import unittest
from dataclasses import replace

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.planfile_sync import Observation, decide


class ReconciliationTest(unittest.TestCase):
    def setUp(self):
        self.base = Observation("open", "open", verified=True, bound=True, previous=True)

    def test_creation_requires_verified_absence(self):
        fresh = replace(self.base, bound=False, previous=False, remote="absent")
        self.assertEqual(decide(fresh), "create")
        for change, expected in [
            (dict(verified=False), "hold_identity"),
            (dict(previous=True), "hold_missing"),
            (dict(pending_create=True), "hold_missing"),
            (dict(bound=True), "hold_missing"),
            (dict(remote="unknown"), "retry_read"),
            (dict(local_only=True), "skip"),
            (dict(status="done"), "skip"),
            (dict(remote="open"), "hold_binding"),
            (dict(remote="open", pending_create=True, managed=True), "bind"),
        ]:
            self.assertEqual(decide(replace(fresh, **change)), expected)

    def test_directions_and_fences(self):
        for change, expected in [
            ({}, "observe"),
            (dict(local_changed=True, managed=True), "update_remote"),
            (dict(local_changed=True, managed=False), "observe"),
            (dict(local_changed=True, status="done"), "close_remote"),
            (dict(status="done", previous=False), "hold_baseline"),
            (dict(local_changed=True, remote_changed=True, managed=True), "hold_conflict"),
            (dict(local_changed=True, remote_changed=True, status="done"), "hold_conflict"),
            (dict(remote_changed=True, remote="completed"), "complete_local"),
            (dict(remote_changed=True, remote="not_planned"), "cancel_local"),
            (dict(remote_changed=True, remote="completed", busy=True), "retry_busy"),
            (dict(remote_changed=True, remote="completed", shared=True), "hold_shared"),
            (dict(remote_changed=True, remote="completed", status="blocked"), "hold_transition"),
            (dict(remote_changed=True, remote="open", status="done"), "hold_transition"),
            (dict(remote="deleted"), "hold_state"),
            (dict(shared=True, local_changed=True, managed=True), "observe"),
        ]:
            self.assertEqual(decide(replace(self.base, **change)), expected)
