# SPDX-License-Identifier: Apache-2.0
"""Unit tests for proposal-only NXDO advisory readback boundary (Atlas r6.66)."""

from __future__ import annotations

import pytest

from urireactor.nxdo_advisory_readback import (
    NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA,
    NXDO_ADVISORY_READBACK_SCHEMA,
    qualify_nxdo_advisory_proposal,
    render_nxdo_advisory_proposal_markdown,
)

DIG_A = "sha256:" + "a" * 64
DIG_B = "sha256:" + "b" * 64
DIG_C = "sha256:" + "c" * 64
DIG_D = "sha256:" + "d" * 64
NOW = "2026-12-29T18:30:00Z"


def _base_report(**overrides) -> dict:
    payload = {
        "grant_ref": "grant:urireactor:nxdo-read-1",
        "snapshot_digest": DIG_A,
        "strategy_digest": DIG_B,
        "policy_digest": DIG_C,
        "producer_digest": DIG_D,
        "observed_at": "2026-12-29T18:25:00Z",
        "ttl_seconds": 600,
        "effect": "read_only",
        "items": [
            {
                "dedupe_key": "repo:item-1",
                "repository": "wellmanifest/report",
                "target_ref": "task-101",
                "strategy_rank": 1,
                "backlog_state": "OPEN",
                "source_reasons": ["verified gap in contract"],
                "inferred_notes": ["likely high leverage"],
                "measurable_target": "tests pass with zero findings",
            }
        ],
    }
    payload.update(overrides)
    return payload


def _assert_hold_invariants(result: dict) -> None:
    assert result["authority"] == "advisory_only"
    assert result["llm_invoked"] is False
    assert result["writes_live_store"] is False
    assert result["auto_import"] is False
    assert result["execution_allowed"] is False
    assert result["grants_execution_authority"] is False
    assert result["acceptance_granted"] is False
    assert result["production_gate"] == "HOLD"


def test_qualified_proposal_separates_source_reasons_and_inferred_notes() -> None:
    res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(), now_utc=NOW)
    assert res["schema"] == NXDO_ADVISORY_READBACK_SCHEMA
    assert res["valid"] is True
    assert res["status"] == "QUALIFIED"
    assert res["suppressed_duplicate"] is False
    assert res["findings"] == []
    assert res["counts"] == {"proposed": 1, "skipped_protected": 0, "rejected": 0}
    prop = res["proposals"][0]
    assert prop["source_reasons"] == ["verified gap in contract"]
    assert prop["inferred_notes"] == ["likely high leverage"]
    assert prop["proposal_only"] is True
    assert prop["acceptance_granted"] is False
    _assert_hold_invariants(res)


def test_duplicate_proposal_is_suppressed_by_composite_digest() -> None:
    first = qualify_nxdo_advisory_proposal(ranking_report=_base_report(), now_utc=NOW)
    second = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(),
        now_utc=NOW,
        prior_proposal_digests=[first["proposal_dedupe_key"]],
    )
    assert second["valid"] is True
    assert second["status"] == "DUPLICATE_PROPOSAL"
    assert second["suppressed_duplicate"] is True
    assert second["proposals"] == []
    _assert_hold_invariants(second)


def test_missing_grant_holds_with_no_proposals() -> None:
    res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(grant_ref="  "), now_utc=NOW)
    assert res["valid"] is False
    assert res["status"] == "HOLD"
    assert "missing_grant" in res["findings"]
    assert res["proposals"] == []
    _assert_hold_invariants(res)


def test_stale_report_and_future_observed_at_hold() -> None:
    stale = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(observed_at="2026-12-29T18:00:00Z", ttl_seconds=60),
        now_utc=NOW,
    )
    assert stale["status"] == "HOLD"
    assert "stale_report" in stale["findings"]
    assert stale["proposals"] == []

    future = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(observed_at="2026-12-29T19:00:00Z", ttl_seconds=600),
        now_utc=NOW,
    )
    assert future["status"] == "HOLD"
    assert "stale_report" in future["findings"]


@pytest.mark.parametrize("effect", ["write", "exec", "unknown", "", None])
def test_unknown_or_mutating_effect_holds(effect) -> None:
    res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(effect=effect), now_utc=NOW)
    assert res["valid"] is False
    assert res["status"] == "HOLD"
    assert "unknown_or_disallowed_effect" in res["findings"]
    assert res["proposals"] == []


def test_protected_backlog_states_and_missing_source_reasons() -> None:
    items = [
        {"dedupe_key": "k-active", "backlog_state": "ACTIVE", "source_reasons": ["r1"]},
        {"dedupe_key": "k-done", "backlog_state": "DONE", "source_reasons": ["r1"]},
        {"dedupe_key": "k-hold", "backlog_state": "HOLD", "source_reasons": ["r1"]},
        {
            "dedupe_key": "k-owned",
            "backlog_state": "OPEN",
            "active_owner": "agent:codex",
            "source_reasons": ["r1"],
        },
        {"dedupe_key": "k-no-reason", "backlog_state": "OPEN", "source_reasons": []},
        {"dedupe_key": "", "backlog_state": "OPEN", "source_reasons": ["r1"]},
        {
            "dedupe_key": "k-valid",
            "backlog_state": "OPEN",
            "repository": "uritime/urireactor",
            "target_ref": "task-9",
            "strategy_rank": 2,
            "source_reasons": ["evidence bound"],
        },
    ]
    res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(items=items), now_utc=NOW)
    assert res["status"] == "QUALIFIED"
    assert res["counts"] == {"proposed": 1, "skipped_protected": 4, "rejected": 2}
    assert [p["dedupe_key"] for p in res["proposals"]] == ["k-valid"]
    assert [s["dedupe_key"] for s in res["skipped_protected"]] == [
        "k-active",
        "k-done",
        "k-hold",
        "k-owned",
    ]


def test_hygiene_leaks_and_authority_escalation_hold() -> None:
    fake_secret = "s" + "k-" + "0123456789abcdefghij"
    fake_path = "/h" + "ome/alice/private/file.txt"
    # Luhn-valid synthetic test PAN built dynamically
    fake_pan = "4111" + "1111" + "1111" + "1111"

    sec = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(
            items=[{"dedupe_key": "k1", "source_reasons": [fake_secret]}]
        ),
        now_utc=NOW,
    )
    assert sec["status"] == "HOLD"
    assert "secret_pattern_detected" in sec["findings"]

    path_leak = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(
            items=[{"dedupe_key": "k2", "source_reasons": [fake_path]}]
        ),
        now_utc=NOW,
    )
    assert path_leak["status"] == "HOLD"
    assert "host_path_leak" in path_leak["findings"]

    pan_leak = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(
            items=[{"dedupe_key": "k3", "source_reasons": [fake_pan]}]
        ),
        now_utc=NOW,
    )
    assert pan_leak["status"] == "HOLD"
    assert "payment_card_pan_forbidden" in pan_leak["findings"]

    esc = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(acceptance_granted=True, auto_import=True, production_gate="LIVE"),
        now_utc=NOW,
    )
    assert esc["status"] == "HOLD"
    assert "authority_escalation_detected" in esc["findings"]


def test_markdown_renderer_deterministic_escaping_and_fail_closed() -> None:
    report = qualify_nxdo_advisory_proposal(
        ranking_report=_base_report(
            items=[
                {
                    "dedupe_key": "k|1\n2",
                    "repository": "wellmanifest/report",
                    "target_ref": "task-1",
                    "strategy_rank": 1,
                    "source_reasons": ["line1\nline2 | pipe"],
                    "inferred_notes": ["note | 1"],
                }
            ]
        ),
        now_utc=NOW,
    )
    md1 = render_nxdo_advisory_proposal_markdown(report)
    md2 = render_nxdo_advisory_proposal_markdown(report)
    assert md1 == md2
    assert md1["schema"] == NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA
    assert md1["valid"] is True
    assert "k\\|1 2" in md1["markdown"]
    assert "line1 line2 \\| pipe" in md1["markdown"]
    _assert_hold_invariants(md1)

    with pytest.raises(ValueError, match="report_digest_mismatch"):
        render_nxdo_advisory_proposal_markdown(dict(report, status="DUPLICATE_PROPOSAL"))

    with pytest.raises(ValueError, match="hold_invariants_violated"):
        render_nxdo_advisory_proposal_markdown(dict(report, production_gate="LIVE"))
