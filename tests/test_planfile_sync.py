import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.planfile_sync import Observation, decide


class ReconciliationTest(unittest.TestCase):
    def setUp(self):
        self.base = Observation(
            "open", "open", verified=True, bound=True, previous=True
        )

    def test_simultaneous_terminal_agreement_needs_explicit_projection_proof(self):
        for status, remote in (("done", "completed"), ("canceled", "not_planned")):
            with self.subTest(status=status):
                agreement = replace(
                    self.base,
                    status=status,
                    remote=remote,
                    managed=True,
                    local_changed=True,
                    remote_changed=True,
                )
                self.assertEqual(decide(agreement), "hold_conflict")
                verified = replace(agreement, terminal_projection_matches=True)
                self.assertEqual(decide(verified), "observe")
                for change, expected in [
                    ({"terminal_projection_matches": "true"}, "hold_conflict"),
                    ({"busy": True}, "hold_conflict"),
                    ({"pending_create": True}, "hold_conflict"),
                    ({"verified": False}, "hold_identity"),
                    ({"bound": False}, "hold_binding"),
                    ({"previous": False}, "hold_baseline"),
                    ({"local_only": True}, "skip"),
                    ({"remote": "unknown"}, "retry_read"),
                    ({"remote": "absent"}, "hold_missing"),
                    ({"remote": "open"}, "hold_conflict"),
                    ({"status": "open"}, "hold_conflict"),
                    ({"status": "open", "remote": "open"}, "hold_conflict"),
                    ({"remote_changed": False}, "hold_transition"),
                ]:
                    with self.subTest(change=change):
                        self.assertEqual(decide(replace(verified, **change)), expected)

    def test_projection_proof_cannot_reverse_completion_or_clear_a_blocker(self):
        for status, remote in [
            ("done", "not_planned"),
            ("canceled", "completed"),
            ("blocked", "completed"),
            ("review", "completed"),
            ("in_progress", "not_planned"),
        ]:
            item = replace(
                self.base,
                status=status,
                remote=remote,
                managed=True,
                local_changed=True,
                remote_changed=True,
                terminal_projection_matches=True,
            )
            with self.subTest(status=status, remote=remote):
                self.assertEqual(decide(item), "hold_conflict")
                self.assertEqual(decide(replace(item, shared=True)), "hold_shared")

    def test_creation_requires_verified_absence(self):
        fresh = replace(self.base, bound=False, previous=False, remote="absent")
        self.assertEqual(decide(fresh), "create")
        for change, expected in [
            ({"verified": False}, "hold_identity"),
            ({"previous": True}, "hold_missing"),
            ({"pending_create": True}, "hold_missing"),
            ({"bound": True}, "hold_missing"),
            ({"remote": "unknown"}, "retry_read"),
            ({"local_only": True}, "skip"),
            ({"status": "done"}, "skip"),
            ({"remote": "open"}, "hold_binding"),
            ({"remote": "open", "pending_create": True, "managed": True}, "bind"),
        ]:
            self.assertEqual(decide(replace(fresh, **change)), expected)

    def test_directions_and_fences(self):
        for change, expected in [
            ({}, "observe"),
            ({"local_changed": True, "managed": True}, "update_remote"),
            ({"local_changed": True, "managed": False}, "observe"),
            ({"local_changed": True, "status": "done"}, "close_remote"),
            ({"status": "done", "previous": False}, "hold_baseline"),
            (
                {"local_changed": True, "remote_changed": True, "managed": True},
                "hold_conflict",
            ),
            (
                {"local_changed": True, "remote_changed": True, "status": "done"},
                "hold_conflict",
            ),
            ({"remote_changed": True, "remote": "completed"}, "complete_local"),
            ({"remote_changed": True, "remote": "not_planned"}, "cancel_local"),
            (
                {"remote_changed": True, "remote": "completed", "busy": True},
                "retry_busy",
            ),
            (
                {"remote_changed": True, "remote": "completed", "shared": True},
                "hold_shared",
            ),
            (
                {"remote_changed": True, "remote": "completed", "status": "blocked"},
                "hold_transition",
            ),
            (
                {"remote_changed": True, "remote": "open", "status": "done"},
                "hold_transition",
            ),
            ({"remote": "deleted"}, "hold_state"),
            ({"shared": True, "local_changed": True, "managed": True}, "observe"),
        ]:
            self.assertEqual(decide(replace(self.base, **change)), expected)
