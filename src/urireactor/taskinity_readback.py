"""Read the native Taskinity API and qualify a proposal preview. See docs/TASKINITY_READBACK.md."""

from __future__ import annotations

import hashlib
import json
import re
from copy import deepcopy
from datetime import datetime

from . import criteria
from .native import _TICKET, bindings
from .planfile_evidence import Target
from .reactor import ReactorError, _URI
from .scope_readback import REPOSITORY, Task, _unique, digest

_TIME = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                   r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-5][0-9])")
_HISTORY = ("timestamp", "actor", "action", "changes", "reason")


def _require(ok):
    if not ok:
        raise ValueError("unbound readback")


def _revision(text):
    # The native Ticket model emits Z. Taskinity uses datetime.isoformat().
    _require(type(text) is str and _TIME.fullmatch(text) and not text.endswith("-00:00"))
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _reply(read, path, project, fields):
    status, body = read(path)
    _require(type(status) is int and status == 200 and type(body) is bytes and 0 < len(body) <= 16_777_216)
    data = json.loads(body.decode("utf-8"), object_pairs_hook=_unique)
    _require(type(data) is dict and set(data) == {"ok", "project", *fields}
             and data["ok"] is True and data["project"] == project)
    return data


def _check_api(read, project, ticket):
    key = ticket["id"]
    path = f"/projects/{project}/tickets/{key}"
    version = _revision(ticket["updated_at"])
    item = _reply(read, path, project, ("ticket",))["ticket"]
    _require(type(item) is dict and _revision(item.pop("revision")) == version)
    # Check every supplied field of the native agent projection. Never copy text into the result.
    expected = {"id": key, "status": ticket["status"], "labels": ticket["labels"],
                "title": ticket["name"], "description": ticket.get("description") or "",
                "priority": ticket["priority"], "sprint": ticket["sprint"],
                "executor_kind": (ticket.get("executor") or {}).get("kind", "human"),
                "execution_state": (ticket.get("execution") or {}).get("state", "pending"),
                "notes": (ticket.get("outputs") or {}).get("notes") or [],
                "uri_processes": (ticket.get("inputs") or {}).get("uri_processes") or [],
                "blocked_by": ticket.get("blocked_by") or []}
    _require({"id", "status", "labels"} <= item.keys() <= expected.keys()
             and digest(item) == digest({k: expected[k] for k in item}))
    result = _reply(read, path + "/receipts", project, ("ticket_id", "revision", "receipts"))
    # History describes changes, never the conclusion of an independent verifier.
    history = [{k: entry[k] for k in _HISTORY if k in entry} for entry in ticket["history"]]
    _require(result["ticket_id"] == key and _revision(result["revision"]) == version
             and digest(result["receipts"]) == digest(history))


def _native(target, task, subject):
    store = target.store
    row = bindings(store, [task], subject.register_sha256)[task.id]
    _require(row["binding"] == "SINGLE" and row["ticket"] == subject.ticket
             and row["revision"] == subject.revision
             and all(row.get(k) is True for k in ("same_register", "same_proposal", "same_criteria")))
    ticket = store.get_ticket(subject.ticket, repair_index=False).model_dump(mode="json")
    _require(ticket["id"] == subject.ticket and ticket["updated_at"] == subject.revision
             and ticket["status"] == row["status"])
    return row, ticket


def _preview(task, catalog, proposal, target, subject, read, collector, policy, previous, now, deadline):
    from planfile.proposals import admit, validate_bundle

    _require(type(subject) is criteria.Subject and type(target) is Target and type(task) is Task
             and type(catalog) is criteria.Catalog and type(previous) is dict
             and type(now) is int and type(deadline) is int and 0 < now < deadline)
    repo, _, name = task.id.rpartition("/")
    _require(REPOSITORY.fullmatch(repo) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", name)
             and repo == target.repository and _URI.fullmatch(target.store_uri)
             and criteria.REVISION.fullmatch(target.candidate_sha) and _TICKET.fullmatch(subject.ticket)
             and all(criteria.HASH.fullmatch(h) for h in (task.proposal_hash, catalog.sha256, catalog.register, policy))
             and subject == criteria.Subject(task.id, subject.ticket, subject.revision, target.candidate_sha,
                                             catalog.register, task.proposal_hash, catalog.sha256))
    ids = catalog.ids[task.id]
    _require(type(ids) is tuple and len(set(ids)) == len(ids) == len(task.criteria) > 0
             and type(task.criteria) is tuple)
    for key, text in zip(ids, task.criteria):
        suffix = hashlib.sha256(text.encode()).hexdigest()[:16]
        _require(re.fullmatch(re.escape(task.id) + r"#[a-z0-9-]+:" + suffix, key))
    frozen = criteria.Catalog(catalog.register, catalog.sha256, {task.id: ids})
    prior = deepcopy(previous)
    # The monitor commits one review per task. Passing the surrounding report
    # instead would silently discard effect confirmations and watermarks.
    if prior:
        _require(prior["authority"] is False and prior["closes_ticket"] is False and prior["criteria"]
                 and all(c["id"].startswith(task.id + "#") for c in prior["criteria"])
                 and (prior["effect"] != "VERIFIED_EFFECT" or prior["effect_key"] in prior["confirmed_effects"]))
    candidate, = validate_bundle([proposal])
    _require(candidate.proposal_id == candidate.source.finding_id == task.id
             and candidate.source.tool == "scope-project-projection"
             and candidate.source.artifact_digest == catalog.register and candidate.dedupe_key == "scope:" + task.id
             and candidate.acceptance_criteria == task.criteria and candidate.proposal_hash == task.proposal_hash)

    row, ticket = _native(target, task, subject)
    before = digest(ticket)
    _check_api(read, "github.com/" + repo, ticket)
    project = {"repo": repo, "head": target.candidate_sha, "state": "READ", "alias": False}
    observed = dict(row, id=task.id, expected_proposal_hash=task.proposal_hash)
    review = criteria.decide(observed, project, frozen, collector, policy, now, deadline, previous=prior)

    # Recheck the native snapshot after the transport and independent callbacks.
    current, snapshot = _native(target, task, subject)
    _require(current == row and digest(snapshot) == before)
    preview = None
    if review["action"] == "PROPOSE_RESIDUAL":
        _require(review["effect"] == "NO_EFFECT" and review["remaining"] and row["status"] == "open")
        # No client is passed to the SDK. It cannot create or reuse a ticket here.
        checked = admit(None, [json.loads(candidate.canonical_json())], dry_run=True)
        _require(checked["mode"] == "dry-run" and checked["proposal_ids"] == [task.id]
                 and checked["selected"] == 1 and checked["receipts"] == [])
        preview = {"mode": "dry-run", "proposal_id": task.id, "proposal_hash": task.proposal_hash}
    return {"schema": "urireactor.taskinity-readback/v1", "task_id": task.id, "ticket": subject.ticket,
            "revision": subject.revision, "review": review, "preview": preview, "execution_allowed": False}


def preview(task, catalog, proposal, *, target, subject, read, collector, policy_sha256, previous, now, deadline):
    """Check two authenticated native GET responses and preview only a verified residual.

    The caller owns the fixed native Target, Subject, current contract, clock and previous
    committed review ({} on first observation). read(path) returns (HTTP status, raw bytes).
    A missing or conflicting binding stops the preview. Never route or dispatch its result.
    """
    try:
        return _preview(task, catalog, proposal, target, subject, read, collector, policy_sha256,
                        previous, now, deadline)
    except Exception:  # noqa: BLE001 - response bodies, SDK errors and transport details may be private.
        raise ReactorError("REACTOR-TASKINITY", "cannot verify the native ticket readback") from None
