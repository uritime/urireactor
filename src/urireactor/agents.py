"""Advisory follow-up checks for registered worktrees. Never grant or transfer a lease."""

from __future__ import annotations

from collections import Counter, defaultdict

from .scope_readback import counts, digest

_CHECKS = {
    "ACTIVE": "KEEP_OWNER",
    "IDLE_LEASE_LIVE": "KEEP_OWNER",
    "IDLE_TAKEOVER_ELIGIBLE": "RECHECK_HANDOFF",
    "IDLE_FROZEN": "CHECK_PUBLICATION",
    "IDLE_INTEGRATED": "CHECK_INTEGRATION",
    "POLICY_DISABLED": "CHECK_POLICY",
}


def board_binding(root, entry, links, policy):
    """Match the projection to Git without exporting branch titles, actors, paths or lease data."""
    matches = links.get(entry["ticket"], ())
    if len(matches) != 1:
        return {"binding": "AMBIGUOUS" if matches else "UNREGISTERED"}
    if matches[0] is None:
        return {"binding": "UNAVAILABLE"}
    branch, canonical = matches[0]
    lease = root / ".subactor/leases" / (canonical.name + ".json")
    if (entry.get("branchRef") != branch or entry.get("canonicalWorktree") != str(canonical)
            or entry.get("worktree") != str(canonical) or entry.get("leasePath") != str(lease)
            or entry.get("layoutProblems") != []):
        return {"binding": "MISMATCH"}
    dirty = entry.get("dirtyCount")
    idle = entry.get("idleMinutes")
    if (type(dirty) is not int or dirty < 0
            or (idle is not None and (type(idle) is not int or idle < 0))):
        return {"binding": "INCOMPLETE"}
    # Even a consistent eligibility observation only warrants a fresh controller read.
    if entry["state"] == "IDLE_TAKEOVER_ELIGIBLE":
        threshold = policy.get("idleMinutes") if isinstance(policy, dict) else None
        if (type(threshold) is not int or threshold < 1 or policy.get("enabled") is not True
                or idle is None or idle < threshold or entry.get("livePids") != []
                or entry["phase"] not in ("claimed", "editing", "validating", "expired")):
            return {"binding": "INCONSISTENT"}
    if entry["state"] == "IDLE_INTEGRATED" and dirty:
        return {"binding": "INCONSISTENT"}
    return {"binding": "MATCH", "dirty_count": dirty, "idle_minutes": idle, "branch_sha256": digest(branch)}


def _observation(project, board, matches, duplicate, now, max_age):
    if project["state"] != "READ":
        return {"binding": "PROJECT_UNAVAILABLE", "check": "CHECK_PROJECT"}
    if project["alias"]:
        return {"binding": "ALIAS", "check": "CONFIRM_OWNER"}
    if duplicate or len(matches) > 1:
        return {"binding": "AMBIGUOUS", "check": "CHECK_REGISTRATION"}
    if board["state"] != "RECENT":
        return {"binding": board["state"], "check": "REFRESH_BOARD"}
    at = board.get("observed_at")
    if type(at) not in (int, float) or not 0 <= now - at <= max_age:
        return {"binding": "OUTSIDE_WINDOW", "check": "REFRESH_BOARD"}
    if not matches:
        return {"binding": "NO_ENTRY", "check": "REFRESH_BOARD"}
    entry, = matches
    if entry.get("binding") != "MATCH":
        return {"binding": entry.get("binding", "INCOMPLETE"), "check": "CHECK_REGISTRATION"}
    return {"binding": "MATCH", "state": entry["state"], "phase": entry["phase"], "observed_at": at,
            "dirty_count": entry["dirty_count"], "idle_minutes": entry["idle_minutes"],
            "branch_sha256": entry["branch_sha256"],
            "check": _CHECKS.get(entry["state"], "CHECK_LEASE")}


def _compare(item, watermarks):
    if item["binding"] != "MATCH":
        return "UNBOUND"
    key = item["repo"] + "/" + item["ticket"]
    watermark = watermarks.get(key)
    at = item["observed_at"]
    sample = digest([item[k] for k in ("head", "branch_sha256", "state", "phase", "idle_minutes", "dirty_count")])
    if not watermark or at > watermark["at"]:
        watermarks[key] = {"at": at, "digest": sample}
        return "NEWER" if watermark else "FIRST"
    if at == watermark["at"] and sample == watermark["digest"]:
        return "REPEATED"
    watermarks[key] = {"at": watermark["at"], "digest": None}
    item["check"] = "REFRESH_BOARD"
    return "CONFLICT"


def agent_checks(current, previous, now, max_age):
    """One result per Git registration. Missing evidence cannot imply inactivity."""
    prior = (previous or {}).get("agents", {})
    history = prior.get("items", [])
    # Keep conflict history through ambiguous samples, unreadable projects and missing
    # registrations until the board would be too old for any new match.
    watermarks = {k: v for k, v in prior.get("watermarks", {}).items() if now - v["at"] <= max_age}
    items = []
    for project in current["projects"]:
        registered = project.get("registered", [])
        numbers = Counter(row["ticket"] for row in registered)
        board = project.get("board", {"state": "NOT_OBSERVED"})
        entries = defaultdict(list)
        for entry in board.get("tickets", ()):
            entries[entry["ticket"]].append(entry)
        for row in registered:
            repo, ticket, head = project["repo"], row["ticket"], row["head"]
            detail = _observation(project, board, entries[ticket], numbers[ticket] > 1, now, max_age)
            item = {"repo": repo, "ticket": ticket, "head": head, **detail}
            item["sample"] = _compare(item, watermarks)
            items.append(item)

    def changes(rows):
        result = defaultdict(list)
        for row in rows:
            fields = ("ticket", "head", "branch_sha256", "binding", "state", "phase", "check")
            result[row["repo"]].append([row.get(k) for k in fields])
        return result

    first, last = changes(history), changes(items)
    changed = sorted(k for k in first.keys() | last.keys() if first.get(k) != last.get(k)) if previous else []
    return {"authority": False, "items": items, "watermarks": watermarks, "changed_projects": changed,
            "bindings": counts(items, "binding"), "checks": counts(items, "check")}
