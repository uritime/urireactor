"""Synthetic authenticated inputs. The proposal integration runs only in an isolated store."""

import hashlib
import json
import os
import sys
import tempfile
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.criteria import Catalog, Contract, Readback, Requirement, Subject
from urireactor.planfile_evidence import Target
from urireactor.reactor import ReactorError
from urireactor.scope_readback import Task
from urireactor.taskinity_readback import _check_api, preview

REPO = "example/app"
NAME = REPO + "/change"
PROJECT = "github.com/" + REPO
HEAD = "a" * 40
T = 1_800_000_000
POLICY = "b" * 64
REV = "2026-12-26T01:02:03.123456Z"
TEXT = ("Check code", "Check target")
IDS = tuple(NAME + "#check:" + hashlib.sha256(text.encode()).hexdigest()[:16] for text in TEXT)
CATALOG = Catalog("c" * 64, "d" * 64, {NAME: IDS})
PROPOSAL = {"schema": "planfile.ticket-proposal.v1", "proposal_id": NAME, "dedupe_key": "scope:" + NAME,
            "name": "Fixture", "acceptance_criteria": list(TEXT), "source": {"tool": "scope-project-projection",
            "finding_id": NAME, "artifact_digest": CATALOG.register}}


def replies(row):
    version = row["updated_at"].replace("Z", "+00:00")
    item = {"id": row["id"], "status": row["status"], "labels": row["labels"], "revision": version,
            "title": row["name"]}
    fields = ("timestamp", "actor", "action", "changes", "reason")
    history = [{k: entry[k] for k in fields if k in entry} for entry in row["history"]]
    return [{"ok": True, "project": PROJECT, "ticket": item},
            {"ok": True, "project": PROJECT, "ticket_id": row["id"], "revision": version, "receipts": history}]


def transport(pair):
    return lambda path: (200, json.dumps(pair[int(path.endswith("/receipts"))]).encode())


class RawResponseTests(unittest.TestCase):
    def setUp(self):
        self.row = {"id": "PLF-001", "status": "open", "updated_at": REV, "labels": ["dedupe:scope:" + NAME],
                    "name": "Fixture", "sprint": "current", "priority": "normal",
                    "history": [{"actor": "private", "changes": ["name"]}]}

    def test_native_utc_and_offset_are_the_same_instant(self):
        pair = replies(self.row)
        pair[1]["revision"] = "2026-12-26T02:02:03.123456+01:00"
        _check_api(transport(pair), PROJECT, self.row)

    def test_check_both_envelopes_before_client_normalization(self):
        for index in (0, 1):
            for field, value in (("project", "github.com/example/other"), ("ok", False),
                                 ("ok", 1), ("execute", True), ("scope", PROJECT)):
                with self.subTest(index=index, field=field, value=value), self.assertRaises(ValueError):
                    pair = replies(self.row)
                    pair[index][field] = value
                    _check_api(transport(pair), PROJECT, self.row)
            for value in (1, True, REV[:-1], REV.replace("456", "457"), REV.replace("456", "4567"),
                          REV.replace("Z", "-00:00"), None):
                with self.subTest(index=index, value=value), self.assertRaises(ValueError):
                    pair = replies(self.row)
                    (pair[0]["ticket"] if index == 0 else pair[1])["revision"] = value
                    _check_api(transport(pair), PROJECT, self.row)

    def test_other_ticket_labels_status_or_history(self):
        for index, field, value in ((0, "id", "PLF-002"), (0, "labels", []), (0, "status", "done"),
                                    (0, "title", "other"), (0, "project", PROJECT + "/other"),
                                    (0, "priority", "critical"), (0, "ticket_id", "PLF-002"),
                                    (1, "ticket_id", "PLF-002"), (1, "receipts", []), (1, "receipts", {}),
                                    (1, "receipts", [{"actor": "another", "changes": ["name"]}])):
            with self.subTest(field=field), self.assertRaises(ValueError):
                pair = replies(self.row)
                (pair[1] if index else pair[0]["ticket"])[field] = value
                _check_api(transport(pair), PROJECT, self.row)

    def test_reject_duplicate_keys_bad_http_and_malformed_json(self):
        good = json.dumps(replies(self.row)[0]).encode()
        duplicate = good.replace(b'"PLF-001"', b'"PLF-002", "id": "PLF-001"')
        for status, body in ((403, good), (202, good), (200, duplicate), (200, b"{"), (200, b"\xff")):
            with self.subTest(status=status), self.assertRaises(ValueError):
                _check_api(lambda path: (status, body) if not path.endswith("/receipts") else
                           transport(replies(self.row))(path), PROJECT, self.row)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        try:
            from planfile import Planfile
            from planfile.proposals import admit
        except ImportError:
            self.skipTest("requires native Planfile proposals")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        env = patch.dict(os.environ, PLANFILE_MIRROR_WRITE="0", PLANFILE_OPERATIONAL_STORE="0",
                         GIT_CEILING_DIRECTORIES=folder.name)
        env.start()
        self.addCleanup(env.stop)
        self.root = str(Path(folder.name) / "isolated")
        self.pf = Planfile(self.root)
        receipt, = admit(self.pf, [PROPOSAL])["receipts"]
        self.row = self.pf.get_ticket(receipt["ticket_id"]).model_dump(mode="json")
        self.task = Task(NAME, "pilot", "P1", (), receipt["proposal_hash"], TEXT)
        self.sub = Subject(NAME, self.row["id"], self.row["updated_at"], HEAD, CATALOG.register,
                           self.task.proposal_hash, CATALOG.sha256)
        requirements = tuple(Requirement(key, "test", "e" * 64, "f" * 64, "urn:fixture:target") for key in IDS)
        self.contract = Contract(self.sub, POLICY, "op-1", ("worker",), ("reviewer",), requirements)
        self.proof = Readback(self.contract, "reviewer", "1" * 64, T, T + 120, "NO_EFFECT", ((IDS[0], "success"),))
        self.target = Target("urn:fixture:store", REPO, HEAD, self.pf.store)
        self.read = Mock(side_effect=transport(replies(self.row)))
        self.collector = Mock()
        self.collector.resolve.return_value = self.contract
        self.collector.verified.return_value = self.proof

    def check(self, **kw):
        settings = dict(task=self.task, catalog=CATALOG, proposal=PROPOSAL, target=self.target, subject=self.sub,
                        read=self.read, collector=self.collector, policy_sha256=POLICY, previous={}, now=T, deadline=T + 1)
        return preview(**{**settings, **kw})

    def test_one_preview_after_repeated_delivery_without_any_write(self):
        from planfile import Planfile
        from planfile.proposals import admit
        with patch("planfile.proposals.admit", wraps=admit) as call:
            result = self.check()
            call.assert_called_once()
            self.assertIsNone(call.call_args.args[0])
            self.assertEqual(call.call_args.kwargs, {"dry_run": True})
        path = f"/projects/{PROJECT}/tickets/{self.sub.ticket}"
        self.assertEqual([c.args[0] for c in self.read.call_args_list], [path, path + "/receipts"])
        self.assertEqual(result["review"]["remaining"], [IDS[1]])
        self.assertEqual(result["preview"], {"mode": "dry-run", "proposal_id": NAME,
                                             "proposal_hash": self.task.proposal_hash})
        self.assertFalse(result["execution_allowed"] or result["review"]["authority"])
        self.assertNotIn("Fixture", json.dumps(result))
        other = Planfile(self.root)
        self.assertEqual(self.check(target=replace(self.target, store=other.store), previous=result["review"]), result)
        self.assertEqual([t.model_dump(mode="json") for t in other.list_tickets()], [self.row])

    def test_unknown_done_unqualified_or_regression_cannot_call_admit(self):
        complete = tuple((key, "success") for key in IDS)
        with patch("planfile.proposals.admit") as call:
            for proof, action in ((None, "HOLD_FOR_READBACK"),
                                  (replace(self.proof, effect="UNKNOWN_EFFECT"), "HOLD_FOR_READBACK"),
                                  (replace(self.proof, effect="VERIFIED_EFFECT"), "VERIFY_ONLY"),
                                  (replace(self.proof, conclusions=complete), "NO_NEW_WORK"),
                                  (replace(self.proof, conclusions=((IDS[1], "failure"),)), "HOLD_FOR_READBACK"),
                                  (replace(self.proof, verifier="worker"), "HOLD_FOR_READBACK"),
                                  (replace(self.proof, expires_at=T), "HOLD_FOR_READBACK")):
                with self.subTest(action=action):
                    self.collector.verified.return_value = proof
                    result = self.check()
                    self.assertIsNone(result["preview"])
                    self.assertEqual(result["review"]["action"], action)
            call.assert_not_called()

    def test_preserve_previously_verified_effect_across_review_changes(self):
        self.collector.verified.return_value = replace(self.proof, effect="VERIFIED_EFFECT", issued_at=T - 1)
        last = self.check()["review"]
        self.collector.verified.return_value = self.proof
        result = self.check(previous=last)
        self.assertIsNone(result["preview"])
        self.assertEqual(result["review"]["reason"], "CONFLICTING_EFFECT")

    def test_incomplete_or_unrelated_previous_review(self):
        self.collector.verified.return_value = replace(self.proof, effect="VERIFIED_EFFECT", issued_at=T - 1)
        report = self.check()
        self.collector.verified.return_value = self.proof
        for bad in (report, dict(report["review"], confirmed_effects=[]),
                    dict(report["review"], criteria=[{"id": "other/repo/task#check:1"}])):
            with self.subTest(), self.assertRaises(ReactorError):
                self.check(previous=bad)

    def test_bind_all_inputs_before_read(self):
        for change in (dict(proposal=dict(PROPOSAL, name="other")), dict(proposal=dict(PROPOSAL, executor="shell")),
                       dict(task=replace(self.task, criteria=TEXT[::-1])), dict(catalog=replace(CATALOG, ids={NAME: IDS[::-1]})),
                       dict(subject=replace(self.sub, revision=REV)), dict(subject=replace(self.sub, ticket="PLF-765")),
                       dict(subject=replace(self.sub, candidate_sha="1" * 40)),
                       dict(target=replace(self.target, repository="example/other"))):
            with self.subTest(field=next(iter(change))), self.assertRaises(ReactorError):
                self.check(**change)
        self.read.assert_not_called()
        self.collector.resolve.assert_not_called()

    def test_failed_or_contradictory_transport_reaches_no_verifier(self):
        pair = replies(self.row)
        pair[1]["ticket_id"] = "PLF-765"
        for read in (transport(pair), Mock(side_effect=RuntimeError("not for output"))):
            with self.assertRaises(ReactorError) as error:
                self.check(read=read)
            self.assertNotIn("not for output", str(error.exception))
        self.collector.resolve.assert_not_called()

    def test_ticket_changes_during_review(self):
        def changed(subject):
            self.pf.update_ticket(subject.ticket, name="Revised after inspection")
            return self.proof
        self.collector.verified.side_effect = changed
        with patch("planfile.proposals.admit") as call, self.assertRaises(ReactorError):
            self.check()
        call.assert_not_called()
