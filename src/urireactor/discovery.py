"""Historical sources and independent read binding checks (docs/DISCOVERY.md)."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass

from .matching import _count, _uri
from .measure import _HASH, _REVISION, _VERSION
from .reactor import _SCOPE, ReactorError
from .scope_readback import CHECKOUT, _unique

_FIELDS = {"repo", "revision", "readme_blob", "source_url", "tags"}
_TAG = re.compile("[a-z][a-z0-9._-]*")
_READ = frozenset({"pure", "read"})


@dataclass(frozen=True)
class Source:
    repo: str
    revision: str
    readme_blob: str
    inventory_sha256: str


@dataclass(frozen=True)
class Link:
    """Verified outside the Reactor. Never construct from a candidate or an executor's own claims."""

    source: Source
    scope: str
    capability: str
    executor: str
    uri: str
    version: str
    catalog_revision: str
    artifact_sha256: str
    by: str
    evidence_sha256: str
    issued_at: int
    expires_at: int


def _pinned(source):
    return (type(source) is Source and CHECKOUT.fullmatch(source.repo)
            and source.repo.split("/")[1] not in {".", ".."}
            and _REVISION.fullmatch(source.revision) and _REVISION.fullmatch(source.readme_blob)
            and len(source.revision) == len(source.readme_blob) and _HASH.fullmatch(source.inventory_sha256))


def _tags(values):
    if (type(values) not in (list, tuple) or not all(type(v) is str and _TAG.fullmatch(v) for v in values)
            or len(values) != len(set(values))):
        raise ReactorError("REACTOR-DISCOVERY", "expected distinct source tags")
    return set(values)


def discover(raw, expected_sha256, required_tags):
    """Return all exact tag matches in repository order. No URL lookup, registry write or selection."""
    if type(raw) is not bytes or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ReactorError("REACTOR-DISCOVERY", "source inventory digest mismatch")
    wanted = _tags(required_tags)
    rows = json.loads(raw, object_pairs_hook=_unique)
    if type(rows) is not list:
        raise ReactorError("REACTOR-DISCOVERY", "expected a source list")
    seen, hits = set(), []
    for row in rows:
        if (type(row) is not dict or not _FIELDS <= row.keys() <= _FIELDS | {"description", "status"}
                or not all(type(value) is str for key, value in row.items() if key != "tags")):
            raise ReactorError("REACTOR-DISCOVERY", "wrong fields of a source")
        source = Source(row["repo"], row["revision"], row["readme_blob"], expected_sha256)
        tags = _tags(row["tags"])
        if (not _pinned(source) or not tags or source.repo.lower() in seen
                or row["source_url"] != f"https://github.com/{source.repo}/blob/{source.revision}/README.md"):
            raise ReactorError("REACTOR-DISCOVERY", "ambiguous or unpinned source")
        seen.add(source.repo.lower())
        if wanted and wanted <= tags:
            hits.append(source)
    return tuple(sorted(hits, key=lambda source: source.repo))


def _current(link, source, scope, capability, checker, now):
    return (type(link) is Link and (link.source, link.scope, link.capability) == (source, scope, capability)
            and link.by == checker and _uri(link.executor) and _uri(link.uri)
            and checker not in (link.executor, link.uri)
            and (_VERSION.fullmatch(link.version) or _REVISION.fullmatch(link.version))
            and re.fullmatch("sha256:[a-f0-9]{64}", link.catalog_revision)
            and _HASH.fullmatch(link.artifact_sha256) and _HASH.fullmatch(link.evidence_sha256)
            and all(_count(n) for n in (now, link.issued_at, link.expires_at))
            and 0 < link.issued_at <= now < link.expires_at)


def _read(link, registry, context, catalog):
    from urtlog.dsl import OperationUri, parse_utc_us
    from urtlog.poa_catalog import ISSUER

    path = OperationUri.parse(link.uri).op_path
    rows = registry.decision_candidates(context, catalog, allowed_effects=_READ,
                                        include_mutating_proposals=False, prefix=path)
    # Native prefix search may include neighbours. Never fall back to an alias or the first row.
    row, = (item for item in rows if item["address"] == link.uri)
    # A caller may be allowed to see the declaration without the permissions required for the read.
    local = catalog.advisory_binding(link.uri)
    if (local is None or local.uri != link.uri or local.version != link.version
            or not set(local.required_permissions) <= context.all_memberships
            or set(local.effects) != set(row["effects"])):
        return None
    meta = row["metadata"]
    if (row["kind"] == "uri" and row["owner"] == ISSUER and row["path_key"] == path
            and row["canonical"] is True and row["available"] is True
            and row["revision"] == link.catalog_revision and row["effects"] and set(row["effects"]) <= _READ
            and meta["binding_version"] == link.version and meta["candidate_class"] == "advisory_read"
            and meta["execution_allowed"] is False and meta["requires_owner_admission"] is False
            and meta["proposal_only"] is False):
        return parse_utc_us(row["expires_at"])
    return None


def read_binding(source, scope, capability, *, checker, readback, registry, context, catalog, clock):
    """Require one verified link and one visible, current native binding. Never dispatch an operation."""
    unknown = {"status": "UNKNOWN", "binding": None, "execution_allowed": False}
    try:
        from urtlog.adapters import PolyglotUriCatalog
        from urtlog.registry import UnifiedRegistry
        from urtlog.security import AccessContext

        if not (_pinned(source) and _SCOPE.fullmatch(scope) and _uri(capability) and _uri(checker)
                and type(context) is AccessContext and type(catalog) is PolyglotUriCatalog
                and type(registry) is UnifiedRegistry):
            return unknown
        start = clock()
        link, = readback(context, source, scope, capability)
        if not _current(link, source, scope, capability, checker, start):
            return unknown
        catalog_expiry = _read(link, registry, context, catalog)
        if catalog_expiry is None:
            return unknown
        expires = min(link.expires_at, catalog_expiry)
        end = clock()
        if not _count(end) or not start <= end < expires:
            return unknown
    except Exception:
        # A missing adapter, unavailable verifier or incomplete record cannot establish a binding.
        return unknown
    binding = {**asdict(link), "review_expires_at": link.expires_at, "catalog_expires_at": catalog_expiry,
               "expires_at": expires}
    return {"status": "ADVISORY_READ", "binding": binding, "execution_allowed": False}
