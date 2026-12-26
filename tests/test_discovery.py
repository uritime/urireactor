import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.discovery import Link, Source, discover, read_binding


def candidate(name="lab/a", tags=("audit", "event")):
    rev = "a" * 40
    return {"repo": name, "revision": rev, "readme_blob": "b" * 40, "tags": list(tags),
            "source_url": f"https://github.com/{name}/blob/{rev}/README.md",
            "description": "free text", "status": "unverified"}


def pinned(rows):
    raw = json.dumps(rows).encode()
    return raw, hashlib.sha256(raw).hexdigest()


class Sources(unittest.TestCase):
    def test_exact_pins_and_all_requested_tags(self):
        raw, pin = pinned([candidate("lab/b"), candidate("lab/c", ["event"]), candidate()])
        hits = discover(raw, pin, ["event", "audit"])
        self.assertEqual(hits, tuple(Source(repo, "a" * 40, "b" * 40, pin) for repo in ("lab/a", "lab/b")))
        self.assertEqual((), discover(raw, pin, []))
        self.assertEqual((), discover(raw, pin, ["even"]))
        self.assertEqual((), discover(*pinned([]), ["audit"]))

    def test_a_bad_pin_or_untrusted_field_invalidates_the_inventory(self):
        row = candidate()
        for change in ({"repo": "lab/.."}, {"revision": "main"}, {"readme_blob": "abc"},
                       {"source_url": row["source_url"].replace(row["revision"], "main")},
                       {"source_url": row["source_url"] + "?query"}, {"tags": ["audit", "audit"]},
                       {"execution_allowed": True}, {"tags": "audit"}):
            with self.subTest(change), self.assertRaises(ValueError):
                discover(*pinned([candidate(), {**candidate("lab/b"), **change}]), ["event"])
        raw, pin = pinned([row])
        with self.assertRaises(ValueError):
            discover(raw + b" ", pin, ["audit"])
        duplicate = raw.replace(b'"repo":', b'"repo":"lab/b","repo":')
        with self.assertRaises(ValueError):
            discover(duplicate, hashlib.sha256(duplicate).hexdigest(), ["audit"])
        with self.assertRaises(ValueError):
            discover(*pinned([row, row]), ["audit"])


T0 = 1_800_000_000_000_000
URI = "proc://example/observer/inspect/v1"
CHECKER, CAP = "urn:example:judge", "urn:example:capability:inspect"
SCOPE = "scope://example.com/lab/test"


@unittest.skipUnless(importlib.util.find_spec("urtlog"), "requires URTLog")
class ReadBindings(unittest.TestCase):
    def setUp(self):
        from urtlog.adapters import PolyglotUriCatalog
        from urtlog.registry import UnifiedRegistry
        from urtlog.security import AccessContext

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = UnifiedRegistry(tmp.name)
        self.addCleanup(self.registry.close)
        self.catalog = PolyglotUriCatalog()
        self.reader = AccessContext("tester", roles=frozenset({"observe"}))
        self.handler = mock.Mock(side_effect=AssertionError("unexpected execution"))
        self.addCleanup(self.handler.assert_not_called)
        self.cap = self.catalog.register_python(URI, self.handler, effects=("read",),
                                                required_permissions=("observe",), version="2.1")
        self.clock = mock.patch("urtlog.registry._utc_now_us", return_value=T0)
        self.clock.start()
        self.addCleanup(self.clock.stop)
        self.source, = discover(*pinned([candidate()]), ["audit"])
        self.link = Link(self.source, SCOPE, CAP, "urn:example:reader", URI, "2.1", self.publish(),
                         "c" * 64, CHECKER, "d" * 64, T0 - 1, T0 + 80_000_000)

    def publish(self, effects=("read",)):
        from urtlog.dsl import format_utc_us
        from urtlog.poa_catalog import ISSUER, SCHEMA

        item = {"uri": URI, "system": "fixture", "kind": "process", "desc": "test observer",
                "canonical": True, "effects": list(effects), "aliases": [URI + "-alias"]}
        document = {"schema": SCHEMA, "issuer": ISSUER, "declarations": [item]}
        body = json.dumps(document, sort_keys=True, separators=(",", ":")).encode()
        document.update(revision="sha256:" + hashlib.sha256(body).hexdigest(),
                        issued_at=format_utc_us(T0 - 1), expires_at=format_utc_us(T0 + 60_000_000))
        with mock.patch("urtlog.registry.fetch_poa_catalog", return_value=document):
            return self.registry.refresh_poa_catalog()

    def inspect(self, **changes):
        options = dict(registry=self.registry, context=self.reader, catalog=self.catalog, checker=CHECKER,
                       readback=lambda *_: [self.link], clock=lambda: T0)
        return read_binding(self.source, SCOPE, CAP, **{**options, **changes})

    def unknown(self, **changes):
        self.assertEqual(self.inspect(**changes), {"status": "UNKNOWN", "binding": None, "execution_allowed": False})

    def test_exact_read_has_no_authority_and_ends_at_the_earlier_expiry(self):
        before = self.registry.conn.total_changes
        readback = mock.Mock(return_value=[self.link])
        result = self.inspect(readback=readback)
        readback.assert_called_once_with(self.reader, self.source, SCOPE, CAP)
        self.assertEqual(result["status"], "ADVISORY_READ")
        self.assertIs(result["execution_allowed"], False)
        self.assertEqual(result["binding"]["uri"], URI)
        self.assertEqual(result["binding"]["expires_at"], T0 + 60_000_000)
        self.assertEqual(result["binding"]["review_expires_at"], self.link.expires_at)
        self.assertEqual(result["binding"]["catalog_expires_at"], T0 + 60_000_000)
        self.assertNotIn("test observer", json.dumps(result))
        self.assertEqual(before, self.registry.conn.total_changes)

    def test_acl_permissions_and_conflicting_local_registrations(self):
        from urtlog.security import AccessContext

        self.unknown(context=AccessContext("no-role"))
        self.unknown(context=replace(self.reader, max_sensitivity="public"))
        self.catalog.register(replace(self.cap, version="2.2"))
        self.unknown()

    def test_listing_a_binding_does_not_satisfy_its_required_permissions(self):
        from urtlog.adapters import PolyglotUriCatalog

        allowed = replace(self.reader, roles=frozenset({"observe", "inspect"}))
        for visible, required in (("observe", "inspect"), ("inspect", "observe")):
            with self.subTest(visible=visible, required=required):
                catalog = PolyglotUriCatalog()
                catalog.register(replace(self.cap, advisory_permissions=(visible,), required_permissions=(required,)))
                self.unknown(catalog=catalog)
                self.assertEqual(self.inspect(catalog=catalog, context=allowed)["status"], "ADVISORY_READ")

    def test_no_fallback_to_a_tag_alias_or_other_review(self):
        for change in ({"source": replace(self.source, revision="e" * 40)},
                       {"source": replace(self.source, readme_blob="e" * 40)},
                       {"source": replace(self.source, inventory_sha256="e" * 64)},
                       {"scope": SCOPE + "/other"}, {"capability": CAP + "-other"},
                       {"version": "2.0"}, {"uri": URI + "-alias"}, {"uri": URI + "?name=read"},
                       {"artifact_sha256": ""}, {"evidence_sha256": "bad"}, {"by": "urn:example:runner"},
                       {"catalog_revision": "sha256:" + "e" * 64}, {"issued_at": T0 + 1}, {"expires_at": T0}):
            with self.subTest(change):
                self.unknown(readback=lambda *_: [replace(self.link, **change)])

    def test_missing_ambiguous_or_unavailable_proof(self):
        self.unknown(readback=lambda *_: [])
        self.unknown(readback=lambda *_: [self.link, replace(self.link, version="2.2")])
        self.unknown(readback=lambda *_: [self.link.__dict__])
        self.unknown(readback=mock.Mock(side_effect=OSError("private diagnostic")))
        self.unknown(readback=lambda *_: [replace(self.link, by=self.link.executor)], checker=self.link.executor)
        self.unknown(registry=None)
        self.unknown(catalog=None)
        self.unknown(context=None)
        self.unknown(context={"principal": "tester", "roles": ["observe"]})
        fake = mock.Mock()
        self.unknown(registry=fake)
        fake.decision_candidates.assert_not_called()

    def test_a_real_catalog_without_the_exact_read_binding_is_inconclusive(self):
        from urtlog.adapters import PolyglotUriCatalog

        self.unknown(catalog=PolyglotUriCatalog())
        for change in ({"effects": ("write",)}, {"metadata": {"status": "disabled"}},
                       {"proposal_only": True}, {"handler": None}, {"version": None}):
            catalog = PolyglotUriCatalog()
            catalog.register(replace(self.cap, **change))
            with self.subTest(change):
                self.unknown(catalog=catalog)

    def test_clock_rollback_and_expiry_during_readback(self):
        self.unknown(clock=mock.Mock(side_effect=[T0, T0 - 1]))
        self.unknown(clock=mock.Mock(side_effect=[T0, T0 + 60_000_000]))
        self.unknown(readback=lambda *_: [replace(self.link, expires_at=T0 + 1)],
                     clock=mock.Mock(side_effect=[T0, T0 + 1]))

    def test_duplicated_or_mutating_registry_entries_cannot_qualify(self):
        row, = self.registry.decision_candidates(self.reader, self.catalog)
        for rows in ([row, row], [{**row, "effects": ["write"]}], [{**row, "canonical": False}],
                     [{**row, "metadata": {**row["metadata"], "execution_allowed": True}}]):
            with mock.patch.object(self.registry, "decision_candidates", return_value=rows):
                self.unknown()
