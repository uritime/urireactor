import importlib.util
import json
import os
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.agents import agent_checks
from urireactor.monitor import SECOND, cycle
from urireactor.native import board, registered
from urireactor.scope_readback import Inventory

PROJECT = "example/app"
TICKET = "ticket-123"
HEAD = "a" * 40
ELIGIBLE = "IDLE_TAKEOVER_ELIGIBLE"


class AgentTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.worktree = self.root / ".worktrees/ticket-123--private-title"
        self.worktree.mkdir(parents=True)
        (self.worktree / ".git").touch()
        self.ref = "refs/heads/ticket/123-private-title"
        self.record = (b"worktree " + os.fsencode(self.worktree) + b"\0HEAD " + HEAD.encode() +
                       b"\0branch " + self.ref.encode() + b"\0")
        self.path = self.root / ".subactor/cache/autonomy-board.json"
        self.path.parent.mkdir(parents=True)
        self.entry = {"ticket": TICKET, "phase": "claimed", "state": ELIGIBLE,
                      "branchRef": self.ref, "worktree": str(self.worktree), "canonicalWorktree": str(self.worktree),
                      "leasePath": str(self.root / ".subactor/leases" / (self.worktree.name + ".json")),
                      "layoutProblems": [], "ownerSession": "private", "ownerActor": "private",
                      "dirtyPaths": ["private"], "dirtyCount": 1, "idleMinutes": 20, "livePids": []}
        self.data = {"schema": "new-project.autonomy-board/v1", "grantsAuthority": False,
                     "primaryCheckout": str(self.root), "project": "https://github.com/" + PROJECT,
                     "observedAt": "1970-01-01T00:00:40Z", "policy": {"enabled": True, "idleMinutes": 10},
                     "tickets": [self.entry]}

    def project(self, *, extra=b"", now=42, raw=None):
        links = {}
        with patch("urireactor.native.subprocess.run") as run:
            run.return_value.stdout = self.record + extra + b"\0"
            rows = registered(self.root, links)
        self.path.write_text(json.dumps(self.data) if raw is None else raw)
        result = board(self.root, PROJECT, now, 10, links)
        public = {"repo": PROJECT, "alias": False, "state": "READ", "board": result,
                  "registered": rows, "worker": {"state": "NOT_OBSERVED"}, "bindings": {}}
        self.assertNotIn("private", json.dumps(public))
        self.assertNotIn(str(self.root), json.dumps(public))
        return public

    def observe(self, project, previous=None, now=42):
        return agent_checks({"projects": [project]}, {"agents": previous} if previous else None, now, 10)

    def test_exact_checks_omit_private_sessions_and_are_never_actions(self):
        for state, check in [(ELIGIBLE, "RECHECK_HANDOFF"), ("IDLE_LEASE_LIVE", "KEEP_OWNER"),
                             ("ACTIVE", "KEEP_OWNER"), ("IDLE_INTEGRATED", "CHECK_INTEGRATION"),
                             ("IDLE_FROZEN", "CHECK_PUBLICATION"), ("POLICY_DISABLED", "CHECK_POLICY"),
                             ("INVALID_LEASE", "CHECK_LEASE"), ("NEW_STATE", "CHECK_LEASE")]:
            with self.subTest(state=state):
                self.entry.update(state=state, dirtyCount=0)
                report = self.observe(self.project())
                self.assertEqual(report["checks"], {check: 1})
                self.assertEqual(report["bindings"], {"MATCH": 1})
                self.assertEqual(report["changed_projects"], [])
                self.assertEqual(report["items"][0]["head"], HEAD)
                self.assertFalse(report["authority"])
                self.assertNotIn("private", json.dumps(report))

    def test_same_number_without_an_exact_git_and_board_match_is_insufficient(self):
        for change in ({"branchRef": "refs/heads/ticket/123-other"}, {"worktree": "elsewhere"},
                       {"canonicalWorktree": "elsewhere"}, {"layoutProblems": ["branch"]},
                       {"leasePath": "elsewhere"}, {"livePids": [5]}, {"idleMinutes": 1},
                       {"idleMinutes": True}, {"dirtyCount": False}, {"phase": "publication_frozen"},
                       {"state": "IDLE_INTEGRATED"}):
            with self.subTest(change=change):
                self.data["tickets"] = [dict(self.entry, **change)]
                self.assertEqual(self.observe(self.project())["checks"], {"CHECK_REGISTRATION": 1})
        self.data["tickets"] = [self.entry, self.entry]
        self.assertEqual(self.observe(self.project())["bindings"], {"AMBIGUOUS": 1})
        self.data["tickets"] = []
        self.assertEqual(self.observe(self.project())["bindings"], {"NO_ENTRY": 1})

    def test_no_candidate_for_duplicate_locked_prunable_or_redirected_registration(self):
        project = self.project(extra=b"\0" + self.record)
        self.assertEqual(self.observe(project)["bindings"], {"AMBIGUOUS": 2})
        legacy = self.record.replace(b"/.worktrees/", b"/legacy/")
        self.assertEqual(self.observe(self.project(extra=b"\0" + legacy))["bindings"], {"AMBIGUOUS": 1})
        other = self.record.replace(b"123-private-title", b"123-Other")
        self.assertEqual(self.observe(self.project(extra=b"\0" + other))["bindings"], {"AMBIGUOUS": 1})
        for flag in (b"locked\0", b"locked private\0", b"prunable private\0"):
            self.assertEqual(self.observe(self.project(extra=flag))["bindings"], {"UNAVAILABLE": 1})
        moved = self.root / "elsewhere"
        self.worktree.rename(moved)
        self.worktree.symlink_to(moved, target_is_directory=True)
        self.assertEqual(self.observe(self.project())["bindings"], {"UNAVAILABLE": 1})

    def test_board_identity_age_and_policy_are_rechecked(self):
        project = self.project()
        self.assertEqual(self.observe(project, now=51)["bindings"], {"OUTSIDE_WINDOW": 1})
        self.assertEqual(self.observe(project, now=39)["bindings"], {"OUTSIDE_WINDOW": 1})
        self.assertEqual(self.observe(dict(project, alias=True))["checks"], {"CONFIRM_OWNER": 1})
        self.assertEqual(self.observe(dict(project, state="READ_ERROR"))["checks"], {"CHECK_PROJECT": 1})
        self.assertEqual(self.observe(self.project(now=51), now=51)["bindings"], {"STALE": 1})
        self.data["policy"]["enabled"] = False
        self.assertEqual(self.observe(self.project())["bindings"], {"INCONSISTENT": 1})
        for raw in ('{"tickets":[],"tickets":[]}', 'invalid', '[' * 1200 + ']' * 1200):
            self.assertEqual(self.observe(self.project(raw=raw))["bindings"], {"INVALID": 1})
        for change in ({"project": "https://github.com/example/other"}, {"grantsAuthority": True},
                       {"worktreesRoot": "/elsewhere"}, {"leaseRoot": "/elsewhere"},
                       {"primaryCheckout": str(self.worktree)}, {"tickets": {}}, {"tickets": None}):
            project = self.project(raw=json.dumps(dict(self.data, **change)))
            self.assertEqual(self.observe(project)["bindings"], {"INVALID": 1})

    def test_changes_have_a_project_and_head_boundary_and_reject_old_or_conflicting_samples(self):
        project = self.project()
        first = self.observe(project)
        second = self.observe(project, first)
        self.assertEqual(second["items"][0]["sample"], "REPEATED")
        self.assertEqual(second["changed_projects"], [])
        other = dict(project, repo="other/app")
        self.assertEqual(self.observe(other, second)["items"][0]["sample"], "FIRST")
        changed = dict(project, registered=[{"ticket": TICKET, "head": "b" * 40}])
        result = self.observe(changed, second)
        self.assertEqual(result["items"][0]["sample"], "CONFLICT")
        self.assertIn(PROJECT, result["changed_projects"])
        self.assertEqual(self.observe(dict(project, registered=[]), second)["changed_projects"], [PROJECT])
        previous = first
        for change in ({"state": "ACTIVE"}, {"state": ELIGIBLE}, {"state": "IDLE_LEASE_LIVE"}):
            edited = deepcopy(project)
            edited["board"]["tickets"][0].update(change)
            previous = self.observe(edited, previous)
            self.assertEqual(previous["items"][0]["sample"], "CONFLICT")
            self.assertEqual(previous["checks"], {"REFRESH_BOARD": 1})
        lost = self.observe(dict(project, board={"state": "NOT_OBSERVED"}), previous)
        project["board"]["observed_at"] = 39
        old = self.observe(project, lost)
        self.assertEqual(old["checks"], {"REFRESH_BOARD": 1})
        project["board"]["observed_at"] = 41
        result = self.observe(project, old)
        self.assertEqual(result["items"][0]["sample"], "NEWER")
        self.assertEqual(result["checks"], {"RECHECK_HANDOFF": 1})
        self.assertEqual(result["changed_projects"], [PROJECT])

    def test_ambiguity_absence_and_subsecond_order_cannot_reset_an_earlier_observation(self):
        self.data["observedAt"] = "1970-01-01T00:00:40.800000Z"
        project = self.project()
        original = self.observe(project)
        self.data["tickets"] *= 2
        duplicate = self.project()
        self.data["tickets"] = [self.entry]
        self.data["observedAt"] = "1970-01-01T00:00:40.100000Z"
        old = self.project()
        for gap in (duplicate, self.project(extra=b"\0" + self.record), dict(project, registered=[]),
                    dict(project, state="READ_ERROR")):
            unbound = self.observe(gap, original)
            wrong = self.observe(old, unbound)
            self.assertEqual(wrong["checks"], {"REFRESH_BOARD": 1})
            self.assertEqual(wrong["items"][0]["sample"], "CONFLICT")
            self.assertEqual(self.observe(project, wrong)["checks"], {"REFRESH_BOARD": 1})
            expired = self.observe(dict(project, registered=[]), wrong, now=51)
            self.assertFalse(expired["watermarks"])
        self.assertEqual(original["items"][0]["observed_at"], 40.8)

    def test_same_commit_on_a_renamed_branch_requires_an_updated_board(self):
        first = self.observe(self.project())
        self.worktree = self.root / ".worktrees/ticket-123--private-other"
        self.worktree.mkdir()
        (self.worktree / ".git").touch()
        self.record = self.record.replace(b"private-title", b"private-other")
        self.entry.update(worktree=str(self.worktree), canonicalWorktree=str(self.worktree),
                          branchRef=self.ref.replace("title", "other"),
                          leasePath=self.entry["leasePath"].replace("title", "other"))
        conflict = self.observe(self.project(), first)
        self.assertEqual(conflict["changed_projects"], [PROJECT])
        self.assertEqual(conflict["checks"], {"REFRESH_BOARD": 1})
        self.data["observedAt"] = "1970-01-01T00:00:41Z"
        after = self.observe(self.project(), conflict)
        self.assertEqual(after["items"][0]["sample"], "NEWER")
        self.assertEqual(after["checks"], {"RECHECK_HANDOFF": 1})

    @unittest.skipUnless(importlib.util.find_spec("uribus"), "requires URI Bus")
    def test_monitor_restart_replays_one_advisory_read_and_tracks_live_to_eligible(self):
        project = self.project()
        inventory = Inventory("a" * 64, {PROJECT: ()}, {"stage": ["CI"]})
        reads = []

        def read(*args):
            reads.append(1)
            yield project

        def run(now):
            with patch("urireactor.monitor.version", return_value="fixture"):
                return cycle(self.root / "state", inventory, self.root, {}, interval=60, max_age=120,
                             now=lambda: now * SECOND, reader=read)

        project["board"]["tickets"][0]["state"] = "IDLE_LEASE_LIVE"
        project["board"]["observed_at"] = 179
        first, _ = run(180)
        self.assertEqual(first["agents"]["checks"], {"KEEP_OWNER": 1})
        project["board"]["tickets"][0]["state"] = ELIGIBLE
        repeated, status = run(188)
        self.assertEqual((status, repeated, len(reads)), ("repeated", first, 1))
        project["board"]["observed_at"] = 238
        last, _ = run(240)
        self.assertEqual(len(reads), 2)
        self.assertEqual(last["agents"]["changed_projects"], [PROJECT])
        self.assertEqual(last["summary"]["agent_checks"], {"RECHECK_HANDOFF": 1})
        self.assertFalse(last["execution_allowed"])
        self.assertEqual(last["tasks"], [])
