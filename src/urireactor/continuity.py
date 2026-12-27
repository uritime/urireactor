"""Advisory gaps derived from two committed project reads. No commands or ticket writes."""

from __future__ import annotations

from collections import defaultdict

from .reactor import _SCOPE, GAP
from .scope_readback import digest, waiting_task

_EXPECTED = {
    "worker-input": "Fresh worker state and a readback of the input needed for the exact native revision.",
    "worker-state": "Fresh, valid worker state and an independent readback of the previous operation.",
    "worker-lost": "Restore observation of the previously visible worker and reconcile its last operation.",
    "task-binding": "One canonical task, owning project, native ticket and current revision.",
    "task-blocked": "Native blocker, owner and independent evidence for the affected ticket revision.",
    "project-read": "Successful read of the identified project and its native ticket store.",
    "activity-read": "Successful bounded read from the configured activity source.",
}


def _dependents(task_id, children):
    """Transitive structural reach, including paths through completed tasks."""
    if task_id is None:
        return []
    seen, pending = {task_id}, [task_id]
    while pending:
        for child in children.get(pending.pop(), ()):
            if child not in seen:
                pending.append(child)
                seen.add(child)
    return sorted(seen - {task_id})


def _wait_delta(before, after):
    """Counter differences are meaningful only between distinct, ordered samples."""
    keys = ("cycle", "stagnation_streak")
    if (any(type(row.get(k)) is not int or row[k] < 0 for row in (before, after) for k in keys)
            or any(type(row.get("saved_at")) not in (int, float) for row in (before, after))):
        return {"sample": "INCOMPLETE"}
    if after == before:
        return {"sample": "UNCHANGED"}
    if after["saved_at"] <= before["saved_at"] or any(after[k] < before[k] for k in keys):
        return {"sample": "DISCONTINUITY"}
    return {"sample": "NEWER", **{k: after[k] - before[k] for k in keys}}


def _conditions(project, tasks, seen):
    """Keep outages at the project level and ambiguous waits at the worker level."""
    if project["state"] != "READ":
        if project["state"] != "NO_TASKS":
            yield "project-read", project["state"], None
        return
    activity = project.get("activity", {}).get("state")
    if activity not in (None, "OBSERVED", "EMPTY", "NOT_QUERIED"):
        yield "activity-read", activity, None

    for row in tasks:
        if row["binding"] != "SINGLE" or not row.get("revision") or not row.get("ticket"):
            yield "task-binding", row["binding"], row
        elif row["status"] == "blocked":
            yield "task-blocked", "blocked", row

    worker = project["worker"]
    state = worker["state"]
    if state == "WAITING_INPUT":
        yield "worker-input", state, waiting_task(project, tasks)
    elif state == "NOT_OBSERVED":
        if project["repo"] in seen:
            yield "worker-lost", state, None
    elif state in ("STALE", "INVALID", "FAILED", "BLOCKED", "UNRECOGNIZED"):
        yield "worker-state", state, None


def episode_key(repo, kind, condition, task_id, ticket, revision, status):
    """Identify one logical episode; active task status transitions do not fork WAITING_INPUT."""
    effective_status = None if kind == "worker-input" and condition == "WAITING_INPUT" else status
    return digest([repo, kind, condition, task_id, ticket, revision, effective_status])


def _gap(event, observed_at, kind, condition, repo, fingerprint):
    scope = "scope://github.com/" + repo
    # Some Git names cannot be addressed as URG scope segments. Keep those
    # observations with the monitor rather than guessing another owner.
    if not _SCOPE.fullmatch(scope):
        scope = event["scope"]
    seed = digest([fingerprint, event["id"]])
    return {"schema": GAP, "id": f"urn:uritime:gap:reactor-{seed[:40]}", "revision": 1, "previous": None,
            "scope": scope, "target": "urn:urireactor:continuity:" + fingerprint,
            "property": "continuity." + kind, "unit": "1", "frame": event["id"],
            "phenomenon": observed_at, "region": None, "conditions": {"state": {"type": "text", "value": condition}},
            "recognized_at": observed_at, "recorded_at": observed_at, "hypothesis": None,
            "expected_evidence": _EXPECTED[kind]}


def _should_retain(item, project_states, task_by_id):
    """Keep unresolved episodes across outages and same-revision state flips."""
    if project_states.get(item["repo"]) not in ("READ", "NO_TASKS"):
        return True
    if item["kind"] not in ("worker-input", "task-blocked") or not item.get("task") or not item.get("revision"):
        return False
    row = task_by_id.get(item["task"])
    return bool(
        row is not None
        and row.get("ticket") == item.get("ticket")
        and row.get("revision") == item.get("revision")
        and row.get("status") != "done"
    )


def readback(current, previous, event, observed_at, missed_slots):
    """Reuse the original gap while a condition recurs. Absence is never proof of resolution."""
    previous = previous or {}
    history = previous.get("continuity", {})
    old = {item["key"]: item for item in history.get("items", ())}
    suspended_old = {item["key"]: item for item in history.get("suspended", ()) if item["key"] not in old}
    workers = {p["repo"]: p["worker"] for p in previous.get("projects", ())}
    seen = set(history.get("observed_workers", ()))
    project_states = {p["repo"]: p["state"] for p in current["projects"]}
    task_by_id = {row["id"]: row for row in current["tasks"]}
    tasks, children = defaultdict(list), defaultdict(list)
    unfinished = set()
    for row in current["tasks"]:
        tasks[row["id"].rsplit("/", 1)[0]].append(row)
        for parent in row["dependencies"]:
            children[parent].append(row["id"])
        if row["binding"] != "SINGLE" or row.get("status") != "done":
            unfinished.add(row["id"])

    items = []
    for project in current["projects"]:
        repo, worker = project["repo"], project["worker"]
        if worker["state"] != "NOT_OBSERVED":
            seen.add(repo)
        for kind, condition, task in _conditions(project, tasks[repo], seen):
            task = task or {}
            ticket = worker.get("waiting_ticket") if kind == "worker-input" else task.get("ticket")
            task_id, revision = task.get("id"), task.get("revision")
            key = episode_key(repo, kind, condition, task_id, ticket, revision, task.get("status"))
            before = old.pop(key, None)
            from_active = before is not None
            if before is None:
                before = suspended_old.pop(key, None)
            else:
                suspended_old.pop(key, None)
            gap = before["gap"] if before else _gap(event, observed_at, kind, condition, repo, key)
            affected = _dependents(task_id, children)
            consecutive = before["consecutive"] + 1 if from_active and missed_slots == 0 else 1
            item = {"key": key, "kind": kind, "state": condition, "repo": repo, "task": task_id,
                    "ticket": ticket, "revision": revision, "gap": gap,
                    "observations": before["observations"] + 1 if before else 1,
                    "consecutive": consecutive,
                    "dependents": affected, "unfinished_dependents": [t for t in affected if t in unfinished]}
            if kind == "worker-input" and from_active and task_id and missed_slots == 0:
                item["wait_delta"] = _wait_delta(workers[repo], worker)
            items.append(item)

    no_longer_observed = sorted(item["gap"]["id"] for item in old.values())
    suspended = []
    for candidate in (*old.values(), *suspended_old.values()):
        if _should_retain(candidate, project_states, task_by_id):
            suspended.append({k: v for k, v in candidate.items() if k != "wait_delta"})
    suspended.sort(key=lambda entry: entry["key"])
    return {"items": items, "observed_workers": sorted(seen),
            "no_longer_observed": no_longer_observed, "suspended": suspended}
