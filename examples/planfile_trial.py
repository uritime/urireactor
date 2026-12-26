"""Trial with a real executor: event -> reactor -> URI Bus -> Planfile, with a killed worker.

Needs the packages uribus and planfile. Everything happens in a temporary folder.
Workers run in real processes. Each gets the trial clock for its phase, so
process startup time cannot move a check across the five-second lease.
Run it from the repository root: python examples/planfile_trial.py
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import Limits, Reactor, bus_harness, instant, planfile_harness  # noqa: E402

URI, STREAM = "proc://example/planfile/propose", "urn:example:stream:trial"
LIMITS = Limits(lease=5)


def event(number, at):
    return {"schema": "uritime.urireactor/event/v1alpha1", "id": f"urn:example:event:{number}",
            "source": "urn:example:monitor:1", "type": "service.failed", "scope": "scope://example.com/lab/service",
            "subject": f"urn:example:service:{number}", "at": instant(at), "expires_at": instant(at + 60_000_000),
            "data": {"service": number}}


def route(event):
    number = event["data"]["service"]
    return {"uri": URI, "mode": "execute", "cost": 1, "payload": {
        "schema": "planfile.ticket-proposal.v1", "proposal_id": f"trial/{number}",
        "dedupe_key": f"trial:service-{number}", "name": f"Check service {number}",
        "source": {"tool": "urireactor", "finding_id": event["id"]}}}


def grant_at(at):
    def grant(_event, plan):
        return {"id": "urn:example:grant:1", "uri": plan["uri"], "mode": plan["mode"],
                "expires_at": instant(at + 60_000_000)}
    return grant


def reactor(folder, at):
    return Reactor(folder / "reactor.sqlite", STREAM, lambda: at, LIMITS)


def worker(folder, die_after, at):
    """React until nothing is due. End the process after the given effect, before its receipt."""
    from planfile import Planfile
    from planfile.proposals import admit
    from uribus import UriBus, UrtLogStore

    propose, count = planfile_harness(Planfile(str(folder / "project")), admit), 0
    with closing(UrtLogStore(folder / "bus")) as store, closing(UriBus(store)) as bus:
        bus.register_handler(URI, lambda args, _: propose({"mode": "execute", "payload": dict(args)}, None)["result"],
                             allowed_roles=("reactor",))
        call = bus_harness(bus, "reactor", ["reactor"])

        def harness(plan, key):
            nonlocal count
            answer, count = call(plan, key), count + 1
            if count == die_after:
                os._exit(9)
            return answer
        engine, grant = reactor(folder, at), grant_at(at)
        while engine.step(lambda _: "allow", route, grant, harness):
            pass


def run_trial(folder, start):
    """Run the same sequence of restarts with a clock measured in microseconds."""
    from planfile import Planfile

    engine = reactor(folder, start)
    for number in (1, 2, 3):
        engine.accept(event(number, start))

    def run(at, die_after=0):
        command = [sys.executable, __file__, "worker", str(folder), str(die_after), str(at)]
        return subprocess.run(command, timeout=60).returncode

    def tickets():
        found = Planfile(str(folder / "project")).list_tickets()
        return [(ticket.source.context["finding_id"], ticket.id) for ticket in found]

    def states():
        return [engine.state(f"urn:example:event:{number}") for number in (1, 2, 3)]

    report = {"first exit": run(start, die_after=2), "after the kill": states(),
              "tickets after the kill": len(tickets())}
    deadline = start + LIMITS.lease * 1_000_000
    report["second exit"], report["after a restart"] = run(deadline - 1), states()
    report["third exit"], report["after the lease"] = run(deadline), states()
    engine = reactor(folder, deadline)
    for key, ticket in tickets():  # the evidence comes from Planfile, not from the worker
        if engine.state(key) == "unknown":
            engine.resolve(key, True, f"urn:example:ticket:{ticket.lower()}")
    report["fourth exit"], report["after the evidence"] = run(deadline), states()
    report["tickets"] = len(tickets())
    report["starts"] = sum(record["type"] == "reaction.started" for record in engine.records())
    return report


def main():
    with tempfile.TemporaryDirectory() as name:
        report = run_trial(Path(name), time.time_ns() // 1000)
        print(json.dumps(report, indent=1))
        expected = {"first exit": 9, "after the kill": ["done", "running", "waiting"], "tickets after the kill": 2,
                    "second exit": 0, "after a restart": ["done", "running", "done"],
                    "third exit": 0, "after the lease": ["done", "unknown", "done"],
                    "fourth exit": 0, "after the evidence": ["done", "done", "done"], "tickets": 3, "starts": 3}
        if report != expected:
            sys.exit("the trial did not go as expected")
        print("OK: three events, three tickets, no repeated effect")


if __name__ == "__main__":
    if sys.argv[1:2] == ["worker"]:
        worker(Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
    else:
        main()
