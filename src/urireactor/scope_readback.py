"""Read the Scope inventory as data. A proposal, status or gate is never a grant."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

REPOSITORY = re.compile(r"[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*")
CHECKOUT = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*/[a-zA-Z0-9_.-]+")
GATES = "github.com/uritime/urireactor/docs/planfile/rollout-gates.json"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key in inventory")
        result[key] = value
    return result


def _bytes(root, name):
    path = root / name
    if path.resolve() != path or not path.is_file() or path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("unsafe or unavailable inventory document")
    return path.read_bytes()


def _load(root, name):
    return json.loads(_bytes(root, name), object_pairs_hook=_unique)


@dataclass(frozen=True)
class Task:
    id: str
    stage: str
    priority: str
    dependencies: tuple
    proposal_hash: str
    criteria: tuple


@dataclass(frozen=True)
class Inventory:
    register: str
    projects: dict[str, tuple[Task, ...]]
    checks: dict[str, list[str]]

    def fingerprint(self):
        return digest([self.register, self.checks, {
            repo: [(t.id, t.stage, t.proposal_hash) for t in tasks]
            for repo, tasks in self.projects.items()
        }])


def checkout_map(projects, pairs):
    """Only explicit operator paths inside the workspace. An alias still needs native identity checks."""
    result = {}
    for pair in pairs:
        canonical, _, physical = pair.partition("=")
        if (canonical not in projects or canonical in result or not CHECKOUT.fullmatch(physical)
                or physical.split("/")[1] in (".", "..")):
            raise ValueError("invalid checkout mapping")
        result[canonical] = physical
    if len({result.get(repo, repo).lower() for repo in projects}) != len(projects):
        raise ValueError("two scopes would share a checkout")
    return result


class UnsupportedPlanfile(RuntimeError):
    """The optional SDK lacks an API required for a safe read."""


def _validated_bundle(bundle):
    try:
        from planfile.proposals import validate_bundle
    except ImportError as exc:
        raise UnsupportedPlanfile("Planfile proposal validation is unavailable") from exc
    return validate_bundle(bundle)


def load_inventory(directory, expected_sha256):
    root = Path(directory).resolve(strict=True)
    raw = _bytes(root, "task-register.json")
    sha = hashlib.sha256(raw).hexdigest()
    index, gates = _load(root, "project-planfile-index.json"), _load(root, GATES)
    if (sha != expected_sha256 or sha != index["task_register_sha256"] or sha != gates["task_register_sha256"]
            or index["no_admission"] is not True or gates["execution_allowed"] is not False
            or gates["schema"] != "scope.reactor-rollout/v1-proposal"):
        raise ValueError("register, index or non-executing gates do not agree")
    register = json.loads(raw, object_pairs_hook=_unique)
    tasks = _unique((t["id"], t) for t in register["tasks"])
    if (register["schema"] != "scope-reconciliation/v1-proposal" or not tasks
            or len(tasks) != index["proposal_count"] or len(index["projects"]) != index["project_count"]):
        raise ValueError("invalid register or counts")
    stages, checks = {}, {}
    for group in gates["stages"]:
        stage = group["stage"]
        if stage in checks or group["task_count"] != len(group["task_ids"]) or not group["checks"]:
            raise ValueError("invalid rollout stage")
        checks[stage] = group["checks"]
        for key in group["task_ids"]:
            if key in stages or key not in tasks or not all(dep in stages for dep in tasks[key]["depends_on"]):
                raise ValueError("duplicate, unknown or out-of-order task in rollout")
            stages[key] = stage
    if stages.keys() != tasks.keys():
        raise ValueError("rollout coverage differs from register")
    projects, found = {}, set()
    for entry in index["projects"]:
        repo = entry["repo"]
        if (not REPOSITORY.fullmatch(repo) or repo in projects
                or entry["scope"] != f"scope://github.com/{repo}"):
            raise ValueError("invalid project identity")
        rows = []
        if entry["task_count"]:
            bundle = _load(root, f"github.com/{repo}/docs/planfile/proposals.json")
            for proposal in _validated_bundle(bundle):
                key = proposal.proposal_id
                task = tasks.get(key)
                if (not task or key in found or task["repo"] != repo or not key.startswith(repo + "/")
                        or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", key[len(repo) + 1:])
                        or proposal.dedupe_key != "scope:" + key or proposal.source.finding_id != key
                        or proposal.source.tool != "scope-project-projection"
                        or proposal.source.artifact_digest != sha or not proposal.acceptance_criteria):
                    raise ValueError("unbound project proposal")
                criteria = [task["acceptance"]] + [item["acceptance"] for item in task.get("amendments", [])
                                                   if item.get("acceptance")]
                if tuple(dict.fromkeys(text.strip() for text in criteria)) != proposal.acceptance_criteria:
                    raise ValueError("proposal criteria differ from the register")
                found.add(key)
                rows.append(Task(key, stages[key], task["priority"], tuple(task["depends_on"]),
                                 proposal.proposal_hash, proposal.acceptance_criteria))
        if len(rows) != entry["task_count"]:
            raise ValueError("incorrect project count")
        projects[repo] = tuple(rows)
    if found != tasks.keys():
        raise ValueError("proposal coverage differs from register")
    return Inventory(sha, projects, checks)


def counts(rows, key):
    return dict(sorted(Counter(row[key] for row in rows).items()))


def waiting_task(project, tasks):
    """Bind the latest wait only within its confirmed project and native revision."""
    worker = project["worker"]
    ticket = worker.get("waiting_ticket")
    if (project["state"] != "READ" or project["alias"]
            or worker["state"] != "WAITING_INPUT" or not ticket):
        return None
    matches = [row for row in tasks if row["id"].rsplit("/", 1)[0] == project["repo"]
               and row.get("ticket") == ticket]
    if len(matches) != 1 or matches[0]["binding"] != "SINGLE" or not matches[0].get("revision"):
        return None
    return matches[0]


def checks_needed(project, native, *, waiting):
    """Reasons for human or independent readback, never executor instructions."""
    reasons = []
    if project["alias"]:
        reasons.append("CONFIRM_OWNER")
    if native["binding"] != "SINGLE":
        return reasons + ["RESOLVE_BINDING"]
    if not native["same_criteria"]:
        reasons.append("COMPARE_CRITERIA")
    if not native["same_register"] or not native["same_proposal"]:
        reasons.append("RECONCILE_REVISION")
    if waiting:
        reasons.append("CHECK_WORKER_INPUT")
    reasons.append({"done": "VERIFY_EVIDENCE", "blocked": "CHECK_BLOCKER", "review": "CHECK_REVIEW",
                    "in_progress": "CHECK_PROGRESS"}.get(native["status"], "CHECK_ELIGIBILITY"))
    return reasons


def report(inventory, projects):
    """Keep local task state and runtime evidence separate, even when every ticket says done."""
    rows = []
    for project in projects:
        local = []
        for task in inventory.projects[project["repo"]]:
            native = project["bindings"].get(task.id, {"binding": project["state"]})
            local.append({"id": task.id, "stage": task.stage, "priority": task.priority,
                          "dependencies": task.dependencies, "expected_proposal_hash": task.proposal_hash,
                          "expected_criteria_sha256": digest(task.criteria), "effect": "UNKNOWN",
                          "action": "HOLD_FOR_READBACK", **native})
        waiting = waiting_task(project, local)
        for row in local:
            row["checks_needed"] = checks_needed(project, row, waiting=row is waiting)
        rows.extend(local)
    linked = [row for row in rows if row["binding"] == "SINGLE"]
    return {
        "schema": "uritime.urireactor/project-readback/v1",
        "register_sha256": inventory.register, "execution_allowed": False,
        "runtime_evidence": "UNKNOWN",
        "summary": {
            "projects": len(projects), "project_states": counts(projects, "state"),
            "tasks": len(rows), "bindings": counts(rows, "binding"), "native_status": counts(linked, "status"),
            "same_criteria": sum(r["same_criteria"] for r in linked),
            "same_proposal": sum(r["same_proposal"] for r in linked),
            "done_criteria_changed": sum(r["status"] == "done" and not r["same_criteria"] for r in linked),
            "registered_tickets": sum(len(p.get("registered", ())) for p in projects),
            "repositories_with_tickets": sum(bool(p.get("registered")) for p in projects),
            "worker_states": counts((p["worker"] for p in projects), "state"),
            "activity_states": counts((p["activity"] for p in projects if "activity" in p), "state"),
            "board_states": counts((p["board"] for p in projects), "state"),
            "board_tickets": counts((t for p in projects for t in p["board"].get("tickets", ())), "state"),
        },
        "gates": [{"stage": stage, "checks_to_verify": checks, "evidence": "UNKNOWN",
                   "tasks": sum(row["stage"] == stage for row in rows),
                   "native_status": counts((r for r in linked if r["stage"] == stage), "status")}
                  for stage, checks in inventory.checks.items()],
        "projects": [{k: v for k, v in p.items() if k != "bindings"} for p in projects],
        "tasks": rows,
    }
