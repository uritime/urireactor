# SPDX-License-Identifier: Apache-2.0
"""Tests for urireactor.nxdo_plan_adapter covering Atlas r6.69 REACTOR-QUALIFICATION matrix."""

from __future__ import annotations

import copy
import hashlib
import json
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from urireactor import Reactor, instant
from urireactor.nxdo_advisory_readback import (
    NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA,
    NXDO_ADVISORY_READBACK_SCHEMA,
    nxdo_advisory_harness,
    render_nxdo_advisory_proposal_markdown,
)
from urireactor.nxdo_plan_adapter import (
    NXDO_INTENT_RISK_SCHEMA,
    NXDO_PLAN_ADAPTER_SCHEMA,
    adapt_nxdo_plan_to_ranking_report,
    qualify_nxdo_intent_risk_plan,
)

DIG_SNAP_1 = "sha256:" + "a" * 64
DIG_SNAP_2 = "sha256:" + "e" * 64
DIG_STRAT = "sha256:" + "b" * 64
DIG_POL = "sha256:" + "c" * 64
DIG_PROV_API = "sha256:" + "1" * 64
DIG_PROV_URG = "sha256:" + "2" * 64
OBSERVED_AT = "2026-12-29T22:00:00Z"
NOW_UTC = "2026-12-29T22:05:00Z"
AT_US = 1_767_045_600_000_000


def _nxdo_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _make_intent_risk_report(
    *,
    schema: str = NXDO_INTENT_RISK_SCHEMA,
    observed_at: str | None = OBSERVED_AT,
    repository: str | None = "uritime/urireactor",
    report_status: str = "READY",
    findings: list[str] | None = None,
    provider_statuses: dict[str, str] | None = None,
    provider_digests: dict[str, str] | None = None,
    recommendations: list[dict[str, Any]] | None = None,
    preserved_items: list[str] | None = None,
    suppressed_duplicates: list[str] | None = None,
    authority: str = "advisory_only",
    mutates_tickets: bool = False,
    mutates_owners: bool = False,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "schema": schema,
        "intent_version": "intent/v1",
        "ticket_id": "PLF-TEST-100",
        "report_status": report_status,
        "findings": list(findings or []),
        "visible_commit_count": 5,
        "excluded_future_commits": 0,
        "excluded_out_of_window_commits": 1,
        "provider_statuses": (
            dict(provider_statuses)
            if provider_statuses is not None
            else {"apifit": "VERIFIED", "urg": "VERIFIED"}
        ),
        "provider_digests": (
            dict(provider_digests)
            if provider_digests is not None
            else {"apifit": DIG_PROV_API, "urg": DIG_PROV_URG}
        ),
        "recommendations": (
            copy.deepcopy(recommendations)
            if recommendations is not None
            else [
                {
                    "dedupe_key": "repo:PLF-OPEN-1",
                    "ticket_ref": "PLF-OPEN-1",
                    "status": "READY",
                    "reasons": ["all_required_evidence_verified"],
                    "bound_provider_digests": {"apifit": DIG_PROV_API, "urg": DIG_PROV_URG},
                }
            ]
        ),
        "preserved_items": (
            list(preserved_items)
            if preserved_items is not None
            else ["PLF-ACT-1:ACTIVE", "PLF-DONE-1:DONE", "PLF-HOLD-1:HOLD"]
        ),
        "suppressed_duplicates": list(suppressed_duplicates or []),
    }
    if observed_at is not None:
        body["observed_at"] = observed_at
    if repository is not None:
        body["repository"] = repository
    digest = _nxdo_sha256(body)
    return {
        **body,
        "report_digest": digest,
        "authority": authority,
        "mutates_tickets": mutates_tickets,
        "mutates_owners": mutates_owners,
    }


def _make_task_plan(**overrides: Any) -> dict[str, Any]:
    plan: dict[str, Any] = {
        "project_name": "urireactor",
        "summary": "Advisory plan preview",
        "tasks": [
            {
                "number": 1,
                "title": "Verify advisory readback wiring",
                "description": "Confirm contract fields match.",
            }
        ],
    }
    plan.update(overrides)
    return plan


@dataclass(frozen=True)
class _FakeDataclassReport:
    schema: str
    intent_version: str
    ticket_id: str
    observed_at: str
    repository: str
    report_status: str
    findings: tuple[str, ...]
    visible_commit_count: int
    excluded_future_commits: int
    excluded_out_of_window_commits: int
    provider_statuses: dict[str, str]
    provider_digests: dict[str, str]
    recommendations: tuple[dict[str, Any], ...]
    preserved_items: tuple[str, ...]
    suppressed_duplicates: tuple[str, ...]
    report_digest: str
    authority: str = "advisory_only"
    mutates_tickets: bool = False
    mutates_owners: bool = False


class NxdoPlanAdapterTests(unittest.TestCase):
    def _assert_hold_invariants(self, obj: dict[str, Any]) -> None:
        self.assertEqual(obj["authority"], "advisory_only")
        self.assertIs(obj["llm_invoked"], False)
        self.assertIs(obj["writes_live_store"], False)
        self.assertIs(obj["auto_import"], False)
        self.assertIs(obj["execution_allowed"], False)
        self.assertIs(obj["grants_execution_authority"], False)
        self.assertIs(obj["acceptance_granted"], False)
        self.assertEqual(obj["production_gate"], "HOLD")

    def test_ready_report_qualifies_and_separates_source_reasons_from_inferred_notes(self) -> None:
        report = _make_intent_risk_report()
        res = qualify_nxdo_intent_risk_plan(
            intent_risk_report=report,
            task_plan=_make_task_plan(),
            grant_ref="grant:urireactor:test-1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
            now_utc=NOW_UTC,
        )
        self._assert_hold_invariants(res)
        self.assertEqual(res["adapter"]["schema"], NXDO_PLAN_ADAPTER_SCHEMA)
        self.assertEqual(res["status"], "QUALIFIED")
        self.assertIs(res["valid"], True)

        readback = res["readback"]
        self.assertEqual(readback["schema"], NXDO_ADVISORY_READBACK_SCHEMA)
        self.assertEqual(readback["digests"]["producer"], report["report_digest"])
        self.assertEqual(
            readback["counts"], {"proposed": 1, "skipped_protected": 3, "rejected": 0}
        )
        prop = readback["proposals"][0]
        self.assertIn(f"verified_provider:apifit={DIG_PROV_API}", prop["source_reasons"])
        self.assertIn(f"verified_provider:urg={DIG_PROV_URG}", prop["source_reasons"])
        self.assertIn("all_required_evidence_verified", prop["source_reasons"])
        self.assertFalse(any(r.startswith("task_plan:") for r in prop["source_reasons"]))
        self.assertEqual(
            prop["inferred_notes"],
            ["task_plan:urireactor:#1:Verify advisory readback wiring"],
        )

        md = render_nxdo_advisory_proposal_markdown(readback)
        self.assertEqual(md["schema"], NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA)
        self.assertIs(md["valid"], True)
        self._assert_hold_invariants(md)

    def test_dataclass_report_and_non_ascii_digest_verify(self) -> None:
        raw = _make_intent_risk_report(
            recommendations=[
                {
                    "dedupe_key": "repo:PLF-PL-1",
                    "ticket_ref": "PLF-PL-1",
                    "status": "READY",
                    "reasons": ["zweryfikowane źródło"],
                    "bound_provider_digests": {"apifit": DIG_PROV_API},
                }
            ],
            preserved_items=[],
        )
        dc = _FakeDataclassReport(
            schema=raw["schema"],
            intent_version=raw["intent_version"],
            ticket_id=raw["ticket_id"],
            observed_at=raw["observed_at"],
            repository=raw["repository"],
            report_status=raw["report_status"],
            findings=tuple(raw["findings"]),
            visible_commit_count=raw["visible_commit_count"],
            excluded_future_commits=raw["excluded_future_commits"],
            excluded_out_of_window_commits=raw["excluded_out_of_window_commits"],
            provider_statuses=raw["provider_statuses"],
            provider_digests=raw["provider_digests"],
            recommendations=tuple(raw["recommendations"]),
            preserved_items=tuple(raw["preserved_items"]),
            suppressed_duplicates=tuple(raw["suppressed_duplicates"]),
            report_digest=raw["report_digest"],
        )
        adapted = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=dc,
            grant_ref="grant:urireactor:test-dc",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(adapted["status"], "READY")
        self.assertEqual(adapted["producer_digest"], raw["report_digest"])

    def test_unknown_and_hold_reports_fail_closed(self) -> None:
        unknown_report = _make_intent_risk_report(
            report_status="UNKNOWN",
            recommendations=[
                {
                    "dedupe_key": "repo:PLF-U-1",
                    "ticket_ref": "PLF-U-1",
                    "status": "UNKNOWN",
                    "reasons": ["missing_provider_evidence:urg"],
                    "bound_provider_digests": {"apifit": DIG_PROV_API},
                }
            ],
        )
        res_u = qualify_nxdo_intent_risk_plan(
            intent_risk_report=unknown_report,
            grant_ref="grant:urireactor:u",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
            now_utc=NOW_UTC,
        )
        self.assertEqual(res_u["status"], "UNKNOWN")
        self.assertIs(res_u["valid"], False)
        self.assertIsNone(res_u["readback"])
        self.assertIn("intent_risk_report_unknown", res_u["findings"])
        self._assert_hold_invariants(res_u)

        hold_report = _make_intent_risk_report(
            report_status="HOLD",
            findings=["stale_provider_evidence:apifit"],
            recommendations=[
                {
                    "dedupe_key": "repo:PLF-H-1",
                    "ticket_ref": "PLF-H-1",
                    "status": "HOLD",
                    "reasons": ["stale_provider_evidence:apifit"],
                    "bound_provider_digests": {},
                }
            ],
        )
        res_h = qualify_nxdo_intent_risk_plan(
            intent_risk_report=hold_report,
            grant_ref="grant:urireactor:h",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
            now_utc=NOW_UTC,
        )
        self.assertEqual(res_h["status"], "HOLD")
        self.assertIs(res_h["valid"], False)
        self.assertIsNone(res_h["readback"])
        self.assertIn("intent_risk_report_hold", res_h["findings"])

    def test_security_and_contract_negatives_fail_closed(self) -> None:
        # Tampered digest
        tampered = _make_intent_risk_report()
        tampered["visible_commit_count"] = 999
        r_tamper = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=tampered,
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_tamper["status"], "HOLD")
        self.assertIn("intent_risk_digest_mismatch", r_tamper["findings"])

        # Authority escalation (mutates_tickets / mutates_owners)
        mut_report = _make_intent_risk_report(mutates_tickets=True)
        r_mut = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=mut_report,
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_mut["status"], "HOLD")
        self.assertIn("authority_escalation_detected", r_mut["findings"])

        # Secret and host-path leak (dynamically composed)
        fake_secret = "g" + "hp_" + "A" * 24
        fake_host = "/h" + "ome/" + "user/secret"
        r_leak = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=_make_intent_risk_report(),
            task_plan=_make_task_plan(
                tasks=[{"number": 1, "title": f"leak {fake_secret} {fake_host}"}]
            ),
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_leak["status"], "HOLD")
        self.assertIn("secret_pattern_detected", r_leak["findings"])
        self.assertIn("host_path_leak", r_leak["findings"])

        # Missing bound_provider_digests
        no_bound = _make_intent_risk_report(
            recommendations=[
                {
                    "dedupe_key": "repo:PLF-NB-1",
                    "ticket_ref": "PLF-NB-1",
                    "status": "READY",
                    "reasons": ["claimed_ready"],
                    "bound_provider_digests": {},
                }
            ]
        )
        r_nb = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=no_bound,
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_nb["status"], "HOLD")
        self.assertIn("missing_bound_provider_digests", r_nb["findings"])

        # Malformed task_plan
        r_mp = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=_make_intent_risk_report(),
            task_plan={"tasks": "not-a-list"},
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_mp["status"], "HOLD")
        self.assertIn("malformed_task_plan", r_mp["findings"])

        # Bad schema
        bad_schema = _make_intent_risk_report()
        bad_schema["schema"] = "wrong/v0"
        r_bs = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=bad_schema,
            grant_ref="g1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(r_bs["status"], "HOLD")
        self.assertIn("invalid_intent_risk_schema", r_bs["findings"])

    def test_active_owner_protected_and_reactor_harness_dedupes_across_snapshots(self) -> None:
        report = _make_intent_risk_report()
        owner_res = qualify_nxdo_intent_risk_plan(
            intent_risk_report=report,
            task_plan=_make_task_plan(),
            grant_ref="grant:urireactor:owner",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
            now_utc=NOW_UTC,
            active_owners={"PLF-OPEN-1": "agent:existing-owner"},
        )
        self.assertEqual(owner_res["status"], "QUALIFIED")
        self.assertEqual(
            owner_res["readback"]["counts"],
            {"proposed": 0, "skipped_protected": 4, "rejected": 0},
        )

        # Two changed snapshots fed through Reactor + nxdo_advisory_harness
        adapted_1 = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=report,
            task_plan=_make_task_plan(),
            grant_ref="grant:urireactor:cyc-1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        adapted_2 = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=report,
            task_plan=_make_task_plan(),
            grant_ref="grant:urireactor:cyc-2",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_2,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(adapted_1["status"], "READY")
        self.assertEqual(adapted_2["status"], "READY")

        with tempfile.TemporaryDirectory() as tmp:
            engine = Reactor(
                Path(tmp) / "reactor.sqlite",
                "urn:uritime:stream:nxdo-plan-adapter",
                lambda: AT_US,
            )
            harness = nxdo_advisory_harness()

            def _ev(num: int, rr: dict[str, Any]) -> dict[str, Any]:
                return {
                    "schema": "uritime.urireactor/event/v1alpha1",
                    "id": f"urn:example:nxdo-plan:event:{num}",
                    "source": "urn:example:nxdo:producer:1",
                    "type": "nxdo.advisory.ranked",
                    "scope": "scope://example.com/nxdo/advisory",
                    "subject": f"urn:example:nxdo-plan:snap:{num}",
                    "at": instant(AT_US),
                    "expires_at": instant(AT_US + 60_000_000),
                    "data": {"ranking_report": rr, "now_utc": NOW_UTC},
                }

            def _route(ev: dict[str, Any]) -> dict[str, Any]:
                return {
                    "uri": "proc://uritime-urireactor/nxdo-advisory-readback/v1",
                    "mode": "read",
                    "cost": 1,
                    "payload": ev["data"],
                }

            def _grant(_ev: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
                return {
                    "id": "urn:example:grant:nxdo-plan-1",
                    "uri": plan["uri"],
                    "mode": plan["mode"],
                    "expires_at": instant(AT_US + 60_000_000),
                }

            self.assertEqual(engine.accept(_ev(1, adapted_1["ranking_report"])), "accepted")
            engine.step(lambda _e: "allow", _route, _grant, harness)
            r1 = [r for r in engine.records() if r["type"] == "reaction.receipt"][-1]["data"][
                "result"
            ]
            self.assertEqual(r1["receipt"]["counts"]["proposed"], 1)
            self.assertEqual(r1["receipt"]["counts"]["skipped_protected"], 3)
            self.assertIs(r1["markdown_receipt"]["valid"], True)

            self.assertEqual(engine.accept(_ev(2, adapted_2["ranking_report"])), "accepted")
            engine.step(lambda _e: "allow", _route, _grant, harness)
            r2 = [r for r in engine.records() if r["type"] == "reaction.receipt"][-1]["data"][
                "result"
            ]
            self.assertEqual(r2["receipt"]["status"], "QUALIFIED")
            self.assertEqual(r2["receipt"]["counts"]["proposed"], 0)
            self.assertEqual(r2["receipt"]["counts"]["skipped_protected"], 4)
            self.assertEqual(
                [x["reason"] for x in r2["receipt"]["skipped_protected"]].count(
                    "duplicate_finding_across_snapshots"
                ),
                1,
            )
            self.assertIs(r2["markdown_receipt"]["valid"], True)
            self._assert_hold_invariants(r2["receipt"])

    def test_spoofed_observed_at_and_repository_binding_fail_closed(self) -> None:
        old_time = "2026-11-29T22:00:00Z"
        old_report = _make_intent_risk_report(observed_at=old_time)

        # 1. Caller attempts to spoof fresh observed_at for a 30-day-old report -> HOLD
        spoofed = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=old_report,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(spoofed["status"], "HOLD")
        self.assertIsNone(spoofed["ranking_report"])
        self.assertIn("observed_at_mismatch", spoofed["findings"])

        # 2. Matching old observed_at still fails closed as stale_report in readback
        stale_q = qualify_nxdo_intent_risk_plan(
            intent_risk_report=old_report,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=old_time,
            now_utc=NOW_UTC,
        )
        self.assertEqual(stale_q["status"], "HOLD")
        self.assertIn("stale_report", stale_q["findings"])

        # 3. Repository mismatch -> HOLD
        other_repo_report = _make_intent_risk_report(repository="wellmanifest/uriprocess")
        repo_mismatch = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=other_repo_report,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(repo_mismatch["status"], "HOLD")
        self.assertIsNone(repo_mismatch["ranking_report"])
        self.assertIn("repository_mismatch", repo_mismatch["findings"])

        # 4. Legacy v0.1 schema rejected -> HOLD
        legacy = _make_intent_risk_report(schema="nxdo.intent-regression-risk-preview/v0.1")
        legacy_res = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=legacy,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(legacy_res["status"], "HOLD")
        self.assertIn("invalid_intent_risk_schema", legacy_res["findings"])

        # 5. Missing observed_at or repository -> HOLD
        no_time = _make_intent_risk_report(observed_at=None)
        no_time_res = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=no_time,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(no_time_res["status"], "HOLD")
        self.assertIn("missing_report_observed_at", no_time_res["findings"])

        no_repo = _make_intent_risk_report(repository=None)
        no_repo_res = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=no_repo,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(no_repo_res["status"], "HOLD")
        self.assertIn("missing_report_repository", no_repo_res["findings"])

        # 6. Tampered observed_at / repository without recomputing report_digest -> HOLD
        tampered_time = dict(_make_intent_risk_report(observed_at=old_time))
        tampered_time["observed_at"] = OBSERVED_AT
        t_time_res = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=tampered_time,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(t_time_res["status"], "HOLD")
        self.assertIn("intent_risk_digest_mismatch", t_time_res["findings"])

        tampered_repo = dict(_make_intent_risk_report(repository="wellmanifest/uriprocess"))
        tampered_repo["repository"] = "uritime/urireactor"
        t_repo_res = adapt_nxdo_plan_to_ranking_report(
            intent_risk_report=tampered_repo,
            grant_ref="urn:example:grant:1",
            repository="uritime/urireactor",
            snapshot_digest=DIG_SNAP_1,
            strategy_digest=DIG_STRAT,
            policy_digest=DIG_POL,
            observed_at=OBSERVED_AT,
        )
        self.assertEqual(t_repo_res["status"], "HOLD")
        self.assertIn("intent_risk_digest_mismatch", t_repo_res["findings"])


if __name__ == "__main__":
    unittest.main()
