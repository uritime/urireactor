"""Synthetic verification and grants, real Reactor, plus isolated native SDK coverage."""

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import unittest
from copy import deepcopy
from dataclasses import replace
from inspect import signature
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import Reactor, ReactorError
from urireactor.criteria import Catalog, Contract, Readback, Requirement, Subject
from urireactor.effects import accept_effect, plan_digest
from urireactor.planfile_evidence import (
    COLLECTION,
    Target,
    observe,
    prepare,
    step_evidence,
)
from urireactor.reactor import EVENT, instant
from urireactor.scope_readback import Task

T = 1_800_000_000
STORE = "urn:fixture:store:1"
REPO = "example/app"
NAME = REPO + "/change"
TEXT = "Check the observed target"
ID = NAME + "#primary:" + hashlib.sha256(TEXT.encode()).hexdigest()[:16]
TASK = Task(NAME, "pilot", "P1", (), "b" * 64, (TEXT,))
CATALOG = Catalog("a" * 64, "c" * 64, {NAME: (ID,)})
POLICY = "d" * 64
HEAD = "e" * 40
SUBJECT = Subject(NAME, "PLF-001", "r1", HEAD, CATALOG.register, TASK.proposal_hash, CATALOG.sha256)
REQUIREMENT = Requirement(ID, "target", "f" * 64, "0" * 64, "urn:fixture:target")
CONTRACT = Contract(SUBJECT, POLICY, "operation-1", ("worker",), ("reviewer",), (REQUIREMENT,))
PROOF = Readback(CONTRACT, "reviewer", "1" * 64, T, T + 120, "VERIFIED_EFFECT", ((ID, "success"),))


def make(task=TASK, catalog=CATALOG, contract=CONTRACT, verified=PROOF, policy=POLICY, store=STORE):
    return prepare(task, catalog, contract, verified, policy_sha256=policy, store_uri=store)


def grant(intent, plan):
    return {"id": "urn:fixture:approval", "uri": plan["uri"], "mode": "execute",
            "expires_at": intent.expires_at, "intent_sha256": intent.digest}


class TestStore:
    __test__ = False

    def __init__(self):
        context = {"finding_id": NAME, "proposal_id": NAME, "proposal_hash": TASK.proposal_hash,
                   "artifact_digest": CATALOG.register}
        self.row = {"id": SUBJECT.ticket, "status": "open", "updated_at": "r1", "acceptance_criteria": [TEXT],
                    "source": {"tool": "scope-project-projection", "context": context},
                    "labels": ["dedupe:scope:" + NAME], "outputs": {"result": {COLLECTION: []}}}
        self.extra = []
        self.calls = []
        self.fail = None

    def sprint_signature(self, scope):
        return "stable"

    def ticket_records(self, scope):
        return [self.row, *self.extra]

    def get_ticket(self, ticket_id, *, repair_index):
        assert not repair_index and ticket_id == self.row["id"]
        ticket = Mock(id=ticket_id)
        ticket.model_dump.return_value = deepcopy(self.row)
        return ticket

    def append_ticket_evidence(self, ticket_id, *, expected_updated_at, **kwargs):
        self.calls.append((ticket_id, expected_updated_at, kwargs))
        if self.row["updated_at"] != expected_updated_at:
            raise RuntimeError("stale revision")
        self.row["outputs"]["result"][COLLECTION].append(kwargs["evidence"])
        self.row["updated_at"] = "r2"
        if self.fail:
            raise self.fail
        return self.get_ticket(ticket_id, repair_index=False), True


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.now = T
        self.restart()
        self.batch = make()
        self.store = TestStore()
        self.target = Target(STORE, REPO, HEAD, self.store)

    def restart(self):
        self.engine = Reactor(self.root / "effects.sqlite", "urn:fixture:effects", lambda: self.now * 1_000_000)

    def submit(self, n=1):
        intent = self.batch.intent
        delivery = {"schema": EVENT, "id": f"urn:fixture:delivery:{n}", "source": intent.source,
                    "scope": intent.scope, "subject": intent.subject, "type": intent.event_type, "at": intent.at,
                    "expires_at": intent.expires_at, "data": {"private": "do-not-emit", "store_uri": "wrong"}}
        return accept_effect(self.engine, delivery, lambda _: intent)

    def step(self, approve=grant):
        return step_evidence(self.engine, lambda _: "allow", lambda _: self.batch, lambda _: self.target, approve)

    def test_one_reference_survives_append_revision_and_new_transport_id(self):
        key, _ = self.submit()
        self.assertEqual(observe(self.batch, self.target), "NOT_OBSERVED")
        result = self.step()
        self.assertTrue(result["data"]["result"]["recorded"])
        self.assertEqual(self.engine.state(key), "done")
        self.restart()
        self.assertEqual(self.submit(2), (key, "repeated"))
        self.assertIsNone(self.step())
        self.assertEqual(observe(self.batch, self.target), "PRESENT")
        self.assertEqual(len(self.store.calls), 1)
        ticket, revision, kwargs = self.store.calls[0]
        self.assertEqual((ticket, revision, kwargs["collection"]), ("PLF-001", "r1", COLLECTION))
        self.assertEqual(kwargs["idempotency_key"], self.batch.intent.effect_id)
        self.assertEqual(kwargs["evidence"]["criterion_ids"], [ID])
        self.assertFalse(kwargs["evidence"]["authority"] or kwargs["evidence"]["closes_ticket"])
        self.assertNotIn("do-not-emit", json.dumps(self.engine.records()))
        self.assertNotIn("urn:fixture:target", self.batch.reference)

    def test_self_review_unknown_criteria_and_wrong_contract_are_rejected(self):
        for overrides in ({"verified": replace(PROOF, verifier="worker")}, {"verified": {}},
                          {"verified": replace(PROOF, conclusions=((ID, "success"), (ID, "failure")))},
                          {"verified": replace(PROOF, conclusions=(("other", "success"),))},
                          {"verified": replace(PROOF, conclusions=())},
                          {"verified": replace(PROOF, expires_at=T)},
                          {"contract": replace(CONTRACT, implementers=("reviewer",))},
                          {"task": replace(TASK, criteria=("changed",))},
                          {"catalog": replace(CATALOG, register="2" * 64)}, {"policy": "9" * 64}):
            with self.subTest(overrides=overrides), self.assertRaises(ReactorError):
                make(**overrides)

    def test_duplicate_identity_and_drift_do_not_reach_grant(self):
        self.submit()
        approval = Mock()
        self.store.extra = [dict(self.store.row, id="PLF-010")]
        self.assertEqual(self.step(approval)["data"]["state"], "gap")
        approval.assert_not_called()
        self.store.extra.clear()
        for field in ("artifact_digest", "proposal_hash", "finding_id"):
            with patch.dict(self.store.row["source"]["context"], {field: "different"}):
                self.assertEqual(observe(self.batch, self.target), "WRONG_BINDING")
        self.store.row["acceptance_criteria"] = ["other"]
        self.assertEqual(observe(self.batch, self.target), "WRONG_BINDING")
        self.assertFalse(self.store.calls)

    def test_different_repository_store_or_head_cannot_reuse_ticket_number(self):
        for changes in ({"store_uri": "urn:fixture:other"}, {"repository": "other/app"}, {"candidate_sha": "1" * 40}):
            self.assertEqual(observe(self.batch, replace(self.target, **changes)), "WRONG_TARGET")
        self.assertEqual(observe(self.batch, [self.target, self.target]), "WRONG_TARGET")

    def test_missing_grant_and_legacy_sdk_never_append(self):
        self.submit()
        self.assertEqual(self.step(lambda *_: None)["data"]["state"], "gap")
        self.engine.reopen(self.batch.intent.event_id, "urn:fixture:check")
        with patch.object(self.store, "append_ticket_evidence", lambda *args, **kwargs: self.fail("no CAS")):
            self.assertEqual(self.step()["data"]["state"], "gap")
        self.assertFalse(self.store.calls)

    def test_live_grant_expires_during_preparation(self):
        self.submit()

        def expired(intent, plan):
            self.now += 3
            return dict(grant(intent, plan), expires_at=instant((T + 2) * 1_000_000))

        self.assertEqual(self.step(expired)["data"]["state"], "gap")
        self.assertFalse(self.store.calls)

    def test_change_during_grant_cannot_refresh_revision_or_trigger_retry(self):
        key, _ = self.submit()

        def changed(intent, plan):
            self.store.row["updated_at"] = "r3"
            return grant(intent, plan)

        self.step(changed)
        self.assertEqual(self.engine.state(key), "gap")
        self.assertFalse(self.store.calls)
        self.assertEqual(observe(self.batch, self.target), "REVISION_CHANGED")
        self.assertIsNone(self.step())

    def test_lost_reply_plus_read_only_reconciliation_after_restart(self):
        self.store.fail = TimeoutError("do-not-emit")
        key, _ = self.submit()
        self.step()
        self.restart()
        self.assertEqual(self.submit(2), (key, "repeated"))
        self.assertIsNone(self.step())
        self.assertEqual(observe(self.batch, self.target), "PRESENT")
        self.assertEqual(self.engine.state(key), "unknown")
        self.assertEqual(len(self.store.calls), 1)
        self.assertNotIn("do-not-emit", json.dumps(self.engine.records()))
        item, = self.store.row["outputs"]["result"][COLLECTION]
        item["verifier_sha256"] = "2" * 64
        self.assertEqual(observe(self.batch, self.target), "CONFLICT")

    def test_same_proof_different_revision_conflicts_in_both_stores(self):
        self.submit()
        self.step()
        old = self.batch
        contract = replace(CONTRACT, subject=replace(SUBJECT, revision="r2"))
        self.batch = make(contract=contract, verified=replace(PROOF, contract=contract))
        self.assertEqual(old.intent.effect_id, self.batch.intent.effect_id)
        with self.assertRaises(ReactorError):
            self.submit(2)
        self.assertEqual(observe(self.batch, self.target), "CONFLICT")
        changed = make(verified=replace(PROOF, evidence_digest="4" * 64))
        self.assertNotEqual(old.intent.effect_id, changed.intent.effect_id)
        self.assertEqual(observe(changed, self.target), "REVISION_CHANGED")

    def test_existing_receipt_is_not_appended_again(self):
        self.store.row["outputs"]["result"][COLLECTION].append(json.loads(self.batch.reference))
        self.store.row["updated_at"] = "r3"
        self.submit()
        self.assertFalse(self.step()["data"]["result"]["recorded"])
        self.assertFalse(self.store.calls)

    def test_receipt_removed_while_waiting_for_grant_blocks_start(self):
        items = self.store.row["outputs"]["result"][COLLECTION]
        items.append(json.loads(self.batch.reference))
        key, _ = self.submit()

        def delayed(intent, plan):
            items.clear()
            return grant(intent, plan)

        self.step(delayed)
        self.assertEqual(self.engine.state(key), "gap")
        self.assertFalse(self.store.calls)

    def test_race_at_append_boundary_uses_original_revision(self):
        key, _ = self.submit()
        write = self.store.append_ticket_evidence

        def append(*args, expected_updated_at, **kwargs):
            self.store.row["updated_at"] = "r3"
            return write(*args, expected_updated_at=expected_updated_at, **kwargs)

        with patch.object(self.store, "append_ticket_evidence", append):
            self.step()
        self.assertEqual(self.engine.state(key), "unknown")
        self.assertEqual(self.store.calls[0][1], "r1")
        self.assertEqual(observe(self.batch, self.target), "REVISION_CHANGED")

    def test_mixed_protected_snapshots_fail_before_admission(self):
        self.submit()
        self.batch = replace(self.batch, subject=replace(SUBJECT, revision="r2"))
        self.store.row["updated_at"] = "r2"
        self.assertEqual(observe(self.batch, self.target), "WRONG_BINDING")
        approval = Mock()
        self.assertEqual(self.step(approval)["data"]["state"], "gap")
        approval.assert_not_called()
        self.assertFalse(self.store.calls)

    def test_all_intent_fields_belong_to_the_same_independent_receipt(self):
        mismatches = {"effect_id": "urn:other:effect", "scope": "scope://github.com/other/app",
                      "subject": "urn:other:subject", "source": "urn:other:issuer", "event_type": "other.type",
                      "revision": "r2", "target": "urn:fixture:other", "policy_sha256": "7" * 64,
                      "profile_sha256": "7" * 64, "artifact_sha256": "7" * 64, "plan_sha256": "7" * 64,
                      "at": instant((T - 1) * 1_000_000), "expires_at": instant((T + 200) * 1_000_000)}
        self.assertEqual(set(mismatches), set(vars(self.batch.intent)))
        for field, value in mismatches.items():
            with self.subTest(field=field):
                intent = replace(self.batch.intent, **{field: value})
                other = replace(self.batch, intent=intent)
                self.assertEqual(observe(other, replace(self.target, store_uri=intent.target)), "WRONG_BINDING")

    def test_mixed_window_cannot_extend_the_proofs_lifetime(self):
        intent = replace(self.batch.intent, expires_at=instant((T + 200) * 1_000_000))
        self.batch = replace(self.batch, intent=intent)
        self.now += 150
        self.submit()
        self.assertEqual(self.step()["data"]["state"], "gap")
        self.assertFalse(self.store.calls)

    def test_a_rehashed_reference_cannot_introduce_fields_or_authority(self):
        for update in ({"schema": "other"}, {"authority": True}, {"closes_ticket": True}, {"extra": "injected"},
                       {"criterion_ids": ["other"]}, {"issued_at": T - 10}, {"readback_sha256": "2" * 64}):
            with self.subTest(update=update):
                record = dict(json.loads(self.batch.reference), **update)
                mixed = replace(self.batch, reference=json.dumps(record, sort_keys=True))
                intent = replace(mixed.intent, plan_sha256=plan_digest(mixed.plan()))
                self.assertEqual(observe(replace(mixed, intent=intent), self.target), "WRONG_BINDING")
        self.assertNotIn("urn:fixture:target", repr(self.batch))

    def test_changed_location_or_duplicate_task_during_grant_cannot_append(self):
        key, _ = self.submit()
        original = self.target
        for change in ("candidate", "store", "duplicate", "revocation"):
            with self.subTest(change=change):
                self.target = original
                self.store.extra.clear()
                current = self.batch

                def delayed(intent, plan, change=change):
                    if change == "candidate":
                        self.target = replace(original, candidate_sha="0" * 40)
                    elif change == "store":
                        self.target = replace(original, store=TestStore())
                    elif change == "duplicate":
                        self.store.extra = [dict(self.store.row, id="PLF-010")]
                    else:
                        self.batch = None
                    return grant(intent, plan)

                self.assertEqual(self.step(delayed)["data"]["state"], "gap")
                self.assertFalse(self.store.calls or self.target.store.calls)
                self.batch = current
                self.engine.reopen(key, "urn:fixture:check")

    @unittest.skipUnless(importlib.util.find_spec("planfile"), "requires local Planfile")
    def test_isolated_native_store_and_fresh_reader(self):
        try:
            from planfile import Planfile
            from planfile.proposals import admit
        except ImportError:
            self.skipTest("requires native proposal support")
        with patch.dict(os.environ, PLANFILE_MIRROR_WRITE="0", PLANFILE_OPERATIONAL_STORE="0"):
            root = str(self.root / "isolated")
            pf = Planfile(root)
            payload = {"schema": "planfile.ticket-proposal.v1", "proposal_id": NAME, "dedupe_key": "scope:" + NAME,
                       "name": "Fixture", "acceptance_criteria": [TEXT], "source": {"tool": "scope-project-projection",
                       "finding_id": NAME, "artifact_digest": CATALOG.register}}
            info, = admit(pf, [payload])["receipts"]
            ticket = pf.get_ticket(info["ticket_id"])
            task = replace(TASK, proposal_hash=info["proposal_hash"])
            subject = replace(SUBJECT, ticket=ticket.id, proposal_sha256=task.proposal_hash,
                              revision=ticket.model_dump(mode="json")["updated_at"])
            contract = replace(CONTRACT, subject=subject)
            self.batch = make(task=task, contract=contract, verified=replace(PROOF, contract=contract))
            self.target = replace(self.target, store=pf.store)
            self.submit()
            result = self.step()
            other = replace(self.target, store=Planfile(root).store)
            new = other.store.get_ticket(ticket.id)
            self.assertEqual((new.id, new.status, new.labels), (ticket.id, ticket.status, ticket.labels))
            if "expected_updated_at" not in signature(pf.store.append_ticket_evidence).parameters:
                self.assertEqual(result["data"]["state"], "gap")
                self.assertEqual(new.updated_at, ticket.updated_at)
                self.assertFalse(any((Path(root) / ".planfile/evidence").glob("*.jsonl")))
                return
            self.assertEqual(result["data"]["state"], "done")
            self.assertEqual(observe(self.batch, other), "PRESENT")
            self.assertEqual(new.outputs.result[COLLECTION], [json.loads(self.batch.reference)])
            self.restart()
            self.assertEqual(self.submit(2)[1], "repeated")
            self.assertIsNone(self.step())
            self.assertEqual(len(Planfile(root).list_tickets()), 1)
