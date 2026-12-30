# SPDX-License-Identifier: Apache-2.0
"""Tests for read-only G24 PR Flow Health projection and Stage 4 interop."""

from __future__ import annotations

import unittest

from urireactor.pr_flow_health import (
    MERGE_PROVENANCE_VALUES,
    OBSERVED_STATES,
    PR_FLOW_HEALTH_SCHEMA,
    build_twin_graph_projection,
    build_uribus_evidence_entries,
    classify_pr_observation,
    project_pr_flow_health,
    render_pr_flow_health_markdown,
)

SHA_A = "a" * 40
SHA_B = "b" * 40
SHA_C = "c" * 40
AS_OF = "2026-12-30T11:45:00Z"


def _base_obs(**overrides):
    data = {
        "repository": "subactor/example",
        "pr_reference": 1,
        "observed_at": "2026-12-30T11:40:00Z",
        "source_identity": "github:api",
        "head_revision": SHA_A,
        "check_status": "SUCCESS",
        "review_status": "REVIEW_PENDING",
    }
    data.update(overrides)
    return data


class PrFlowHealthTests(unittest.TestCase):
    def test_all_eight_observed_states_and_provenance_separation(self) -> None:
        fixtures = [
            (_base_obs(pr_reference=1, check_status="QUEUED", review_status="UNKNOWN"), "QUEUED"),
            (_base_obs(pr_reference=2, check_status="RUNNING", review_status="UNKNOWN"), "RUNNING"),
            (
                _base_obs(
                    pr_reference=3,
                    check_status="SUCCESS",
                    check_runs=[{"name": "ci", "conclusion": "FAILURE"}],
                ),
                "FAILED",
            ),
            (
                _base_obs(pr_reference=4, check_status="SUCCESS", review_status="REVIEW_REQUIRED"),
                "REVIEW_PENDING",
            ),
            (_base_obs(pr_reference=5, owner_decision_required=True), "OWNER_DECISION"),
            (_base_obs(pr_reference=6, check_status="UNKNOWN", review_status="UNKNOWN"), "UNKNOWN"),
            (
                _base_obs(
                    repository="subactor/twin-bench",
                    pr_reference=5,
                    check_status="QUEUED",
                    review_status="UNKNOWN",
                    merged_at="2026-12-30T11:19:57Z",
                    merged_by="tom-sapletta-com",
                    merge_provenance="manual-owner-override",
                ),
                "MERGED_SOURCE",
            ),
            (
                _base_obs(
                    repository="uritime/urireactor",
                    pr_reference=147,
                    check_status="SUCCESS",
                    review_status="APPROVED",
                    merged_at="2026-12-30T11:37:40Z",
                    merged_by="app/ifuri-validator-agent",
                    merge_provenance="autonomous-validator-proof",
                    evidence_reference="review:6559585584",
                ),
                "ACCEPTED_INDEPENDENT",
            ),
        ]
        seen_states = set()
        for obs, expected in fixtures:
            entry = classify_pr_observation(obs)
            self.assertEqual(entry["state"], expected)
            self.assertEqual(entry["authority"], "advisory_only")
            self.assertIs(entry["grants_execution_authority"], False)
            self.assertIs(entry["acceptance_granted"], False)
            self.assertEqual(entry["production_gate"], "HOLD")
            seen_states.add(entry["state"])

        self.assertEqual(seen_states, set(OBSERVED_STATES))

    def test_autonomous_merge_without_evidence_stays_merged_source(self) -> None:
        entry = classify_pr_observation(
            _base_obs(
                check_status="SUCCESS",
                review_status="APPROVED",
                merged_at="2026-12-30T11:35:54Z",
                merge_provenance="autonomous-validator-proof",
                evidence_reference=None,
            )
        )
        self.assertEqual(entry["state"], "MERGED_SOURCE")

    def test_queue_is_distinct_from_failure_even_with_passing_checks(self) -> None:
        entry = classify_pr_observation(
            _base_obs(
                check_status="QUEUED",
                review_status="APPROVED",
                check_runs=[
                    {"name": "test", "conclusion": "SUCCESS"},
                    {"name": "governance / remote lifecycle", "conclusion": ""},
                ],
            )
        )
        self.assertEqual(entry["state"], "QUEUED")

    def test_latency_measurement_never_invents_or_allows_negative_values(self) -> None:
        measured = classify_pr_observation(
            _base_obs(
                check_status="QUEUED",
                queued_at="2026-12-30T11:30:00Z",
                observed_at="2026-12-30T11:40:00Z",
                review_requested_at="2026-12-30T11:35:00Z",
                reviewed_at="2026-12-30T11:38:00Z",
            )
        )
        self.assertEqual(measured["observed_queued_seconds"], 600.0)
        self.assertEqual(measured["review_wait_seconds"], 180.0)
        self.assertIsNone(measured["time_to_independent_acceptance_seconds"])

        missing = classify_pr_observation(_base_obs(check_status="QUEUED"))
        self.assertIsNone(missing["observed_queued_seconds"])
        self.assertIsNone(missing["review_wait_seconds"])

        negative = classify_pr_observation(
            _base_obs(
                check_status="QUEUED",
                queued_at="2026-12-30T11:50:00Z",
                observed_at="2026-12-30T11:40:00Z",
            )
        )
        self.assertIsNone(negative["observed_queued_seconds"])
        self.assertIn("NEGATIVE_QUEUED_DURATION", negative["findings"])

    def test_hygiene_rejects_host_paths_and_synthetic_credentials(self) -> None:
        bad_path = classify_pr_observation(
            _base_obs(evidence_reference="/ho" + "me/alice/secret-log.txt")
        )
        self.assertIs(bad_path["hygiene_rejected"], True)
        self.assertEqual(bad_path["state"], "UNKNOWN")
        self.assertIn("HYGIENE_VIOLATION", bad_path["findings"])

        bad_cred = classify_pr_observation(
            _base_obs(unknown_reason="gh" + "p_" + "A" * 24)
        )
        self.assertIs(bad_cred["hygiene_rejected"], True)
        self.assertIn("HYGIENE_VIOLATION", bad_cred["findings"])

        report = project_pr_flow_health(
            [_base_obs(), _base_obs(evidence_reference="/ho" + "me/bob/x")],
            as_of=AS_OF,
        )
        self.assertIs(report["valid"], False)
        self.assertEqual(report["summary"]["hygiene_rejected_count"], 1)

    def test_report_digest_is_order_independent_and_validates_as_of(self) -> None:
        obs_a = _base_obs(repository="subactor/b", pr_reference=2, head_revision=SHA_B)
        obs_b = _base_obs(repository="subactor/a", pr_reference=1, head_revision=SHA_A)
        r1 = project_pr_flow_health([obs_a, obs_b], as_of=AS_OF, snapshot_id="snap-1")
        r2 = project_pr_flow_health([obs_b, obs_a], as_of=AS_OF, snapshot_id="snap-1")
        self.assertEqual(r1["schema"], PR_FLOW_HEALTH_SCHEMA)
        self.assertIs(r1["valid"], True)
        self.assertEqual(r1["status"], "HOLD")
        self.assertEqual(r1["report_digest"], r2["report_digest"])
        self.assertEqual(set(r1["counts_by_provenance"].keys()), set(MERGE_PROVENANCE_VALUES))

        bad_as_of = project_pr_flow_health([obs_a], as_of="not-a-timestamp")
        self.assertIs(bad_as_of["valid"], False)
        self.assertIn("INVALID_AS_OF", bad_as_of["findings"])

    def test_twin_graph_uribus_projections_and_markdown_render(self) -> None:
        report = project_pr_flow_health(
            [
                _base_obs(
                    repository="subactor/coding-agent",
                    pr_reference=574,
                    check_status="QUEUED",
                    review_status="UNKNOWN",
                    merged_at="2026-12-30T11:20:03Z",
                    merge_provenance="manual-owner-override",
                    head_revision=SHA_A,
                ),
                _base_obs(
                    repository="subactor/twin-graph",
                    pr_reference=3,
                    check_status="SUCCESS",
                    review_status="APPROVED",
                    merged_at="2026-12-30T11:35:54Z",
                    merge_provenance="autonomous-validator-proof",
                    evidence_reference="review:6559500000",
                    head_revision=SHA_B,
                ),
                _base_obs(
                    repository="subactor/twin-graph",
                    pr_reference=4,
                    check_status="QUEUED",
                    review_status="REVIEW_REQUIRED",
                    queued_at="2026-12-30T10:52:47Z",
                    observed_at="2026-12-30T11:40:00Z",
                    head_revision=SHA_C,
                ),
                _base_obs(
                    repository="semcod/nxdo",
                    pr_reference=200,
                    check_status="FAILED",
                    review_status="UNKNOWN",
                    head_revision=SHA_A,
                ),
            ],
            as_of=AS_OF,
            snapshot_id="atlas-r682-test",
        )

        with self.assertRaises(ValueError):
            build_twin_graph_projection({"observations": []}, graph_id="g", revision="r1")

        tg = build_twin_graph_projection(report, graph_id="pr-flow", revision="r6.82")
        self.assertEqual(set(tg.keys()), {"graph", "snapshot"})
        ev = tg["snapshot"]["evidence"]
        self.assertEqual(ev["ev:subactor-coding-agent:574"], "UNKNOWN")
        self.assertEqual(ev["ev:subactor-twin-graph:3"], "PASS")
        self.assertEqual(ev["ev:subactor-twin-graph:4"], "UNKNOWN")
        self.assertEqual(ev["ev:semcod-nxdo:200"], "FAIL")

        entries = build_uribus_evidence_entries(report, scope="atlas-r682-g24")
        self.assertEqual(len(entries), 4)
        for rec in entries:
            self.assertTrue(rec["uri_namespace"].startswith("urn:pr-flow-health:"))
            self.assertTrue(rec["evidence_digest"].startswith("sha256:"))
            self.assertNotEqual(rec["qualification_state"], "independent_acceptance")
            self.assertEqual(rec["authority"], "advisory_only")
            self.assertIs(rec["grants_execution_authority"], False)

        md = render_pr_flow_health_markdown(report)
        self.assertIn("HOLD", md)
        self.assertIn("manual-owner-override", md)
        self.assertIn("autonomous-validator-proof", md)
        self.assertIn("MERGED_SOURCE", md)
        self.assertIn("ACCEPTED_INDEPENDENT", md)

    def test_rfc3339_offset_timestamps_parse_and_normalize_to_utc(self) -> None:
        obs_offset = _base_obs(
            repository="uritime/urireactor",
            pr_reference=159,
            observed_at="2026-12-30T14:05:00+02:00",
            queued_at="2026-12-30T12:00:00+00:00",
            started_at="2026-12-30T14:01:30+02:00",
            review_requested_at="2026-12-30T14:01:30+02:00",
            reviewed_at="2026-12-30T12:04:00+00:00",
            merged_at="2026-12-30T14:04:30+02:00",
            check_status="PASSED",
            review_status="APPROVED_VALIDATOR",
            merge_provenance="autonomous-validator-proof",
            evidence_reference="review:6561999999",
        )
        rep = project_pr_flow_health(
            [obs_offset],
            as_of="2026-12-30T14:10:00+02:00",
            cohort_id="cohort-offset",
        )
        self.assertIs(rep["valid"], True)
        entry = rep["observations"][0]
        self.assertEqual(entry["state"], "ACCEPTED_INDEPENDENT")
        self.assertEqual(entry["observed_queued_seconds"], 90.0)
        self.assertEqual(entry["review_wait_seconds"], 150.0)
        self.assertEqual(entry["time_to_independent_acceptance_seconds"], 270.0)

        ub_entries = build_uribus_evidence_entries(rep, scope="cohort-offset")
        self.assertEqual(ub_entries[0]["observed_at"], "2026-12-30T12:05:00Z")

        # Naive and invalid-offset timestamps remain rejected fail-closed.
        naive = classify_pr_observation(_base_obs(observed_at="2026-12-30T12:00:52"))
        self.assertEqual(naive["state"], "UNKNOWN")
        self.assertIn("INVALID_OBSERVED_AT", naive["findings"])

        bad_offset = classify_pr_observation(_base_obs(observed_at="2026-12-30T12:00:52+25:00"))
        self.assertEqual(bad_offset["state"], "UNKNOWN")
        self.assertIn("INVALID_OBSERVED_AT", bad_offset["findings"])

    def test_r683_report_status_parity_and_conservative_fail_closed(self) -> None:
        from urireactor.pr_flow_retrospective import evaluate_pr_flow_retrospective

        # Report-style PASSED + APPROVED_VALIDATOR without provenance/evidence stays MERGED_SOURCE.
        merged_no_proof = classify_pr_observation(
            _base_obs(
                repository="subactor/twin-graph",
                pr_reference=3,
                observed_at="2026-12-30T12:00:52+00:00",
                merged_at="2026-12-30T12:00:52+00:00",
                check_status="PASSED",
                review_status="APPROVED_VALIDATOR",
                merge_provenance=None,
                evidence_reference=None,
            )
        )
        self.assertEqual(merged_no_proof["state"], "MERGED_SOURCE")
        self.assertIs(merged_no_proof["acceptance_granted"], False)
        self.assertEqual(merged_no_proof["production_gate"], "HOLD")

        # Explicit proof promotes state to ACCEPTED_INDEPENDENT while keeping acceptance_granted False.
        merged_with_proof = classify_pr_observation(
            _base_obs(
                repository="subactor/twin-graph",
                pr_reference=3,
                observed_at="2026-12-30T12:00:52+00:00",
                merged_at="2026-12-30T12:00:52+00:00",
                check_status="PASSED",
                review_status="APPROVED_VALIDATOR",
                merge_provenance="autonomous-validator-proof",
                evidence_reference="review:6559558696",
            )
        )
        self.assertEqual(merged_with_proof["state"], "ACCEPTED_INDEPENDENT")
        self.assertIs(merged_with_proof["acceptance_granted"], False)
        self.assertEqual(merged_with_proof["production_gate"], "HOLD")

        # MIXED check status on a merged PR stays conservatively MERGED_SOURCE.
        merged_mixed = classify_pr_observation(
            _base_obs(
                repository="semcod/planfile",
                pr_reference=692,
                observed_at="2026-12-30T12:00:52+00:00",
                merged_at="2026-12-30T12:00:52+00:00",
                check_status="MIXED",
                review_status="APPROVED_VALIDATOR",
                merge_provenance="autonomous-validator-proof",
                evidence_reference="review:6550000000",
            )
        )
        self.assertEqual(merged_mixed["state"], "MERGED_SOURCE")

        # FAILED check status classifies as FAILED.
        failed = classify_pr_observation(
            _base_obs(
                repository="subactor/coding-agent",
                pr_reference=574,
                observed_at="2026-12-30T12:00:52+00:00",
                merged_at="2026-12-30T12:00:52+00:00",
                check_status="FAILED",
                review_status="UNKNOWN",
            )
        )
        self.assertEqual(failed["state"], "FAILED")

        # Open PR with PASSED check status classifies as REVIEW_PENDING.
        open_passed = classify_pr_observation(
            _base_obs(
                observed_at="2026-12-30T12:00:52+00:00",
                check_status="PASSED",
                review_status="REVIEW_PENDING",
            )
        )
        self.assertEqual(open_passed["state"], "REVIEW_PENDING")

        # Stage 3 retrospective shares _parse_utc and accepts +00:00 as_of cleanly.
        base_rep = project_pr_flow_health(
            [_base_obs(observed_at="2026-12-30T11:00:00+00:00", check_status="PASSED")],
            as_of="2026-12-30T11:05:00+00:00",
            cohort_id="r683-offset",
        )
        cand_rep = project_pr_flow_health(
            [_base_obs(observed_at="2026-12-30T12:00:00+00:00", check_status="PASSED")],
            as_of="2026-12-30T12:05:00+00:00",
            cohort_id="r683-offset",
        )
        retro = evaluate_pr_flow_retrospective(base_rep, cand_rep)
        self.assertIs(retro["valid"], True)
        self.assertEqual(retro["comparability"], "EXACT_MATCH")

    def test_atlas_r683_field_fallbacks_and_self_actor_enforcement(self) -> None:
        from urireactor.pr_flow_retrospective import evaluate_pr_flow_retrospective

        # Fallback populates merged_by from merge_actor, review_wait_seconds from validator_approved_at,
        # and classifies flow_state="MERGED_SOURCE" without merged_at conservatively.
        fallback_entry = classify_pr_observation(
            _base_obs(
                repository="subactor/twin-graph",
                pr_reference=3,
                observed_at="2026-12-30T12:00:52+00:00",
                check_status="PASSED",
                review_status="APPROVED_VALIDATOR",
                merge_actor="ifuri-validator-agent[bot]",
                review_requested_at="2026-12-30T11:30:29Z",
                validator_approved_at="2026-12-30T11:35:29Z",
                flow_state="MERGED_SOURCE",
                merge_provenance=None,
                evidence_reference="https://github.com/subactor/twin-graph/pull/3",
            )
        )
        self.assertEqual(fallback_entry["state"], "MERGED_SOURCE")
        self.assertEqual(fallback_entry["merge_provenance"], "unknown")
        self.assertEqual(fallback_entry["merged_by"], "ifuri-validator-agent[bot]")
        self.assertEqual(fallback_entry["review_wait_seconds"], 300.0)
        self.assertIs(fallback_entry["acceptance_granted"], False)
        self.assertEqual(fallback_entry["production_gate"], "HOLD")

        # Canonical fields take precedence over atlas.pr-flow-health/v1 aliases.
        precedence_entry = classify_pr_observation(
            _base_obs(
                repository="subactor/twin-graph",
                pr_reference=3,
                observed_at="2026-12-30T12:00:52+00:00",
                check_status="PASSED",
                review_status="APPROVED_VALIDATOR",
                merged_by="canonical-merger",
                merge_actor="alias-merger",
                review_requested_at="2026-12-30T11:30:00Z",
                reviewed_at="2026-12-30T11:31:00Z",
                validator_approved_at="2026-12-30T11:35:00Z",
                pr_state="OPEN",
                flow_state="MERGED_SOURCE",
            )
        )
        self.assertEqual(precedence_entry["merged_by"], "canonical-merger")
        self.assertEqual(precedence_entry["review_wait_seconds"], 60.0)
        self.assertEqual(precedence_entry["state"], "UNKNOWN")

        # Stage 3 retrospective catches self-label and self-acceptance via merge_actor -> merged_by.
        base_rep = project_pr_flow_health(
            [
                _base_obs(
                    repository="subactor/twin-graph",
                    pr_reference=3,
                    observed_at="2026-12-30T11:50:00+00:00",
                    check_status="PASSED",
                    review_status="APPROVED_VALIDATOR",
                    merge_actor="ifuri-validator-agent[bot]",
                    flow_state="MERGED_SOURCE",
                )
            ],
            as_of="2026-12-30T11:55:00+00:00",
            cohort_id="delivery_review_20261230",
        )
        cand_rep = project_pr_flow_health(
            [
                _base_obs(
                    repository="subactor/twin-graph",
                    pr_reference=3,
                    observed_at="2026-12-30T12:00:52+00:00",
                    check_status="PASSED",
                    review_status="APPROVED_VALIDATOR",
                    merge_actor="ifuri-validator-agent[bot]",
                    flow_state="MERGED_SOURCE",
                )
            ],
            as_of="2026-12-30T12:05:00+00:00",
            cohort_id="delivery_review_20261230",
        )
        retro = evaluate_pr_flow_retrospective(
            base_rep,
            cand_rep,
            independent_labels=[
                {
                    "repository": "subactor/twin-graph",
                    "pr_reference": 3,
                    "label_actor": "ifuri-validator-agent[bot]",
                    "label": "PASS",
                    "evidence_reference": "review:1",
                }
            ],
            formal_acceptance_records=[
                {
                    "repository": "subactor/twin-graph",
                    "pr_reference": 3,
                    "head_revision": SHA_A,
                    "reviewer_actor": "ifuri-validator-agent[bot]",
                    "accepted": True,
                    "attestation_digest": "sha256:" + "d" * 64,
                }
            ],
        )
        self.assertIn("SELF_LABEL_REJECTED", retro["findings"])
        self.assertIn("SELF_ACCEPTANCE_REJECTED", retro["findings"])
        self.assertEqual(retro["labels"]["rejected_label_count"], 1)
        self.assertEqual(retro["formal_acceptance"]["rejected_acceptance_count"], 1)
        self.assertEqual(retro["formal_acceptance"]["formal_acceptance_count"], 0)

    def test_approval_to_merge_seconds_and_summary_metrics(self) -> None:
        # Measures from validator_approved_at when reviewed_at is absent.
        via_validator_ts = classify_pr_observation(
            _base_obs(
                pr_reference=10,
                check_status="PASSED",
                review_status="APPROVED_VALIDATOR",
                validator_approved_at="2026-12-30T11:35:29Z",
                merged_at="2026-12-30T11:35:54Z",
            )
        )
        self.assertEqual(via_validator_ts["approval_to_merge_seconds"], 25.0)
        self.assertIsNone(via_validator_ts["review_wait_seconds"])

        # Canonical reviewed_at takes precedence over validator_approved_at.
        via_reviewed_ts = classify_pr_observation(
            _base_obs(
                pr_reference=11,
                check_status="PASSED",
                review_status="APPROVED",
                reviewed_at="2026-12-30T11:35:30Z",
                validator_approved_at="2026-12-30T11:35:00Z",
                merged_at="2026-12-30T11:35:51Z",
            )
        )
        self.assertEqual(via_reviewed_ts["approval_to_merge_seconds"], 21.0)

        # Missing either timestamp returns None (never invents duration from observed_at).
        missing_approval = classify_pr_observation(
            _base_obs(pr_reference=12, merged_at="2026-12-30T11:35:54Z")
        )
        missing_merge = classify_pr_observation(
            _base_obs(pr_reference=13, validator_approved_at="2026-12-30T11:35:29Z")
        )
        self.assertIsNone(missing_approval["approval_to_merge_seconds"])
        self.assertIsNone(missing_merge["approval_to_merge_seconds"])

        empty_rep = project_pr_flow_health([missing_approval, missing_merge], as_of=AS_OF)
        self.assertEqual(empty_rep["summary"]["approval_to_merge_sample_count"], 0)
        self.assertIsNone(empty_rep["summary"]["median_approval_to_merge_seconds"])
        self.assertIsNone(empty_rep["summary"]["max_approval_to_merge_seconds"])

        # Negative approval-to-merge duration returns None with explicit finding.
        negative = classify_pr_observation(
            _base_obs(
                pr_reference=14,
                validator_approved_at="2026-12-30T11:36:00Z",
                merged_at="2026-12-30T11:35:50Z",
            )
        )
        self.assertIsNone(negative["approval_to_merge_seconds"])
        self.assertIn("NEGATIVE_APPROVAL_TO_MERGE_DURATION", negative["findings"])

        # Multi-PR cohort computes exact sample count, median, and max.
        cohort_rep = project_pr_flow_health(
            [
                _base_obs(
                    pr_reference=21,
                    validator_approved_at="2026-12-30T11:35:00Z",
                    merged_at="2026-12-30T11:35:21Z",
                ),
                _base_obs(
                    pr_reference=22,
                    validator_approved_at="2026-12-30T11:35:00Z",
                    merged_at="2026-12-30T11:35:25Z",
                ),
                _base_obs(
                    pr_reference=23,
                    validator_approved_at="2026-12-30T11:35:00Z",
                    merged_at="2026-12-30T11:35:34Z",
                ),
                missing_approval,
            ],
            as_of=AS_OF,
        )
        self.assertEqual(cohort_rep["summary"]["approval_to_merge_sample_count"], 3)
        self.assertEqual(cohort_rep["summary"]["median_approval_to_merge_seconds"], 25.0)
        self.assertEqual(cohort_rep["summary"]["max_approval_to_merge_seconds"], 34.0)


if __name__ == "__main__":
    unittest.main()
