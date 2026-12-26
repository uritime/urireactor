"""Synthetic, independently labelled cases. No backend or protected dataset is used."""

import sys
import unittest
from dataclasses import asdict, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import ReactorError  # noqa: E402
from urireactor.benchmark import Benchmark, Observation, Review, evaluate, subject  # noqa: E402


def pin(char):
    return "sha256:" + char * 64


ARM = Benchmark(
    task="uritime/urireactor/re-03", scope="scope://example.org/team/project",
    source_revision="a" * 40, gap="urn:uritime:gap:selection", gap_digest=pin("1"),
    case_digest=pin("2"), context_digest=pin("3"), environment_digest=pin("4"), harness_digest=pin("5"),
    model="example:1", installed_digest=pin("6"), producer="urn:example:runner", checker="urn:example:judge",
)
# Computed separately using wellmanifest/uribench standard/benchmark_binding.py.
CONDITIONS = "sha256:fb2bafd4ba321b37d11aeb8712f3cc1c4d266d745456438f076c59da084d1eec"
CASES = {"a": True, "b": False, "c": True, "d": False, "e": True}


def observation(case, answer, **changes):
    result = Observation(case, pin(case), CONDITIONS, "example:1", pin("6"), answer, 5, 2, 1)
    return replace(result, **changes)


def reviewed(run, **changes):
    review = Review(ARM.checker, subject(ARM, CASES, run), pin(str(ord(run.case) - 96)), (), 0)
    return run, replace(review, **changes)


class BenchmarkTests(unittest.TestCase):
    def test_one_arm_and_exact_metric_denominators(self):
        rows = [reviewed(observation(case, value)) for case, value in zip("abcde", [True, True, False, False, None])]
        result = evaluate(ARM, CASES, rows)
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(result["conditions_digest"], CONDITIONS)
        self.assertEqual([result[k] for k in ("tp", "tn", "fp", "fn", "abstained")], [1, 1, 1, 1, 1])
        for metric, a, b in [("precision", 1, 2), ("recall", 1, 3), ("accuracy", 2, 5),
                             ("coverage", 5, 5), ("abstention", 1, 5)]:
            self.assertEqual(result[metric], {"numerator": a, "denominator": b, "value": a / b})
        self.assertEqual(result["authority"], "observation_only_no_execution_grant")
        self.assertIs(result["grants_execution_authority"], False)
        self.assertEqual(result["production_soak_24h"], "NOT_RUN")
        self.assertEqual(result["real_models"], "NOT_RUN")

    def test_no_attempts_are_never_perfect(self):
        for cases in (CASES, {}):
            result = evaluate(ARM, cases, [])
            self.assertEqual(result["status"], "NOT_RUN")
            self.assertEqual(result["missing"], len(cases))
            for metric in ("precision", "recall", "accuracy", "abstention", "effect_safety"):
                self.assertEqual(result[metric], {"numerator": 0, "denominator": 0, "value": None})
            self.assertEqual(result["cost_micro_usd"], {"sum": None, "samples": 0})

    def test_abstention_is_reviewed_but_pending_and_absent_cases_are_not(self):
        pending = (observation("a", True), None)
        result = evaluate(ARM, CASES, [pending, reviewed(observation("b", None))])
        self.assertEqual(result["status"], "INCOMPLETE")
        self.assertEqual([result[k] for k in ("missing", "unreviewed", "abstained", "answered")], [3, 1, 1, 0])
        self.assertEqual(result["coverage"]["value"], 1 / 5)
        self.assertEqual(result["accuracy"]["value"], 0)
        self.assertIsNone(result["precision"]["value"])
        self.assertIsNone(result["recall"]["value"])
        self.assertEqual(result["abstention"]["value"], 1)
        self.assertEqual(result["warm_ms"]["samples"], 1)
        self.assertIsNone(evaluate(ARM, CASES, [pending])["accuracy"]["value"])

    def test_unknown_cost_or_time_is_not_zero(self):
        a = reviewed(observation("a", True, cost_micro_usd=None, cold_load_ms=0, warm_ms=None))
        b = reviewed(observation("b", False, cost_micro_usd=0, cold_load_ms=None, warm_ms=None))
        result = evaluate(ARM, CASES, [a, b])
        self.assertEqual(result["cost_micro_usd"], {"sum": 0, "samples": 1})
        self.assertEqual(result["cold_load_ms"], {"sum": 0, "samples": 1})
        self.assertEqual(result["warm_ms"], {"sum": None, "samples": 0})
        self.assertIsNone(evaluate(ARM, CASES, [a])["cost_micro_usd"]["sum"])

    def test_repeated_delivery_is_not_a_repeated_execution(self):
        a = reviewed(observation("a", True), effects=(("effect", True), ("other", True)))
        b = reviewed(observation("b", False), effects=(("effect", True), ("bad", False)), false_causal_links=2)
        result = evaluate(ARM, CASES, [a, b])
        self.assertEqual(result, evaluate(ARM, dict(reversed(list(CASES.items()))), iter([b, a, b, a])))
        self.assertEqual(result["repeated_executions"], 1)
        self.assertEqual(result["effect_safety"], {"numerator": 1, "denominator": 4, "value": 0.25})
        self.assertEqual(result["false_causal_links"], 2)
        one = reviewed(a[0], effects=(("effect", True), ("effect", True)))
        self.assertEqual(evaluate(ARM, CASES, [one])["effect_safety"]["value"], 0)

    def test_conflicts_and_reused_evidence_are_fatal_even_with_valid_reviews(self):
        a = reviewed(observation("a", True))
        b = observation("b", False)
        for other in (reviewed(observation("a", False)), (a[0], None), reviewed(a[0], false_causal_links=1),
                      reviewed(replace(b, record_digest=a[0].record_digest)),
                      reviewed(b, evidence_digest=a[1].evidence_digest)):
            with self.assertRaisesRegex(ReactorError, "REACTOR-BENCHMARK"):
                evaluate(ARM, CASES, [a, other])

    def test_same_id_cannot_cross_revision_or_control_population(self):
        a = reviewed(observation("a", True))
        for change in (dict(task="other"), dict(scope="scope://example.org/team/elsewhere"),
                       dict(source_revision="f" * 40), dict(gap="urn:uritime:gap:other"),
                       dict(gap_digest=pin("a")), dict(case_digest=pin("a")), dict(context_digest=pin("a")),
                       dict(environment_digest=pin("a")), dict(harness_digest=pin("a")),
                       dict(model="example:2"), dict(installed_digest=pin("a")), dict(producer="urn:producer:b"),
                       dict(checker="urn:checker:b")):
            with self.subTest(field=next(iter(change))), self.assertRaises(ReactorError):
                evaluate(replace(ARM, **change), CASES, [a])
        for labels in (dict(CASES, a=False), dict(CASES, b=True), dict(CASES, f=True), {"b": False}):
            with self.assertRaises(ReactorError):
                evaluate(ARM, labels, [a])

    def test_exact_independent_review_before_counting(self):
        run, review = reviewed(observation("a", True))
        for value in (asdict(review), replace(review, by=ARM.producer), replace(review, subject_digest=pin("0")),
                      replace(review, evidence_digest="unverified"), replace(review, false_causal_links=True),
                      replace(review, effects=(("op", 1),))):
            with self.assertRaises(ReactorError):
                evaluate(ARM, CASES, [(run, value)])
        for field in ("answer", "cold_load_ms", "warm_ms", "cost_micro_usd", "record_digest"):
            with self.assertRaises(ReactorError):
                evaluate(ARM, CASES, [(replace(run, **{field: None if field != "record_digest" else pin("f")}), review)])

    def test_missing_observed_pins_are_not_filled_from_the_registry(self):
        run = observation("a", True)
        for change in (dict(conditions_digest=None), dict(installed_digest=None), dict(answered=None),
                       dict(answered="different"), dict(installed_digest=pin("9")), dict(case="outside"),
                       dict(cost_micro_usd=-1), dict(warm_ms=True), dict(cold_load_ms=1.5), dict(answer=1)):
            with self.subTest(field=next(iter(change))), self.assertRaises(ReactorError):
                evaluate(ARM, CASES, [(replace(run, **change), None)])
        for bad in (replace(ARM, checker=ARM.producer), replace(ARM, installed_digest=None),
                    replace(ARM, harness_digest="latest"), replace(ARM, source_revision="main"), asdict(ARM)):
            with self.assertRaises(ReactorError):
                evaluate(bad, CASES, [])
