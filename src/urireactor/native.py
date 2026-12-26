"""Read native Planfile identities and optional Koru heartbeats, without starting either runtime."""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from http.client import HTTPConnection, HTTPException
from inspect import signature
from pathlib import Path
from urllib.parse import urlencode

from .agents import board_binding
from .scope_readback import CHECKOUT, UnsupportedPlanfile, _unique, digest

_TICKET = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,80}")
_PREFIX = "dedupe:scope:"


def _get(port, path, timeout):
    """Direct loopback, no proxy, redirects, cookies or credentials."""
    client = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        client.request("GET", path)
        response = client.getresponse()
        if response.status != 200:
            raise ValueError("unavailable URTLog query")
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("oversized URTLog page")
        return json.loads(raw)
    finally:
        client.close()


def _time(value):
    at = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if not at.tzinfo:
        raise ValueError("unqualified time")
    return at


def _signals(page, checkout, since, until):
    events, overlaps = [], 0
    if (not isinstance(page["events"], list) or type(page["count"]) is not int
            or page["count"] != len(page["events"]) or page["count"] > 10):
        raise ValueError("inconsistent page")
    for event in page["events"]:
        if event["repository"] != checkout or event["stage"] != "completed":
            raise ValueError("wrong event binding")
        urt = event["urt"]
        at = _time(urt["at"])
        if not since <= at.timestamp() <= until:
            # URTLog selects overlapping ranges. An event spanning the cutoff can finish after the scan began.
            start, end = _time(urt["start"]), _time(urt["end"])
            if not (start <= at <= end and start.timestamp() <= until and end.timestamp() >= since):
                raise ValueError("wrong event window")
            overlaps += 1
            continue
        source = event["source"]
        if source not in ("onedev-agent", "validator-agent", "koru", "willman", "planfile", "reflex",
                          "reflex-check", "oqllm-fact-attempt", "oqllm-fact-advice"):
            source = "other"
        status = event["status"]
        known = ("succeeded", "failed", "skipped", "denied", "started", "canceled", "unknown")
        item = {"source": source, "at": at.isoformat(), "status": status if status in known else "other"}
        meta = event.get("metadata") or {}
        if type(meta.get("pull_request")) is int and meta["pull_request"] > 0:
            item["pull_request"] = meta["pull_request"]
        for key in ("head_sha", "main_sha"):
            if re.fullmatch(r"[a-f0-9]{40}", meta.get(key) or ""):
                item[key] = meta[key]
        events.append(item)
    return {"state": "OBSERVED" if events else "EMPTY", "events": events, "more": bool(page.get("next_cursor")),
            "outside_cutoff": overlaps}


def activity(rows, port, until, max_age, get=_get):
    """Add bounded URTLog signals to already identified local repositories. Never infer approval."""
    if not 1 <= port <= 65535:
        raise ValueError("invalid loopback port")
    since = until - max_age
    bounds = {k: datetime.fromtimestamp(v, timezone.utc).isoformat() for k, v in
              (("since", since), ("until", until))}
    deadline = time.monotonic() + 45
    errors = (OSError, HTTPException, AttributeError, KeyError, ValueError, TypeError, OverflowError, RecursionError)
    try:
        health = get(port, "/health", 2)
        healthy = health["schema"] == "uritime.urtlog.rest/v1" and health["status"] == "ok"
    except errors:
        healthy = False

    def query(row, path, timeout):
        try:
            page = get(port, path, timeout)
            row["activity"] = _signals(page, row["checkout"], since, until)
        except errors as exc:
            row["activity"] = {"state": "READ_ERROR", "error": type(exc).__name__}
            return isinstance(exc, (TimeoutError, ConnectionResetError))
        return False

    retry = []
    for row in rows:
        if row["state"] != "READ":
            row["activity"] = {"state": "NOT_QUERIED"}
        elif not healthy:
            row["activity"] = {"state": "UNAVAILABLE"}
        else:
            params = dict(bounds, repository=row["checkout"], stage="completed", limit=10)
            path = "/v1/events?" + urlencode(params)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                row["activity"] = {"state": "BUDGET_EXHAUSTED"}
            elif query(row, path, min(2, remaining)):
                retry.append((row, path))

    # Preserve the first failure if a full retry no longer fits after the sweep.
    for row, path in retry:
        if deadline - time.monotonic() < 2:
            break
        query(row, path, 2)


def board(root, checkout, now, max_age, links=None):
    """Consume only an existing managed projection, never run scripts from the observed checkout."""
    path = root / ".subactor/cache/autonomy-board.json"
    try:
        if path.resolve() != path or path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError
        data = json.loads(path.read_bytes(), object_pairs_hook=_unique)
        if (data["schema"] != "new-project.autonomy-board/v1" or data["grantsAuthority"] is not False
                or data["primaryCheckout"] != str(root)
                or data.get("worktreesRoot", str(root / ".worktrees")) != str(root / ".worktrees")
                or data.get("leaseRoot", str(root / ".subactor/leases")) != str(root / ".subactor/leases")
                or data["project"].lower() != "https://github.com/" + checkout.lower()):
            raise ValueError
        at = datetime.fromisoformat(data["observedAt"].replace("Z", "+00:00"))
        if not at.tzinfo or at.timestamp() > now:
            raise ValueError
        if now - at.timestamp() > max_age:
            return {"state": "STALE", "observed_at": int(at.timestamp())}
        if not isinstance(data["tickets"], list):
            raise TypeError
        tickets = []
        for ticket in data["tickets"]:
            if (not re.fullmatch(r"ticket-[0-9]{3,}", ticket["ticket"])
                    or not re.fullmatch(r"[A-Z_]{1,60}", ticket["state"])
                    or not re.fullmatch(r"[a-z_-]{1,60}", ticket["phase"])):
                raise ValueError
            selected = {key: ticket[key] for key in ("ticket", "state", "phase")}
            if links is not None:
                selected.update(board_binding(root, ticket, links, data.get("policy")))
            tickets.append(selected)
        return {"state": "RECENT", "observed_at": at.timestamp(), "tickets": tickets}
    except FileNotFoundError:
        return {"state": "NOT_OBSERVED"}
    except (OSError, KeyError, ValueError, TypeError, AttributeError, OverflowError, RecursionError):
        return {"state": "INVALID"}


def heartbeat(root, now, max_age):
    """Report only the worker's bounded public state. Progress requires separate evidence."""
    path = root / ".planfile/.koru/autonomous-state.json"
    try:
        if path.resolve() != path or path.stat().st_size > 4 * 1024 * 1024:
            raise ValueError
        data = json.loads(path.read_bytes())
        saved, cycle = data["saved_at"], data["cycle"]
        streak = data["state"].get("stagnation_streak")
        waiting = data.get("waiting_ticket")
        if waiting == "-":
            waiting = None
        if (type(saved) not in (int, float) or not math.isfinite(saved) or not 0 < saved <= now
                or type(cycle) is not int or cycle < 0
                or ("stagnation_streak" in data["state"] and (type(streak) is not int or streak < 0))
                or (waiting and not _TICKET.fullmatch(waiting))):
            raise ValueError
        queue = data["queue_status"]
        if queue not in ("waiting_input", "idle", "active", "running", "blocked", "paused", "failed",
                         "busy", "completed"):
            queue = "unrecognized"
        return {"state": "STALE" if now - saved > max_age else queue.upper(), "queue": queue,
                "saved_at": saved, "cycle": cycle, "stagnation_streak": streak, "waiting_ticket": waiting or None}
    except FileNotFoundError:
        return {"state": "NOT_OBSERVED"}
    except (OSError, KeyError, ValueError, TypeError, AttributeError, OverflowError):
        return {"state": "INVALID"}


def _identity(record):
    context = (record.get("source") or {}).get("context") or {}
    labels = [v[len(_PREFIX):] for v in record.get("labels", []) if v.startswith(_PREFIX)]
    return context, labels


def _matches(store, tasks):
    hits = {task.id: [] for task in tasks}
    for record in store.ticket_records("all"):
        context, labels = _identity(record)
        for key in set(labels + [context.get("finding_id"), context.get("proposal_id")]):
            if key in hits:
                hits[key].append(record)
    return hits


def _bind(store, task, records, register):
    if not records:
        return {"binding": "MISSING"}
    if len(records) != 1:
        return {"binding": "AMBIGUOUS", "matches": len(records)}
    key = records[0]["id"]
    if not _TICKET.fullmatch(key):
        return {"binding": "INVALID_ID"}
    ticket = store.get_ticket(key, repair_index=False)
    if ticket is None or ticket.id != key:
        return {"binding": "UNCONFIRMED"}
    native = ticket.model_dump(mode="json")
    context, labels = _identity(native)
    if (context, labels) != _identity(records[0]) or native["status"] != records[0]["status"]:
        return {"binding": "CHANGED_DURING_READ"}
    exact = (labels == [task.id] and context.get("finding_id") == context.get("proposal_id") == task.id
             and native["source"]["tool"] == "scope-project-projection" and records[0].get("updated_at"))
    criteria = native.get("acceptance_criteria") or []
    return {"binding": "SINGLE" if exact else "IDENTITY_GAP", "ticket": key,
            "status": native["status"], "revision": native["updated_at"] if records[0].get("updated_at") else None,
            "same_register": context.get("artifact_digest") == register,
            "same_proposal": context.get("proposal_hash") == task.proposal_hash,
            "criteria_missing": len(set(task.criteria) - set(criteria)),
            "criteria_extra": len(set(criteria) - set(task.criteria)),
            "criteria_sha256": digest(criteria), "same_criteria": tuple(criteria) == task.criteria}


def bindings(store, tasks, register):
    """One bounded re-read if Planfile archives a ticket while the current sprint is being read."""
    for _ in range(2):
        before = store.sprint_signature("all")
        matches = _matches(store, tasks)
        result = {t.id: _bind(store, t, matches[t.id], register) for t in tasks}
        if before == store.sprint_signature("all"):
            return result
    return {t.id: {"binding": "CHANGED_DURING_READ"} for t in tasks}


def _head(root):
    return subprocess.run(["git", "--no-optional-locks", "-C", str(root), "rev-parse", "--verify", "HEAD"],
                          check=True, capture_output=True, timeout=5, text=True).stdout.strip()


def registered(root, links=None):
    """Local Git facts only. A registration says nothing about a live writer or completed work."""
    data = subprocess.run(["git", "--no-optional-locks", "-C", str(root), "worktree", "list", "--porcelain", "-z"],
                          check=True, capture_output=True, timeout=10).stdout
    result = []
    for record in data.split(b"\0\0"):
        fields = dict(item.split(b" ", 1) for item in record.split(b"\0") if b" " in item)
        branch = fields.get(b"branch", b"")
        match = re.fullmatch(rb"refs/heads/ticket/([0-9]{3,})-([a-z0-9-]+)", branch)
        if not match or not re.fullmatch(rb"[a-f0-9]{40}(?:[a-f0-9]{24})?", fields.get(b"HEAD", b"")):
            number = re.match(rb"refs/heads/ticket/([0-9]{3,})(?:-|$)", branch)
            if number and links is not None:
                links.setdefault("ticket-" + number[1].decode(), []).append(None)
            continue
        ticket = "ticket-" + match[1].decode()
        canonical = root / ".worktrees" / (ticket + "--" + match[2].decode())
        if fields.get(b"worktree") == os.fsencode(canonical):
            result.append({"ticket": ticket, "head": fields[b"HEAD"].decode()})
            if links is not None:
                meta = canonical / ".git"
                flags = {part.split(b" ", 1)[0] for part in record.split(b"\0")}
                usable = (not flags.intersection({b"prunable", b"locked"})
                          and re.fullmatch(rb"[a-z0-9]+(?:-[a-z0-9]+)*", match[2])
                          and not (root / ".worktrees").is_symlink() and not canonical.is_symlink()
                          and not meta.is_symlink() and meta.is_file())
                links.setdefault(ticket, []).append((branch.decode(), canonical) if usable else None)
        elif links is not None:
            # A second registration outside the supported layout still creates ambiguity.
            links.setdefault(ticket, []).append(None)
    return sorted(result, key=lambda row: row["ticket"])


def _redirected(root):
    base = root / ".planfile"
    configs = ("github.planfile.yaml", "integrations.oql.planfile.yaml")
    paths = [root / ".git", base, base / "config.yaml", base / "sprints", base / "index",
             base / "index/history-locations.yaml", *(folder / name for folder in (root, base) for name in configs)]
    if any(path.is_symlink() for path in paths):
        return True
    for path in (base / "sprints").iterdir():
        if path.is_symlink() or (path.suffix == ".shards" and any(p.is_symlink() for p in path.iterdir())):
            return True
    return False


def store_api():
    """Require the read-only interface before constructing any Store, including on legacy SDKs."""
    try:
        from planfile.core.store import Store
        from planfile.project_paths import (
            is_operational_store_enabled,
            project_repository,
        )
    except ImportError as exc:
        raise UnsupportedPlanfile("Project routing is unavailable") from exc
    methods = ("get_ticket", "sprint_signature", "ticket_records", "ticket_index_enabled")
    if (not all(callable(getattr(Store, name, None)) for name in methods)
            or "operational" not in signature(Store).parameters
            or "repair_index" not in signature(Store.get_ticket).parameters):
        raise UnsupportedPlanfile("Read-only store capabilities are unavailable")
    return Store, is_operational_store_enabled, project_repository


def read_project(workspace, repo, checkout, tasks, register, max_age):
    row = {"repo": repo, "checkout": checkout, "alias": checkout.lower() != repo, "bindings": {},
           "worker": {"state": "NOT_OBSERVED"}, "state": "NO_TASKS"}
    if not tasks:
        return row
    logical = workspace / checkout
    root = logical.resolve()
    if not root.is_relative_to(workspace) or not (root / ".git").is_dir():
        return dict(row, state="NO_LOCAL_GIT")
    # An organization may have moved within the workspace. Still verify the original Git identity below.
    if root != logical:
        physical = root.relative_to(workspace).as_posix()
        if logical.is_symlink() or not CHECKOUT.fullmatch(physical):
            return dict(row, state="UNSAFE_STORE")
        row.update(alias=True, physical=physical)
    base = root / ".planfile"
    if not (base / "sprints").is_dir():
        return dict(row, state="NO_STORE")
    if _redirected(root):
        return dict(row, state="UNSAFE_STORE")
    Store, is_operational_store_enabled, project_repository = store_api()
    if (project_repository(root) or "").lower() != checkout.lower():
        return dict(row, state="OWNER_MISMATCH")
    row["head"] = _head(root)
    links = {}
    row["registered"] = registered(root, links)
    row["worker"] = heartbeat(root, time.time(), max_age)
    row["board"] = board(root, checkout, time.time(), max_age, links)
    # Constructing Planfile or an operational Store may initialize or migrate files.
    if is_operational_store_enabled(root):
        return dict(row, state="OPERATIONAL_STORE")
    if os.environ.get("PLANFILE_MIRROR_WRITE") != "0":
        raise RuntimeError("mirror writes must be disabled before starting the monitor")
    store = Store(root, operational=False)
    if store.base_dir != base or store.ticket_index_enabled():
        return dict(row, state="UNSUPPORTED_STORE")
    result = bindings(store, tasks, register)
    if row["head"] != _head(root):
        return dict(row, state="CHANGED_DURING_READ")
    return dict(row, state="READ", bindings=result)


def observe(inventory, workspace, checkouts, max_age, reader=read_project):
    """Keep reading the other projects after one inaccessible or malformed native store."""
    root = Path(workspace).resolve(strict=True)
    for repo, tasks in inventory.projects.items():
        checkout = checkouts.get(repo, repo)
        try:
            row = reader(root, repo, checkout, tasks, inventory.register, max_age)
        except Exception as exc:  # noqa: BLE001 - contain third-party failures within this project.
            # Paths, subprocess output and native ticket contents do not belong in receipts.
            row = {"repo": repo, "checkout": checkout, "alias": checkout.lower() != repo,
                   "state": "READ_ERROR", "error": type(exc).__name__, "bindings": {},
                   "worker": {"state": "NOT_OBSERVED"}}
        row.setdefault("board", {"state": "NOT_OBSERVED"})
        yield dict(row, observed_at=int(time.time()))
