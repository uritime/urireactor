# SPDX-License-Identifier: Apache-2.0
"""Isolated synthetic Reactor -> NXDO advisory cycle tests (Atlas r6.66 item 4)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any

from urireactor import Reactor, instant
from urireactor.nxdo_advisory_readback import (
    NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA,
    NXDO_ADVISORY_READBACK_SCHEMA,
    nxdo_advisory_harness,
)

STREAM = "urn:uritime:stream:nxdo-advisory-cycle"
ROUTE_URI = "proc://uritime-urireactor/nxdo-advisory-readback/v1"
SCOPE = "scope://example.com/nxdo/advisory"
AT_US = 1_767_032_800_000_000  # 2025-12-29T18:26:40Z (synthetic monotonic clock)
EVENT_AT = instant(AT_US)
NOW_UTC = "2026-12-29T18:30:00Z"

DIG_A = "sha256:" + "a" * 64
DIG_B = "sha256:" + "b" * 64
DIG_C = "sha256:" + "c" * 64
DIG_D = "sha256:" + "d" * 64


def _ranking_report(**overrides: Any) -> dict[str, Any]:
    report: dict[str, Any] = {
        "grant_ref": "grant:urireactor:nxdo-read-cycle-1",
        "snapshot_digest": DIG_A,
        "strategy_digest": DIG_B,
        "policy_digest": DIG_C,
        "producer_digest": DIG_D,
        "observed_at": "2026-12-29T18:25:00Z",
        "ttl_seconds": 600,
        "effect": "read_only",
        "items": [
            {
                "dedupe_key": "repo:item-eligible",
                "repository": "wellmanifest/report",
                "target_ref": "task-101",
                "strategy_rank": 1,
                "backlog_state": "OPEN",
                "source_reasons": ["verified schema gap"],
                "inferred_notes": ["reduces manual triage"],
                "measurable_target": "validator passes with zero findings",
            },
            {
                "dedupe_key": "repo:item-active",
                "repository": "semcod/planfile",
                "target_ref": "ticket-469",
                "strategy_rank": 2,
                "backlog_state": "ACTIVE",
                "active_owner": "agent:owner-x",
                "source_reasons": ["active owner protected"],
            },
            {
                "dedupe_key": "repo:item-done",
                "repository": "prototypowanie/fabless",
                "target_ref": "ticket-071",
                "strategy_rank": 3,
                "backlog_state": "DONE",
                "source_reasons": ["already merged"],
            },
            {
                "dedupe_key": "repo:item-hold",
                "repository": "uritime/urireactor",
                "target_ref": "gate-prod",
                "strategy_rank": 4,
                "backlog_state": "HOLD",
                "source_reasons": ["production gate held"],
            },
        ],
    }
    report.update(overrides)
    return report


def _event(num: int, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": "uritime.urireactor/event/v1alpha1",
        "id": f"urn:example:nxdo:event:{num}",
        "source": "urn:example:nxdo:producer:1",
        "type": "nxdo.advisory.ranked",
        "scope": SCOPE,
        "subject": f"urn:example:nxdo:snapshot:{num}",
        "at": EVENT_AT,
        "expires_at": instant(AT_US + 60_000_000),
        "data": payload,
    }


def _allow_policy(_event: dict[str, Any]) -> str:
    return "allow"


def _make_route(*, mode: str = "read", payload_override: dict[str, Any] | None = None):
    def route(ev: dict[str, Any]) -> dict[str, Any]:
        payload = ev["data"] if payload_override is None else payload_override
        return {"uri": ROUTE_URI, "mode": mode, "cost": 1, "payload": payload}

    return route


def _valid_grant(_ev: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": "urn:example:grant:nxdo-read-1",
        "uri": plan["uri"],
        "mode": plan["mode"],
        "expires_at": instant(AT_US + 60_000_000),
    }


class NxdoAdvisoryReactorCycleTests(unittest.TestCase):
    def _assert_hold_invariants(self, obj: dict[str, Any]) -> None:
        self.assertEqual(obj["authority"], "advisory_only")
        self.assertIs(obj["llm_invoked"], False)
        self.assertIs(obj["writes_live_store"], False)
        self.assertIs(obj["auto_import"], False)
        self.assertIs(obj["execution_allowed"], False)
        self.assertIs(obj["grants_execution_authority"], False)
        self.assertIs(obj["acceptance_granted"], False)
        self.assertEqual(obj["production_gate"], "HOLD")

    def _new_reactor(self, tmp_dir: str, name: str = "reactor.sqlite") -> Reactor:
        return Reactor(Path(tmp_dir) / name, STREAM, lambda: AT_US)

    def _last_receipt(self, engine: Reactor) -> dict[str, Any]:
        receipts = [r for r in engine.records() if r["type"] == "reaction.receipt"]
        self.assertTrue(receipts, "expected at least one reaction.receipt")
        return receipts[-1]

    def test_authorized_read_only_cycle_qualifies_and_protects_backlog(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            harness = nxdo_advisory_harness()
            ev = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            self.assertEqual(engine.accept(ev), "accepted")
            engine.step(_allow_policy, _make_route(), _valid_grant, harness)

            self.assertEqual(engine.state(ev["id"]), "done")
            result = self._last_receipt(engine)["data"]["result"]
            self._assert_hold_invariants(result)
            receipt = result["receipt"]
            self.assertEqual(receipt["schema"], NXDO_ADVISORY_READBACK_SCHEMA)
            self.assertEqual(receipt["status"], "QUALIFIED")
            self.assertEqual(
                receipt["counts"], {"proposed": 1, "skipped_protected": 3, "rejected": 0}
            )
            self.assertEqual(receipt["proposals"][0]["dedupe_key"], "repo:item-eligible")
            self._assert_hold_invariants(receipt)

            md = result["markdown_receipt"]
            self.assertEqual(md["schema"], NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA)
            self.assertIs(md["valid"], True)
            self._assert_hold_invariants(md)

    def test_replay_same_digests_suppresses_duplicate_proposal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            harness = nxdo_advisory_harness()
            payload = {"ranking_report": _ranking_report(), "now_utc": NOW_UTC}
            ev1, ev2 = _event(1, payload), _event(2, payload)
            engine.accept(ev1)
            engine.accept(ev2)

            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            first = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(first["status"], "QUALIFIED")

            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            self.assertEqual(engine.state(ev2["id"]), "done")
            second = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(second["status"], "DUPLICATE_PROPOSAL")
            self.assertIs(second["suppressed_duplicate"], True)
            self.assertEqual(second["proposals"], [])
            self._assert_hold_invariants(second)

    def test_policy_deny_never_invokes_harness(self) -> None:
        calls = 0
        inner = nxdo_advisory_harness()

        def counting_harness(plan: dict[str, Any], key: str) -> dict[str, Any]:
            nonlocal calls
            calls += 1
            return inner(plan, key)

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            ev = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            engine.accept(ev)
            engine.step(lambda _ev: "deny", _make_route(), _valid_grant, counting_harness)

            self.assertEqual(engine.state(ev["id"]), "denied")
            self.assertEqual(calls, 0)

    def test_missing_or_expired_grant_emits_urg_gap_without_calling_harness(self) -> None:
        calls = 0
        inner = nxdo_advisory_harness()

        def counting_harness(plan: dict[str, Any], key: str) -> dict[str, Any]:
            nonlocal calls
            calls += 1
            return inner(plan, key)

        def expired_grant(_ev: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any]:
            return {
                "id": "urn:example:grant:expired",
                "uri": plan["uri"],
                "mode": plan["mode"],
                "expires_at": instant(AT_US - 1_000_000),
            }

        for label, grant_fn in (("missing", lambda _e, _p: None), ("expired", expired_grant)):
            with self.subTest(grant=label), tempfile.TemporaryDirectory() as tmp:
                engine = self._new_reactor(tmp)
                ev = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
                engine.accept(ev)
                engine.step(_allow_policy, _make_route(), grant_fn, counting_harness)

                self.assertEqual(engine.state(ev["id"]), "gap")
                gap = self._last_receipt(engine)["data"]["gap"]
                self.assertIsNotNone(gap)
                self.assertEqual(gap["schema"], "wellmanifest.urg/gap/v1alpha2")
                self.assertEqual(gap["property"], "reaction.grant")
                self.assertEqual(calls, 0)

    def test_execute_mode_and_extra_payload_keys_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            harness = nxdo_advisory_harness()

            ev_exec = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            engine.accept(ev_exec)
            engine.step(_allow_policy, _make_route(mode="execute"), _valid_grant, harness)
            self.assertEqual(engine.state(ev_exec["id"]), "failed")
            exec_res = self._last_receipt(engine)["data"]["result"]
            self.assertEqual(exec_res["reason"], "nxdo_advisory_readback_requires_read_mode")
            self._assert_hold_invariants(exec_res)

            ev_extra = _event(
                2,
                {
                    "ranking_report": _ranking_report(),
                    "now_utc": NOW_UTC,
                    "write_ticket": True,
                },
            )
            engine.accept(ev_extra)
            engine.step(_allow_policy, _make_route(mode="read"), _valid_grant, harness)
            self.assertEqual(engine.state(ev_extra["id"]), "failed")
            extra_res = self._last_receipt(engine)["data"]["result"]
            self.assertEqual(extra_res["reason"], "invalid_nxdo_advisory_payload")
            self._assert_hold_invariants(extra_res)

    def test_stale_ungranted_leaked_or_escalated_reports_hold_and_do_not_pollute_dedupe(self) -> None:
        leaked_host_path = "/" + "h" + "ome/exampleuser/secret.txt"
        bad_reports = {
            "stale": _ranking_report(observed_at="2026-12-29T17:00:00Z", ttl_seconds=60),
            "missing_grant_ref": _ranking_report(grant_ref=""),
            "disallowed_effect": _ranking_report(effect="write"),
            "production_gate_open": _ranking_report(production_gate="OPEN"),
            "host_path_leak": _ranking_report(
                items=[
                    {
                        "dedupe_key": "repo:leak",
                        "source_reasons": [leaked_host_path],
                    }
                ]
            ),
        }
        harness = nxdo_advisory_harness()
        for label, bad_report in bad_reports.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                engine = self._new_reactor(tmp)
                ev = _event(1, {"ranking_report": bad_report, "now_utc": NOW_UTC})
                engine.accept(ev)
                engine.step(_allow_policy, _make_route(), _valid_grant, harness)
                self.assertEqual(engine.state(ev["id"]), "failed")
                result = self._last_receipt(engine)["data"]["result"]
                self.assertEqual(result["receipt"]["status"], "HOLD")
                self.assertIsNone(result["markdown_receipt"])
                self._assert_hold_invariants(result)

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            valid_ev = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            engine.accept(valid_ev)
            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            self.assertEqual(engine.state(valid_ev["id"]), "done")
            valid_receipt = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(valid_receipt["status"], "QUALIFIED")
            self.assertIs(valid_receipt["suppressed_duplicate"], False)

    def test_deterministic_markdown_digest_across_isolated_runs(self) -> None:
        payload = {"ranking_report": _ranking_report(), "now_utc": NOW_UTC}
        with tempfile.TemporaryDirectory() as tmp_a, tempfile.TemporaryDirectory() as tmp_b:
            eng_a = self._new_reactor(tmp_a)
            eng_b = self._new_reactor(tmp_b)
            eng_a.accept(_event(1, payload))
            eng_b.accept(_event(1, payload))
            eng_a.step(_allow_policy, _make_route(), _valid_grant, nxdo_advisory_harness())
            eng_b.step(_allow_policy, _make_route(), _valid_grant, nxdo_advisory_harness())

            res_a = self._last_receipt(eng_a)["data"]["result"]
            res_b = self._last_receipt(eng_b)["data"]["result"]
            self.assertEqual(res_a["receipt"]["report_digest"], res_b["receipt"]["report_digest"])
            self.assertEqual(
                res_a["markdown_receipt"]["markdown_digest"],
                res_b["markdown_receipt"]["markdown_digest"],
            )
            self.assertEqual(
                res_a["markdown_receipt"]["markdown"],
                res_b["markdown_receipt"]["markdown"],
            )

    def test_unknown_state_and_duplicate_in_report_fail_closed_in_reactor(self) -> None:
        harness = nxdo_advisory_harness()
        bad_cases = {
            "unknown_state": _ranking_report(
                items=[
                    {
                        "dedupe_key": "repo:item-eligible",
                        "backlog_state": "UNKNOWN",
                        "source_reasons": ["state unresolved"],
                    }
                ]
            ),
            "duplicate_item": _ranking_report(
                items=[
                    {
                        "dedupe_key": "repo:item-eligible",
                        "backlog_state": "OPEN",
                        "source_reasons": ["first copy"],
                    },
                    {
                        "dedupe_key": "repo:item-eligible",
                        "backlog_state": "OPEN",
                        "source_reasons": ["second copy"],
                    },
                ]
            ),
        }
        for label, bad_report in bad_cases.items():
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                engine = self._new_reactor(tmp)
                ev = _event(1, {"ranking_report": bad_report, "now_utc": NOW_UTC})
                engine.accept(ev)
                engine.step(_allow_policy, _make_route(), _valid_grant, harness)
                self.assertEqual(engine.state(ev["id"]), "failed")
                result = self._last_receipt(engine)["data"]["result"]
                self.assertEqual(result["receipt"]["status"], "HOLD")
                self.assertEqual(result["receipt"]["proposals"], [])
                self.assertIsNone(result["markdown_receipt"])
                self._assert_hold_invariants(result)

        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            valid_ev = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            engine.accept(valid_ev)
            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            self.assertEqual(engine.state(valid_ev["id"]), "done")
            valid_receipt = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(valid_receipt["status"], "QUALIFIED")
            self.assertEqual([p["dedupe_key"] for p in valid_receipt["proposals"]], ["repo:item-eligible"])

    def test_changed_snapshot_suppresses_already_proposed_finding(self) -> None:
        harness = nxdo_advisory_harness()
        with tempfile.TemporaryDirectory() as tmp:
            engine = self._new_reactor(tmp)
            ev1 = _event(1, {"ranking_report": _ranking_report(), "now_utc": NOW_UTC})
            engine.accept(ev1)
            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            first = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(first["status"], "QUALIFIED")
            self.assertEqual([p["dedupe_key"] for p in first["proposals"]], ["repo:item-eligible"])

            changed_report = _ranking_report(
                snapshot_digest="sha256:" + "e" * 64,
                items=[
                    {
                        "dedupe_key": "repo:item-eligible",
                        "repository": "wellmanifest/report",
                        "target_ref": "task-101",
                        "strategy_rank": 1,
                        "backlog_state": "OPEN",
                        "source_reasons": ["same finding on newer snapshot"],
                    },
                    {
                        "dedupe_key": "repo:item-new",
                        "repository": "wellmanifest/report",
                        "target_ref": "task-102",
                        "strategy_rank": 2,
                        "backlog_state": "OPEN",
                        "source_reasons": ["new finding on newer snapshot"],
                    },
                ],
            )
            ev2 = _event(2, {"ranking_report": changed_report, "now_utc": NOW_UTC})
            engine.accept(ev2)
            engine.step(_allow_policy, _make_route(), _valid_grant, harness)
            second = self._last_receipt(engine)["data"]["result"]["receipt"]
            self.assertEqual(second["status"], "QUALIFIED")
            self.assertEqual([p["dedupe_key"] for p in second["proposals"]], ["repo:item-new"])
            self.assertEqual(
                [s["reason"] for s in second["skipped_protected"]],
                ["duplicate_finding_across_snapshots"],
            )
            self.assertEqual(
                [s["dedupe_key"] for s in second["skipped_protected"]],
                ["repo:item-eligible"],
            )
            self._assert_hold_invariants(second)


if __name__ == "__main__":
    unittest.main()
