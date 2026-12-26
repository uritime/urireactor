"""Summarize local Coding Agent history in explicitly selected projects. Linux, read only."""

from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import re
import sqlite3
import stat
import sys
import time
from collections import Counter, defaultdict
from contextlib import closing, contextmanager
from decimal import ROUND_CEILING, Decimal
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.measure import summary
from urireactor.scope_readback import _unique, digest

EXECUTORS = {name: f"urn:uritime:executor:{name}" for name in
             ("subllm-aider", "opencode", "agy", "codex", "claude", "cursor")}
TYPE = "code-edit"
_SCHEMA = "subactor.coding-agent.executor-routing/v1"
_REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}/[A-Za-z0-9][A-Za-z0-9_.-]{0,99}")
_OUTCOMES = {"succeeded": "done", "rejected": "failed", "failed": "failed", "unavailable": "unavailable"}
_MAX_ENTRIES = 2048
_MAX_REPORTS = 1024


@contextmanager
def _directory(parent, name):
    """Descend one component, never through an alias supplied by a project."""
    fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def _folders(parent, parts, skipped, budget):
    if not parts:
        yield parent
        return
    names = [parts[0]]
    if parts[0] is None:
        with os.scandir(parent) as entries:
            batch = list(islice(entries, min(budget[0], _MAX_ENTRIES) + 1))
            budget[0] -= len(batch)
            if budget[0] < 0:
                raise ValueError("directory budget exceeded")
            if len(batch) > _MAX_ENTRIES:
                skipped["directory_limit"] += 1
                return
            names = sorted(e.name for e in batch if e.is_dir(follow_symlinks=False))
            skipped["linked_directory"] += sum(e.is_symlink() for e in batch)
    for name in names:
        try:
            with _directory(parent, name) as folder:
                yield from _folders(folder, parts[1:], skipped, budget)
        except FileNotFoundError:
            continue
        except OSError:
            skipped["unreadable_directory"] += 1


def _read(folder, name, maximum, *, tail=False):
    """Use a stable regular file. Only a short suffix of tests.log may be read."""
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    with os.fdopen(fd, "rb", buffering=0) as source:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or (not tail and before.st_size > maximum):
            raise ValueError("unsafe or oversized file")
        offset = max(0, before.st_size - maximum)
        source.seek(offset)
        data = source.read(maximum)
        after = os.stat(name, dir_fd=folder, follow_symlinks=False)
        if (len(data) != before.st_size - offset or not os.path.samestat(before, after)
                or before.st_ctime_ns != after.st_ctime_ns or before.st_mtime_ns != after.st_mtime_ns):
            raise ValueError("file changed while reading")
        if offset:
            data = data.partition(b"\n")[2]
        return data, before.st_mtime_ns


def _preflight(folder, ended):
    """Earliest file marker for the full selection sequence."""
    try:
        start = os.stat("worktree-overlap-preflight.json", dir_fd=folder, follow_symlinks=False)
    except OSError:
        return None
    if not stat.S_ISREG(start.st_mode) or start.st_nlink != 1 or start.st_mtime_ns > ended:
        return None
    return start.st_mtime_ns


def _exit(folder, ended, now):
    """A runner writes EXIT after each command, including intermediate steps."""
    try:
        data, at = _read(folder, "tests.log", 512, tail=True)
    except (OSError, ValueError):
        return "missing"
    found = re.search(rb"(?:^|\n)EXIT=(-?\d{1,5})\r?\n?\Z", data)
    if not found or not ended <= at <= now:
        return "unknown"
    return "nonzero" if int(found[1]) else "zero"


def _session(folder, started, ended):
    """Optional aggregate of a single, closed, bounded OpenCode self-report."""
    if not all(hasattr(sqlite3.Connection, k) for k in ("deserialize", "setlimit")):
        return None, None
    for suffix in ("-wal", "-shm", "-journal"):
        try:
            os.stat("opencode.db" + suffix, dir_fd=folder, follow_symlinks=False)
        except FileNotFoundError:
            continue
        return None, None
    data, at = _read(folder, "opencode.db", 16 * 1024 * 1024)
    if not started <= at <= ended:
        return None, None
    with closing(sqlite3.connect(":memory:")) as base:
        base.deserialize(data)
        base.execute("PRAGMA trusted_schema=OFF")
        base.execute("PRAGMA query_only=ON")
        base.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 1024 * 1024)
        steps = iter(range(500))
        base.set_progress_handler(lambda: next(steps, None) is None, 1000)
        if base.execute("SELECT type FROM pragma_table_list WHERE schema='main' AND name='session'").fetchall() != [
            ("table",)
        ]:
            return None, None
        rows = base.execute("""
            SELECT CASE WHEN typeof(version)='text' AND length(CAST(version AS BLOB)) <= 32 THEN version END,
                   CASE WHEN typeof(cost) IN ('integer', 'real') THEN cost END
            FROM main.session LIMIT 257
        """).fetchall()
    if not 1 <= len(rows) <= 256:
        return None, None
    version = rows[0][0]
    if (not isinstance(version, str) or not re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,6}\.[0-9]{1,6}", version)
            or any(v != version for v, _ in rows)):
        return None, None
    if any(type(c) not in (int, float) or not math.isfinite(c) or not 0 <= c <= 1_000_000 for _, c in rows):
        return version, None
    value = sum(Decimal(str(c)) * 1_000_000 for _, c in rows)
    return version, int(value.to_integral_value(rounding=ROUND_CEILING))


def _attempts(data):
    routing = json.loads(data, object_pairs_hook=_unique)
    if (not isinstance(routing, dict) or routing.get("schema") != _SCHEMA
            or not {"selected_executor", "selected_model", "configured_executors", "attempts"} <= routing.keys()):
        raise ValueError("wrong routing schema")
    attempts, configured = routing["attempts"], routing["configured_executors"]
    if (not isinstance(attempts, list) or not 1 <= len(attempts) <= 64
            or not isinstance(configured, list) or not 1 <= len(configured) <= 64
            or not all(isinstance(s, str) for s in configured)):
        raise ValueError("invalid attempt series")
    for item in attempts:
        if (not isinstance(item, dict) or item.get("executor") not in configured
                or item.get("outcome") not in _OUTCOMES or "model" not in item
                or not isinstance(item["model"], (str, type(None)))):
            raise ValueError("unknown attempt")
    if any(a["outcome"] not in ("unavailable", "rejected") for a in attempts[:-1]):
        raise ValueError("result after terminal attempt")
    last = attempts[-1]
    expected = (last["executor"], last["model"]) if last["outcome"] == "succeeded" else (None, None)
    if (routing["selected_executor"], routing["selected_model"]) != expected:
        raise ValueError("ambiguous executor selection")
    return attempts


def _collect(folder, since_ns, now_ns, with_cost, groups, skipped):
    try:
        data, at = _read(folder, "executor-routing.json", 256 * 1024)
    except FileNotFoundError:
        return
    if not since_ns <= at <= now_ns:
        skipped["outside_window"] += 1
        return
    attempts = _attempts(data)
    location = os.fstat(folder)
    start = _preflight(folder, at)
    single = sum(a["executor"] == "opencode" for a in attempts) == 1
    for index, attempt in enumerate(attempts):
        name, result = attempt["executor"], attempt["outcome"]
        if name not in EXECUTORS:
            skipped["unknown_executor"] += 1
            continue
        version = cost = None
        if with_cost and name == "opencode" and single and start is not None and result != "unavailable":
            try:
                version, cost = _session(folder, start, at)
            except (OSError, sqlite3.Error, ValueError, OverflowError):
                pass
        group = groups[name, version]
        key = digest([location.st_dev, location.st_ino, index])
        # These are routing records, without a verified grade, duration or resource bound.
        group["runs"].append({"id": key, "executor": EXECUTORS[name], "version": version, "type": TYPE,
                              "outcome": _OUTCOMES[result], "passed": None, "cost": None, "seconds": None})
        group["routes"][result] += 1
        if result == "succeeded":
            group["last_exit"][_exit(folder, at, now_ns)] += 1
        if cost is not None:
            group["reported"].append(cost)
        if start is not None and len(attempts) == 1:
            group["windows"].append((at - start + 999_999_999) // 1_000_000_000)


def read(root, repositories, since_ns, *, now_ns=None, with_cost=False):
    """Inventory only explicitly named primary checkouts. Never promote discovery to facts."""
    root = Path(root).expanduser().absolute()
    repos = sorted(set(repositories))
    if (root.resolve(strict=True) != root or not 1 <= len(repos) <= 128
            or not all(_REPO.fullmatch(repo) for repo in repos)):
        raise ValueError("use a canonical root and explicit owner/repository names")
    now_ns = time.time_ns() if now_ns is None else now_ns
    if type(since_ns) is not int or type(now_ns) is not int or not 0 <= since_ns <= now_ns:
        raise ValueError("invalid UTC observation window")
    skipped = Counter()
    groups = defaultdict(lambda: {"runs": [], "routes": Counter(), "last_exit": Counter(),
                                  "reported": [], "windows": []})
    seen, budget = set(), [16_384]
    with _directory(None, root) as base:
        for repo in repos:
            owner, name = repo.split("/")
            try:
                with _directory(base, owner) as account, _directory(account, name) as project:
                    parts = [".subactor", "sessions", None, "artifacts", None]
                    for folder in _folders(project, parts, skipped, budget):
                        info = os.fstat(folder)
                        key = (info.st_dev, info.st_ino)
                        if key in seen:
                            continue
                        if len(seen) >= _MAX_REPORTS:
                            raise ValueError("reduce the number of selected artifact folders")
                        seen.add(key)
                        try:
                            _collect(folder, since_ns, now_ns, with_cost, groups, skipped)
                        except (OSError, ValueError, TypeError, RecursionError):
                            skipped["unusable_routing"] += 1
            except OSError:
                skipped["unavailable_repository"] += 1
    report = []
    for (name, version), group in sorted(groups.items(), key=lambda pair: (pair[0][0], pair[0][1] or "")):
        counts = summary(group["runs"], EXECUTORS[name], version, TYPE)
        report.append({"executor": name, "reported_version": version, **counts, "routes": group["routes"],
                       "last_exit": group["last_exit"], "reported_cost_samples": len(group["reported"]),
                       "reported_max_micro_usd": max(group["reported"], default=None),
                       "window_samples": len(group["windows"]), "longest_window_seconds": max(group["windows"], default=None)})
    return {"schema": "urireactor.routing-summary/v1", "authority": False, "execution_allowed": False,
            "facts": [], "projects_selected": len(repos), "attempts": sum(r["runs"] for r in report),
            "skipped": {k: v for k, v in sorted(skipped.items()) if v}, "executors": report}


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", help="canonical folder containing owner/repository checkouts")
    parser.add_argument("--repo", required=True, action="append", help="owner/repository, repeat for each project")
    parser.add_argument("--since", required=True, type=datetime.date.fromisoformat, help="first UTC day, YYYY-MM-DD")
    parser.add_argument("--reported-cost", action="store_true", help="inspect trusted, closed OpenCode databases")
    options = parser.parse_args(arguments)
    since = (options.since - datetime.date(1970, 1, 1)).days * 86_400_000_000_000
    try:
        result = read(options.root, options.repo, since, with_cost=options.reported_cost)
    except (OSError, ValueError, RuntimeError):
        parser.error("check the root, explicit project selection, input bounds and UTC date")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
