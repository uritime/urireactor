"""Read local Git facts for a pinned, current monitor snapshot without acting on registered work."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

from .reactor import instant
from .readiness import readiness
from .scope_readback import _unique

_COMMIT = re.compile("[0-9a-f]{40}")
_TICKET = re.compile(r"ticket-[0-9]{3,}")
_TOKEN = re.compile(r"(?:^|[^0-9a-z])ticket[-_/]?([0-9]+)(?=[^0-9a-z]|$)", re.IGNORECASE | re.ASCII)
_IO_ERRORS = (ValueError, TypeError, OSError, KeyError, AttributeError, RuntimeError, OverflowError,
              subprocess.SubprocessError)
_FIELDS = {"ticket", "receiptRef", "headSha", "terminalSha", "outcome", "targetBranch", "occurredAt"}
_ISO = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
                  r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])")
_MAX = 4 * 1024 * 1024


def _raw(path, limit):
    if path.resolve() != path:
        raise ValueError("not a local file")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
            raise ValueError("not a regular file")
        raw = handle.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("local file too large")
    return raw


def _read(path, limit):
    return json.loads(_raw(path, limit).decode("utf-8"), object_pairs_hook=_unique)


def _identity(value, repo):
    return value.lower().removesuffix(".git") in (
        "https://github.com/" + repo, "git@github.com:" + repo, "ssh://git@github.com/" + repo)


def _git(root, until, *args):
    remaining = until - time.monotonic()
    if remaining <= 0:
        raise TimeoutError
    return subprocess.run(
        ["git", "--no-pager", "--no-optional-locks", "--no-replace-objects", "--no-lazy-fetch",
         "-C", str(root), *args],
        env={"PATH": os.defpath, "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
             "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": ""},
        check=False, capture_output=True, timeout=min(remaining, 5), text=True)


def _value(root, until, *args):
    result = _git(root, until, *args)
    result.check_returncode()
    return result.stdout.rstrip("\n")


def _ancestor(root, until, before, after):
    try:
        result = _git(root, until, "merge-base", "--is-ancestor", before, after)
        return {0: "INCLUDED", 1: "OUTSIDE"}.get(result.returncode, "UNKNOWN")
    except _IO_ERRORS:
        return "UNKNOWN"


def _registry(root, repo):
    """Only the plain v1 registry is supported. Never pick a winner among duplicate receipts."""
    try:
        path = root / ".git/new-project/terminal-receipts.json"
        registry = _read(path, _MAX)
        if (type(registry) is not dict or set(registry) != {"schema", "repositoryRef", "receipts"}
                or registry["schema"] != "new-project.terminal-receipt-registry/v1"
                or not _identity(registry["repositoryRef"], repo) or type(registry["receipts"]) is not list):
            raise ValueError
        refs = set()
        for row in registry["receipts"]:
            if (type(row) is not dict or set(row) != _FIELDS
                    or not _TICKET.fullmatch(row["ticket"]) or _ticket(row["ticket"][7:]) != row["ticket"]
                    or not _COMMIT.fullmatch(row["headSha"])
                    or not _COMMIT.fullmatch(row["terminalSha"]) or not _ISO.fullmatch(row["occurredAt"])
                    or not re.fullmatch(r"[a-zA-Z0-9._/-]+", row["targetBranch"])
                    or not isinstance(row["outcome"], str) or not row["outcome"]
                    or not re.fullmatch(r"receipt:\S+", row["receiptRef"]) or row["receiptRef"] in refs):
                raise ValueError
            refs.add(row["receiptRef"])
        return registry["receipts"]
    except FileNotFoundError:
        return []
    except _IO_ERRORS:
        return None


def _pointer(path, prefix=""):
    text = _raw(path, 4096).decode("utf-8").removesuffix("\n")
    if not text.startswith(prefix) or not text[len(prefix):] or "\n" in text:
        raise ValueError
    return Path(os.path.abspath(path.parent / text[len(prefix):]))


def _linked(root, path):
    try:
        meta = path / ".git"
        admin = _pointer(meta, "gitdir: ")
        return (admin.parent == root / ".git/worktrees" and admin.resolve() == admin
                and _pointer(admin / "commondir") == root / ".git"
                and _pointer(admin / "gitdir") == meta)
    except _IO_ERRORS:
        return False


def _ticket(number):
    return "ticket-" + (number.lstrip("0") or "0").zfill(3)


def _index(root, until):
    """Read all ticket branches under the same deadline, counting even unusable duplicates."""
    text = _value(root, until, "worktree", "list", "--porcelain", "-z")
    if len(text) > _MAX or not text.endswith("\0\0"):
        raise ValueError
    links = {}
    for block in text[:-2].split("\0\0"):
        fields = {}
        for entry in block.split("\0"):
            name, _, value = entry.partition(" ")
            if name in fields:
                raise ValueError
            fields[name] = value
        branch = fields.get("branch", "")
        tokens = list(_TOKEN.finditer(branch.removeprefix("refs/heads/")))
        if not tokens:
            continue
        found = [_ticket(m[1]) for m in tokens]
        match = re.fullmatch(r"refs/heads/ticket/([0-9]{3,})-([a-z0-9]+(?:-[a-z0-9]+)*)", branch)
        candidate = None
        if match and len(found) == 1 and "ticket-" + match[1] == found[0]:
            path = root / ".worktrees" / (found[0] + "--" + match[2])
            head = fields.get("HEAD", "")
            if (_COMMIT.fullmatch(head) and fields.get("worktree") == str(path)
                    and "locked" not in fields and "prunable" not in fields and _linked(root, path)):
                candidate = (head, branch)
        for ticket in found:
            links.setdefault(ticket, []).append(candidate)
    return links


def _terminal(root, until, rows, repo, target, ticket, head, primary, seen):
    if rows is None:
        return {"terminal": "INVALID"}
    matches = [r for r in rows if r["ticket"] == ticket]
    if len(matches) != 1:
        return {"terminal": "AMBIGUOUS" if matches else "NOT_OBSERVED"}
    row, = matches
    try:
        recorded, merged = row["headSha"], row["terminalSha"]
        pr = re.fullmatch("receipt:github-pr:" + re.escape(repo) + r":([1-9][0-9]{0,17})", row["receiptRef"])
        when = datetime.fromisoformat(row["occurredAt"].replace("Z", "+00:00"))
        if (not pr or not when.tzinfo or not _ISO.fullmatch(row["occurredAt"])
                or row["occurredAt"].endswith("-00:00") or not 0 < when.timestamp() <= seen / 1_000_000
                or not _COMMIT.fullmatch(recorded) or not _COMMIT.fullmatch(merged)):
            return {"terminal": "INVALID"}
        if row["outcome"] != "merged" or row["targetBranch"] != target:
            return {"terminal": "OTHER_OUTCOME_OR_TARGET"}
    except _IO_ERRORS:
        return {"terminal": "INVALID"}
    if head == recorded:
        relation = "SAME_HEAD"
    elif head == merged:
        relation = "MERGE_COMMIT"
    else:
        ahead = _ancestor(root, until, recorded, head)
        behind = _ancestor(root, until, head, recorded)
        relation = {("INCLUDED", "OUTSIDE"): "AFTER_HEAD", ("OUTSIDE", "INCLUDED"): "BEFORE_HEAD",
                    ("OUTSIDE", "OUTSIDE"): "OTHER_HEAD"}.get((ahead, behind), "UNKNOWN")
    return {"terminal": relation, "pull_request": int(pr[1]), "recorded_head": recorded,
            "recorded_merge": merged, "merge_in_primary": _ancestor(root, until, merged, primary)}


def _observe(root, repo, until):
    git_dir = root / ".git"
    if (root.resolve() != root or git_dir.is_symlink() or not git_dir.is_dir()
            or (git_dir / "info/grafts").exists()
            or not _identity(_value(root, until, "config", "--local", "--get-all", "remote.origin.url"), repo)
            or _value(root, until, "rev-parse", "--is-shallow-repository") != "false"):
        raise ValueError
    target = _value(root, until, "symbolic-ref", "--short", "HEAD")
    primary = _value(root, until, "rev-parse", "--verify", "HEAD^{commit}")
    if not _COMMIT.fullmatch(primary) or not re.fullmatch(r"[a-zA-Z0-9._/-]+", target):
        raise ValueError
    return primary, target, _index(root, until), _registry(root, repo)


def _project(workspace, project, until, started):
    repo = project["repo"]
    root = workspace / repo
    requests = project["registered"]

    def unknown(reason):
        return [{"binding": reason} for _ in requests]

    if project["state"] != "READ" or project.get("alias") is not False or project.get("checkout") != repo:
        return unknown("CONFIRM_OWNER")
    if time.monotonic() >= until:
        return unknown("BUDGET_EXHAUSTED")
    try:
        before = _observe(root, repo, until)
        primary, target, links, registry = before
        if project.get("head") != primary:
            return unknown("PRIMARY_CHANGED")
        rows = []
        frequency = Counter(item["ticket"] for item in requests)
        for item in requests:
            ticket, head = item["ticket"], item["head"]
            candidates = links.get(ticket, ())
            if frequency[ticket] != 1 or len(candidates) > 1:
                rows.append({"binding": "AMBIGUOUS"})
            elif not candidates or candidates[0] is None or candidates[0][0] != head:
                rows.append({"binding": "RECHECK_REGISTRATION"})
            else:
                detail = _terminal(root, until, registry, repo, target, ticket, head, primary, started)
                rows.append(dict(detail, binding="MATCH", primary_head=primary,
                                 head_in_primary=_ancestor(root, until, head, primary)))
        if _observe(root, repo, until) != before:
            return unknown("CHANGED_DURING_READ")
        if time.monotonic() >= until:
            return unknown("BUDGET_EXHAUSTED")
        return rows
    except (TimeoutError, subprocess.TimeoutExpired):
        return unknown("BUDGET_EXHAUSTED")
    except _IO_ERRORS:
        return unknown("UNAVAILABLE")


def _clock():
    return time.time_ns() // 1_000


def compare(snapshot, *, expected_sha256, workspace, now=_clock, budget_seconds=60):
    """Compare local facts only. Never infer publication, eligibility, ownership, activity or closure."""
    if type(budget_seconds) is not int or not 1 <= budget_seconds <= 300:
        raise ValueError("invalid read budget")
    if any(key in os.environ for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY")):
        raise ValueError("run outside a redirected Git environment")
    started = now()
    initial = readiness(snapshot, expected_sha256=expected_sha256, now=started)
    if initial["local"]["state"] != "CURRENT":
        raise ValueError("monitor snapshot is not current")
    root = Path(workspace).resolve(strict=True)
    until = time.monotonic() + budget_seconds
    items = []
    for project in snapshot["projects"]:
        rows = project.get("registered", [])
        if (type(rows) is not list or any(type(r) is not dict or set(r) != {"ticket", "head"}
                                         or type(r["ticket"]) is not str or type(r["head"]) is not str
                                         or not _TICKET.fullmatch(r["ticket"]) or not _COMMIT.fullmatch(r["head"])
                                         or _ticket(r["ticket"][7:]) != r["ticket"]
                                         for r in rows)):
            raise ValueError("invalid Git registration")
        if rows:
            details = _project(root, project, until, started)
            items.extend(dict(r, repo=project["repo"], **detail) for r, detail in zip(rows, details))
    count = snapshot["summary"].get("registered_tickets")
    finished = now()
    final = readiness(snapshot, expected_sha256=expected_sha256, now=finished)
    if (final["local"]["state"] != "CURRENT" or finished < started or type(count) is not int
            or count != len(items)):
        raise ValueError("incomplete or expired comparison")
    return {"schema": "urireactor.registration-readback/v1", "receipt_id": initial["receipt_id"],
            "snapshot_sha256": expected_sha256, "started_at": instant(started), "observed_at": instant(finished),
            "expires_at": initial["local"]["expires_at"], "authority": False, "execution_allowed": False,
            "bindings": dict(Counter(r["binding"] for r in items)),
            "ancestry": dict(Counter(r["head_in_primary"] for r in items if r["binding"] == "MATCH")),
            "terminals": dict(Counter(r["terminal"] for r in items if r["binding"] == "MATCH")), "items": items}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--snapshot-sha256", required=True, help="independent canonical JSON digest")
    args = parser.parse_args()
    try:
        out = compare(_read(Path(os.path.abspath(args.snapshot)), 32 * 1024 * 1024),
                      expected_sha256=args.snapshot_sha256, workspace=args.workspace)
    except _IO_ERRORS:
        parser.error("could not compare current, pinned registrations")
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
