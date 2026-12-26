import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from examples import planfile_trial as trial
from test_reactor import SECOND, T0, _has


class PlanfileTrialTests(unittest.TestCase):
    def test_expired_worker_is_not_replayed_at_the_lease_boundary(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            item = trial.event(2, T0)
            effects = []

            def interrupted(_plan, key):
                effects.append(key)
                raise SystemExit(9)

            def step(engine, at):
                return engine.step(lambda _: "allow", trial.route, trial.grant_at(at), interrupted)

            first = trial.reactor(folder, T0)
            first.accept(item)
            with self.assertRaises(SystemExit):
                step(first, T0)
            deadline = T0 + 5 * SECOND
            for at, expected in ((deadline - 1, "running"), (deadline, "unknown")):
                restarted = trial.reactor(folder, at)
                self.assertIsNone(step(restarted, at))
                self.assertEqual(restarted.state(item["id"]), expected)
            self.assertEqual(effects, [item["id"]])

    @unittest.skipUnless(_has("uribus") and _has("planfile.proposals"), "needs URI Bus and Planfile proposals")
    def test_real_workers_use_the_injected_time_and_read_back_planfile_evidence(self):
        from planfile import Planfile

        with tempfile.TemporaryDirectory() as name, patch.dict(
            os.environ, PLANFILE_OPERATIONAL_STORE="0", PLANFILE_MIRROR_WRITE="0"
        ):
            folder = Path(name)
            # Start far from the system clock. Reading wall time in any child would expire all three events.
            report = trial.run_trial(folder, T0)
            self.assertEqual([report[key + " exit"] for key in ("first", "second", "third", "fourth")], [9, 0, 0, 0])
            self.assertEqual(report["after the kill"], ["done", "running", "waiting"])
            self.assertEqual(report["after a restart"], ["done", "running", "done"])
            self.assertEqual(report["after the lease"], ["done", "unknown", "done"])
            self.assertEqual(report["after the evidence"], ["done", "done", "done"])
            self.assertEqual((report["tickets after the kill"], report["tickets"], report["starts"]), (2, 3, 3))
            found = Planfile(str(folder / "project")).list_tickets()
            ids = [trial.event(number, T0)["id"] for number in (1, 2, 3)]
            self.assertCountEqual([ticket.source.context["finding_id"] for ticket in found], ids)
            records = trial.reactor(folder, T0 + 5 * SECOND).records()
            starts = [(r["event"], r["at"]) for r in records if r["type"] == "reaction.started"]
            deadline = T0 + 5 * SECOND
            self.assertEqual(starts, [(ids[0], trial.instant(T0)), (ids[1], trial.instant(T0)),
                                      (ids[2], trial.instant(deadline - 1))])
            unknown = [(r["event"], r["at"]) for r in records if r["data"].get("state") == "unknown"]
            self.assertEqual(unknown, [(ids[1], trial.instant(deadline))])
            resolved = [r for r in records if r["data"].get("evidence")]
            ticket = next(t for t in found if t.source.context["finding_id"] == ids[1])
            self.assertEqual([(r["event"], r["data"]["evidence"]) for r in resolved],
                             [(ids[1], f"urn:example:ticket:{ticket.id.lower()}")])
