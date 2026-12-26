import importlib.util
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.native import (
    activity,
    bindings,
    board,
    heartbeat,
    observe,
    read_project,
    registered,
    store_api,
)
from urireactor.scope_readback import Inventory, Task, UnsupportedPlanfile

REPO = "example/app"
KEY = REPO + "/change"
PIN = "a" * 64
TASK = Task(KEY, "first", "P1", (), "b" * 64, ("Test me",))


def record():
    return {"id": "PLF-007", "name": "Change it", "status": "done", "updated_at": "2026-01-01T10:00:00Z",
            "source": {"tool": "scope-project-projection",
                       "context": {"proposal_id": KEY, "finding_id": KEY, "proposal_hash": TASK.proposal_hash,
                                   "artifact_digest": PIN}},
            "labels": ["dedupe:scope:" + KEY], "acceptance_criteria": list(TASK.criteria)}


class MemoryStore:
    def __init__(self, rows, signatures=(1, 1)):
        self.rows, self.signatures = rows, iter(signatures)
        self.reads = 0

    def sprint_signature(self, sprint):
        return next(self.signatures)

    def ticket_records(self, sprint):
        self.reads += 1
        if sprint != "all":
            raise ValueError("history was not included")
        return iter(self.rows)

    def get_ticket(self, ticket_id, *, repair_index):
        if repair_index:
            raise ValueError("index repair attempted")
        row = self.rows[0]

        class Ticket:
            id = ticket_id

            @staticmethod
            def model_dump(mode):
                return row
        return Ticket()


class BindingTests(unittest.TestCase):
    def test_equal_numbers_in_different_repositories_do_not_bind(self):
        other = Task("org/other/change", "first", "P1", (), TASK.proposal_hash, TASK.criteria)
        rows = bindings(MemoryStore([record()]), [other, TASK], PIN)
        self.assertEqual(rows[other.id]["binding"], "MISSING")
        self.assertEqual(rows[KEY]["binding"], "SINGLE")

    def test_only_one_complete_ticket_counts(self):
        for rows, expected in (([], "MISSING"), ([record(), record()], "AMBIGUOUS"),
                               ([dict(record(), labels=[])], "IDENTITY_GAP"),
                               ([dict(record(), updated_at=None)], "IDENTITY_GAP"),
                               ([dict(record(), source={})], "IDENTITY_GAP")):
            with self.subTest(expected=expected):
                self.assertEqual(bindings(MemoryStore(rows), [TASK], PIN)[KEY]["binding"], expected)

    def test_rereads_once_on_archive_rotation_and_never_guesses(self):
        for signatures, expected in (((1, 2, 2, 2), "SINGLE"), ((1, 2, 2, 3), "CHANGED_DURING_READ")):
            store = MemoryStore([record()], signatures)
            self.assertEqual(bindings(store, [TASK], PIN)[KEY]["binding"], expected)
            self.assertEqual(store.reads, 2)

    def test_revision_and_criteria_checked_separately(self):
        row = record()
        row["source"]["context"].update(proposal_hash="c" * 64)
        row["acceptance_criteria"].append("Updated")
        result = bindings(MemoryStore([row]), [TASK], PIN)[KEY]
        self.assertEqual((result["same_register"], result["same_proposal"], result["same_criteria"]),
                         (True, False, False))
        self.assertEqual((result["criteria_missing"], result["criteria_extra"]), (0, 1))

    def test_bad_store_does_not_hide_the_next_repository_or_log_its_content(self):
        def read(root, repo, *args):
            if repo == "bad/project":
                raise ValueError("PRIVATE DATA")
            return {"repo": repo, "state": "READ"}
        inventory = Inventory(PIN, {"bad/project": (), REPO: ()}, {})
        results = list(observe(inventory, Path.cwd(), {}, 60, read))
        self.assertEqual([r["state"] for r in results], ["READ_ERROR", "READ"])
        self.assertNotIn("PRIVATE DATA", json.dumps(results))


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.health = {"schema": "uritime.urtlog.rest/v1", "status": "ok"}
        self.event = {"repository": REPO, "stage": "completed", "urt": {"at": "1970-01-01T00:00:40Z"},
                      "source": "validator-agent", "status": "failed",
                      "metadata": {"pull_request": 22, "head_sha": "a" * 40, "main_sha": "private",
                                   "detail": "private"}}
        self.rows = [{"state": "READ", "checkout": REPO}, {"state": "NO_TASKS"}]

    def test_completed_events_are_scoped_bounded_and_minimized(self):
        page = {"count": 1, "events": [self.event], "next_cursor": "private"}
        get = Mock(side_effect=[self.health, TimeoutError, page])
        activity(self.rows, 8765, 42, 5, get)
        self.assertEqual(get.call_count, 3)
        port, path, timeout = get.call_args.args
        self.assertEqual(port, 8765)
        self.assertLessEqual(timeout, 2)
        parts = urlsplit(path)
        self.assertEqual(parts.path, "/v1/events")
        self.assertEqual(parse_qs(parts.query), {
            "repository": [REPO], "stage": ["completed"], "limit": ["10"],
            "since": ["1970-01-01T00:00:37+00:00"], "until": ["1970-01-01T00:00:42+00:00"],
        })
        self.assertEqual(self.rows[0]["activity"], {
            "state": "OBSERVED", "more": True, "outside_cutoff": 0, "events": [
                {"source": "validator-agent", "status": "failed", "pull_request": 22,
                 "head_sha": "a" * 40, "at": "1970-01-01T00:00:40+00:00"}]})
        self.assertEqual(self.rows[1]["activity"], {"state": "NOT_QUERIED"})
        self.assertNotIn("private", json.dumps(self.rows))

    def test_overlapping_duration_does_not_hide_results_or_publish_a_future_signal(self):
        end = "1970-01-01T00:00:45Z"
        overlap = dict(self.event, urt={"at": end, "start": "1970-01-01T00:00:41Z", "end": end})
        page = {"count": 2, "events": [overlap, self.event]}
        activity(self.rows, 8765, 42, 5, Mock(side_effect=[self.health, page]))
        data = self.rows[0]["activity"]
        self.assertEqual((data["state"], data["outside_cutoff"], len(data["events"])), ("OBSERVED", 1, 1))
        self.assertEqual(data["events"][0]["at"], "1970-01-01T00:00:40+00:00")

    def test_wrong_binding_time_or_count_never_becomes_a_signal(self):
        for event in (dict(self.event, repository="example/other"), dict(self.event, stage="planned"),
                      dict(self.event, urt={"at": "1970-01-01T00:00:43Z"}),
                      dict(self.event, urt={"at": "1970-01-01T00:00:36Z"}), {}):
            page = {"count": 1, "events": [event]}
            activity(self.rows, 8765, 42, 5, Mock(side_effect=[self.health, page]))
            self.assertEqual(self.rows[0]["activity"]["state"], "READ_ERROR")
        for page in ({"count": 1, "events": []}, {"count": 11, "events": [self.event] * 11}):
            activity(self.rows, 8765, 42, 5, Mock(side_effect=[self.health, page]))
            self.assertEqual(self.rows[0]["activity"]["state"], "READ_ERROR")

    def test_timeouts_are_bounded_and_other_owners_still_read(self):
        self.rows.append({"state": "READ", "checkout": "other/project"})
        get = Mock(side_effect=[self.health, TimeoutError("private"), {"count": 0, "events": []},
                                TimeoutError("private")])
        activity(self.rows, 8765, 42, 5, get)
        self.assertEqual(get.call_count, 4)
        self.assertEqual(get.call_args_list[1], get.call_args_list[3])
        self.assertEqual([r["activity"]["state"] for r in self.rows], ["READ_ERROR", "NOT_QUERIED", "EMPTY"])
        self.assertNotIn("private", json.dumps(self.rows))
        with patch("urireactor.native.time.monotonic", side_effect=[10, 90, 90, 90]):
            activity(self.rows, 8765, 42, 5, Mock(return_value=self.health))
        self.assertEqual(self.rows[0]["activity"]["state"], "BUDGET_EXHAUSTED")

    def test_slow_projects_do_not_spend_retry_time_before_the_first_sweep(self):
        for recover in (False, True):
            with self.subTest(recover=recover):
                self._run_slow_sweep(recover)

    def _run_slow_sweep(self, recover):
        projects = [f"example/p{i}" for i in range(98)]
        slow = projects[:7] + [projects[76]]
        rows = [{"state": "READ", "checkout": project} for project in projects]
        calls = []
        clock = 0.0

        def get(port, path, timeout):
            nonlocal clock
            self.assertLess(clock, 45)
            self.assertGreater(timeout, 0)
            self.assertLessEqual(timeout, min(2, 45 - clock))
            if path == "/health":
                clock += 0.1
                return self.health
            project = parse_qs(urlsplit(path).query)["repository"][0]
            calls.append(project)
            if (project in slow and (not recover or calls.count(project) == 1)) or timeout < 0.187:
                clock += timeout
                raise TimeoutError("private")
            clock += 0.187
            return {"count": 0, "events": []}

        with patch("urireactor.native.time.monotonic", side_effect=lambda: clock):
            activity(rows, 8765, 42, 5, get)
        self.assertEqual(calls[:98], projects)
        self.assertEqual(calls[98:], slow if recover else slow[:6])
        self.assertLessEqual(clock, 45)
        for row in rows:
            failed = row["checkout"] in slow and not recover
            self.assertEqual(row["activity"]["state"], "READ_ERROR" if failed else "EMPTY")
        self.assertNotIn("private", json.dumps(rows))

    def test_reset_retried_after_other_owners_with_identical_scope_and_validation(self):
        self.rows.extend([{"state": "READ", "checkout": "other/first"},
                          {"state": "READ", "checkout": "other/last"}])
        wrong = {"count": 1, "events": [dict(self.event, repository="other/last")]}
        get = Mock(side_effect=[self.health, ConnectionResetError, {"count": 1, "events": []},
                                {"count": 0, "events": []}, wrong])
        activity(iter(self.rows), 8765, 42, 5, get)
        self.assertEqual(get.call_count, 5)
        self.assertEqual(get.call_args_list[1], get.call_args_list[-1])
        self.assertEqual([r["activity"]["state"] for r in self.rows],
                         ["READ_ERROR", "NOT_QUERIED", "READ_ERROR", "EMPTY"])
        self.assertEqual(self.rows[0]["activity"]["error"], "ValueError")

    def test_deadline_preserves_attempted_errors_and_distinguishes_unattempted_owners(self):
        self.rows.extend([{"state": "READ", "checkout": "other/first"},
                          {"state": "READ", "checkout": "other/last"}])
        clock = 0

        def get(port, path, timeout):
            nonlocal clock
            if path == "/health":
                return self.health
            if clock == 0:
                clock = 44.75
                raise ConnectionResetError
            self.assertEqual(timeout, 0.25)
            clock = 45
            return {"count": 0, "events": []}

        with patch("urireactor.native.time.monotonic", side_effect=lambda: clock):
            activity(self.rows, 8765, 42, 5, get)
        self.assertEqual(self.rows[0]["activity"], {"state": "READ_ERROR", "error": "ConnectionResetError"})
        self.assertEqual([r["activity"]["state"] for r in self.rows[1:]],
                         ["NOT_QUERIED", "EMPTY", "BUDGET_EXHAUSTED"])

    def test_no_project_query_without_local_urtlog(self):
        for health in (TimeoutError, {"schema": "unrecognized", "status": "ok"}):
            get = Mock(side_effect=[health])
            activity(self.rows, 8765, 42, 5, get)
            get.assert_called_once_with(8765, "/health", 2)
            self.assertEqual(self.rows[0]["activity"]["state"], "UNAVAILABLE")
        with self.assertRaises(ValueError):
            activity(self.rows, 0, 42, 5)


class SignalsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_registered_counts_only_canonical_git_worktrees_without_branch_titles(self):
        record = (b"worktree /project/.worktrees/ticket-026--internal\0HEAD " + b"a" * 40
                  + b"\0branch refs/heads/ticket/026-internal\0\0")
        with patch("urireactor.native.subprocess.run") as run:
            run.return_value.stdout = record + record.replace(b"/.worktrees/", b"/legacy/")
            self.assertEqual(registered(Path("/project")), [{"ticket": "ticket-026", "head": "a" * 40}])

    def test_worker_stale_future_missing_idle_waiting(self):
        path = self.root / ".planfile/.koru/autonomous-state.json"
        path.parent.mkdir(parents=True)
        self.assertEqual(heartbeat(self.root, 42, 5)["state"], "NOT_OBSERVED")
        data = {"saved_at": 40, "state": {"stagnation_streak": 7}, "cycle": 10,
                "queue_status": "waiting_input", "waiting_ticket": "PLF-007"}
        path.write_text(json.dumps(data))
        self.assertEqual(heartbeat(self.root, 42, 5)["state"], "WAITING_INPUT")
        self.assertEqual(heartbeat(self.root, 48, 5)["state"], "STALE")
        self.assertEqual(heartbeat(self.root, 39, 5)["state"], "INVALID")
        path.write_text(json.dumps(dict(data, queue_status="idle", waiting_ticket="-")))
        self.assertIsNone(heartbeat(self.root, 42, 5)["waiting_ticket"])

    def test_completed_checkpoint_preserves_last_wait_and_missing_counter(self):
        path = self.root / ".planfile/.koru/autonomous-state.json"
        path.parent.mkdir(parents=True)
        data = {"saved_at": 40, "state": {}, "cycle": 10,
                "queue_status": "completed", "waiting_ticket": "PLF-007"}
        path.write_text(json.dumps(data))
        observed = heartbeat(self.root, 42, 5)
        self.assertEqual(observed["state"], "COMPLETED")
        self.assertEqual(observed["waiting_ticket"], "PLF-007")
        self.assertIsNone(observed["stagnation_streak"])
        self.assertEqual(heartbeat(self.root, 48, 5)["state"], "STALE")
        for invalid in (False, None, -1):
            data["state"]["stagnation_streak"] = invalid
            path.write_text(json.dumps(data))
            self.assertEqual(heartbeat(self.root, 42, 5)["state"], "INVALID")

    def test_board_identity_age_and_minimization(self):
        path = self.root / ".subactor/cache/autonomy-board.json"
        path.parent.mkdir(parents=True)
        data = {"schema": "new-project.autonomy-board/v1", "grantsAuthority": False,
                "primaryCheckout": str(self.root), "project": "https://github.com/" + REPO,
                "observedAt": "1970-01-01T00:00:40Z",
                "tickets": [{"ticket": "ticket-123", "phase": "claimed", "state": "ACTIVE",
                             "ownerSession": "private", "dirtyPaths": ["private"]}]}
        path.write_text(json.dumps(data))
        result = board(self.root, REPO, 42, 5)
        self.assertEqual(result["tickets"], [{"ticket": "ticket-123", "phase": "claimed", "state": "ACTIVE"}])
        self.assertEqual(board(self.root, REPO, 48, 5)["state"], "STALE")
        self.assertEqual(board(self.root, "example/other", 42, 5)["state"], "INVALID")
        path.write_text(json.dumps(dict(data, grantsAuthority=True)))
        self.assertEqual(board(self.root, REPO, 42, 5)["state"], "INVALID")

    def test_incomplete_sdk_is_rejected_without_opening_a_store(self):
        constructor = Mock(side_effect=AssertionError)
        paths = SimpleNamespace(is_operational_store_enabled=Mock(), project_repository=Mock())
        with patch.dict(sys.modules, {"planfile.project_paths": paths,
                                      "planfile.core.store": SimpleNamespace(Store=constructor)}), \
                self.assertRaises(UnsupportedPlanfile):
            store_api()
        constructor.assert_not_called()
        with patch.dict(sys.modules, {"planfile.project_paths": None}), self.assertRaises(UnsupportedPlanfile):
            store_api()

    def test_no_project_initialization_or_operational_migration(self):
        self.assertEqual(read_project(self.root, REPO, REPO, [TASK], PIN, 60)["state"], "NO_LOCAL_GIT")
        self.assertFalse((self.root / REPO).exists())
        root = self.root / REPO
        (root / ".git").mkdir(parents=True)
        (root / ".planfile/sprints").mkdir(parents=True)
        constructor = Mock(side_effect=AssertionError)
        identity = Mock(return_value="example/other")
        operational = Mock(return_value=True)
        with patch("urireactor.native.store_api", return_value=(constructor, operational, identity)), \
                patch("urireactor.native._head", return_value="a" * 40), \
                patch("urireactor.native.registered", return_value=[]):
            self.assertEqual(read_project(self.root, REPO, REPO, [TASK], PIN, 60)["state"], "OWNER_MISMATCH")
            identity.return_value = REPO
            self.assertEqual(read_project(self.root, REPO, REPO, [TASK], PIN, 60)["state"], "OPERATIONAL_STORE")
        operational.assert_called_once_with(root)
        constructor.assert_not_called()

    def test_workspace_owner_alias_preserves_git_binding_and_real_path(self):
        root = self.root / "physical/app"
        (root / ".git").mkdir(parents=True)
        (root / ".planfile/sprints").mkdir(parents=True)
        (self.root / "example").symlink_to(root.parent)
        repo = Mock(return_value="physical/app")
        with patch("urireactor.native.store_api", return_value=(None, None, repo)):
            row = read_project(self.root, REPO, REPO, [TASK], PIN, 60)
        repo.assert_called_once_with(root)
        self.assertEqual(row["state"], "OWNER_MISMATCH")
        self.assertEqual(row["physical"], "physical/app")
        self.assertTrue(row["alias"])

    def test_redirected_native_store_refused_before_read(self):
        root = self.root / REPO
        (root / ".git").mkdir(parents=True)
        sprints = root / ".planfile/sprints"
        sprints.mkdir(parents=True)
        (sprints / "current.yaml").symlink_to(self.root / "other-owner.yaml")
        with patch("urireactor.native.store_api", side_effect=AssertionError):
            self.assertEqual(read_project(self.root, REPO, REPO, [TASK], PIN, 60)["state"], "UNSAFE_STORE")

    @unittest.skipUnless(importlib.util.find_spec("planfile") and importlib.util.find_spec("planfile.project_paths"),
                         "requires Planfile with project routing")
    def test_native_archived_ticket_without_writes(self):
        Store, operational, _ = store_api()

        root = self.root / REPO
        sprints = root / ".planfile/sprints"
        sprints.mkdir(parents=True)
        (sprints / "history-2026-01-01.yaml").write_text(json.dumps({"sprint": {"tickets": {"PLF-007": record()}}}))

        def tree():
            return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

        before = tree()
        with patch.dict(os.environ, PLANFILE_OPERATIONAL_STORE="true"):
            self.assertTrue(operational(root))
        with patch.dict(os.environ, PLANFILE_MIRROR_WRITE="0"):
            result = bindings(Store(root, operational=False), [TASK], PIN)[KEY]
        self.assertEqual(tree(), before)
        self.assertEqual((result["binding"], result["ticket"], result["status"]), ("SINGLE", "PLF-007", "done"))
