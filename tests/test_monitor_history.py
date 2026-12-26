import importlib.util
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.monitor import SECOND, _exclusive, cycle
from urireactor.monitor_history import inspect_history, main
from urireactor.monitor_status import inspect_monitor
from urireactor.reactor import instant
from urireactor.scope_readback import Inventory, Task, digest

START = 1_800_000_000 * SECOND
PERIOD = 900
STEP = PERIOD * SECOND
REPO = "example/private-project"
TASK = Task(REPO + "/private-task", "first", "P1", (), "b" * 64, ("Test me",))


class OfflineHistoryTests(unittest.TestCase):
    def test_refuse_absent_state_without_creating_files(self):
        with tempfile.TemporaryDirectory() as root:
            missing = Path(root) / "missing"
            self.assertEqual(inspect_history(missing, stream="urn:urireactor:monitor:" + "a" * 64, slots=1),
                             {"state": "UNAVAILABLE", "authority": False, "execution_allowed": False})
            self.assertFalse(missing.exists())


@unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
class MonitorHistoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.state = self.root / "private #1?"
        self.projection = self.state / "latest.json"
        self.store = self.state / "monitor.sqlite"
        self.inventory = Inventory("a" * 64, {REPO: (TASK,)}, {"first": ["CI"]})
        self.reads = 0

    def observe(self, slot, *, state="READ", activity="EMPTY", delay=0, fail=False, duration=0):
        self.now = START + slot * STEP + delay

        def read(*args):
            self.reads += 1
            self.now += duration
            if fail:
                return
            yield {"repo": REPO, "checkout": REPO, "alias": False, "state": state,
                   "board": {"state": "RECENT", "tickets": []}, "worker": {"state": "IDLE"},
                   "bindings": {}, "head": "a" * 40, "activity": {"state": activity}}

        with patch("urireactor.monitor.version", return_value="fixture"):
            result, _ = cycle(self.state, self.inventory, self.root, {}, interval=PERIOD, max_age=60,
                              now=lambda: self.now, reader=read)
        self.stream = result["receipt_id"].rpartition(":")[0]
        return result

    def report(self, slots, expected="CURRENT"):
        value = inspect_history(self.state, stream=self.stream, slots=slots, now=lambda: self.now)
        self.assertEqual(value["state"], expected)
        self.assertIs(value["authority"], False)
        self.assertIs(value["execution_allowed"], False)
        self.assertNotIn(REPO, json.dumps(value))
        if "complete_slots" in value:
            self.assertEqual(sum(value[name] for name in ("before_baseline", "absent_slots", "unsuccessful_slots",
                                                           "incomplete_slots", "complete_slots")), slots)
        return value

    def fingerprint(self):
        return {p.relative_to(self.state): (p.stat().st_mtime_ns, p.read_bytes())
                for p in self.state.rglob("*") if p.is_file()}

    def change(self, seq, edit):
        with closing(sqlite3.connect(self.store)) as db:
            row = json.loads(db.execute("SELECT body FROM outbox WHERE seq=?", (seq,)).fetchone()[0])
            edit(row)
            db.execute("UPDATE outbox SET body=? WHERE seq=?", (json.dumps(row), seq))
            db.commit()

    def test_restart_after_commit_and_duplicate_read(self):
        self.observe(0, delay=STEP - 1)
        with patch("urireactor.monitor._atomic", side_effect=OSError), self.assertRaises(OSError):
            self.observe(1)
        self.report(2, "UNAVAILABLE")
        recovered = self.observe(1)
        self.assertEqual(recovered, self.observe(1, delay=SECOND))
        self.assertEqual(self.reads, 2)
        before = self.fingerprint()
        report = self.report(2)
        self.assertEqual(report["elapsed_us"], 1)
        self.assertEqual(report["snapshot_sha256"], digest(recovered))
        self.assertEqual(self.report(96, "DEGRADED")["before_baseline"], 94)
        self.assertEqual(self.report(1)["complete_slots"], 1)
        self.now = START + STEP - 1
        self.report(2, "FUTURE")
        self.now = START + 2 * STEP
        self.report(2, "STALE")
        self.assertEqual(before, self.fingerprint())

    def test_missed_slot_before_two_recent_successes(self):
        self.observe(0)
        self.observe(2)
        self.observe(3)
        latest = inspect_monitor(self.state, stream=self.stream, now=lambda: self.now)
        self.assertEqual(latest["state"], "CURRENT")
        self.assertEqual(self.report(4, "DEGRADED")["absent_slots"], 1)
        self.assertEqual(self.report(3, "DEGRADED")["absent_slots"], 1)
        self.assertEqual(self.report(2)["complete_slots"], 2)
        self.observe(999)
        self.assertEqual(self.report(96, "DEGRADED")["absent_slots"], 95)

    def test_unsuccessful_slot_and_interleaved_expiry(self):
        self.observe(0)
        with self.assertRaises(RuntimeError):
            self.observe(1, fail=True)
        self.report(2, "UNAVAILABLE")
        self.observe(2)
        self.observe(3)
        value = self.report(4, "DEGRADED")
        self.assertEqual((value["unsuccessful_slots"], value["absent_slots"]), (1, 0))
        self.assertEqual(self.report(2)["complete_slots"], 2)

    def test_retry_in_same_slot_is_one_observation(self):
        self.observe(0)
        # A transport abort before delivery is distinct from a failed
        # handler result retained by the bus for its idempotency key.
        with (
            patch("urireactor.monitor.bus_harness", return_value=lambda *_: {"status": "again", "result": None}),
            self.assertRaisesRegex(RuntimeError, "waiting"),
        ):
            self.observe(1)
        self.observe(1, delay=5 * SECOND)
        result = self.report(2)
        self.assertEqual(result["retries"], 1)
        self.assertEqual(result["complete_slots"], 2)
        for deadline in (None, instant(START), instant(self.now + 1)):
            with self.subTest(deadline=deadline):
                self.change(6, lambda r, date=deadline: r["data"].update(next_at=date))
                self.report(2, "UNAVAILABLE")

    def test_exhausted_attempts_remain_unsuccessful(self):
        self.observe(0)
        with self.assertRaisesRegex(RuntimeError, "waiting"):
            self.observe(1, fail=True)
        with self.assertRaisesRegex(RuntimeError, "failed"):
            self.observe(1, delay=5 * SECOND, fail=True)
        self.report(2, "UNAVAILABLE")
        self.observe(2)
        value = self.report(3, "DEGRADED")
        self.assertEqual((value["retries"], value["unsuccessful_slots"]), (1, 1))

    def test_collection_crosses_expiry_then_recovers(self):
        self.observe(0, duration=STEP)
        stale = self.report(1, "STALE")
        self.assertEqual(stale["late_observations"], 1)
        self.observe(1)
        self.observe(2)
        recovered = self.report(3, "DEGRADED")
        self.assertEqual((recovered["late_commits"], recovered["incomplete_slots"]), (1, 1))
        self.report(2)

    def test_observation_cannot_precede_first_start(self):
        self.observe(0, delay=1)
        self.observe(1)
        self.change(3, lambda r: r["data"]["result"].update(started_at=instant(START),
                                                            observed_at=instant(START)))
        self.report(2, "UNAVAILABLE")

    def test_late_commit_and_reversed_commit_clock(self):
        for slot in range(3):
            self.observe(slot, delay=1)
        with closing(sqlite3.connect(self.store)) as db:
            db.execute("UPDATE reactions SET due=? WHERE expires=?", (START + STEP, START + STEP))
            db.commit()
        self.change(3, lambda r: r.update(at=instant(START + STEP)))
        report = self.report(3, "DEGRADED")
        self.assertEqual((report["late_commits"], report["late_observations"]), (1, 0))
        self.change(3, lambda r: r.update(at=instant(START + 2 * STEP)))
        self.report(3, "UNAVAILABLE")

    def test_earlier_partial_project_and_activity_reads(self):
        self.observe(0)
        self.observe(1, state="UNAVAILABLE")
        self.observe(2, activity="READ_ERROR")
        self.observe(3)
        value = self.report(4, "DEGRADED")
        self.assertEqual((value["complete_slots"], value["incomplete_slots"]), (2, 2))
        self.assertEqual((value["slots_with_unread_projects"], value["slots_with_activity_errors"]), (1, 1))
        self.report(1)

    def test_missing_or_changed_middle_record(self):
        for slot in range(4):
            self.observe(slot)
        original = self.store.read_bytes()
        for update in ("UPDATE reactions SET due=0", "UPDATE reactions SET lease=expires",
                       "DELETE FROM outbox WHERE seq=5", "DELETE FROM outbox WHERE seq=6",
                       "DELETE FROM outbox WHERE seq=1", "UPDATE outbox SET body='{}' WHERE seq=5",
                       "UPDATE reactions SET attempts=0", "UPDATE reactions SET digest='other' WHERE expires="
                       + str(START + 2 * STEP)):
            with self.subTest(update=update):
                self.store.write_bytes(original)
                with closing(sqlite3.connect(self.store)) as db:
                    db.execute(update)
                    db.commit()
                self.report(4, "UNAVAILABLE")
        for seq, edit in (
            (4, lambda r: r["data"].update(digest="wrong")),
            (5, lambda r: r["data"].update(attempt=True)),
            (5, lambda r: r["data"]["plan"].update(cost=2)),
            (6, lambda r: r["data"].update(next_at=instant(START + STEP))),
            (6, lambda r: r["data"].update(gap={"state": "unknown"})),
            (6, lambda r: r["data"]["result"].update(profile_sha256="b" * 64)),
            (6, lambda r: r["data"]["result"].update(changes={"baseline": True})),
            (6, lambda r: r["data"]["result"]["changes"].update(missed_slots=True)),
            (9, lambda r: r["data"]["result"]["changes"].update(
                previous_receipt=self.stream + ":3", missed_slots=1)),
        ):
            with self.subTest(seq=seq):
                self.store.write_bytes(original)
                self.change(seq, edit)
                self.report(4, "UNAVAILABLE")

    def test_busy_or_untrusted_state_and_limits(self):
        self.observe(0)
        self.observe(1)
        before = self.fingerprint()
        with _exclusive(self.state):
            self.report(2, "BUSY")
        for slots in (0, 97, 1.0, False):
            with self.subTest(slots=slots):
                self.report(slots, "UNAVAILABLE")
        with patch("urireactor.monitor_history._MAX_ROWS", 4):
            self.report(2, "UNAVAILABLE")
        with patch("urireactor.monitor_history._MAX_BYTES", 100):
            self.report(1, "UNAVAILABLE")
        self.assertEqual(before, self.fingerprint())
        self.stream = "urn:urireactor:monitor:" + "0" * 64
        self.report(1, "UNAVAILABLE")

    def test_command_exit_and_privacy(self):
        self.observe(0)
        for slots, code in ((1, 0), (2, 1), (97, 2)):
            out = io.StringIO()
            args = ["--state-dir", str(self.state), "--stream", self.stream, "--slots", str(slots)]
            with patch("urireactor.monitor.time.time_ns", return_value=START * 1000), redirect_stdout(out):
                self.assertEqual(main(args), code)
            self.assertNotIn(REPO, out.getvalue())
            self.assertNotIn(str(self.root), out.getvalue())
