"""An observation may identify an open gap. It never authenticates or closes it."""

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_readiness import END, NOW, SECOND, START, STREAM, snapshot

from urireactor.continuity import readback
from urireactor.gap_events import prepare_opening
from urireactor.reactor import instant
from urireactor.scope_readback import digest

REPO = "private/repo"


def observed(*, blocked=False, previous=None, step=0, revision="r1"):
    data = snapshot()
    delta = step * (END - START)
    for k in ("started_at", "observed_at", "expires_at"):
        data[k] = instant(delta + {"started_at": START + 1, "observed_at": START + 2, "expires_at": END}[k])
    data["slot"] += delta // SECOND
    data["event_id"] = f'{STREAM}:{data["slot"]}'
    data["receipt_seq"] += step * 3
    data["receipt_id"] = f'{STREAM}:{data["receipt_seq"]}'
    data["max_age"] = 600
    worker = {"state": "IDLE"} if blocked else {
        "state": "WAITING_INPUT", "waiting_ticket": "PLF-101", "queue": "waiting_input",
        "saved_at": data["slot"], "cycle": 3 + step, "stagnation_streak": 2 + step}
    data["projects"][0].update(alias=False, checkout=REPO, worker=worker)
    data["projects"][1].update(worker={"state": "NOT_OBSERVED"})
    data["tasks"] = [{"id": REPO + "/first", "binding": "SINGLE", "ticket": "PLF-101",
                      "status": "blocked" if blocked else "open", "revision": revision, "dependencies": []}]
    data["continuity"] = readback(data, previous, {"id": data["event_id"]}, data["observed_at"], 0)
    return data


def prepare(data, **options):
    args = {"expected_sha256": digest(data), "stream": STREAM, "now": NOW,
            "gap_id": data["continuity"]["items"][0]["gap"]["id"]}
    return prepare_opening(data, **{**args, **options})


class GapEventTests(unittest.TestCase):
    def test_continuing_gap_keeps_the_first_frame_and_digest(self):
        for blocked in (True, False):
            with self.subTest(blocked=blocked):
                data = observed(blocked=blocked)
                prior = copy.deepcopy(data)
                item, = data["continuity"]["items"]
                opening = prepare(data)
                self.assertEqual(opening.gap_id, item["gap"]["id"])
                self.assertEqual(opening.at_us, START + 2)
                self.assertEqual(opening.context, item["gap"]["target"] + " sha256:" + digest(item["gap"]))
                self.assertEqual(opening.scope, "scope://github.com/" + REPO)
                self.assertEqual(data, prior)
                later = observed(previous=data, step=1, blocked=blocked)
                self.assertEqual(opening, prepare(later, now=END + SECOND))
                new = observed(previous=data, step=1, revision="r2", blocked=blocked)
                self.assertNotEqual(opening.gap_id, prepare(new, now=END + SECOND).gap_id)
                with self.assertRaises(ValueError):
                    prepare(new, now=END + SECOND, gap_id=opening.gap_id)

    def test_wrong_trust_inputs_expiry_and_missing_episode(self):
        data = observed()
        for option in ({"now": START}, {"now": END}, {"stream": STREAM + "1"},
                       {"expected_sha256": "0" * 64}, {"gap_id": "urn:uritime:gap:other"}):
            with self.subTest(option=option), self.assertRaises(ValueError):
                prepare(data, **option)
        initial = prepare(data)
        data["continuity"]["items"].clear()
        with self.assertRaises(ValueError):
            prepare_opening(data, expected_sha256=digest(data), stream=STREAM, gap_id=initial.gap_id, now=NOW)

    def test_even_a_pinned_mismatch_requires_new_readback(self):
        mutations = (
            lambda d, e, p, t: d.update(execution_allowed=True),
            lambda d, e, p, t: d["continuity"]["items"].append(copy.deepcopy(e)),
            lambda d, e, p, t: d["continuity"]["no_longer_observed"].append(e["gap"]["id"]),
            lambda d, e, p, t: d["tasks"].append(dict(t, id=REPO + "/other")),
            lambda d, e, p, t: d["tasks"].append(dict(t, ticket="PLF-102")),
            lambda d, e, p, t: p.update(alias=True),
            lambda d, e, p, t: p.update(checkout="other/project"),
            lambda d, e, p, t: t.update(binding="IDENTITY_GAP"),
            lambda d, e, p, t: t.update(revision="changed"),
            lambda d, e, p, t: t.update(status="done"),
            lambda d, e, p, t: e.update(revision=None),
            lambda d, e, p, t: e.update(ticket="PLF-404"),
            lambda d, e, p, t: e.update(repo="other/repo"),
            lambda d, e, p, t: e.update(task="other/repo/first"),
            lambda d, e, p, t: e.update(key="0" * 64),
            lambda d, e, p, t: e.update(kind="task-binding"),
            lambda d, e, p, t: e.update(state="INVALID"),
        )
        for blocked in (True, False):
            for i, mutate in enumerate(mutations):
                data = observed(blocked=blocked)
                mutate(data, data["continuity"]["items"][0], data["projects"][0], data["tasks"][0])
                with self.subTest(case=i, blocked=blocked), self.assertRaises(ValueError):
                    prepare(data)

    def test_worker_must_still_support_the_observation(self):
        for change in ({"state": "STALE"}, {"queue": "idle"}, {"waiting_ticket": None},
                       {"saved_at": START // SECOND + 1}, {"saved_at": True}, {"saved_at": 0}):
            data = observed()
            data["projects"][0]["worker"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                prepare(data)
        self.assertEqual(prepare(observed(), now=START + 600 * SECOND), prepare(observed()))
        with self.assertRaises(ValueError):
            prepare(observed(), now=START + 600 * SECOND + 1)

    def test_noncanonical_gap_and_inconsistent_frame(self):
        for key, value in (("id", "urn:uritime:gap:other"), ("revision", True), ("scope", "scope://github.com/a/b"),
                           ("expected_evidence", "untrusted"), ("other", "private"), ("recorded_at", instant(NOW)),
                           ("frame", STREAM + ":0900"), ("frame", STREAM + ":1"), ("frame", "other:1800000000"),
                           ("frame", STREAM + ":1800000900"), ("conditions", {}), ("target", "urn:other:target")):
            data = observed()
            data["continuity"]["items"][0]["gap"][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                prepare(data)

    def test_other_project_can_use_the_same_native_number(self):
        data = observed()
        opening = prepare(data)
        data["tasks"].append(dict(data["tasks"][0], id="other/repo/other"))
        self.assertEqual(prepare(data), opening)

    def test_builder_receives_only_fixed_fields_and_the_confirmed_gap(self):
        opening = prepare(observed())
        with patch.dict(sys.modules, {"uribus.plan_events": None}), self.assertRaises(RuntimeError):
            opening.record()
        with patch.dict(sys.modules, {"uribus.plan_events": unittest.mock.Mock()}) as modules:
            builder = modules["uribus.plan_events"].build_plan_event
            self.assertIs(opening.record(), builder.return_value)
            builder.assert_called_once_with("plan.gap.opened", scope=opening.scope, subject=opening.gap_id,
                                            actor="urn:urireactor:local:monitor", idempotency_key="open:" + opening.gap_id,
                                            at_us=opening.at_us, data={"context": opening.context,
                                                                     "criterion": opening.criterion})

    @unittest.skipUnless(importlib.util.find_spec("uribus") and importlib.util.find_spec("uribus.plan_events"),
                         "requires the native URI Bus plan event extension")
    def test_native_checkpoint_and_replay(self):
        from uribus.plan_events import commit_plan_checkpoint, restore_plan_projection
        from uribus.records import read_records, write_jsonl
        from uribus.subscriptions import DurableSubscriptionStore

        data = observed()
        opening = prepare(data)
        record = opening.record()
        self.assertEqual(record, prepare(observed(previous=data, step=1), now=END + SECOND).record())
        self.assertNotIn("PLF-101", json.dumps(record))
        with TemporaryDirectory() as root:
            file = Path(root) / "observations.jsonl"
            path = Path(root) / "cursor.sqlite"
            write_jsonl(file, [record, record])
            rows = read_records([file])
            args = ("observer", "plan")
            with DurableSubscriptionStore(path) as cursor:
                cursor.register(*args)
                view, _ = restore_plan_projection(cursor, *args, opening.scope)
                first, = cursor.fetch(*args, rows, limit=1)
                self.assertEqual(view.apply(first), "applied")
            with DurableSubscriptionStore(path) as cursor:
                view, old = restore_plan_projection(cursor, *args, opening.scope)
                self.assertEqual(old.acked_position, -1)
                cursor.resume(*args)
                self.assertEqual([view.apply(r) for r in cursor.fetch(*args, rows, limit=2)], ["applied", "duplicate"])
                commit_plan_checkpoint(cursor, *args, cursor.cursor(*args).delivered_position, view)
            with DurableSubscriptionStore(path) as cursor:
                view, old = restore_plan_projection(cursor, *args, opening.scope)
                self.assertEqual(old.acked_position, 1)
                self.assertEqual(view.apply(record), "duplicate")
                changed = copy.deepcopy(record)
                changed["metadata"]["plan_event"]["data"]["criterion"] = "changed"
                self.assertEqual(view.apply(changed), "rejected:idempotency_conflict")
                self.assertEqual(view.gaps[opening.gap_id]["state"], "open")
                self.assertEqual(view.gaps[opening.gap_id]["revision"], 1)
                self.assertFalse(view.evidence)

    def test_waiting_input_opening_survives_active_status_transition_same_revision(self):
        data = observed(blocked=False)
        initial = prepare(data)
        later = observed(previous=data, step=1, blocked=False)
        later["tasks"][0]["status"] = "in_progress"
        later["continuity"] = readback(later, data, {"id": later["event_id"]}, later["observed_at"], 0)
        reopened = prepare(later, now=END + SECOND, gap_id=initial.gap_id)
        self.assertEqual(reopened, initial)
        done = copy.deepcopy(later)
        done["tasks"][0]["status"] = "done"
        with self.assertRaises(ValueError):
            prepare(done, now=END + SECOND, gap_id=initial.gap_id)
