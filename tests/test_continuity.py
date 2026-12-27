import importlib.util
import json
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from urireactor.continuity import readback
from urireactor.monitor import SECOND, _event, cycle
from urireactor.scope_readback import Inventory, Task, report

PROJECT = "example/app"
ID = PROJECT + "/first"
START = 1_800_000_000


def native(key=ID, **overrides):
    return dict({"id": key, "dependencies": [], "binding": "SINGLE", "status": "open",
                 "ticket": "PLF-001", "revision": "r1"}, **overrides)


def sample():
    return {"projects": [{"repo": PROJECT, "alias": False, "state": "READ", "worker": {
        "state": "WAITING_INPUT", "waiting_ticket": "PLF-001", "cycle": 10, "saved_at": START,
        "stagnation_streak": 2}}], "tasks": [native()]}


def examine(data, previous=None, slot=0, missed=0):
    event = _event("a" * 64, START + 60 * slot, 60)
    data = deepcopy(data)
    data["continuity"] = readback(data, previous, event, event["at"], missed if previous else None)
    return data


def wait(report):
    item, = [item for item in report["continuity"]["items"] if item["kind"] == "worker-input"]
    return item


class ContinuityTests(unittest.TestCase):
    def test_task_input_checks_match_only_confirmed_waits_in_the_owning_project(self):
        def project(repo, state):
            return {"repo": repo, "state": "READ", "alias": False, "bindings": {},
                    "worker": {"state": state, "waiting_ticket": "PLF-001"},
                    "board": {"state": "NOT_OBSERVED"}}

        for case in ("exact", "alias", "duplicate", "revision", "weak", "STALE", "FAILED",
                     "IDLE", "COMPLETED", "BLOCKED", "NOT_OBSERVED", "UNRECOGNIZED"):
            with self.subTest(case=case):
                local = project(PROJECT, case if case.isupper() else "WAITING_INPUT")
                other = project("other/app", "WAITING_INPUT" if case == "exact" else "IDLE")
                projects = {}
                for row in (local, other):
                    keys = [row["repo"] + "/first"]
                    if row is local and case == "duplicate":
                        keys.append(PROJECT + "/second")
                    projects[row["repo"]] = tuple(Task(k, "stage", "P1", (), "b" * 64, ("Test",)) for k in keys)
                    row["bindings"] = {k: native(k, same_register=True, same_proposal=True,
                                                 same_criteria=True) for k in keys}
                if case == "alias":
                    local["alias"] = True
                elif case == "revision":
                    local["bindings"][ID]["revision"] = None
                elif case == "weak":
                    local["bindings"][ID]["binding"] = "IDENTITY_GAP"
                result = examine(report(Inventory("a" * 64, projects, {"stage": ["CI"]}), [local, other]))
                self.assertFalse(result["execution_allowed"])
                hints = [t["id"] for t in result["tasks"] if "CHECK_WORKER_INPUT" in t["checks_needed"]]
                waits = [g for g in result["continuity"]["items"] if g["kind"] == "worker-input"]
                self.assertEqual(hints, [ID, "other/app/first"] if case == "exact" else [])
                self.assertEqual(hints, [g["task"] for g in waits if g["task"]])
                self.assertEqual([g["repo"] for g in waits],
                                 [p["repo"] for p in (local, other) if p["worker"]["state"] == "WAITING_INPUT"])
                if case == "COMPLETED":
                    self.assertEqual(result["continuity"]["items"], [])

    def test_wait_is_stable_across_commits_and_distinct_samples(self):
        data = sample()
        first = examine(data)
        data["projects"][0]["head"] = "b" * 40
        repeated = examine(data, first, 1)
        self.assertEqual(wait(repeated)["wait_delta"], {"sample": "UNCHANGED"})
        data["projects"][0]["worker"].update(saved_at=START + 110, cycle=13, stagnation_streak=4)
        later = wait(examine(data, repeated, 2))
        self.assertEqual(later["gap"], wait(first)["gap"])
        self.assertEqual((later["observations"], later["consecutive"]), (3, 3))
        self.assertEqual(later["wait_delta"], {"sample": "NEWER", "cycle": 3, "stagnation_streak": 2})

    def test_reset_regression_and_incomplete_signal_do_not_imply_progress(self):
        first = examine(sample())
        for fields, reason in [({"saved_at": START - 5}, "DISCONTINUITY"),
                               ({"cycle": 12}, "DISCONTINUITY"),
                               ({"cycle": 1, "saved_at": START + 1}, "DISCONTINUITY"),
                               ({"stagnation_streak": 0, "saved_at": START + 1}, "DISCONTINUITY"),
                               ({"cycle": None}, "INCOMPLETE"),
                               ({"stagnation_streak": None}, "INCOMPLETE")]:
            with self.subTest(fields=fields):
                data = sample()
                data["projects"][0]["worker"].update(fields)
                self.assertEqual(wait(examine(data, first, 1))["wait_delta"], {"sample": reason})

    def test_weak_or_nonunique_claim_never_routes_by_number(self):
        for change in ("alias", "missing", "ambiguous", "unconfirmed", "revision", "unknown", "other"):
            with self.subTest(change=change):
                data = sample()
                if change == "alias":
                    data["projects"][0]["alias"] = True
                elif change == "missing":
                    data["projects"][0]["worker"].pop("waiting_ticket")
                elif change == "ambiguous":
                    data["tasks"].append(native(PROJECT + "/second"))
                elif change == "unconfirmed":
                    data["tasks"][0]["binding"] = "IDENTITY_GAP"
                elif change == "revision":
                    data["tasks"][0]["revision"] = None
                elif change == "unknown":
                    data["tasks"][0]["ticket"] = "PLF-010"
                else:
                    data["tasks"] = [native("other/app/first")]
                current = examine(data)
                item = wait(examine(data, current, 1))
                self.assertIsNone(item["task"])
                self.assertIsNone(item["revision"])
                self.assertNotIn("wait_delta", item)
                self.assertEqual(item["dependents"], [])

    def test_changed_revision_or_ticket_gets_a_new_record(self):
        first = examine(sample())
        for ticket, revision in [("PLF-001", "r2"), ("PLF-002", "r1")]:
            data = sample()
            data["projects"][0]["worker"]["waiting_ticket"] = ticket
            data["tasks"][0].update(ticket=ticket, revision=revision)
            new = examine(data, first, 1)
            self.assertNotEqual(wait(first)["gap"]["id"], wait(new)["gap"]["id"])
            self.assertEqual(wait(new)["observations"], 1)
            self.assertNotIn("wait_delta", wait(new))
            self.assertEqual(new["continuity"]["no_longer_observed"], [wait(first)["gap"]["id"]])

    def test_graph_counts_each_dependent_once_even_with_a_back_edge(self):
        data = sample()
        a, b, c = ("other/app/" + name for name in "abc")
        data["tasks"].extend([native(a, dependencies=[ID], status="done"),
                              native(b, dependencies=[ID], binding="MISSING", status="done"),
                              native(c, dependencies=[a, b])])
        data["tasks"][0]["dependencies"] = [c]
        item = wait(examine(data))
        self.assertEqual(item["task"], ID)
        self.assertEqual(item["dependents"], [a, b, c])
        self.assertEqual(item["unfinished_dependents"], [b, c])

    def test_optional_signal_loss_persists_through_unavailable_store(self):
        missing = sample()
        missing["projects"][0]["worker"] = {"state": "NOT_OBSERVED"}
        self.assertEqual(examine(missing)["continuity"]["items"], [])
        failed = deepcopy(missing)
        failed["projects"][0]["state"] = "READ_ERROR"
        failed["tasks"][0]["binding"] = "READ_ERROR"
        outage = examine(failed, examine(sample()), 1)
        self.assertEqual([i["kind"] for i in outage["continuity"]["items"]], ["project-read"])
        lost = examine(missing, outage, 2)
        again = examine(missing, lost, 3)
        item, = again["continuity"]["items"]
        self.assertEqual((item["kind"], item["observations"]), ("worker-lost", 2))
        missing["projects"][0]["worker"] = {"state": "IDLE"}
        after = examine(missing, again, 4)
        self.assertEqual(after["continuity"]["items"], [])
        self.assertEqual(after["continuity"]["no_longer_observed"], [item["gap"]["id"]])
        self.assertNotIn("resolved", after["continuity"])

    def test_stale_failed_or_invalid_worker_does_not_identify_a_task(self):
        for state in ("STALE", "INVALID", "FAILED", "BLOCKED", "UNRECOGNIZED"):
            with self.subTest(state=state):
                data = sample()
                data["projects"][0]["worker"]["state"] = state
                item, = examine(data)["continuity"]["items"]
                self.assertEqual((item["kind"], item["state"]), ("worker-state", state))
                self.assertIsNone(item["task"])
                self.assertIsNone(item["ticket"])
        data["projects"][0]["state"] = "NO_TASKS"
        self.assertEqual(examine(data)["continuity"]["items"], [])

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "requires jsonschema")
    def test_all_conditions_conform_to_pinned_urg_schema(self):
        from jsonschema import Draft202012Validator

        validator = Draft202012Validator(json.loads((HERE / "fixtures" / "urg-gap.schema.json").read_text()))
        data = sample()
        data["projects"][0]["activity"] = {"state": "BUDGET_EXHAUSTED"}
        data["tasks"].extend([native(PROJECT + "/two", ticket="PLF-002", status="blocked"),
                              native(PROJECT + "/missing", ticket=None, binding="MISSING")])
        observed = examine(data)
        items = list(observed["continuity"]["items"])
        for index, state in enumerate(("INVALID", "NOT_OBSERVED"), 1):
            data["projects"][0]["worker"] = {"state": state}
            items.extend(examine(data, observed, index)["continuity"]["items"])
        data["projects"][0].update(state="OWNER_MISMATCH", repo="example/app-")
        items.extend(examine(data)["continuity"]["items"])
        self.assertEqual(len({item["kind"] for item in items}), 7)
        for item in items:
            validator.validate(item["gap"])
        self.assertEqual(items[-1]["gap"]["scope"], "scope://github.com/uritime/urireactor")

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_restart_reuses_gap_and_skipped_slot_breaks_consecutive_count(self):
        task = Task(ID, "stage", "P1", (), "b" * 64, ("Test me",))
        inventory = Inventory("a" * 64, {PROJECT: (task,)}, {"stage": ["CI"]})
        reads = []

        def reader(*_):
            reads.append(1)
            row = sample()["projects"][0]
            binding = native(same_criteria=True, same_register=True, same_proposal=True)
            yield dict(row, bindings={ID: binding}, board={"state": "NOT_OBSERVED"})

        def scan(offset):
            result, _ = cycle(path / "state", inventory, path, {}, interval=60, max_age=600, reader=reader,
                              now=lambda: (START + offset) * SECOND)
            self.assertFalse(result["execution_allowed"])
            self.assertEqual(result["summary"]["continuity_gaps"], 1)
            return result

        with tempfile.TemporaryDirectory() as folder, patch("urireactor.monitor.version", return_value="fixture"):
            path = Path(folder)
            first = scan(0)
            (path / "state" / "latest.json").unlink()
            self.assertEqual(first, scan(5))
            self.assertEqual(wait(scan(60))["consecutive"], 2)
            after = wait(scan(180))
            self.assertEqual(after["gap"], wait(first)["gap"])
            self.assertEqual((after["observations"], after["consecutive"]), (3, 1))
            self.assertNotIn("wait_delta", after)
            self.assertEqual(len(reads), 3)

    def test_gap_identity_survives_multi_slot_outage_and_same_revision_state_flip(self):
        first = examine(sample())
        orig = wait(first)
        outage = sample()
        outage["projects"][0]["state"] = "READ_ERROR"
        outage["tasks"][0]["binding"] = "READ_ERROR"
        during1 = examine(outage, first, 1)
        self.assertEqual([i["kind"] for i in during1["continuity"]["items"]], ["project-read"])
        self.assertEqual(during1["continuity"]["no_longer_observed"], [orig["gap"]["id"]])
        self.assertEqual([i["gap"]["id"] for i in during1["continuity"]["suspended"]], [orig["gap"]["id"]])
        during2 = examine(outage, during1, 2)
        self.assertEqual([i["gap"]["id"] for i in during2["continuity"]["suspended"]], [orig["gap"]["id"]])

        restored = wait(examine(sample(), during2, 3))
        self.assertEqual(restored["gap"], orig["gap"])
        self.assertEqual((restored["observations"], restored["consecutive"]), (2, 1))
        self.assertNotIn("wait_delta", restored)

        # Transient worker/status flip on the same ticket revision reuses the original gap on return.
        flipped = sample()
        flipped["projects"][0]["worker"]["state"] = "IDLE"
        flipped["tasks"][0]["status"] = "in_progress"
        paused = examine(flipped, examine(sample(), during2, 3), 4)
        self.assertEqual(paused["continuity"]["items"], [])
        self.assertEqual([i["gap"]["id"] for i in paused["continuity"]["suspended"]], [orig["gap"]["id"]])
        returned = wait(examine(sample(), paused, 5))
        self.assertEqual(returned["gap"], orig["gap"])
        self.assertEqual((returned["observations"], returned["consecutive"]), (3, 1))
        self.assertNotIn("wait_delta", returned)

        # Moving to done or a new revision drops the old suspended episode.
        done = sample()
        done["projects"][0]["worker"]["state"] = "IDLE"
        done["tasks"][0]["status"] = "done"
        closed = examine(done, paused, 6)
        self.assertEqual(closed["continuity"]["suspended"], [])

        bumped = sample()
        bumped["projects"][0]["worker"]["state"] = "IDLE"
        bumped["tasks"][0]["revision"] = "r2"
        self.assertEqual(examine(bumped, paused, 6)["continuity"]["suspended"], [])

    def test_waiting_input_keeps_gap_id_across_active_status_changes_and_stays_distinct_from_blocked(self):
        first = examine(sample())
        orig = wait(first)
        prev = first
        for step, status in enumerate(("in_progress", "review", "blocked"), 1):
            with self.subTest(status=status):
                data = sample()
                data["tasks"][0]["status"] = status
                current = examine(data, prev, step)
                waited = wait(current)
                self.assertEqual(waited["gap"], orig["gap"])
                self.assertEqual((waited["observations"], waited["consecutive"]), (step + 1, step + 1))
                if status == "blocked":
                    blocked, = [i for i in current["continuity"]["items"] if i["kind"] == "task-blocked"]
                    self.assertNotEqual(blocked["gap"]["id"], orig["gap"]["id"])
                prev = current
