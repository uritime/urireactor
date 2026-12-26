import importlib.util
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.monitor import SECOND, _exclusive, cycle
from urireactor.monitor_status import inspect_monitor, main
from urireactor.scope_readback import Inventory, Task, digest

START = 1_800_000_000 * SECOND
PERIOD = 600
NEXT = START + PERIOD * SECOND
REPO = "example/private-project"
TASK = Task(REPO + "/private-task", "first", "P1", (), "b" * 64, ("Test me",))


class OfflineStatusTests(unittest.TestCase):
    def test_absence_does_not_create_state(self):
        with tempfile.TemporaryDirectory() as root:
            missing = Path(root) / "missing"
            self.assertEqual(inspect_monitor(missing, stream="urn:urireactor:monitor:" + "a" * 64),
                             {"state": "UNAVAILABLE", "authority": False, "execution_allowed": False})
            self.assertFalse(missing.exists())


@unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
class MonitorStatusTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.state = self.root / "private #1?"
        self.projection = self.state / "latest.json"
        self.store = self.state / "monitor.sqlite"
        self.inventory = Inventory("a" * 64, {REPO: (TASK,)}, {"first": ["CI"]})
        self.reads = 0

    def observe(self, at=START, *, state="READ", activity=None):
        def read(*args):
            self.reads += 1
            project = {"repo": REPO, "checkout": REPO, "alias": False, "state": state,
                       "board": {"state": "RECENT", "tickets": []}, "worker": {"state": "IDLE"},
                       "bindings": {}, "head": "a" * 40}
            if activity:
                project["activity"] = {"state": activity}
            yield project

        with patch("urireactor.monitor.version", return_value="fixture"):
            result, _ = cycle(self.state, self.inventory, self.root, {}, interval=PERIOD, max_age=60,
                              now=lambda: at, reader=read)
        self.stream = result["receipt_id"].rpartition(":")[0]
        return result

    def status(self, at=START, expected="CURRENT"):
        value = inspect_monitor(self.state, stream=self.stream, now=lambda: at)
        self.assertEqual(value["state"], expected)
        self.assertIs(value["authority"], False)
        self.assertIs(value["execution_allowed"], False)
        self.assertNotIn(REPO, json.dumps(value))
        return value

    def fingerprint(self):
        return {p.relative_to(self.state): (p.stat().st_mtime_ns, p.read_bytes())
                for p in self.state.rglob("*") if p.is_file()}

    def test_exact_repeat_and_clock_boundaries_without_writes(self):
        first = self.observe()
        self.assertEqual(first, self.observe(START + SECOND))
        before = self.fingerprint()
        observed = self.status()
        self.assertEqual(observed["snapshot_sha256"], digest(first))
        self.assertEqual(observed["receipt_id"], first["receipt_id"])
        self.assertEqual((observed["reads"], observed["unread"]), (1, 0))
        self.assertIsNone(observed["missed_slots"])
        self.assertEqual(self.status(NEXT - 1)["slots_since_read"], 0)
        self.assertEqual(self.status(NEXT, "STALE")["slots_since_read"], 1)
        self.assertEqual(self.status(NEXT + 2 * PERIOD * SECOND, "STALE")["slots_since_read"], 3)
        self.status(START - 1, "FUTURE")
        self.assertEqual(self.reads, 1)
        self.assertEqual(before, self.fingerprint())

    def test_interrupted_projection_recovery_and_missed_slot(self):
        self.observe()
        with patch("urireactor.monitor._atomic", side_effect=OSError), self.assertRaises(OSError):
            self.observe(NEXT)
        before = self.fingerprint()
        self.status(NEXT, "UNAVAILABLE")
        self.assertEqual(before, self.fingerprint())
        result = self.observe(NEXT)
        self.assertEqual(self.reads, 2)
        recovered = self.status(NEXT)
        self.assertEqual(recovered["snapshot_sha256"], digest(result))
        self.assertEqual(recovered["missed_slots"], 0)
        self.observe(NEXT + 2 * PERIOD * SECOND)
        gap = self.status(NEXT + 2 * PERIOD * SECOND, "DEGRADED")
        self.assertEqual(gap["missed_slots"], 1)
        self.observe(NEXT + 3 * PERIOD * SECOND)
        self.assertEqual(self.status(NEXT + 3 * PERIOD * SECOND)["missed_slots"], 0)

    def test_unavailable_project_and_activity(self):
        self.observe(state="UNAVAILABLE")
        self.assertEqual(self.status(START, "DEGRADED")["unread"], 1)
        self.observe(NEXT, activity="TIMEOUT")
        self.assertEqual(self.status(NEXT, "DEGRADED")["activity_failures"], 1)
        self.observe(NEXT + PERIOD * SECOND, activity="EMPTY")
        self.assertEqual(self.status(NEXT + PERIOD * SECOND)["activity_failures"], 0)
        self.observe(NEXT + 2 * PERIOD * SECOND, activity="NOT_QUERIED")
        self.assertEqual(self.status(NEXT + 2 * PERIOD * SECOND, "DEGRADED")["activity_failures"], 1)

    def test_no_fallback_to_older_success(self):
        self.observe()
        with closing(sqlite3.connect(self.store)) as db:
            db.execute("INSERT INTO outbox (seq,body) VALUES(4,?)", ('{"type":"reaction.accepted"}',))
            db.commit()
        self.status(START, "UNAVAILABLE")

    def test_refuse_wrong_stream_or_projection(self):
        value = self.observe()
        pin = "urn:urireactor:monitor:" + "0" * 64
        self.assertEqual(inspect_monitor(self.state, stream=pin)["state"], "UNAVAILABLE")
        raw = self.projection.read_bytes()
        for changed in (b"", b"{", b'{"slot":123,' + raw[1:],
                        json.dumps(dict(value, authority=True)).encode(),
                        json.dumps(dict(value, receipt_seq=True)).encode()):
            with self.subTest(length=len(changed)):
                self.projection.write_bytes(changed)
                self.status(START, "UNAVAILABLE")
        self.projection.unlink()
        self.status(START, "UNAVAILABLE")
        self.assertFalse(self.projection.exists())

    def test_refuse_inconsistent_reaction_and_ledger(self):
        self.observe()
        original = self.store.read_bytes()
        for update in ("DELETE FROM stream", "UPDATE stream SET uri='other'",
                       "UPDATE reactions SET expires=expires+1", "UPDATE reactions SET state='waiting'",
                       "UPDATE reactions SET plan='{}'", "UPDATE reactions SET digest='other'",
                       "UPDATE reactions SET body='{}'", "DELETE FROM outbox",
                       "UPDATE outbox SET body='{}' WHERE seq=3"):
            with self.subTest(update=update):
                self.store.write_bytes(original)
                with closing(sqlite3.connect(self.store)) as db:
                    db.execute(update)
                    db.commit()
                self.status(START, "UNAVAILABLE")

    def test_previous_receipt_must_be_present(self):
        self.observe()
        self.observe(NEXT)
        with closing(sqlite3.connect(self.store)) as db:
            db.execute("DELETE FROM outbox WHERE seq=3")
            db.commit()
        self.status(NEXT, "UNAVAILABLE")

    def test_readers_do_not_recover_or_follow_redirects(self):
        self.observe()
        with _exclusive(self.state):
            self.status(START, "BUSY")
        for ending in ("-journal", "-wal", "-shm"):
            marker = self.state / ("monitor.sqlite" + ending)
            marker.touch()
            self.status(START, "UNAVAILABLE")
            self.assertTrue(marker.exists())
            marker.unlink()
        for name in ("monitor.lock", "monitor.sqlite", "latest.json"):
            with self.subTest(name=name):
                current, saved = self.state / name, self.root / name
                current.rename(saved)
                self.status(START, "UNAVAILABLE")
                self.assertFalse(current.exists())
                current.symlink_to(saved)
                self.status(START, "UNAVAILABLE")
                current.unlink()
                os.link(saved, current)
                self.status(START, "UNAVAILABLE")
                current.unlink()
                saved.rename(current)
        self.state.chmod(0o755)
        self.status(START, "UNAVAILABLE")
        self.state.chmod(0o700)
        self.status()

    def test_command_diagnostics_do_not_include_state_or_contents(self):
        self.observe()
        for at, code, expected in ((START, 0, "CURRENT"), (NEXT, 1, "STALE"), (None, 2, "UNAVAILABLE")):
            if at is None:
                self.store.unlink()
            out = io.StringIO()
            with patch("urireactor.monitor.time.time_ns", return_value=(at or START) * 1000), redirect_stdout(out):
                self.assertEqual(main(["--state-dir", str(self.state), "--stream", self.stream]), code)
            self.assertEqual(json.loads(out.getvalue())["state"], expected)
            self.assertNotIn(REPO, out.getvalue())
            self.assertNotIn(str(self.root), out.getvalue())
