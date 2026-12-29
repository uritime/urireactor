# SPDX-License-Identifier: Apache-2.0
"""Synthetic tests for R3 benchmark arm comparability and R4 continuity soak verifiers."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.benchmark import Benchmark, Observation, Review, evaluate, subject
from urireactor.soak_comparability import (
    HOURS_US,
    OBSERVATION_ONLY_AUTHORITY,
    R3_SCHEMA,
    R4_SCHEMA,
    BenchmarkArmReport,
    ObserverContinuity,
    compare_benchmark_arms,
    qualify_continuity_soak,
)


def _pin(ch: str) -> str:
    return "sha256:" + ch * 64


CASES = {"a": True, "b": False, "c": True, "d": False}


def _arm(model: str, *, installed_char: str = "6", task: str = "uritime/urireactor/re-03",
         case_char: str = "2", producer: str = "urn:example:runner",
         checker: str = "urn:example:judge") -> Benchmark:
    return Benchmark(
        task=task, scope="scope://example.org/team/project",
        source_revision="a" * 40, gap="urn:uritime:gap:selection", gap_digest=_pin("1"),
        case_digest=_pin(case_char), context_digest=_pin("3"),
        environment_digest=_pin("4"), harness_digest=_pin("5"),
        model=model, installed_digest=_pin(installed_char),
        producer=producer, checker=checker,
    )


def _build_report(
    arm: Benchmark,
    answers: dict[str, bool | None],
    *,
    cold_load_ms: int = 10,
    warm_ms: int = 5,
    cost_micro_usd: int = 100,
    effects: tuple[tuple[str, bool], ...] = (),
    false_causal_links: int = 0,
    cases: dict[str, bool] = CASES,
    reviewed: bool = True,
) -> dict:
    # Derive conditions_digest from an empty evaluate() call to reuse benchmark.py's exact pin.
    conditions_digest = evaluate(arm, cases, [])["conditions_digest"]
    pairs = []
    for idx, (case_id, answer) in enumerate(answers.items(), start=1):
        rec_char = f"{idx:x}"
        run = Observation(
            case_id, _pin(rec_char), conditions_digest,
            arm.model, arm.installed_digest, answer,
            cold_load_ms, warm_ms, cost_micro_usd,
        )
        rev = (
            Review(
                arm.checker, subject(arm, cases, run), _pin(f"{idx + 8:x}"),
                effects if idx == 1 else (),
                false_causal_links if idx == 1 else 0,
            )
            if reviewed else None
        )
        pairs.append((run, rev))
    return evaluate(arm, cases, pairs)


def _history(**overrides) -> dict:
    base = {
        "authority": False,
        "execution_allowed": False,
        "state": "CURRENT",
        "elapsed_us": 24 * HOURS_US,
        "requested_slots": 96,
        "complete_slots": 96,
        "incomplete_slots": 0,
        "unsuccessful_slots": 0,
        "absent_slots": 0,
        "before_baseline": 0,
        "slots_with_unread_projects": 0,
        "slots_with_activity_errors": 0,
        "late_commits": 0,
        "late_observations": 0,
    }
    base.update(overrides)
    return base


class ComparabilityAndSoakTests(unittest.TestCase):
    def _assert_hold(self, receipt: dict) -> None:
        self.assertEqual(receipt["authority"], OBSERVATION_ONLY_AUTHORITY)
        self.assertIs(receipt["grants_execution_authority"], False)
        self.assertIs(receipt["execution_allowed"], False)
        self.assertIs(receipt["acceptance_granted"], False)
        self.assertEqual(receipt["production_gate"], "HOLD")

    def test_r3_ranks_safety_and_quality_over_cost_and_never_speed(self):
        # Fast but inaccurate / unsafe arm.
        arm_unsafe = _arm("fast-unsafe", installed_char="7")
        rep_unsafe = _build_report(
            arm_unsafe, {"a": True, "b": False, "c": True, "d": False},
            cold_load_ms=1, warm_ms=1, cost_micro_usd=1, false_causal_links=1,
        )
        # Slow, safe, 100% accurate, higher cost.
        arm_best = _arm("slow-best", installed_char="8")
        rep_best = _build_report(
            arm_best, {"a": True, "b": False, "c": True, "d": False},
            cold_load_ms=5000, warm_ms=900, cost_micro_usd=500,
        )
        # Equal quality, lower cost beats higher cost despite being slower.
        arm_cheaper = _arm("slow-cheaper", installed_char="9")
        rep_cheaper = _build_report(
            arm_cheaper, {"a": True, "b": False, "c": True, "d": False},
            cold_load_ms=9000, warm_ms=1500, cost_micro_usd=200,
        )
        arms = (
            BenchmarkArmReport("unsafe", arm_unsafe, rep_unsafe),
            BenchmarkArmReport("best", arm_best, rep_best),
            BenchmarkArmReport("cheaper", arm_cheaper, rep_cheaper),
        )
        result = compare_benchmark_arms(arms)
        self.assertEqual(result["schema"], R3_SCHEMA)
        self.assertTrue(result["comparable"])
        self.assertEqual(result["status"], "COMPARED")
        self.assertEqual(result["real_models"], "NOT_RUN")
        self.assertEqual([r["arm_label"] for r in result["ranking"]], ["cheaper", "best", "unsafe"])
        self._assert_hold(result)

        # Input order invariance.
        reversed_result = compare_benchmark_arms(tuple(reversed(arms)))
        self.assertEqual(result["ranking"], reversed_result["ranking"])
        self.assertEqual(result["comparison_digest"], reversed_result["comparison_digest"])

    def test_r3_rejects_incomparable_and_invalid_arms(self):
        arm_a = _arm("model-a", installed_char="6")
        rep_a = _build_report(arm_a, CASES)

        # Empty arms.
        empty = compare_benchmark_arms(())
        self.assertEqual(empty["status"], "INCOMPARABLE")
        self.assertIn("empty_arms", empty["findings"])

        # Incomparable conditions_digest.
        arm_diff_cases = _arm("model-b", installed_char="7", case_char="f")
        rep_diff = _build_report(arm_diff_cases, CASES)
        mixed = compare_benchmark_arms((
            BenchmarkArmReport("a", arm_a, rep_a),
            BenchmarkArmReport("b", arm_diff_cases, rep_diff),
        ))
        self.assertFalse(mixed["comparable"])
        self.assertIn("incomparable_conditions:b", mixed["findings"])

        # Task mismatch.
        arm_diff_task = _arm("model-c", installed_char="8", task="uritime/urireactor/other")
        rep_task = _build_report(arm_diff_task, CASES)
        task_err = compare_benchmark_arms((
            BenchmarkArmReport("a", arm_a, rep_a),
            BenchmarkArmReport("c", arm_diff_task, rep_task),
        ))
        self.assertIn("task_mismatch:c", task_err["findings"])

        # Expected population mismatch.
        small_cases = {"a": True, "b": False}
        rep_small = _build_report(arm_a, small_cases, cases=small_cases)
        pop_err = compare_benchmark_arms((
            BenchmarkArmReport("a", arm_a, rep_a),
            BenchmarkArmReport("s", arm_a, rep_small),
        ))
        self.assertIn("expected_population_mismatch:s", pop_err["findings"])

        # Tampered conditions_digest.
        tampered = dict(rep_a, conditions_digest=_pin("0"))
        tamp_err = compare_benchmark_arms((BenchmarkArmReport("a", arm_a, tampered),))
        self.assertIn("conditions_digest_mismatch:a", tamp_err["findings"])

        # Duplicate label & duplicate arm_digest.
        dup_label = compare_benchmark_arms((
            BenchmarkArmReport("a", arm_a, rep_a),
            BenchmarkArmReport("a", arm_a, rep_a),
        ))
        self.assertIn("duplicate_arm_label:a", dup_label["findings"])
        self.assertIn("duplicate_arm_digest:a", dup_label["findings"])

        # Self-attestation & authority violation.
        self_arm = replace(arm_a, checker=arm_a.producer)
        auth_rep = dict(rep_a, grants_execution_authority=True)
        bad = compare_benchmark_arms((BenchmarkArmReport("x", self_arm, auth_rep),))
        self.assertIn("self_attestation_forbidden:x", bad["findings"])
        self.assertIn("authority_violation:x", bad["findings"])

    def test_r3_excludes_incomplete_and_not_run_arms(self):
        arm_a = _arm("model-a", installed_char="6")
        arm_b = _arm("model-b", installed_char="7")
        rep_empty = evaluate(arm_a, CASES, [])
        rep_partial = _build_report(arm_b, {"a": True, "b": False})
        result = compare_benchmark_arms((
            BenchmarkArmReport("empty", arm_a, rep_empty),
            BenchmarkArmReport("partial", arm_b, rep_partial),
        ))
        self.assertTrue(result["comparable"])
        self.assertEqual(result["status"], "NO_ELIGIBLE_ARMS")
        self.assertEqual(result["eligible_count"], 0)
        self.assertEqual(len(result["excluded"]), 2)
        self._assert_hold(result)

    def test_r3_type_errors(self):
        with self.assertRaises(TypeError):
            compare_benchmark_arms([])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            compare_benchmark_arms((), require_complete=1)  # type: ignore[arg-type]

    def test_r4_reactor_57_21h_clean_is_incomplete_duration(self):
        obs = ObserverContinuity(164, 164, 21.63, 30.0)
        res = qualify_continuity_soak(
            _history(elapsed_us=21 * HOURS_US, requested_slots=85, complete_slots=85),
            target_hours=24,
            observer=obs,
            producer_actor="urn:urireactor:monitor",
            verifier_actor="urn:uritime:validator",
        )
        self.assertEqual(res["schema"], R4_SCHEMA)
        self.assertEqual(res["status"], "INCOMPLETE_DURATION")
        self.assertTrue(res["clean_window"])
        self.assertFalse(res["meets_target_duration"])
        self.assertFalse(res["qualified"])
        self.assertIn("duration_below_target", res["findings"])
        self._assert_hold(res)

    def test_r4_clean_24h_qualified_observation_still_hold(self):
        obs = ObserverContinuity(192, 192, 18.5, 30.0)
        res = qualify_continuity_soak(
            _history(),
            target_hours=24,
            observer=obs,
            producer_actor="urn:urireactor:monitor",
            verifier_actor="urn:uritime:validator",
        )
        self.assertEqual(res["status"], "QUALIFIED_OBSERVATION")
        self.assertTrue(res["qualified"])
        self.assertTrue(res["clean_window"])
        self.assertTrue(res["meets_target_duration"])
        self._assert_hold(res)

    def test_r4_verifier_and_authority_boundaries(self):
        missing = qualify_continuity_soak(_history(), producer_actor="urn:monitor")
        self.assertEqual(missing["status"], "UNKNOWN")
        self.assertIn("missing_independent_verifier", missing["findings"])

        same = qualify_continuity_soak(
            _history(), producer_actor="urn:same", verifier_actor="urn:same",
        )
        self.assertEqual(same["status"], "REJECTED")
        self.assertIn("self_attestation_forbidden", same["findings"])

        auth = qualify_continuity_soak(
            _history(execution_allowed=True), verifier_actor="urn:validator",
        )
        self.assertEqual(auth["status"], "REJECTED")
        self.assertIn("authority_violation", auth["findings"])

    def test_r4_degraded_windows_and_observer_failures(self):
        cases = (
            (_history(state="DEGRADED"), None, "history_state:DEGRADED"),
            (_history(state="STALE"), None, "history_state:STALE"),
            (_history(slots_with_unread_projects=1), None, "nonzero_slots_with_unread_projects"),
            (_history(slots_with_activity_errors=2), None, "nonzero_slots_with_activity_errors"),
            (_history(late_commits=1), None, "nonzero_late_commits"),
            (_history(late_observations=1), None, "nonzero_late_observations"),
            (_history(absent_slots=1), None, "nonzero_absent_slots"),
            (_history(), ObserverContinuity(164, 163, 20.0, 30.0), "observer_reaction_gap"),
            (_history(), ObserverContinuity(164, 164, 31.0, 30.0), "p95_latency_exceeded"),
        )
        for hist, obs, expected_finding in cases:
            with self.subTest(expected=expected_finding):
                res = qualify_continuity_soak(hist, observer=obs, verifier_actor="urn:validator")
                self.assertEqual(res["status"], "DEGRADED")
                self.assertFalse(res["clean_window"])
                self.assertFalse(res["qualified"])
                self.assertIn(expected_finding, res["findings"])

    def test_r4_strict_bool_and_nonfinite_rejection(self):
        bool_hist = qualify_continuity_soak(_history(elapsed_us=True), verifier_actor="urn:validator")
        self.assertEqual(bool_hist["status"], "REJECTED")
        self.assertIn("invalid_history_fields", bool_hist["findings"])

        with self.assertRaises(ValueError):
            qualify_continuity_soak(_history(), target_hours=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            qualify_continuity_soak(_history(), observer=ObserverContinuity(10, True, 1.0, 2.0))  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            qualify_continuity_soak(_history(), observer=ObserverContinuity(10, 10, float("nan"), 2.0))
        with self.assertRaises(ValueError):
            qualify_continuity_soak(_history(), observer=ObserverContinuity(10, 10, 1.0, float("inf")))


if __name__ == "__main__":
    unittest.main()
