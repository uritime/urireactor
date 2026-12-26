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
from urireactor import ReactorError
from urireactor.monitor import SECOND, _exclusive, cycle, main
from urireactor.scope_readback import Inventory, Task, UnsupportedPlanfile

REPO = "example/app"
TASK = Task(REPO + "/change", "first", "P1", (), "b" * 64, ("Test me",))
NOW = 1_800_000_000 * SECOND


class MonitorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.state = Path(folder.name), Path(folder.name) / "monitor"
        self.inventory = Inventory("a" * 64, {REPO: (TASK,)}, {"first": ["CI"]})
        self.reads, self.now = 0, NOW

    def read(self, *args):
        self.reads += 1
        yield {"repo": REPO, "checkout": REPO, "alias": False, "state": "READ", "head": str(self.reads),
               "board": {"state": "RECENT", "tickets": []}, "worker": {"state": "IDLE"},
               "bindings": {TASK.id: {"binding": "SINGLE", "ticket": "PLF-001", "same_register": True,
                                       "same_proposal": True, "same_criteria": True,
                                       "status": "done" if self.reads > 1 else "open"}}}

    def check(self, **overrides):
        args = {"state": self.state, "inventory": self.inventory, "workspace": self.root, "checkouts": {},
                "interval": 600, "max_age": 60, "now": lambda: self.now, "reader": self.read}
        # SDK packaging is tested separately. The bus and SQLite are real.
        with patch("urireactor.monitor.version", return_value="fixture"):
            return cycle(**dict(args, **overrides))

    def test_locked_or_redirected_state_refused(self):
        (self.root / "alias").symlink_to(self.root)
        with self.assertRaises(ValueError), _exclusive(self.root / "alias/redirected"):
            self.fail("wrote through a directory symlink")
        self.assertFalse((self.root / "redirected").exists())
        with _exclusive(self.state), self.assertRaises(BlockingIOError), _exclusive(self.state):
            self.fail("second writer entered the state directory")
        (self.state / "latest.json").symlink_to(self.root / "other-file")
        with self.assertRaises(ValueError), _exclusive(self.state):
            self.fail("redirected state accepted")
        self.assertFalse((self.root / "other-file").exists())

    def test_entrypoint_bounds_and_failure_redaction(self):
        args = ["--workspace", str(self.root), "--inventory", str(self.root),
                "--state-dir", str(self.state), "--register-sha256", "0" * 64]
        stdout = io.StringIO()
        with patch("urireactor.monitor.load_inventory", side_effect=ValueError("private")), \
                redirect_stdout(stdout), patch.dict("os.environ"):
            self.assertEqual(main(args), 1)
        self.assertNotIn("private", stdout.getvalue())
        self.assertEqual(json.loads(stdout.getvalue())["state"], "NO_FRESH_READ")
        self.assertFalse(self.state.exists())
        with self.assertRaises(ValueError):
            self.check(interval=0)

    def test_legacy_planfile_refuses_to_open_monitor_or_claim_success(self):
        args = ["--workspace", str(self.root), "--inventory", str(self.root),
                "--state-dir", str(self.state), "--register-sha256", "0" * 64]
        stdout = io.StringIO()
        with patch("urireactor.monitor.load_inventory", return_value=self.inventory), \
                patch("urireactor.monitor.store_api", side_effect=UnsupportedPlanfile), \
                redirect_stdout(stdout), patch.dict("os.environ"):
            self.assertEqual(main(args), 1)
        self.assertEqual(json.loads(stdout.getvalue())["error"], "UnsupportedPlanfile")
        self.assertFalse(self.state.exists())

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_replay_recovers_lost_and_damaged_projection_without_new_reads(self):
        first, accepted = self.check()
        self.assertEqual(accepted, "accepted")
        latest = self.state / "latest.json"
        latest.unlink()
        self.now += SECOND
        second, repeated = self.check()
        self.assertEqual((self.reads, repeated), (1, "repeated"))
        self.assertEqual(first, second)
        latest.write_text('{"receipt_seq": 123456789012345678901234, "execution_allowed":true}')
        self.assertEqual(self.check()[0], first)
        self.assertFalse(json.loads(latest.read_text())["execution_allowed"])
        with closing(sqlite3.connect(self.state / "monitor.sqlite")) as db:
            self.assertEqual(db.execute("SELECT state, attempts FROM reactions").fetchall(), [("done", 1)])
            self.assertEqual(db.execute("SELECT count(*) FROM outbox").fetchone()[0], 3)
        records = [json.loads(line) for line in (self.state / "bus/events.jsonl").read_text().splitlines()]
        self.assertEqual([r["status"] for r in records], ["planned", "succeeded"])

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_crash_after_commit_and_missed_slot(self):
        with patch("urireactor.monitor._atomic", side_effect=OSError), self.assertRaises(OSError):
            self.check()
        first, repeated = self.check()
        self.assertEqual((repeated, self.reads), ("repeated", 1))
        self.now += 1200 * SECOND
        second, accepted = self.check()
        self.assertEqual((accepted, self.reads), ("accepted", 2))
        changes = second["changes"]
        self.assertEqual(changes["previous_receipt"], first["receipt_id"])
        self.assertEqual(changes["changed_tasks"][0]["fields"]["status"], ["open", "done"])
        self.assertEqual(changes["changed_heads"], [REPO])
        self.assertEqual(changes["missed_slots"], 1)
        self.assertEqual(second["tasks"][0]["effect"], "UNKNOWN")
        self.now -= 600 * SECOND
        with self.assertRaisesRegex(RuntimeError, "clock regressed"):
            self.check()
        self.assertEqual(self.reads, 2)

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_scope_and_profile_change_refuse_old_ledger(self):
        self.check()
        for change in ({"max_age": 100}, {"checkouts": {REPO: "other/owner"}}, {"urtlog_port": 8765},
                       {"inventory": Inventory("0" * 64, self.inventory.projects, self.inventory.checks)}):
            with self.subTest(change=change), self.assertRaises(ReactorError):
                self.check(**change)
        self.assertEqual(self.reads, 1)

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_missing_projects_never_become_a_successful_empty_report(self):
        with self.assertRaisesRegex(RuntimeError, "no fresh projection"):
            self.check(reader=lambda *_: ())
        self.assertFalse((self.state / "latest.json").exists())
