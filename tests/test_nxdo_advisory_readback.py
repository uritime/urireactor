# SPDX-License-Identifier: Apache-2.0
"""Unit tests for proposal-only NXDO advisory readback boundary (Atlas r6.66)."""

from __future__ import annotations

import unittest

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


class NxdoAdvisoryReadbackTests(unittest.TestCase):
    def _assert_hold_invariants(self, result: dict) -> None:
        self.assertEqual(result["authority"], "advisory_only")
        self.assertIs(result["llm_invoked"], False)
        self.assertIs(result["writes_live_store"], False)
        self.assertIs(result["auto_import"], False)
        self.assertIs(result["execution_allowed"], False)
        self.assertIs(result["grants_execution_authority"], False)
        self.assertIs(result["acceptance_granted"], False)
        self.assertEqual(result["production_gate"], "HOLD")

    def test_qualified_proposal_separates_source_reasons_and_inferred_notes(self) -> None:
        res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(), now_utc=NOW)
        self.assertEqual(res["schema"], NXDO_ADVISORY_READBACK_SCHEMA)
        self.assertIs(res["valid"], True)
        self.assertEqual(res["status"], "QUALIFIED")
        self.assertIs(res["suppressed_duplicate"], False)
        self.assertEqual(res["findings"], [])
        self.assertEqual(res["counts"], {"proposed": 1, "skipped_protected": 0, "rejected": 0})
        prop = res["proposals"][0]
        self.assertEqual(prop["source_reasons"], ["verified gap in contract"])
        self.assertEqual(prop["inferred_notes"], ["likely high leverage"])
        self.assertIs(prop["proposal_only"], True)
        self.assertIs(prop["acceptance_granted"], False)
        self._assert_hold_invariants(res)

    def test_duplicate_proposal_is_suppressed_by_composite_digest(self) -> None:
        first = qualify_nxdo_advisory_proposal(ranking_report=_base_report(), now_utc=NOW)
        second = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(),
            now_utc=NOW,
            prior_proposal_digests=[first["proposal_dedupe_key"]],
        )
        self.assertIs(second["valid"], True)
        self.assertEqual(second["status"], "DUPLICATE_PROPOSAL")
        self.assertIs(second["suppressed_duplicate"], True)
        self.assertEqual(second["proposals"], [])
        self._assert_hold_invariants(second)

    def test_missing_grant_holds_with_no_proposals(self) -> None:
        res = qualify_nxdo_advisory_proposal(ranking_report=_base_report(grant_ref="  "), now_utc=NOW)
        self.assertIs(res["valid"], False)
        self.assertEqual(res["status"], "HOLD")
        self.assertIn("missing_grant", res["findings"])
        self.assertEqual(res["proposals"], [])
        self._assert_hold_invariants(res)

    def test_stale_report_and_future_observed_at_hold(self) -> None:
        stale = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(observed_at="2026-12-29T18:00:00Z", ttl_seconds=60),
            now_utc=NOW,
        )
        self.assertEqual(stale["status"], "HOLD")
        self.assertIn("stale_report", stale["findings"])
        self.assertEqual(stale["proposals"], [])

        future = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(observed_at="2026-12-29T19:00:00Z", ttl_seconds=600),
            now_utc=NOW,
        )
        self.assertEqual(future["status"], "HOLD")
        self.assertIn("stale_report", future["findings"])

    def test_unknown_or_mutating_effect_holds(self) -> None:
        for effect in ("write", "exec", "unknown", "", None):
            with self.subTest(effect=effect):
                res = qualify_nxdo_advisory_proposal(
                    ranking_report=_base_report(effect=effect),
                    now_utc=NOW,
                )
                self.assertIs(res["valid"], False)
                self.assertEqual(res["status"], "HOLD")
                self.assertIn("unknown_or_disallowed_effect", res["findings"])
                self.assertEqual(res["proposals"], [])

    def test_protected_backlog_states_and_missing_source_reasons(self) -> None:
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
        self.assertEqual(res["status"], "QUALIFIED")
        self.assertEqual(res["counts"], {"proposed": 1, "skipped_protected": 4, "rejected": 2})
        self.assertEqual([p["dedupe_key"] for p in res["proposals"]], ["k-valid"])
        self.assertEqual(
            [s["dedupe_key"] for s in res["skipped_protected"]],
            ["k-active", "k-done", "k-hold", "k-owned"],
        )

    def test_hygiene_leaks_and_authority_escalation_hold(self) -> None:
        fake_secret = "s" + "k-" + "0123456789abcdefghij"
        fake_path = "/h" + "ome/alice/private/file.txt"
        fake_pan = "4111" + "1111" + "1111" + "1111"

        sec = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[{"dedupe_key": "k1", "backlog_state": "OPEN", "source_reasons": [fake_secret]}]
            ),
            now_utc=NOW,
        )
        self.assertEqual(sec["status"], "HOLD")
        self.assertIn("secret_pattern_detected", sec["findings"])

        path_leak = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[{"dedupe_key": "k2", "backlog_state": "OPEN", "source_reasons": [fake_path]}]
            ),
            now_utc=NOW,
        )
        self.assertEqual(path_leak["status"], "HOLD")
        self.assertIn("host_path_leak", path_leak["findings"])

        pan_leak = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[{"dedupe_key": "k3", "backlog_state": "OPEN", "source_reasons": [fake_pan]}]
            ),
            now_utc=NOW,
        )
        self.assertEqual(pan_leak["status"], "HOLD")
        self.assertIn("payment_card_pan_forbidden", pan_leak["findings"])

        esc = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                acceptance_granted=True,
                auto_import=True,
                production_gate="LIVE",
            ),
            now_utc=NOW,
        )
        self.assertEqual(esc["status"], "HOLD")
        self.assertIn("authority_escalation_detected", esc["findings"])

    def test_markdown_renderer_deterministic_escaping_and_fail_closed(self) -> None:
        report = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[
                    {
                        "dedupe_key": "k|1\n2",
                        "repository": "wellmanifest/report",
                        "target_ref": "task-1",
                        "strategy_rank": 1,
                        "backlog_state": "OPEN",
                        "source_reasons": ["line1\nline2 | pipe"],
                        "inferred_notes": ["note | 1"],
                    }
                ]
            ),
            now_utc=NOW,
        )
        md1 = render_nxdo_advisory_proposal_markdown(report)
        md2 = render_nxdo_advisory_proposal_markdown(report)
        self.assertEqual(md1, md2)
        self.assertEqual(md1["schema"], NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA)
        self.assertIs(md1["valid"], True)
        self.assertIn("k\\|1 2", md1["markdown"])
        self.assertIn("line1 line2 \\| pipe", md1["markdown"])
        self._assert_hold_invariants(md1)

        with self.assertRaisesRegex(ValueError, "report_digest_mismatch"):
            render_nxdo_advisory_proposal_markdown(dict(report, status="DUPLICATE_PROPOSAL"))

        with self.assertRaisesRegex(ValueError, "hold_invariants_violated"):
            render_nxdo_advisory_proposal_markdown(dict(report, production_gate="LIVE"))

    def test_unknown_or_missing_backlog_state_holds_fail_closed(self) -> None:
        for state in ("UNKNOWN", "", None, "IN_REVIEW"):
            with self.subTest(backlog_state=state):
                item: dict = {"dedupe_key": "k-unk", "source_reasons": ["verified gap"]}
                if state is not None:
                    item["backlog_state"] = state
                res = qualify_nxdo_advisory_proposal(
                    ranking_report=_base_report(
                        items=[
                            item,
                            {
                                "dedupe_key": "k-open",
                                "backlog_state": "OPEN",
                                "source_reasons": ["should not leak on hold"],
                            },
                        ]
                    ),
                    now_utc=NOW,
                )
                self.assertIs(res["valid"], False)
                self.assertEqual(res["status"], "HOLD")
                self.assertIn("unknown_backlog_state", res["findings"])
                self.assertEqual(res["proposals"], [])
                self._assert_hold_invariants(res)

    def test_duplicate_dedupe_key_within_same_report_holds_entire_report(self) -> None:
        dup_eligible = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[
                    {"dedupe_key": "k-dup", "backlog_state": "OPEN", "source_reasons": ["r1"]},
                    {"dedupe_key": "k-dup", "backlog_state": "OPEN", "source_reasons": ["r2"]},
                ]
            ),
            now_utc=NOW,
        )
        self.assertIs(dup_eligible["valid"], False)
        self.assertEqual(dup_eligible["status"], "HOLD")
        self.assertIn("duplicate_item_dedupe_key", dup_eligible["findings"])
        self.assertEqual(dup_eligible["proposals"], [])
        self._assert_hold_invariants(dup_eligible)

        dup_protected_collision = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                items=[
                    {"dedupe_key": "k-col", "backlog_state": "ACTIVE", "source_reasons": ["r1"]},
                    {"dedupe_key": "k-col", "backlog_state": "OPEN", "source_reasons": ["r2"]},
                ]
            ),
            now_utc=NOW,
        )
        self.assertIs(dup_protected_collision["valid"], False)
        self.assertEqual(dup_protected_collision["status"], "HOLD")
        self.assertIn("duplicate_item_dedupe_key", dup_protected_collision["findings"])
        self.assertEqual(dup_protected_collision["proposals"], [])

    def test_duplicate_finding_suppressed_across_changed_snapshots(self) -> None:
        new_snapshot = "sha256:" + "e" * 64
        res = qualify_nxdo_advisory_proposal(
            ranking_report=_base_report(
                snapshot_digest=new_snapshot,
                items=[
                    {"dedupe_key": "repo:old", "backlog_state": "OPEN", "source_reasons": ["r1"]},
                    {"dedupe_key": "repo:new", "backlog_state": "OPEN", "source_reasons": ["r2"]},
                ],
            ),
            now_utc=NOW,
            prior_item_dedupe_keys=["repo:old"],
        )
        self.assertIs(res["valid"], True)
        self.assertEqual(res["status"], "QUALIFIED")
        self.assertEqual([p["dedupe_key"] for p in res["proposals"]], ["repo:new"])
        self.assertEqual(
            res["skipped_protected"],
            [
                {
                    "index": 0,
                    "dedupe_key": "repo:old",
                    "backlog_state": "OPEN",
                    "active_owner": None,
                    "reason": "duplicate_finding_across_snapshots",
                }
            ],
        )
        self._assert_hold_invariants(res)
