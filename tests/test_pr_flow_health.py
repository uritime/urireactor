# SPDX-License-Identifier: Apache-2.0
"""Tests for read-only G24 PR Flow Health projection and Stage 4 interop."""

from __future__ import annotations

import pytest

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


def test_all_eight_observed_states_and_provenance_separation() -> None:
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
        (_base_obs(pr_reference=4, check_status="SUCCESS", review_status="REVIEW_REQUIRED"), "REVIEW_PENDING"),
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
        assert entry["state"] == expected
        assert entry["authority"] == "advisory_only"
        assert entry["grants_execution_authority"] is False
        assert entry["acceptance_granted"] is False
        assert entry["production_gate"] == "HOLD"
        seen_states.add(entry["state"])

    assert seen_states == set(OBSERVED_STATES)


def test_autonomous_merge_without_evidence_stays_merged_source() -> None:
    entry = classify_pr_observation(
        _base_obs(
            check_status="SUCCESS",
            review_status="APPROVED",
            merged_at="2026-12-30T11:35:54Z",
            merge_provenance="autonomous-validator-proof",
            evidence_reference=None,
        )
    )
    assert entry["state"] == "MERGED_SOURCE"


def test_queue_is_distinct_from_failure_even_with_passing_checks() -> None:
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
    assert entry["state"] == "QUEUED"


def test_latency_measurement_never_invents_or_allows_negative_values() -> None:
    measured = classify_pr_observation(
        _base_obs(
            check_status="QUEUED",
            queued_at="2026-12-30T11:30:00Z",
            observed_at="2026-12-30T11:40:00Z",
            review_requested_at="2026-12-30T11:35:00Z",
            reviewed_at="2026-12-30T11:38:00Z",
        )
    )
    assert measured["observed_queued_seconds"] == 600.0
    assert measured["review_wait_seconds"] == 180.0
    assert measured["time_to_independent_acceptance_seconds"] is None

    missing = classify_pr_observation(_base_obs(check_status="QUEUED"))
    assert missing["observed_queued_seconds"] is None
    assert missing["review_wait_seconds"] is None

    negative = classify_pr_observation(
        _base_obs(
            check_status="QUEUED",
            queued_at="2026-12-30T11:50:00Z",
            observed_at="2026-12-30T11:40:00Z",
        )
    )
    assert negative["observed_queued_seconds"] is None
    assert "NEGATIVE_QUEUED_DURATION" in negative["findings"]


def test_hygiene_rejects_host_paths_and_synthetic_credentials() -> None:
    bad_path = classify_pr_observation(
        _base_obs(evidence_reference="/ho" + "me/alice/secret-log.txt")
    )
    assert bad_path["hygiene_rejected"] is True
    assert bad_path["state"] == "UNKNOWN"
    assert "HYGIENE_VIOLATION" in bad_path["findings"]

    bad_cred = classify_pr_observation(
        _base_obs(unknown_reason="gh" + "p_" + "A" * 24)
    )
    assert bad_cred["hygiene_rejected"] is True
    assert "HYGIENE_VIOLATION" in bad_cred["findings"]

    report = project_pr_flow_health([_base_obs(), _base_obs(evidence_reference="/ho" + "me/bob/x")], as_of=AS_OF)
    assert report["valid"] is False
    assert report["summary"]["hygiene_rejected_count"] == 1


def test_report_digest_is_order_independent_and_validates_as_of() -> None:
    obs_a = _base_obs(repository="subactor/b", pr_reference=2, head_revision=SHA_B)
    obs_b = _base_obs(repository="subactor/a", pr_reference=1, head_revision=SHA_A)
    r1 = project_pr_flow_health([obs_a, obs_b], as_of=AS_OF, snapshot_id="snap-1")
    r2 = project_pr_flow_health([obs_b, obs_a], as_of=AS_OF, snapshot_id="snap-1")
    assert r1["schema"] == PR_FLOW_HEALTH_SCHEMA
    assert r1["valid"] is True
    assert r1["status"] == "HOLD"
    assert r1["report_digest"] == r2["report_digest"]
    assert set(r1["counts_by_provenance"].keys()) == set(MERGE_PROVENANCE_VALUES)

    bad_as_of = project_pr_flow_health([obs_a], as_of="not-a-timestamp")
    assert bad_as_of["valid"] is False
    assert "INVALID_AS_OF" in bad_as_of["findings"]


def test_twin_graph_uribus_projections_and_markdown_render() -> None:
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

    with pytest.raises(ValueError):
        build_twin_graph_projection({"observations": []}, graph_id="g", revision="r1")

    tg = build_twin_graph_projection(report, graph_id="pr-flow", revision="r6.82")
    assert set(tg.keys()) == {"graph", "snapshot"}
    ev = tg["snapshot"]["evidence"]
    assert ev["ev:subactor-coding-agent:574"] == "UNKNOWN"
    assert ev["ev:subactor-twin-graph:3"] == "PASS"
    assert ev["ev:subactor-twin-graph:4"] == "UNKNOWN"
    assert ev["ev:semcod-nxdo:200"] == "FAIL"

    entries = build_uribus_evidence_entries(report, scope="atlas-r682-g24")
    assert len(entries) == 4
    for rec in entries:
        assert rec["uri_namespace"].startswith("urn:pr-flow-health:")
        assert rec["evidence_digest"].startswith("sha256:")
        assert rec["qualification_state"] != "independent_acceptance"
        assert rec["authority"] == "advisory_only"
        assert rec["grants_execution_authority"] is False

    md = render_pr_flow_health_markdown(report)
    assert "HOLD" in md
    assert "manual-owner-override" in md
    assert "autonomous-validator-proof" in md
    assert "MERGED_SOURCE" in md
    assert "ACCEPTED_INDEPENDENT" in md
