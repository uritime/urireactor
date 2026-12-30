# SPDX-License-Identifier: Apache-2.0
"""Pure stdlib unit tests for G24 Stage 3 PR Flow Cohort Retrospective."""

from __future__ import annotations

import unittest

from urireactor.pr_flow_health import project_pr_flow_health
from urireactor.pr_flow_retrospective import (
    PR_FLOW_RETROSPECTIVE_SCHEMA,
    evaluate_pr_flow_retrospective,
)

_REV_A = "a" * 40
_REV_B = "b" * 40
_DIGEST_OK = "sha256:" + ("c" * 64)


def _queued_obs(
    repo: str,
    pr_ref: int,
    *,
    queued_at: str,
    observed_at: str,
    head: str = _REV_A,
    source_identity: str = "github-actions:ci",
) -> dict:
    return {
        "repository": repo,
        "pr_reference": pr_ref,
        "observed_at": observed_at,
        "queued_at": queued_at,
        "source_identity": source_identity,
        "head_revision": head,
        "check_status": "QUEUED",
        "review_status": "REVIEW_PENDING",
    }


def _validator_merged_obs(
    repo: str,
    pr_ref: int,
    *,
    queued_at: str,
    started_at: str,
    review_requested_at: str,
    reviewed_at: str,
    merged_at: str,
    observed_at: str,
    head: str = _REV_A,
) -> dict:
    return {
        "repository": repo,
        "pr_reference": pr_ref,
        "observed_at": observed_at,
        "queued_at": queued_at,
        "started_at": started_at,
        "review_requested_at": review_requested_at,
        "reviewed_at": reviewed_at,
        "merged_at": merged_at,
        "merged_by": "ifuri-validator-agent[bot]",
        "source_identity": "github-validator:app",
        "head_revision": head,
        "check_status": "SUCCESS",
        "review_status": "APPROVED",
        "pr_state": "MERGED",
        "merge_provenance": "autonomous-validator-proof",
        "evidence_reference": f"receipt:github-pr:{repo}:{pr_ref}",
    }


def _manual_merged_obs(repo: str, pr_ref: int, *, observed_at: str, head: str = _REV_B) -> dict:
    return {
        "repository": repo,
        "pr_reference": pr_ref,
        "observed_at": observed_at,
        "merged_at": observed_at,
        "merged_by": "owner-human",
        "source_identity": "github-human:owner",
        "head_revision": head,
        "check_status": "SUCCESS",
        "review_status": "MERGED_SOURCE",
        "pr_state": "MERGED",
        "merge_provenance": "manual-owner-override",
    }


class PrFlowRetrospectiveTests(unittest.TestCase):
    def test_exact_match_derives_baseline_thresholds_and_is_deterministic(self) -> None:
        base = project_pr_flow_health(
            [
                _validator_merged_obs(
                    "uritime/urireactor",
                    149,
                    queued_at="2026-12-30T10:00:00Z",
                    started_at="2026-12-30T10:01:00Z",
                    review_requested_at="2026-12-30T10:01:00Z",
                    reviewed_at="2026-12-30T10:03:00Z",
                    merged_at="2026-12-30T10:03:30Z",
                    observed_at="2026-12-30T10:04:00Z",
                )
            ],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-g24-a",
        )
        cand = project_pr_flow_health(
            [
                _validator_merged_obs(
                    "uritime/urireactor",
                    149,
                    queued_at="2026-12-30T11:00:00Z",
                    started_at="2026-12-30T11:02:00Z",
                    review_requested_at="2026-12-30T11:02:00Z",
                    reviewed_at="2026-12-30T11:04:00Z",
                    merged_at="2026-12-30T11:04:30Z",
                    observed_at="2026-12-30T11:05:00Z",
                )
            ],
            as_of="2026-12-30T11:06:00Z",
            cohort_id="cohort-g24-a",
        )
        r1 = evaluate_pr_flow_retrospective(base, cand, wait_threshold_multiplier=1.5)
        r2 = evaluate_pr_flow_retrospective(base, cand, wait_threshold_multiplier=1.5)
        self.assertEqual(r1, r2)
        self.assertEqual(r1["schema"], PR_FLOW_RETROSPECTIVE_SCHEMA)
        self.assertTrue(r1["valid"])
        self.assertEqual(r1["status"], "HOLD")
        self.assertEqual(r1["comparability"], "EXACT_MATCH")
        self.assertEqual(r1["cohort_match"]["matched_keys"], ["uritime/urireactor#149"])
        wt = r1["wait_thresholds"]
        self.assertEqual(wt["threshold_status"], "DERIVED_FROM_BASELINE")
        self.assertEqual(wt["baseline_queued_p50_seconds"], 60.0)
        self.assertEqual(wt["derived_queued_threshold_seconds"], 90.0)
        self.assertEqual(wt["exceeding_queued_threshold"], ["uritime/urireactor#149"])
        self.assertEqual(wt["exceeding_review_wait_threshold"], [])
        self.assertIs(r1["acceptance_granted"], False)
        self.assertEqual(r1["production_gate"], "HOLD")

    def test_partial_match_and_cohort_window_only(self) -> None:
        base = project_pr_flow_health(
            [
                _queued_obs(
                    "uritime/urireactor",
                    10,
                    queued_at="2026-12-30T10:00:00Z",
                    observed_at="2026-12-30T10:01:00Z",
                ),
                _queued_obs(
                    "uritime/urireactor",
                    11,
                    queued_at="2026-12-30T10:00:00Z",
                    observed_at="2026-12-30T10:02:00Z",
                ),
            ],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-g24-b",
        )
        cand_partial = project_pr_flow_health(
            [
                _queued_obs(
                    "uritime/urireactor",
                    10,
                    queued_at="2026-12-30T11:00:00Z",
                    observed_at="2026-12-30T11:01:00Z",
                ),
                _queued_obs(
                    "uritime/urireactor",
                    12,
                    queued_at="2026-12-30T11:00:00Z",
                    observed_at="2026-12-30T11:01:00Z",
                ),
            ],
            as_of="2026-12-30T11:05:00Z",
            cohort_id="cohort-g24-b",
        )
        res_partial = evaluate_pr_flow_retrospective(base, cand_partial)
        self.assertEqual(res_partial["comparability"], "PARTIAL_MATCH")
        self.assertEqual(res_partial["cohort_match"]["baseline_only_count"], 1)
        self.assertEqual(res_partial["cohort_match"]["candidate_only_count"], 1)

        cand_disjoint = project_pr_flow_health(
            [
                _queued_obs(
                    "uritime/urireactor",
                    99,
                    queued_at="2026-12-30T11:00:00Z",
                    observed_at="2026-12-30T11:01:00Z",
                )
            ],
            as_of="2026-12-30T11:05:00Z",
            cohort_id="cohort-g24-b",
        )
        res_disjoint = evaluate_pr_flow_retrospective(base, cand_disjoint)
        self.assertEqual(res_disjoint["comparability"], "COHORT_WINDOW_ONLY")
        self.assertEqual(res_disjoint["cohort_match"]["matched_keys"], [])

    def test_missing_baseline_latencies_never_invent_thresholds(self) -> None:
        base = project_pr_flow_health(
            [_manual_merged_obs("subactor/twin-bench", 5, observed_at="2026-12-30T10:00:00Z")],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-no-lat",
        )
        cand = project_pr_flow_health(
            [
                _queued_obs(
                    "subactor/twin-bench",
                    6,
                    queued_at="2026-12-30T11:00:00Z",
                    observed_at="2026-12-30T11:10:00Z",
                )
            ],
            as_of="2026-12-30T11:15:00Z",
            cohort_id="cohort-no-lat",
        )
        res = evaluate_pr_flow_retrospective(base, cand)
        self.assertTrue(res["valid"])
        self.assertEqual(res["wait_thresholds"]["threshold_status"], "BASELINE_NOT_MEASURED")
        self.assertIsNone(res["wait_thresholds"]["derived_queued_threshold_seconds"])
        self.assertIsNone(res["wait_thresholds"]["derived_review_wait_threshold_seconds"])

    def test_non_comparable_cohorts_and_inverted_windows(self) -> None:
        obs = [
            _queued_obs(
                "uritime/urireactor",
                1,
                queued_at="2026-12-30T10:00:00Z",
                observed_at="2026-12-30T10:01:00Z",
            )
        ]
        r_no_cohort = project_pr_flow_health(obs, as_of="2026-12-30T10:05:00Z")
        r_a = project_pr_flow_health(obs, as_of="2026-12-30T10:05:00Z", cohort_id="a")
        r_b = project_pr_flow_health(obs, as_of="2026-12-30T11:05:00Z", cohort_id="b")
        r_a_early = project_pr_flow_health(obs, as_of="2026-12-30T09:00:00Z", cohort_id="a")

        res_missing = evaluate_pr_flow_retrospective(r_no_cohort, r_a)
        self.assertEqual(res_missing["comparability"], "NOT_COMPARABLE")
        self.assertIn("MISSING_COHORT_ID", res_missing["findings"])
        self.assertIsNone(res_missing["wait_thresholds"]["derived_queued_threshold_seconds"])

        res_mismatch = evaluate_pr_flow_retrospective(r_a, r_b)
        self.assertEqual(res_mismatch["comparability"], "NOT_COMPARABLE")
        self.assertIn("COHORT_MISMATCH", res_mismatch["findings"])

        res_inverted = evaluate_pr_flow_retrospective(r_a, r_a_early)
        self.assertEqual(res_inverted["comparability"], "NOT_COMPARABLE")
        self.assertIn("INVERTED_RETROSPECTIVE_WINDOW", res_inverted["findings"])

    def test_labels_rework_and_missing_telemetry_separation(self) -> None:
        base = project_pr_flow_health(
            [_manual_merged_obs("uritime/urireactor", 1, observed_at="2026-12-30T10:00:00Z")],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-tel",
        )
        cand = project_pr_flow_health(
            [
                _manual_merged_obs("uritime/urireactor", 1, observed_at="2026-12-30T11:00:00Z"),
                _manual_merged_obs("uritime/urireactor", 2, observed_at="2026-12-30T11:00:00Z"),
            ],
            as_of="2026-12-30T11:05:00Z",
            cohort_id="cohort-tel",
        )
        res_omitted = evaluate_pr_flow_retrospective(base, cand)
        self.assertEqual(res_omitted["labels"]["label_status"], "UNKNOWN")
        self.assertEqual(res_omitted["rework"]["rework_status"], "UNKNOWN")
        self.assertIsNone(res_omitted["rework"]["rework_rate"])

        res_populated = evaluate_pr_flow_retrospective(
            base,
            cand,
            independent_labels=[
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 1,
                    "label_actor": "reviewer:independent",
                    "label": "valid_queue_wait",
                    "evidence_reference": "urn:evidence:label:1",
                },
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 2,
                    "label_actor": "owner-human",
                    "label": "self_approved",
                    "evidence_reference": "urn:evidence:label:2",
                },
            ],
            rework_records=[
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 1,
                    "rework_kind": "ci_retry",
                    "observed_at": "2026-12-30T11:02:00Z",
                }
            ],
        )
        self.assertIn("SELF_LABEL_REJECTED", res_populated["findings"])
        self.assertEqual(res_populated["labels"]["label_status"], "RECORDED")
        self.assertEqual(res_populated["labels"]["independent_label_count"], 1)
        self.assertEqual(res_populated["labels"]["rejected_label_count"], 1)
        self.assertEqual(res_populated["labels"]["labeled_pr_count"], 1)
        self.assertEqual(res_populated["labels"]["unlabeled_pr_count"], 1)
        self.assertEqual(res_populated["rework"]["rework_status"], "MEASURED")
        self.assertEqual(res_populated["rework"]["rework_event_count"], 1)
        self.assertEqual(res_populated["rework"]["reworked_pr_count"], 1)
        self.assertEqual(res_populated["rework"]["rework_rate"], 0.5)
        self.assertEqual(res_populated["rework"]["by_kind"], {"ci_retry": 1})

    def test_formal_acceptance_never_inferred_from_merge_or_self_review(self) -> None:
        base = project_pr_flow_health(
            [_manual_merged_obs("uritime/urireactor", 50, observed_at="2026-12-30T10:00:00Z")],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-acc",
        )
        cand = project_pr_flow_health(
            [
                _manual_merged_obs("uritime/urireactor", 50, observed_at="2026-12-30T11:00:00Z", head=_REV_B),
                _validator_merged_obs(
                    "uritime/urireactor",
                    51,
                    queued_at="2026-12-30T11:00:00Z",
                    started_at="2026-12-30T11:01:00Z",
                    review_requested_at="2026-12-30T11:01:00Z",
                    reviewed_at="2026-12-30T11:02:00Z",
                    merged_at="2026-12-30T11:02:30Z",
                    observed_at="2026-12-30T11:03:00Z",
                    head=_REV_A,
                ),
            ],
            as_of="2026-12-30T11:05:00Z",
            cohort_id="cohort-acc",
        )
        res_none = evaluate_pr_flow_retrospective(base, cand)
        fa = res_none["formal_acceptance"]
        self.assertEqual(fa["formal_acceptance_status"], "NOT_RECORDED")
        self.assertEqual(fa["candidate_merged_source_count"], 1)
        self.assertEqual(fa["candidate_validator_merged_count"], 1)
        self.assertEqual(fa["formal_acceptance_count"], 0)
        self.assertIs(res_none["acceptance_granted"], False)

        res_mixed = evaluate_pr_flow_retrospective(
            base,
            cand,
            formal_acceptance_records=[
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 50,
                    "head_revision": _REV_B,
                    "reviewer_actor": "owner-human",
                    "accepted": True,
                    "attestation_digest": _DIGEST_OK,
                },
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 51,
                    "head_revision": _REV_B,
                    "reviewer_actor": "reviewer:ur01",
                    "accepted": True,
                    "attestation_digest": _DIGEST_OK,
                },
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 51,
                    "head_revision": _REV_A,
                    "reviewer_actor": "reviewer:ur01",
                    "accepted": True,
                    "attestation_digest": _DIGEST_OK,
                },
            ],
        )
        self.assertIn("SELF_ACCEPTANCE_REJECTED", res_mixed["findings"])
        self.assertIn("ACCEPTANCE_HEAD_MISMATCH", res_mixed["findings"])
        self.assertEqual(res_mixed["formal_acceptance"]["formal_acceptance_count"], 1)
        self.assertEqual(res_mixed["formal_acceptance"]["rejected_acceptance_count"], 2)
        self.assertEqual(
            res_mixed["formal_acceptance"]["formally_accepted_prs"], ["uritime/urireactor#51"]
        )
        self.assertIs(res_mixed["acceptance_granted"], False)
        self.assertEqual(res_mixed["production_gate"], "HOLD")

    def test_hygiene_and_authority_tampering_fail_closed(self) -> None:
        base = project_pr_flow_health(
            [_manual_merged_obs("uritime/urireactor", 1, observed_at="2026-12-30T10:00:00Z")],
            as_of="2026-12-30T10:05:00Z",
            cohort_id="cohort-sec",
        )
        cand = project_pr_flow_health(
            [_manual_merged_obs("uritime/urireactor", 1, observed_at="2026-12-30T11:00:00Z")],
            as_of="2026-12-30T11:05:00Z",
            cohort_id="cohort-sec",
        )
        bad_path = "/" + "ho" + "me/alice/secret.txt"
        res_hyg = evaluate_pr_flow_retrospective(
            base,
            cand,
            independent_labels=[
                {
                    "repository": "uritime/urireactor",
                    "pr_reference": 1,
                    "label_actor": "reviewer:independent",
                    "label": "note",
                    "evidence_reference": bad_path,
                }
            ],
        )
        self.assertFalse(res_hyg["valid"])
        self.assertEqual(res_hyg["comparability"], "NOT_COMPARABLE")
        self.assertIn("HYGIENE_VIOLATION", res_hyg["findings"])

        tampered = {**cand, "production_gate": "PASS"}
        res_tamp = evaluate_pr_flow_retrospective(base, tampered)
        self.assertFalse(res_tamp["valid"])
        self.assertEqual(res_tamp["comparability"], "NOT_COMPARABLE")
        self.assertIn("AUTHORITY_INVARIANT_VIOLATION", res_tamp["findings"])

    def test_approval_to_merge_only_cohort_derives_threshold_and_preserves_none_waits(self) -> None:
        base = project_pr_flow_health(
            [
                {
                    "repository": "subactor/a",
                    "pr_reference": 1,
                    "observed_at": "2026-12-30T11:40:00Z",
                    "source_identity": "github:api",
                    "head_revision": _REV_A,
                    "check_status": "PASSED",
                    "review_status": "APPROVED_VALIDATOR",
                    "validator_approved_at": "2026-12-30T11:35:00Z",
                    "merged_at": "2026-12-30T11:35:21Z",
                },
                {
                    "repository": "subactor/b",
                    "pr_reference": 2,
                    "observed_at": "2026-12-30T11:40:00Z",
                    "source_identity": "github:api",
                    "head_revision": _REV_A,
                    "check_status": "PASSED",
                    "review_status": "APPROVED_VALIDATOR",
                    "validator_approved_at": "2026-12-30T11:35:00Z",
                    "merged_at": "2026-12-30T11:35:25Z",
                },
                {
                    "repository": "subactor/c",
                    "pr_reference": 3,
                    "observed_at": "2026-12-30T11:40:00Z",
                    "source_identity": "github:api",
                    "head_revision": _REV_A,
                    "check_status": "PASSED",
                    "review_status": "APPROVED_VALIDATOR",
                    "validator_approved_at": "2026-12-30T11:35:00Z",
                    "merged_at": "2026-12-30T11:35:34Z",
                },
            ],
            as_of="2026-12-30T11:45:00Z",
            cohort_id="cohort-atm-only",
        )
        cand = project_pr_flow_health(
            [
                {
                    "repository": "subactor/a",
                    "pr_reference": 1,
                    "observed_at": "2026-12-30T12:00:00Z",
                    "source_identity": "github:api",
                    "head_revision": _REV_A,
                    "check_status": "PASSED",
                    "review_status": "APPROVED_VALIDATOR",
                    "validator_approved_at": "2026-12-30T11:35:00Z",
                    "merged_at": "2026-12-30T11:35:21Z",
                },
                {
                    "repository": "subactor/c",
                    "pr_reference": 3,
                    "observed_at": "2026-12-30T12:00:00Z",
                    "source_identity": "github:api",
                    "head_revision": _REV_A,
                    "check_status": "PASSED",
                    "review_status": "APPROVED_VALIDATOR",
                    "validator_approved_at": "2026-12-30T11:35:00Z",
                    "merged_at": "2026-12-30T11:35:34Z",
                },
            ],
            as_of="2026-12-30T12:05:00Z",
            cohort_id="cohort-atm-only",
        )
        res = evaluate_pr_flow_retrospective(base, cand, wait_threshold_multiplier=1.3)
        self.assertTrue(res["valid"])
        self.assertEqual(res["baseline_summary"]["approval_to_merge_sample_count"], 3)
        self.assertEqual(res["baseline_summary"]["approval_to_merge_p50_seconds"], 25.0)
        self.assertIsNone(res["baseline_summary"]["queued_p50_seconds"])
        self.assertIsNone(res["baseline_summary"]["review_wait_p50_seconds"])
        self.assertEqual(res["candidate_summary"]["approval_to_merge_sample_count"], 2)
        wt = res["wait_thresholds"]
        self.assertEqual(wt["threshold_status"], "DERIVED_FROM_BASELINE")
        self.assertEqual(wt["baseline_approval_to_merge_p50_seconds"], 25.0)
        self.assertEqual(wt["derived_approval_to_merge_threshold_seconds"], 32.5)
        self.assertEqual(wt["exceeding_approval_to_merge_threshold"], ["subactor/c#3"])
        self.assertIsNone(wt["derived_queued_threshold_seconds"])
        self.assertIsNone(wt["derived_review_wait_threshold_seconds"])

        # Fallback path on hygiene violation keeps the new keys with 0/None/[].
        hyg = evaluate_pr_flow_retrospective(
            base,
            cand,
            independent_labels=[{"evidence_reference": "/" + "ho" + "me/alice/x"}],
        )
        self.assertEqual(hyg["baseline_summary"]["approval_to_merge_sample_count"], 0)
        self.assertIsNone(hyg["baseline_summary"]["approval_to_merge_p50_seconds"])
        self.assertEqual(hyg["wait_thresholds"]["exceeding_approval_to_merge_threshold"], [])


if __name__ == "__main__":
    unittest.main()
