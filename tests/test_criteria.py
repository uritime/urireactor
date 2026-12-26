"""Synthetic policy and verifier outputs only. These fixtures never confer trust."""

import hashlib
import json
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.criteria import (
    CATALOG,
    Catalog,
    Contract,
    Readback,
    Requirement,
    Subject,
    decide,
    load_catalog,
)
from urireactor.scope_readback import Inventory, Task

REPO = "example/app"
KEY = REPO + "/change"
TASK = Task(KEY, "first", "P1", (), "b" * 64, ("Test me", "Check target"))
REGISTER = "a" * 64
POLICY = "d" * 64


def item(text, amendment):
    sha = hashlib.sha256(text.encode()).hexdigest()
    return {"task_id": KEY, "criterion_id": f"{KEY}#{amendment}:{sha[:16]}", "criterion_text": text,
            "criterion_sha256": sha, "authority": False, "profile_binding": None, "state": "UNQUALIFIED"}


FIRST, SECOND = item(TASK.criteria[0], "primary"), item(TASK.criteria[1], "target")
ONE, TWO = FIRST["criterion_id"], SECOND["criterion_id"]


class InventoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / CATALOG
        self.path.parent.mkdir(parents=True)
        self.inventory = Inventory(REGISTER, {REPO: (TASK,)}, {"first": ["CI"]})

    def pin(self, criteria, **changes):
        model = {"schema": "scope.criterion-inventory/v1-proposal", "task_count": 1,
                 "task_register_sha256": REGISTER, "criteria": criteria}
        model.update(changes)
        raw = json.dumps(model).encode()
        self.path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def test_exact_pins_required_even_for_plausible_counts(self):
        sha = self.pin([FIRST, SECOND])
        catalog = load_catalog(self.root, self.inventory, sha)
        self.assertEqual(catalog.ids, {KEY: (ONE, TWO)})
        self.assertEqual(catalog.sha256, sha)
        with self.assertRaises(ValueError):
            load_catalog(self.root, self.inventory, "0" * 64)
        for kwargs in ({"schema": "untrusted"}, {"task_count": True}, {"task_register_sha256": "e" * 64}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                load_catalog(self.root, self.inventory, self.pin([FIRST, SECOND], **kwargs))

    def test_no_missing_duplicate_redirected_or_forged_bindings(self):
        for rows in ([FIRST], [FIRST, FIRST], [SECOND, FIRST], [FIRST, SECOND, FIRST],
                     [dict(FIRST, authority=True), SECOND], [dict(FIRST, profile_binding="claimed"), SECOND],
                     [dict(FIRST, criterion_sha256="b" * 64), SECOND], [dict(FIRST, state="VERIFIED"), SECOND],
                     [dict(FIRST, task_id="other/app/task"), SECOND], [dict(FIRST, criterion_id=TWO), SECOND],
                     [item("Almost the same", "primary"), SECOND], [dict(FIRST, proof="success"), SECOND]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                load_catalog(self.root, self.inventory, self.pin(rows))
        pin = self.pin([FIRST, SECOND])
        self.path.rename(self.root / "other")
        self.path.symlink_to(self.root / "other")
        with self.assertRaises(ValueError):
            load_catalog(self.root, self.inventory, pin)


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog(REGISTER, "c" * 64, {KEY: (ONE, TWO)})
        self.project = {"repo": REPO, "head": "f" * 40, "state": "READ", "alias": False}
        self.task = {"id": KEY, "ticket": "PLF-007", "binding": "SINGLE", "revision": "rev-2",
                     "same_criteria": True, "same_proposal": True, "same_register": True,
                     "expected_proposal_hash": TASK.proposal_hash, "status": "done"}
        self.subject = Subject(KEY, "PLF-007", "rev-2", "f" * 40, REGISTER, TASK.proposal_hash, "c" * 64)
        self.requirements = (Requirement(ONE, "ci", "a" * 64, "b" * 64, "check-suite"),
                             Requirement(TWO, "runtime", "c" * 64, "e" * 64, "staging"))
        self.contract = Contract(self.subject, POLICY, "effect-9", ("worker",), ("observer",), self.requirements)
        self.observation = Readback(self.contract, "observer", "f" * 64, 900, 2000, "VERIFIED_EFFECT",
                                    ((ONE, "success"), (TWO, "skipped")))
        self.source = Mock()
        self.source.resolve.return_value = self.contract

    def check(self, previous=None, **overrides):
        self.source.verified.return_value = replace(self.observation, **overrides)
        result = decide(self.task, self.project, self.catalog, self.source, POLICY, 1000, 1200, previous=previous)
        self.assertFalse(result["authority"])
        self.assertFalse(result["closes_ticket"])
        if result["action"] == "HOLD_FOR_READBACK":
            self.assertEqual(result["remaining"], [])
        return result

    def test_decision_id_accounts_for_final_hold_but_not_renewal(self):
        proposed = self.check(effect="NO_EFFECT")
        renewed = self.check(proposed, effect="NO_EFFECT", issued_at=910, evidence_digest="1" * 64)
        confirmed = self.check(renewed, issued_at=920, evidence_digest="2" * 64)
        conflict = self.check(confirmed, effect="NO_EFFECT", issued_at=930, evidence_digest="3" * 64)
        self.assertEqual(proposed["action"], "PROPOSE_RESIDUAL")
        self.assertEqual(renewed["decision_id"], proposed["decision_id"])
        self.assertEqual(conflict["reason"], "CONFLICTING_EFFECT")
        self.assertNotEqual(proposed["decision_id"], conflict["decision_id"])
        self.assertEqual(conflict["remaining"], [])

    def test_equal_issue_time_disagreement_needs_a_strictly_newer_observation(self):
        first = self.check(effect="NO_EFFECT")
        held = self.check(first, effect="NO_EFFECT", conclusions=((ONE, "failure"),),
                          evidence_digest="1" * 64)
        same = self.check(held, effect="NO_EFFECT")
        for result in (held, same):
            self.assertEqual(result["action"], "HOLD_FOR_READBACK")
            self.assertEqual(result["reason"], "CONFLICTING_READBACK")
            self.assertEqual(result["remaining"], [])
        fresh = self.check(same, effect="NO_EFFECT", issued_at=901, evidence_digest="2" * 64)
        self.assertEqual(fresh["action"], "PROPOSE_RESIDUAL")

    def test_another_effect_cannot_clear_the_first_effects_chronology(self):
        first = self.check(effect="UNKNOWN_EFFECT", issued_at=950)
        other = replace(self.contract, effect_id="unrelated")
        self.source.resolve.return_value = other
        independent = self.check(first, contract=other, effect="NO_EFFECT", issued_at=910)
        self.assertEqual(independent["action"], "PROPOSE_RESIDUAL")
        self.source.resolve.return_value = self.contract
        stale = self.check(independent, effect="NO_EFFECT", issued_at=920)
        self.assertEqual(stale["reason"], "STALE_READBACK")
        self.assertEqual(stale["action"], "HOLD_FOR_READBACK")
        self.assertEqual({row["state"] for row in stale["criteria"]}, {"UNKNOWN"})
        self.assertEqual(stale["remaining"], [])

    def test_late_confirmation_survives_ticket_revision_change(self):
        first = self.check(effect="UNKNOWN_EFFECT", issued_at=950)
        late = self.check(first, issued_at=930, evidence_digest="a" * 64)
        self.assertEqual(late["reason"], "STALE_READBACK")
        self.assertEqual(late["effect_watermarks"], first["effect_watermarks"])
        self.task["revision"] = "rev-3"
        changed = replace(self.contract, subject=replace(self.subject, revision="rev-3"))
        self.source.resolve.return_value = changed
        fresh = self.check(late, contract=changed, effect="NO_EFFECT", issued_at=970, evidence_digest="b" * 64)
        self.assertEqual(fresh["action"], "HOLD_FOR_READBACK")
        self.assertEqual(fresh["reason"], "CONFLICTING_EFFECT")

    def test_no_new_work_for_complete_proof_or_repeat_of_verified_effect(self):
        decision = self.check()
        self.assertEqual((decision["action"], decision["remaining"]), ("VERIFY_ONLY", [TWO]))
        self.assertEqual([r["state"] for r in decision["criteria"]], ["VERIFIED", "UNKNOWN"])
        newer = self.check(evidence_digest="1" * 64, issued_at=950)
        self.assertEqual(decision["decision_id"], newer["decision_id"])
        self.assertEqual(self.check(conclusions=((ONE, "success"), (TWO, "success")))["action"], "NO_NEW_WORK")
        missing = self.check(effect="NO_EFFECT", conclusions=((ONE, "success"),))
        self.assertEqual((missing["action"], missing["remaining"]), ("PROPOSE_RESIDUAL", [TWO]))
        self.assertEqual(self.check(effect="UNKNOWN_EFFECT")["action"], "HOLD_FOR_READBACK")
        self.assertEqual(self.check(conclusions=((TWO, "failure"),))["reason"], "RECHECK_REGRESSION")

    def test_unqualified_binding_or_event_flags_never_invoke_verifier(self):
        for change in ({"same_proposal": False}, {"same_criteria": False}, {"same_register": False},
                       {"binding": "AMBIGUOUS"}, {"ticket": None}, {"revision": None}):
            with self.subTest(change=change):
                task = dict(self.task, **change, approved=True, verified=True)
                decision = decide(task, self.project, self.catalog, self.source, POLICY, 1000, 1200)
                self.assertEqual(decision["action"], "HOLD_FOR_READBACK")
        for change in ({"head": "short"}, {"alias": True}, {"state": "NO_STORE"}, {"repo": "other/app"}):
            with self.subTest(change=change):
                result = decide(self.task, dict(self.project, **change), self.catalog, self.source, POLICY, 1000, 1200)
                self.assertEqual(result["reason"], "CONFIRM_BINDING")
        self.source.resolve.assert_not_called()
        self.source.verified.assert_not_called()
        self.assertEqual(decide(self.task, self.project, self.catalog, None, None, 1000, 1200)["reason"],
                         "UNQUALIFIED")

    def test_no_self_approval_wrong_subject_or_incomplete_contract(self):
        for change in ({"policy_digest": "9" * 64}, {"implementers": ("observer",)}, {"implementers": ()},
                       {"effect_id": ""}, {"requirements": self.requirements[:1]},
                       {"requirements": self.requirements[::-1]}):
            self.source.resolve.return_value = replace(self.contract, **change)
            with self.subTest(change=change):
                self.assertEqual(self.check()["reason"], "UNQUALIFIED")
        for field in vars(self.subject):
            bound = replace(self.contract, subject=replace(self.subject, **{field: "different"}))
            self.source.resolve.return_value = bound
            with self.subTest(field=field):
                self.assertEqual(self.check(contract=bound)["reason"], "UNQUALIFIED")
        self.source.verified.assert_not_called()

    def test_wrong_profile_target_or_time_and_malformed_receipts_are_held(self):
        first, second = self.requirements
        for change in ({"stage": "ci"}, {"target_binding": "other"}, {"artifact_digest": "a" * 64},
                       {"profile_digest": "a" * 64}):
            wrong = replace(self.contract, requirements=(first, replace(second, **change)))
            with self.subTest(change=change):
                self.assertEqual(self.check(contract=wrong)["reason"], "UNCONFIRMED_READBACK")
        for change in ({"issued_at": 1001}, {"expires_at": 1199}, {"issued_at": True}, {"verifier": "worker"},
                       {"verifier": "unknown"}, {"effect": "done"}, {"evidence_digest": "yes"},
                       {"conclusions": ((ONE, "success"), (ONE, "failure"))}, {"conclusions": (("other", "success"),)},
                       {"conclusions": ((TWO, "passed"),)}, {"conclusions": ((TWO,),)}):
            with self.subTest(change=change):
                self.assertEqual(self.check(**change)["action"], "HOLD_FOR_READBACK")
        self.source.verified.side_effect = ValueError("private verifier information")
        result = self.check()
        self.assertEqual(result["reason"], "COLLECTOR_ERROR")
        self.assertNotIn("private", json.dumps(result))
