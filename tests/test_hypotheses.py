"""Synthetic URG results and ranking receipts. No signing or execution authority."""

import hashlib
import json
import sys
import unittest
from dataclasses import asdict, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import ReactorError, instant, micros
from urireactor.hypotheses import Hypothesis, Priority, Review, advice, subject

AS_OF = "urt:v1:instant:2026-12-26T12:00:00Z"
NOW = micros(AS_OF)
START = instant(NOW - 1_000_000)
SCOPE = "scope://example.org/team/project"
AUTHOR = "urn:example:author"
CHECKER = "urn:example:reviewer"
SENSOR = "urn:example:sensor"
A, B, C = ("urn:example:" + name for name in "abc")


def pin(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


def case(name="first", state="resolved", verdict="confirmed", **fields):
    scope = fields.pop("scope", SCOPE)
    gap = {
        "schema": "wellmanifest.urg/gap/v1alpha2", "id": "urn:uritime:gap:" + name, "scope": scope,
        "revision": 1, "previous": None, "target": "urn:example:runner", "property": "executor.fit",
        "unit": "1", "frame": "event", "phenomenon": START, "recorded_at": START, "recognized_at": START,
        "region": None, "conditions": {"version": {"type": "text", "value": "1.0"}},
        "hypothesis": {"basis": "Próba", "value": {"type": "boolean", "value": False}},
        "expected_evidence": "Independently checked test",
    }
    plan = replace(Hypothesis(
        "urn:example:hypothesis:" + name, scope, "a" * 40, pin("context"), pin("test"), pin(gap),
        AUTHOR, CHECKER, A, "depends_on", B, ("urn:example:other",), name), **fields)
    ids = ["urn:example:evidence:" + name + str(i) for i in range(
        0 if verdict == "untested" else 2 if verdict == "disputed" else 1)]
    report = {
        "schema": "wellmanifest.urg/hypothesis-review/v1alpha1", "gap": gap["id"],
        "gap_digest": pin(gap), "revision": 1, "as_of": AS_OF, "hypothesis": gap["hypothesis"],
        "forecast": False, "state": state, "verdict": verdict, "late_evidence": ids, "prior_evidence": [],
    }
    evidence = tuple((k, SENSOR, pin(k)) for k in ids)
    return plan, gap, review(plan, gap, report, evidence)


def review(plan, gap, report, evidence):
    key = subject(plan, gap, AS_OF, report, evidence)
    return Review(CHECKER, key, pin(["review", key]), NOW, NOW + 100, report, evidence)


def show(*items, **changes):
    return advice(items, **({"as_of": AS_OF, "now": NOW} | changes))


def rank(view, *names, **changes):
    rows = [{"id": name, "tier": "floor", "intent": "Examine test", "base": 3, "effective": 1.5,
             "explanation": [], "amended": [], "retired": False, "satisfied": False} for name in names]
    raw = {"schema": "wellmanifest.priority/ranking/v2", "executionAuthorized": False,
           "document": {"id": "test", "version": "1.0", "digest": pin("document")}, "readings": None,
           "context": {"digest": pin("context"), "observedAt": AS_OF.removeprefix("urt:v1:instant:"), "revision": "test"},
           "priorities": rows, **changes}
    return Priority(view["subject_digest"], pin(raw), {**raw, "receiptDigest": pin(raw)}, NOW, NOW + 20)


class Hypotheses(unittest.TestCase):
    def invalid(self, *items, **changes):
        with self.assertRaises(ReactorError):
            show(*items, **changes)

    def test_native_verdict_mapping(self):
        for state, verdict, status in (
            ("resolved", "confirmed", "SUPPORTED_IN_CONTEXT"), ("resolved", "refuted", "REFUTED"),
            ("partial", "refuted", "REFUTED"), ("contradicted", "disputed", "MIXED"),
            ("unknown", "untested", "INCONCLUSIVE"), ("access_denied", "untested", "INCONCLUSIVE"),
            ("partial", "supported", "INCONCLUSIVE"),
        ):
            with self.subTest(state=state, verdict=verdict):
                item = case(state=state, verdict=verdict)
                result = show(item)
                self.assertEqual(result["edges"][0]["status"], status)
                self.assertEqual(result["dependency_order"], [B, A] if verdict == "confirmed" else [])
                self.assertFalse(result["execution_allowed"])
                self.assertFalse(result["closes_gap"])
                self.assertEqual(result["causal_evidence"], "UNKNOWN")

    def test_no_result_means_inconclusive_even_with_a_pinned_test(self):
        p, gap, _ = case()
        missing = show((p, gap, None))
        self.assertEqual(missing["status"], "NO_SUPPORTED_EDGE")
        self.assertEqual(missing["edges"][0]["status"], "INCONCLUSIVE")
        self.assertIsNone(missing["edges"][0]["provenance"])
        self.assertEqual(show()["priority"], [])
        self.invalid((p, gap, {"verified": True}))

    def test_exact_native_refs_and_provenance(self):
        p, gap, r = case()
        edge = show((p, gap, r))["edges"][0]
        self.assertFalse(edge["prediction"])
        self.assertTrue(edge["falsifier"])
        self.assertEqual(edge["alternatives"], list(p.alternatives))
        prov = edge["provenance"]
        self.assertEqual(prov["wasAssociatedWith"], CHECKER)
        self.assertEqual(prov["wasGeneratedBy"], [pin(r.result), r.receipt_digest])
        self.assertEqual(prov["used"], [pin(gap), p.test_digest, p.context_digest, r.evidence[0][2]])
        self.assertEqual(prov["evidence"][0]["source"], SENSOR)
        self.assertEqual(edge["review"]["late"], r.result["late_evidence"])
        r.result["late_evidence"].clear()
        self.assertEqual(len(edge["review"]["late"]), 1)
        self.invalid((p, gap, r))

    def test_exact_test_scope_context_and_revision(self):
        p, gap, r = case()
        for change in (
            {"id": "urn:example:different"}, {"source_revision": "b" * 40}, {"scope": SCOPE + "/fork"},
            {"context_digest": pin("else")}, {"test_digest": pin("different")}, {"gap_digest": pin("old")},
            {"producer": "urn:example:producer"}, {"checker": "urn:example:other"},
            {"source": C}, {"target": C}, {"relation": "influences"}, {"alternatives": (C,)}, {"priority_id": None},
        ):
            with self.subTest(change=change):
                self.invalid((replace(p, **change), gap, r))
        self.invalid((p, gap, r), as_of=instant(NOW - 1))
        self.invalid((p, gap, r), now=NOW - 1)
        self.invalid((p, gap, r), now=r.expires_at)
        self.invalid((p, gap, r), now=True)
        for key in ("scope", "revision", "conditions", "frame", "phenomenon", "hypothesis"):
            self.invalid((p, {**gap, key: None}, r))

    def test_invalid_plan_or_gap_even_without_a_review(self):
        p, gap, _r = case()
        for change in (
            {"id": "no"}, {"source_revision": "main"}, {"scope": "any"},
            {"checker": AUTHOR}, {"checker": gap["target"]}, {"alternatives": ()}, {"alternatives": (p.id,)},
            {"alternatives": (C, C)}, {"target": A}, {"relation": "causes"}, {"priority_id": "do something"},
        ):
            with self.subTest(change=change):
                self.invalid((replace(p, **change), gap, None))
        for change in ({"revision": True}, {"verified": True}, {"schema": "invalid"}, {"id": A},
                       {"hypothesis": None}, {"recorded_at": instant(NOW + 1)},
                       {"hypothesis": {"basis": "x", "value": {"type": "boolean", "value": 0}}}):
            changed = {**gap, **change}
            self.invalid((replace(p, gap_digest=pin(changed)), changed, None))

    def test_reject_broken_native_record_even_with_recomputed_digest(self):
        p, gap, r = case()
        for change in ({"verified": True}, {"schema": "other"}, {"as_of": START}, {"revision": True},
                       {"gap": "urn:uritime:gap:b"}, {"gap_digest": pin("other")}, {"hypothesis": {}},
                       {"state": "access_denied"}, {"state": "resolved", "verdict": "untested"}, {"forecast": 1},
                       {"state": "contradicted", "verdict": "disputed"}, {"prior_evidence": r.result["late_evidence"]},
                       {"late_evidence": []}, {"late_evidence": "text"}):
            with self.subTest(change=change):
                self.invalid((p, gap, review(p, gap, {**r.result, **change}, r.evidence)))

    def test_independence_lifetime_and_complete_evidence(self):
        p, gap, r = case()
        for change in ({"by": AUTHOR}, {"receipt_digest": "missing"}, {"subject_digest": pin("other")},
                       {"issued_at": NOW + 1}, {"issued_at": NOW - 1}, {"expires_at": NOW}, {"expires_at": True}):
            self.invalid((p, gap, replace(r, **change)))
        identity, _, digest = r.evidence[0]
        for refs in ((), ((identity, AUTHOR, digest),), ((identity, gap["target"], digest),),
                     ((identity, SENSOR, "bad"),), ((A, SENSOR, digest),), r.evidence * 2):
            self.invalid((p, gap, review(p, gap, r.result, refs)))
        self.invalid((p, gap, asdict(r)))

    def test_one_context_one_revision_per_scope_and_unique_ids(self):
        first = case()
        self.assertEqual(show(first), show(first, first))
        self.invalid(first, case("second", context_digest=pin("different")))
        self.invalid(first, case("second", source_revision="c" * 40))
        self.invalid(first, case("second", id=first[0].id))
        self.invalid(first, (*first[:2], None))
        p, gap, r = case("second")
        self.invalid(first, (p, gap, replace(r, receipt_digest=first[2].receipt_digest)))
        old = first[2].result["late_evidence"]
        record = dict(r.result, late_evidence=old)
        self.invalid(first, (p, gap, review(p, gap, record, ((old[0], SENSOR, pin("mutated")),))))
        self.invalid(first, case("first", scope="scope://example.org/team/other", id=C))

    def test_usable_graph_is_stable_across_scopes_and_input_order(self):
        first = case()
        second = case("second", source=B, target=C, scope="scope://example.com/team/other", source_revision="c" * 40)
        unrelated = case("other", source=C, target=A, relation="explains")
        view = show(first, second, unrelated)
        self.assertEqual(view, show(unrelated, second, first, second))
        self.assertEqual(view["dependency_order"], [C, B, A])
        self.assertEqual(view["unranked"], sorted(v[0].id for v in (first, second, unrelated)))
        self.assertEqual(view["priority"], [])

    def test_cycles_and_disagreement_do_not_yield_advice(self):
        first = case()
        reverse = case("reverse", source=B, target=A)
        view = show(first, reverse)
        self.assertEqual(view["status"], "DEPENDENCY_CYCLE")
        self.assertEqual(len(view["edges"]), 2)
        for field in ("priority", "unranked", "dependency_order"):
            self.assertEqual(view[field], [])
        self.invalid(first, reverse, priority=rank(view, "first"))
        opposite = case("opposite", verdict="refuted")
        self.assertEqual(show(first, opposite)["dependency_order"], [])
        self.assertEqual(show(first, (*opposite[:2], None))["unranked"], [])
        self.assertEqual(show(reverse, opposite)["dependency_order"], [A, B])

    def test_external_priority_preserves_active_order_and_leaves_other_candidates_unranked(self):
        items = [case(), case("second", source=B, target=C), case("third", relation="explains")]
        plain = show(*items)
        first, second, third = [item[0].id for item in items]
        full = rank(plain, "external", "second", "first")
        view = show(*items, priority=full)
        self.assertEqual(view["priority"], [second, first])
        self.assertEqual(view["unranked"], [third])
        self.assertEqual(view["dependency_order"], [C, B, A])
        self.assertEqual(view["ranking_digest"], full.ranking_digest)
        self.assertFalse(view["execution_allowed"])
        rows = full.receipt["priorities"]
        for field in ("satisfied", "retired"):
            inactive = rank(plain, priorities=[{**rows[1], field: True}, rows[2]])
            self.assertEqual(show(*items, priority=inactive)["priority"], [first])
        self.invalid(*items[:2], priority=full)

    def test_rank_is_bound_to_native_shape_issuer_window_and_view(self):
        item = case()
        view = show(item)
        ok = rank(view, "first")
        self.invalid(item, priority=ok.receipt)
        self.invalid(item, now=ok.expires_at, priority=ok)
        self.invalid(item, priority=replace(ok, subject_digest=pin("else")))
        self.invalid(item, priority=replace(ok, ranking_digest=pin("other")))
        self.invalid(item, priority=rank(view, "first", "first"))
        self.invalid(item, priority=replace(ok, expires_at=NOW + 900_000_001))
        self.assertEqual(show(item, priority=replace(ok, expires_at=NOW + 900_000_000))["priority"], [item[0].id])
        context = ok.receipt["context"]
        later = {**context, "observedAt": "2026-12-26T12:00:00.000001Z"}
        broken = {"id": "first", "satisfied": False, "retired": False}
        row = ok.receipt["priorities"][0]
        for changes in ({"executionAuthorized": True}, {"execute": True}, {"schema": "other"},
                        {"document": {}}, {"context": None}, {"context": later}, {"readings": later},
                        {"context": {**context, "observedAt": "2026-12-26"}},
                        {"context": {**context, "revision": ""}}, {"priorities": [broken]},
                        {"priorities": [{**row, "tier": "higher"}]}, {"priorities": [{**row, "base": True}]},
                        {"priorities": [{**row, "extra": 1}]}, {"priorities": [{**row, "retired": 0}]}):
            with self.subTest(changes=changes):
                self.invalid(item, priority=rank(view, "first", **changes))
        earlier = {**context, "observedAt": "2026-12-26T12:59:59+01:00"}
        self.assertEqual(show(item, priority=rank(view, "first", readings=earlier))["priority"], [item[0].id])
        ok.receipt["priorities"].clear()
        self.invalid(item, priority=ok)

    def test_only_a_future_phenomenon_was_forecast(self):
        p, gap, r = case()
        self.invalid((p, gap, review(p, gap, {**r.result, "forecast": True}, r.evidence)))
        interval = "urt:v1:interval:2026-12-26T11:59:59.1Z/2026-12-26T11:59:59.9Z"
        updated = {**gap, "phenomenon": interval}
        newer = replace(p, gap_digest=pin(updated))
        record = {**r.result, "forecast": True, "gap_digest": pin(updated)}
        view = show((newer, updated, review(newer, updated, record, r.evidence)))
        self.assertTrue(view["edges"][0]["review"]["forecast"])
        wrong = {**updated, "phenomenon": interval.replace("59.9", "59.1")}
        self.invalid((replace(newer, gap_digest=pin(wrong)), wrong, None))

    def test_partial_interval_and_evidence_cutoffs(self):
        p, gap, r = case()

        def at(phenomenon, **changes):
            newer = {**gap, "phenomenon": phenomenon}
            other = replace(p, gap_digest=pin(newer))
            result = {**r.result, "forecast": True, "gap_digest": pin(newer), **changes}
            return other, newer, review(other, newer, result, r.evidence)

        span = "urt:v1:interval:2026-12-26T11:59:59.1Z/2026-12-26T12:00:01Z"
        self.invalid(at(span))
        partial = at(span, state="partial", verdict="supported")
        self.assertEqual(show(partial)["status"], "NO_SUPPORTED_EDGE")
        self.invalid(at(span, state="partial", verdict="supported", prior_evidence=r.result["late_evidence"],
                        late_evidence=[]))
        self.invalid(at(instant(NOW + 1)))
        self.invalid(at(instant(NOW + 1), state="partial", verdict="refuted"))
        same = {**gap, "recorded_at": AS_OF}
        changed = replace(p, gap_digest=pin(same))
        result = {**r.result, "gap_digest": pin(same)}
        self.invalid((changed, same, review(changed, same, result, r.evidence)))

    def test_gap_projection_does_not_accept_untyped_context(self):
        p, gap, _ = case()
        for change in ({"conditions": {"executor": True}}, {"region": ["x"]}, {"region": {"x": ["1"]}},
                       {"previous": pin("other")}, {"revision": 2}, {"property": "unknown property"}):
            broken = {**gap, **change}
            self.invalid((replace(p, gap_digest=pin(broken)), broken, None))


if __name__ == "__main__":
    unittest.main()
