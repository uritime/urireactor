"""Trial with a real executor: event -> reactor -> URI Bus -> Planfile, with a killed worker.

Needs the packages uribus and planfile. Everything happens in a temporary folder.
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


def now():
    return time.time_ns() // 1000


def event(number):
    at = now()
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


def grant(_event, plan):
    return {"id": "urn:example:grant:1", "uri": plan["uri"], "mode": plan["mode"],
            "expires_at": instant(now() + 60_000_000)}


def reactor(folder):
    return Reactor(folder / "reactor.sqlite", STREAM, now, Limits(lease=5))


def worker(folder, die_after):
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
        while reactor(folder).step(lambda _: "allow", route, grant, harness):
            pass


def main():
    from planfile import Planfile

    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        for number in (1, 2, 3):
            reactor(folder).accept(event(number))

        def run(die_after=0):
            return subprocess.run([sys.executable, __file__, "worker", name, str(die_after)], timeout=60).returncode

        def tickets():
            found = Planfile(str(folder / "project")).list_tickets()
            return {ticket.source.context["finding_id"]: ticket.id for ticket in found}

        def states():
            return [reactor(folder).state(f"urn:example:event:{number}") for number in (1, 2, 3)]
        report = {"first exit": run(die_after=2), "after the kill": states(), "tickets after the kill": len(tickets())}
        report["second exit"], report["after a restart"] = run(), states()
        time.sleep(5.1)  # the lease of the killed worker ends
        report["third exit"], report["after the lease"] = run(), states()
        for key, ticket in tickets().items():  # the evidence comes from Planfile, not from the worker
            if reactor(folder).state(key) == "unknown":
                reactor(folder).resolve(key, True, f"urn:example:ticket:{ticket.lower()}")
        report["fourth exit"], report["after the evidence"] = run(), states()
        report["tickets"] = len(tickets())
        report["starts"] = sum(record["type"] == "reaction.started" for record in reactor(folder).records())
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
        worker(Path(sys.argv[2]), int(sys.argv[3]))
    else:
        main()
