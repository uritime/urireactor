import importlib.util
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import Reactor, ReactorError
from urireactor.criteria import Catalog, Contract, Readback, Requirement, Subject
from urireactor.monitor import SECOND, _event, _exclusive, cycle, main
from urireactor.native import bindings, store_api
from urireactor.scope_readback import Inventory, Task, UnsupportedPlanfile

REPO = "example/app"
TASK = Task(REPO + "/change", "first", "P1", (), "b" * 64, ("Test me",))
NOW = 1_800_000_000 * SECOND
CRITERION = TASK.id + "#primary:synthetic"
CATALOG = Catalog("a" * 64, "d" * 64, {TASK.id: (CRITERION,)})
POLICY = "e" * 64


class MonitorTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.state = Path(folder.name), Path(folder.name) / "monitor"
        self.inventory = Inventory("a" * 64, {REPO: (TASK,)}, {"first": ["CI"]})
        self.reads, self.now = 0, NOW

    def read(self, *args):
        self.reads += 1
        yield {"repo": REPO, "checkout": REPO, "alias": False, "state": "READ", "head": f"{self.reads:040x}",
               "board": {"state": "RECENT", "tickets": []}, "worker": {"state": "IDLE"},
               "bindings": {TASK.id: {"binding": "SINGLE", "ticket": "PLF-001", "same_register": True,
                                       "revision": "rev-2",
                                       "same_proposal": True, "same_criteria": True,
                                       "status": "done" if self.reads > 1 else "open"}}}

    def check(self, **overrides):
        args = {"state": self.state, "inventory": self.inventory, "workspace": self.root, "checkouts": {},
                "interval": 600, "max_age": 60, "now": lambda: self.now, "reader": self.read}
        # SDK packaging is tested separately. The bus and SQLite are real.
        with patch("urireactor.monitor.version", return_value="fixture"):
            return cycle(**dict(args, **overrides))

    def test_clock_rollback_during_grant_preserves_slot_and_retry_boundaries(self):
        event = _event("a" * 64, NOW // SECOND, 600)
        path = self.root / "clock.sqlite"
        stream = "urn:fixture:clock"
        reactor = Reactor(path, stream, lambda: self.now)
        plan = {"uri": "proc://fixture/read", "mode": "read", "payload": {}, "cost": 1}
        grant = {"id": "test", "uri": plan["uri"], "mode": "read", "expires_at": event["expires_at"]}
        harness = Mock(side_effect=[{"status": "again", "result": None}, {"status": "done", "result": {}}])

        def step(authorize):
            return reactor.step(lambda _: "allow", lambda _: plan, authorize, harness)

        def rollback(*_):
            self.now -= 1
            return grant

        reactor.accept(event)
        for attempts in (0, 1):
            due = reactor.next_at()
            self.now = due
            held = step(rollback)
            self.assertEqual(held["data"]["state"], "waiting")
            self.assertEqual(reactor.next_at(), due)
            self.assertIsNone(step(rollback))
            self.assertEqual(harness.call_count, attempts)
            with closing(sqlite3.connect(path)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM starts").fetchone()[0], attempts)
            reactor = Reactor(path, stream, lambda: self.now)
            self.now = due
            step(lambda *_: grant)
        self.assertEqual(reactor.state(event["id"]), "done")
        self.assertEqual(harness.call_count, 2)

    def test_future_slot_waits_and_missing_grant_still_opens_a_gap(self):
        event = _event("a" * 64, NOW // SECOND, 600)
        reactor = Reactor(self.root / "future.sqlite", "urn:fixture:future", lambda: self.now)
        self.now = NOW - SECOND
        reactor.accept(event)
        self.assertEqual(reactor.next_at(), NOW)
        self.assertIsNone(reactor.step(None, None, None, None))
        self.now = NOW

        def no_grant(*_) -> None:
            self.now -= SECOND

        plan = {"uri": "proc://fixture/read", "mode": "read", "payload": {}, "cost": 1}
        harness = Mock()
        receipt = reactor.step(lambda _: "allow", lambda _: plan, no_grant, harness)
        self.assertEqual(receipt["data"]["state"], "gap")
        harness.assert_not_called()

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
        latest.write_text('{"receipt_seq": 1e309}')
        self.assertEqual(self.check(), (first, "repeated"))
        with closing(sqlite3.connect(self.state / "monitor.sqlite")) as db:
            self.assertEqual(db.execute("SELECT state, attempts FROM reactions").fetchall(), [("done", 1)])
            self.assertEqual(db.execute("SELECT count(*) FROM outbox").fetchone()[0], 3)
        records = [json.loads(line) for line in (self.state / "bus/events.jsonl").read_text().splitlines()]
        self.assertEqual([r["status"] for r in records], ["planned", "succeeded"])

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_recovery_ignores_stale_projection_and_skips_an_unsuccessful_tail(self):
        first, _ = self.check()
        self.now += 600 * SECOND
        second, _ = self.check()
        self.now += 600 * SECOND
        with self.assertRaises(RuntimeError):
            self.check(reader=lambda *_: ())
        db_path = self.state / "monitor.sqlite"
        stream = second["receipt_id"].rsplit(":", 1)[0]
        reactor = Reactor(db_path, stream, lambda: self.now)
        with closing(sqlite3.connect(db_path)) as db:
            tail = db.execute("SELECT COUNT(*) FROM outbox WHERE seq >= ?", (second["receipt_seq"],)).fetchone()[0]
        self.assertGreater(tail, 1)
        with patch("urireactor.reactor.json.loads", wraps=json.loads) as decode:
            self.assertEqual(reactor.last_successful_receipt()["id"], second["receipt_id"])
            self.assertEqual(decode.call_count, tail)
        latest = self.state / "latest.json"
        latest.write_text(json.dumps(first))
        self.now += 600 * SECOND
        with patch.object(Reactor, "records", side_effect=AssertionError("full outbox read")):
            recovered, accepted = self.check()
            self.assertEqual(accepted, "accepted")
            self.assertEqual(recovered["changes"]["previous_receipt"], second["receipt_id"])
            self.assertEqual(recovered["changes"]["missed_slots"], 1)
            latest.unlink()
            self.assertEqual(self.check(), (recovered, "repeated"))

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

    def test_bad_evidence_setup_fails_before_accepting_an_event(self):
        source = Mock(batch_sha256="b" * 64)
        for kwargs in ({"collector": source}, {"policy_sha256": POLICY},
                       {"collector": source, "policy_sha256": POLICY},
                       {"collector": source, "policy_sha256": "wrong", "catalog": CATALOG},
                       {"collector": Mock(batch_sha256="wrong"), "policy_sha256": POLICY, "catalog": CATALOG},
                       {"catalog": replace(CATALOG, register="b" * 64)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.check(**kwargs)
        self.assertFalse(self.state.exists())

    def collector_fixture(self):
        source = Mock(batch_sha256="b" * 64)
        subject = Subject(TASK.id, "PLF-001", "rev-2", f"{1:040x}", "a" * 64, TASK.proposal_hash, CATALOG.sha256)
        requirement = Requirement(CRITERION, "ci", "a" * 64, "b" * 64, "checks")
        contract = Contract(subject, POLICY, "effect-9", ("worker",), ("observer",), (requirement,))
        source.resolve.return_value = contract
        readback = Readback(contract, "observer", "a" * 64, NOW // SECOND, NOW // SECOND + 3600,
                            "VERIFIED_EFFECT", ())
        source.verified.return_value = readback

        def fixed_reader(*args):
            yield dict(next(self.read(*args)), head=subject.candidate_sha)

        args = {"collector": source, "policy_sha256": POLICY, "catalog": CATALOG, "reader": fixed_reader}
        return source, readback, args

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_committed_criterion_transition_survives_restart_without_a_second_signal(self):
        source, readback, args = self.collector_fixture()

        def run(value, marker):
            source.batch_sha256 = marker * 64
            source.verified.return_value = replace(readback, issued_at=self.now // SECOND,
                                                   conclusions=((CRITERION, value),), evidence_digest=marker * 64)
            result, acceptance = self.check(**args)
            self.assertEqual(acceptance, "accepted")
            self.assertFalse(result["execution_allowed"])
            return result

        baseline = run("success", "1")
        self.assertTrue(baseline["changes"]["baseline"])
        (self.state / "latest.json").write_text("missing")
        self.now += 600 * SECOND
        failure = run("failure", "2")
        signal, = failure["changes"]["regressions"]
        self.assertEqual(signal["criterion_id"], CRITERION)
        self.assertEqual(signal["before"]["evidence_digest"], "1" * 64)
        self.assertEqual(signal["after"]["evidence_digest"], "2" * 64)
        self.assertFalse(signal["interrupted"] or signal["authority"] or signal["execution_allowed"])
        self.assertEqual(failure["summary"]["reasons"], {"RECHECK_REGRESSION": 1})
        self.assertEqual(failure["summary"]["task_actions"], {"HOLD_FOR_READBACK": 1})
        self.assertEqual(failure["continuity"]["items"], [])
        (self.state / "latest.json").unlink()
        self.assertEqual(self.check(**args), (failure, "repeated"))
        self.assertEqual(source.verified.call_count, 2)
        for marker, value in (("3", "failure"), ("4", "unknown"), ("5", "failure"), ("6", "success")):
            self.now += 600 * SECOND
            self.assertFalse(run(value, marker)["changes"]["regressions"])
        self.now += 1200 * SECOND
        readback = replace(readback, expires_at=self.now // SECOND + 3600)
        after = run("failure", "7")
        later, = after["changes"]["regressions"]
        self.assertEqual(after["changes"]["missed_slots"], 1)
        self.assertTrue(later["interrupted"])
        self.assertNotEqual(signal["id"], later["id"])
        with closing(sqlite3.connect(self.state / "monitor.sqlite")) as db:
            self.assertEqual(db.execute("SELECT state, attempts FROM reactions").fetchall(), [("done", 1)] * 7)

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_criterion_expiry_and_initial_failure_do_not_signal_regression(self):
        source, readback, args = self.collector_fixture()
        source.verified.return_value = replace(readback, conclusions=((CRITERION, "failure"),),
                                               expires_at=self.now // SECOND + 600)
        first, _ = self.check(**args)
        self.assertEqual(first["summary"]["reasons"], {"RECHECK_FAILURE": 1})
        self.now += 600 * SECOND
        source.verified.return_value = None
        source.batch_sha256 = "d" * 64
        gap, _ = self.check(**args)
        self.assertFalse(gap["changes"]["regressions"])
        self.assertEqual(gap["tasks"][0]["review"]["criteria"],
                         [{"id": CRITERION, "state": "UNKNOWN", "prior_evidence": "EXPIRED"}])
        self.assertEqual(gap["summary"]["task_actions"], {"HOLD_FOR_READBACK": 1})

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_receipt_replay_rechecks_both_slot_boundaries_before_projection(self):
        source, _, args = self.collector_fixture()
        first, _ = self.check(**args)
        latest = self.state / "latest.json"
        latest.unlink()
        accept = Reactor.accept

        def jump(reactor, event):
            accepted = accept(reactor, event)
            self.now = boundary
            return accepted

        for boundary in (NOW - 1, NOW + 600 * SECOND):
            self.now = NOW
            with self.subTest(boundary=boundary), patch.object(Reactor, "accept", jump):
                with self.assertRaisesRegex(RuntimeError, "stale evidence"):
                    self.check(**args)
                self.assertFalse(latest.exists())
        self.now = NOW
        self.assertEqual(self.check(**args), (first, "repeated"))
        source.verified.assert_called_once()

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_no_effect_cannot_rewind_a_newer_observation_after_a_gap_and_restart(self):
        source, readback, args = self.collector_fixture()
        source.verified.return_value = replace(readback, effect="UNKNOWN_EFFECT")
        first, _ = self.check(**args)
        self.assertEqual(first["tasks"][0]["action"], "HOLD_FOR_READBACK")
        self.now += 600 * SECOND
        source.verified.return_value = None
        source.batch_sha256 = "c" * 64
        gap, _ = self.check(**args)
        self.assertEqual(gap["tasks"][0]["review"]["reason"], "UNCONFIRMED_READBACK")
        (self.state / "latest.json").write_text("unreadable")
        self.now += 600 * SECOND
        source.verified.return_value = replace(readback, effect="NO_EFFECT", issued_at=readback.issued_at - 1,
                                               evidence_digest="d" * 64)
        source.batch_sha256 = "d" * 64
        report, _ = self.check(**args)
        result = report["tasks"][0]["review"]
        self.assertEqual((result["action"], result["reason"]), ("HOLD_FOR_READBACK", "STALE_READBACK"))
        self.assertFalse(result["remaining"])
        self.assertEqual(self.check(**args), (report, "repeated"))

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_repeated_event_and_new_read_cannot_repropose_confirmed_effect(self):
        source, readback, args = self.collector_fixture()
        subject = readback.contract.subject
        first, _ = self.check(**args)
        self.assertEqual(first["summary"]["task_actions"], {"VERIFY_ONLY": 1})
        self.assertEqual(first["tasks"][0]["review"]["remaining"], [CRITERION])
        self.assertFalse(first["execution_allowed"])
        (self.state / "latest.json").unlink()
        self.assertEqual(self.check(**args), (first, "repeated"))
        source.verified.assert_called_once_with(subject)
        with self.assertRaises(ReactorError):
            self.check(**dict(args, policy_sha256="9" * 64))
        source.batch_sha256 = "c" * 64
        with self.assertRaises(ReactorError):
            self.check(**args)
        self.assertEqual(self.reads, 1)
        self.now += 600 * SECOND
        second, _ = self.check(**args)
        self.assertEqual(first["tasks"][0]["review"]["decision_id"], second["tasks"][0]["review"]["decision_id"])
        self.assertNotIn("decision_id", second["changes"]["changed_tasks"][0]["fields"])
        source.verified.return_value = None
        source.batch_sha256 = "d" * 64
        self.now += 600 * SECOND
        third, _ = self.check(**args)
        self.assertEqual(third["tasks"][0]["action"], "HOLD_FOR_READBACK")
        source.batch_sha256 = "e" * 64
        source.verified.return_value = replace(readback, effect="NO_EFFECT", evidence_digest="f" * 64)
        self.now += 600 * SECOND
        fourth, _ = self.check(**args)
        decision = fourth["tasks"][0]["review"]
        self.assertEqual((decision["action"], decision["reason"]), ("HOLD_FOR_READBACK", "CONFLICTING_EFFECT"))
        self.assertFalse(decision["remaining"])
        with closing(sqlite3.connect(self.state / "monitor.sqlite")) as db:
            self.assertEqual(db.execute("SELECT state, attempts FROM reactions").fetchall(), [("done", 1)] * 4)

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_batched_read_cannot_switch_snapshot_during_collection(self):
        source = Mock(batch_sha256="a" * 64)

        def switch(subject):
            source.batch_sha256 = "b" * 64

        source.resolve.side_effect = switch
        with self.assertRaisesRegex(RuntimeError, "no fresh projection"):
            self.check(catalog=CATALOG, collector=source, policy_sha256=POLICY)
        self.assertFalse((self.state / "latest.json").exists())

    @unittest.skipUnless(importlib.util.find_spec("uribus") and importlib.util.find_spec("planfile")
                         and importlib.util.find_spec("planfile.project_paths"), "requires URI Bus and Planfile")
    def test_archived_planfile_task_via_bus_remains_unqualified_on_restart(self):
        Store, _, _ = store_api()
        root = self.root / REPO
        path = root / ".planfile/sprints/history-2026-01-01.yaml"
        path.parent.mkdir(parents=True)
        record = {"id": "PLF-007", "name": "Change it", "status": "done", "updated_at": "2026-01-01T10:00:00Z",
                  "source": {"tool": "scope-project-projection",
                             "context": {"proposal_id": TASK.id, "finding_id": TASK.id,
                                         "proposal_hash": TASK.proposal_hash, "artifact_digest": CATALOG.register}},
                  "labels": ["dedupe:scope:" + TASK.id], "acceptance_criteria": list(TASK.criteria)}
        raw = json.dumps({"sprint": {"tickets": {"PLF-007": record}}})
        path.write_text(raw)

        def read(*args):
            store = Store(root, operational=False)
            yield dict(next(self.read(*args)), bindings=bindings(store, [TASK], CATALOG.register))

        with patch.dict(os.environ, PLANFILE_MIRROR_WRITE="0"):
            observed, _ = self.check(catalog=CATALOG, reader=read)
            self.assertEqual(self.check(catalog=CATALOG, reader=read), (observed, "repeated"))
        self.assertEqual(observed["summary"]["criterion_states"], {"UNKNOWN": 1})
        self.assertEqual(observed["summary"]["reasons"], {"UNQUALIFIED": 1})
        self.assertEqual(observed["tasks"][0]["status"], "done")
        self.assertEqual(observed["tasks"][0]["action"], "HOLD_FOR_READBACK")
        self.assertEqual((self.reads, path.read_text()), (1, raw))
        self.assertEqual([p for p in root.rglob("*") if p.is_file()], [path])
