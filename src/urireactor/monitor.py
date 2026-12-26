"""A local, read-only Scope observer. Invoke as python -m urireactor.monitor."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
import time
from contextlib import closing, contextmanager
from importlib.metadata import version
from pathlib import Path

from . import Limits, Reactor, bus_harness, instant
from .agents import agent_checks
from .continuity import readback
from .criteria import HASH, annotate, load_catalog
from .native import activity, observe, store_api
from .reactor import EVENT
from .scope_readback import checkout_map, digest, load_inventory, report

URI = "proc://urireactor/portfolio/read"
SCOPE = "scope://github.com/uritime/urireactor"
SECOND = 1_000_000
SOURCE = {name: hashlib.sha256(Path(__file__).with_name(name + ".py").read_bytes()).hexdigest()
          for name in ("monitor", "agents", "continuity", "criteria", "native", "scope_readback", "reactor", "adapters")}


def clock():
    return time.time_ns() // 1_000


@contextmanager
def _exclusive(state):
    import fcntl

    if state.resolve() != state.absolute():
        raise ValueError("redirected monitor state")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if state.stat().st_mode & 0o077 or state.stat().st_uid != os.getuid():
        raise ValueError("use a private, owned state directory without symlinks")
    with _lock_file(state) as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def _lock_file(state):
    if (any(path.is_symlink() for path in state.iterdir())
            or any(path.is_symlink() for path in (state / "bus").glob("*"))):
        raise ValueError("redirected monitor state")
    return (state / "monitor.lock").open("a")


def _atomic(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as handle:
        try:
            json.dump(value, handle, sort_keys=True, indent=2, allow_nan=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
            os.replace(handle.name, path)
        finally:
            Path(handle.name).unlink(missing_ok=True)


def _event(scope_hash, slot, interval, batch=None):
    data = {"inventory": scope_hash, "slot": slot}
    if batch is not None:
        # A different batch in a completed slot conflicts with the original event.
        data["batch_sha256"] = batch
    return {"schema": EVENT, "id": f"urn:urireactor:monitor:{scope_hash}:{slot}",
            "source": "urn:urireactor:local:monitor", "type": "monitor.read",
            "scope": SCOPE, "subject": f"urn:urireactor:inventory:{scope_hash}",
            "at": instant(slot * SECOND), "expires_at": instant((slot + interval) * SECOND),
            "data": data}


def _run_read(reactor, state, event, collect):
    from uribus import UriBus, UrtLogStore

    # The only operation selected by this invocation is a local read of the fixed inventory.
    # No handler, credentials, grant, role, paths or executable come from an event.
    payload = event["data"]
    plan = {"uri": URI, "mode": "read", "payload": payload, "cost": 1}

    def grant(incoming, requested):
        if incoming == event and requested == plan:
            return {"id": "urn:urireactor:local-read:" + payload["inventory"], "mode": "read",
                    "uri": URI, "expires_at": event["expires_at"]}

    def read(args, _command):
        if dict(args) != payload:
            raise ValueError("wrong read scope")
        return collect()

    with closing(UrtLogStore(state / "bus")) as store, closing(UriBus(store, register_builtins=False)) as bus:
        bus.register_handler(URI, read, allowed_roles=("observer",), placement_mode="local-only")
        harness = bus_harness(bus, "scope-observer", ("observer",))
        while True:
            result = reactor.step(lambda e: "allow" if e == event else "deny", lambda _: plan, grant, harness)
            if result is None or result["event"] == event["id"]:
                return result


def _changes(prior, current, slot, interval):
    if prior is None:
        return {"baseline": True}
    old = prior["data"]["result"]
    tasks = {row["id"]: row for row in old["tasks"]}
    projects = {row["repo"]: row for row in old["projects"]}
    changed, regressions = [], []
    for task in current["tasks"]:
        before = tasks[task["id"]]
        fields = {k: [before.get(k), task.get(k)] for k in ("binding", "ticket", "status", "revision",
                                                           "criteria_sha256", "same_proposal", "same_register",
                                                           "effect", "action")
                  if before.get(k) != task.get(k)}
        first, last = before.get("review", {}), task.get("review", {})
        for key in ("reason", "decision_id", "evidence_digest"):
            if first.get(key) != last.get(key):
                fields[key] = [first.get(key), last.get(key)]
        prior_history = first.get("criterion_history", {})
        for key, entry in last.get("criterion_history", {}).items():
            signal = entry.get("regression")
            if signal and signal != prior_history.get(key, {}).get("regression"):
                regressions.append(signal)
        if fields:
            changed.append({"id": task["id"], "fields": fields})
    return {
        "baseline": False, "previous_receipt": prior["id"],
        "missed_slots": (slot - prior["data"]["plan"]["payload"]["slot"]) // interval - 1,
        "changed_tasks": changed, "regressions": regressions,
        "changed_heads": [r["repo"] for r in current["projects"]
                          if r.get("head") != projects[r["repo"]].get("head")],
        "changed_registrations": [r["repo"] for r in current["projects"]
                                  if r.get("registered") != projects[r["repo"]].get("registered")],
        "changed_workers": [r["repo"] for r in current["projects"]
                            if r["worker"].get("state") != projects[r["repo"]]["worker"].get("state")],
    }


def cycle(state, inventory, workspace, checkouts, *, interval, max_age, now=clock, reader=observe, urtlog_port=None,
          catalog=None, collector=None, policy_sha256=None):
    """One read per input set and UTC slot, including across restart or a lost projection."""
    if interval < 60 or max_age < 1:
        raise ValueError("invalid monitoring period or heartbeat age")
    if catalog is not None and catalog.register != inventory.register:
        raise ValueError("wrong criterion register")
    if (collector is None) != (policy_sha256 is None):
        raise ValueError("pin the collector policy")
    batch = None
    if collector is not None:
        batch = getattr(collector, "batch_sha256", None)
        if (catalog is None or not isinstance(policy_sha256, str) or not HASH.fullmatch(policy_sha256)
                or not isinstance(batch, str) or not HASH.fullmatch(batch)):
            raise ValueError("missing criterion catalog, policy or observation batch")
    workspace = Path(workspace).resolve(strict=True)
    profile = digest([SOURCE, version("planfile"), version("uribus"), version("uritime-urtlog")])
    scope_hash = digest([profile, inventory.fingerprint(), str(workspace), checkouts, interval, max_age,
                         urtlog_port, catalog.sha256 if catalog else None, policy_sha256])
    with _exclusive(state):
        start = now()
        slot = (start // SECOND // interval) * interval
        event = _event(scope_hash, slot, interval, batch)
        reactor = Reactor(state / "monitor.sqlite", "urn:urireactor:monitor:" + scope_hash, now,
                          Limits(lease=interval, window=interval, starts=3, attempts=2))
        latest = state / "latest.json"
        prior = reactor.last_successful_receipt()
        if prior and prior["data"]["plan"]["payload"]["slot"] > slot:
            raise RuntimeError("clock regressed since the last observation")
        accepted = reactor.accept(event)

        def collect():
            rows = list(reader(inventory, workspace, checkouts, max_age))
            if [r["repo"] for r in rows] != list(inventory.projects):
                raise ValueError("incomplete project read")
            if urtlog_port is not None:
                activity(rows, urtlog_port, start // SECOND, max_age)
            current = report(inventory, rows)
            previous = prior["data"]["result"] if prior else None
            if catalog is not None:
                missed = prior is not None and prior["data"]["plan"]["payload"]["slot"] + interval != slot
                annotate(current, catalog, collector, policy_sha256, now() // SECOND, slot + interval, previous,
                         missed=missed)
                if collector is not None and batch != collector.batch_sha256:
                    raise ValueError("observation batch changed during read")
            finished = now()
            observed_at = instant(finished)
            changes = _changes(prior, current, slot, interval)
            continuity = readback(current, previous, event, observed_at, changes.get("missed_slots"))
            current["summary"]["continuity_gaps"] = len(continuity["items"])
            current["agents"] = agent_checks(current, previous, finished / SECOND, max_age)
            current["summary"]["agent_checks"] = current["agents"]["checks"]
            return dict(current, profile_sha256=profile, max_age=max_age, started_at=instant(start),
                        observed_at=observed_at, changes=changes, continuity=continuity)

        if reactor.state(event["id"]) != "done":
            _run_read(reactor, state, event, collect)
        status = reactor.state(event["id"])
        if status != "done":
            raise RuntimeError(f"monitor read is {status}, no fresh projection")
        receipt = reactor.last_successful_receipt()
        if receipt is None or receipt["event"] != event["id"]:
            raise RuntimeError("no matching committed monitor receipt")
        if collector is not None and (batch != collector.batch_sha256
                                      or not slot * SECOND <= now() < (slot + interval) * SECOND):
            raise RuntimeError("stale evidence snapshot")
        output = dict(receipt["data"]["result"], receipt_seq=receipt["seq"], receipt_id=receipt["id"],
                      event_id=event["id"], slot=slot, expires_at=event["expires_at"])
        _atomic(latest, output)
        return output, accepted


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--register-sha256", required=True)
    parser.add_argument("--criteria-sha256", help="pin and read the complete proposal criterion inventory")
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--checkout", action="append", default=[], metavar="ORG/PROJECT=LOCAL/NAME")
    parser.add_argument("--interval", type=int, default=900, help="seconds per UTC slot, minimum 60")
    parser.add_argument("--max-age", type=int, default=1800, help="signal freshness window in seconds")
    parser.add_argument("--urtlog-port", type=int, help="opt in to bounded loopback URTLog GETs")
    parser.add_argument("--cycles", type=int, default=1, help="bounded foreground observations")
    args = parser.parse_args(argv)
    if args.cycles < 1 or args.interval < 60 or args.max_age < 1:
        parser.error("invalid observation window")
    if args.urtlog_port is not None and not 1 <= args.urtlog_port <= 65535:
        parser.error("invalid loopback port")
    os.environ["PLANFILE_MIRROR_WRITE"] = "0"
    failed = False
    for index in range(args.cycles):
        try:
            inventory = load_inventory(args.inventory, args.register_sha256)
            catalog = (load_catalog(args.inventory, inventory, args.criteria_sha256)
                       if args.criteria_sha256 is not None else None)
            checkouts = checkout_map(inventory.projects, args.checkout)
            store_api()
            output, accepted = cycle(args.state_dir, inventory, args.workspace, checkouts,
                                     interval=args.interval, max_age=args.max_age, urtlog_port=args.urtlog_port,
                                     catalog=catalog)
            expired = clock() >= (output["slot"] + args.interval) * SECOND
            print(json.dumps({"accept": accepted, "receipt": output["receipt_id"], "expired": expired,
                              "observed_at": output["observed_at"], "summary": output["summary"],
                              "execution_allowed": False}), flush=True)
            failed |= expired or any(p["state"] not in ("READ", "NO_TASKS") for p in output["projects"])
            failed |= bool(set(output["summary"]["activity_states"]) - {"OBSERVED", "EMPTY", "NOT_QUERIED"})
        except Exception as exc:  # noqa: BLE001 - a later slot may recover, never print the raw exception.
            failed = True
            print(json.dumps({"state": "NO_FRESH_READ", "error": type(exc).__name__,
                              "at": instant(clock()), "execution_allowed": False}), flush=True)
        if index + 1 < args.cycles:
            time.sleep(args.interval - time.time() % args.interval)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
