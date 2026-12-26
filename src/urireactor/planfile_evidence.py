"""Opt-in conditional append of an independent receipt reference. See docs/PLANFILE_EVIDENCE.md."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, field
from inspect import Parameter, signature

from .criteria import (
    HASH,
    REVISION,
    Catalog,
    Contract,
    Readback,
    Subject,
    _evaluate,
    _qualified,
)
from .effects import EffectIntent, plan_digest, step_effect
from .native import _TICKET, bindings
from .reactor import ReactorError, _text, instant
from .scope_readback import REPOSITORY, Task, digest

URI = "proc://urireactor/planfile/append-evidence"
COLLECTION = "reactor_evidence"
SECOND = 1_000_000


@dataclass(frozen=True)
class Target:
    """One already opened native Store, independently located and fenced by its owner."""

    store_uri: str
    repository: str
    candidate_sha: str
    store: object


@dataclass(frozen=True)
class Evidence:
    """A trusted in-process snapshot. Fields are never loaded from a delivery or local projection."""

    task: Task
    intent: EffectIntent
    subject: Subject
    reference: str
    verified: Readback = field(repr=False)

    def plan(self):
        return _plan(self.reference)


def _plan(reference):
    return {"uri": URI, "mode": "execute", "cost": 1,
            "payload": {"reference_sha256": hashlib.sha256(reference.encode()).hexdigest()}}


def _require(check):
    if not check:
        raise ReactorError("REACTOR-EVIDENCE", "invalid independent evidence binding")


def prepare(task, catalog, contract, verified, *, policy_sha256, store_uri):
    """Use only after protected authentication, chronology and revocation checks by the designated owners."""
    _require(type(task) is Task and type(catalog) is Catalog and type(contract) is Contract
             and type(contract.subject) is Subject and type(verified) is Readback)
    subject = contract.subject
    repo, _, name = task.id.rpartition("/")
    ids = catalog.ids.get(task.id)
    _require(REPOSITORY.fullmatch(repo) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", name)
             and task.id == subject.task_id and _TICKET.fullmatch(subject.ticket)
             and REVISION.fullmatch(subject.candidate_sha) and subject.revision.strip() == subject.revision
             and task.proposal_hash == subject.proposal_sha256 and catalog.register == subject.register_sha256
             and catalog.sha256 == subject.catalog_sha256 and all(HASH.fullmatch(h) for h in
                 (catalog.register, catalog.sha256, task.proposal_hash, policy_sha256))
             and type(task.criteria) is tuple and type(ids) is tuple and len(ids) == len(task.criteria) > 0
             and len(set(ids)) == len(ids)
             and _qualified(contract, subject, ids, policy_sha256))
    for key, text in zip(ids, task.criteria):
        suffix = hashlib.sha256(text.encode()).hexdigest()[:16]
        _require(re.fullmatch(re.escape(task.id) + r"#[a-z0-9-]+:" + suffix, key))
    # Reuse the monitor's verifier, target and criterion checks for the frozen evidence window.
    # Actual dispatch time is checked by the effect ledger and the independent grant owner.
    decision = _evaluate(contract, verified, ids, verified.issued_at, verified.expires_at)
    _require("evidence_digest" in decision and verified.conclusions)

    identity = digest([subject.task_id, subject.ticket, contract.effect_id, verified.evidence_digest])
    operation = "urn:urireactor:planfile-evidence:" + identity
    profile = digest([asdict(r) for r in contract.requirements])
    reference = _text({
        "schema": "uritime.urireactor/planfile-evidence/v1", "idempotency_key": operation,
        "subject": asdict(subject), "contract_sha256": digest(asdict(contract)), "profile_sha256": profile,
        "policy_sha256": policy_sha256, "store_sha256": digest(store_uri),
        "criteria_sha256": digest(task.criteria), "criterion_ids": list(ids),
        "evidence_sha256": verified.evidence_digest, "readback_sha256": digest(asdict(verified)),
        "verifier_sha256": digest(verified.verifier), "issued_at": verified.issued_at,
        "expires_at": verified.expires_at, "authority": False, "closes_ticket": False,
    })
    intent = EffectIntent(
        effect_id=operation, scope="scope://github.com/" + repo,
        subject="urn:urireactor:ticket:" + digest([subject.task_id, subject.ticket]),
        revision=subject.revision, source="urn:urireactor:verifier:" + digest(verified.verifier),
        event_type="evidence.record", at=instant(verified.issued_at * SECOND),
        expires_at=instant(verified.expires_at * SECOND), policy_sha256=policy_sha256, profile_sha256=profile,
        artifact_sha256=verified.evidence_digest, target=store_uri, plan_sha256=plan_digest(_plan(reference)))
    return Evidence(task, intent, subject, reference, verified)


def _inspect(batch, target):
    """Match the native canonical binding and exact immutable reference. Absence grants no retry."""
    subject, intent = batch.subject, batch.intent
    # Rebuild the entire intent and closed reference from the authenticated readback,
    # including its original expiry. Even a matching plan digest cannot extend the contract.
    contract = batch.verified.contract
    source = contract.subject
    ids = tuple(r.criterion_id for r in contract.requirements)
    catalog = Catalog(source.register_sha256, source.catalog_sha256, {source.task_id: ids})
    if batch != prepare(batch.task, catalog, contract, batch.verified,
                        policy_sha256=contract.policy_digest, store_uri=intent.target):
        return "WRONG_BINDING"
    if (type(target) is not Target or target.store_uri != intent.target
            or target.repository != subject.task_id.rsplit("/", 1)[0]
            or target.candidate_sha != subject.candidate_sha):
        return "WRONG_TARGET"
    store = target.store
    row = bindings(store, [batch.task], subject.register_sha256)[subject.task_id]
    if (row["binding"] != "SINGLE" or row.get("ticket") != subject.ticket
            or not all(row.get(k) is True for k in ("same_register", "same_proposal", "same_criteria"))):
        return "WRONG_BINDING"
    current = store.get_ticket(subject.ticket, repair_index=False)
    if current is None or current.id != subject.ticket:
        return "UNAVAILABLE"
    ticket = current.model_dump(mode="json")
    if ticket.get("updated_at") != row["revision"] or ticket.get("status") != row["status"]:
        return "CHANGED_DURING_READ"
    result = (ticket.get("outputs") or {}).get("result")
    items = [] if result is None else result.get(COLLECTION, [])
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        return "CONFLICT"
    matches = [item for item in items if item.get("idempotency_key") == intent.effect_id]
    if matches:
        return "PRESENT" if len(matches) == 1 and _text(matches[0]) == batch.reference else "CONFLICT"
    return "NOT_OBSERVED" if row["revision"] == subject.revision else "REVISION_CHANGED"


def observe(batch, target):
    """Read only. Even PRESENT requires independent confirmation before resolving an unknown effect."""
    try:
        return _inspect(batch, target)
    except Exception:  # noqa: BLE001 - never disclose storage or verifier internals
        return "UNAVAILABLE"


def _conditional(store):
    param = signature(store.append_ticket_evidence).parameters.get("expected_updated_at")
    return param is not None and param.kind in (Parameter.KEYWORD_ONLY, Parameter.POSITIONAL_OR_KEYWORD)


def step_evidence(reactor, policy, resolve, locate, grant):
    """One protected step. Discovery, authentication, uniqueness and the live grant belong to the host."""
    selected = None

    def route(intent):
        nonlocal selected
        batch = resolve(intent)
        _require(type(batch) is Evidence and batch.intent == intent)
        target = locate(intent)
        state = observe(batch, target)
        _require(state in ("NOT_OBSERVED", "PRESENT") and _conditional(target.store))
        selected = batch, target, state
        return batch.plan()

    def authorize(intent, plan):
        nonlocal selected
        batch, target, state = selected
        permission = grant(intent, plan)
        if not permission:
            return None
        # A concurrent publication, revocation or owner handoff can occur during grant issuance.
        # Require the same protected batch, open store and binding again before recording a start.
        current = locate(intent)
        _require(type(current) is Target and current.store is target.store and resolve(intent) == batch)
        latest = observe(batch, current)
        _require(latest == "PRESENT" or state == latest == "NOT_OBSERVED")
        selected = batch, current, latest
        return permission

    def append(plan, key):
        batch, target, state = selected
        intent = batch.intent
        _require(intent.event_id == key and plan_digest(plan) == intent.plan_sha256)
        if state == "PRESENT":
            # A grant can be slow. Never report success for a reference that disappeared during admission.
            if observe(batch, target) != "PRESENT":
                return {"status": "unclear", "result": None}
            recorded = False
        else:
            # Never refresh expected_updated_at from another read. CAS and deduplication
            # must take place together, under the SDK's own mutation lock.
            try:
                current, recorded = target.store.append_ticket_evidence(
                    batch.subject.ticket, idempotency_key=intent.effect_id, collection=COLLECTION,
                    evidence=json.loads(batch.reference), reason="Independent evidence reference",
                    actor="urireactor", expected_updated_at=batch.subject.revision)
            except Exception:  # noqa: BLE001 - an exception can follow a durable write
                return {"status": "unclear", "result": None}
            if (current is None or current.id != batch.subject.ticket or type(recorded) is not bool
                    or observe(batch, target) != "PRESENT"):
                return {"status": "unclear", "result": None}
        return {"status": "done", "result": {"recorded": recorded, "ticket": batch.subject.ticket,
                "reference_sha256": plan["payload"]["reference_sha256"]}}

    return step_effect(reactor, policy, route, authorize, append)
