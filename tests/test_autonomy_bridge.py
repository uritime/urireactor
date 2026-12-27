"""Tests for the bounded Validator/UriBus autonomy incident bridge."""

from __future__ import annotations

from pathlib import Path

import pytest

from urireactor import Limits, Reactor, instant
from urireactor.autonomy_bridge import (
    PROBE_URI,
    PROPOSAL_URI,
    autonomy_incident_policy,
    autonomy_incident_route,
    cotutorial_probe_harness,
    onedev_config_drift_event,
    process_autonomy_incidents,
    uribus_invalid_effect_event,
    validator_gap_events,
)

NOW_US = 1_798_411_000_000_000
STREAM = "urn:urireactor:autonomy:test"


def _grant_for_allowed(_event: dict, plan: dict) -> dict:
    return {
        "id": "urn:tellmesh:grant:probe-1",
        "uri": plan["uri"],
        "mode": plan["mode"],
        "expires_at": instant(NOW_US + 3_600_000_000),
    }


def test_validator_gaps_dedupe_and_route_to_cotutorial_probe(tmp_path: Path) -> None:
    discovery = {
        "gaps": [
            {
                "repository": "founder-pl/pay-obslugabiurowa-pl",
                "reason": "VALIDATOR_PROFILE_MISSING",
                "has_onedev": False,
                "candidate_checks": ["test"],
                "candidate_bases": ["main"],
            },
            {
                "repository": "founder-pl/pay-obslugabiurowa-pl",
                "reason": "VALIDATOR_PROFILE_MISSING",
                "has_onedev": False,
                "candidate_checks": ["test"],
                "candidate_bases": ["main"],
            },
            {
                "repository": "ignored/other",
                "reason": "UNRELATED_REASON",
            },
        ]
    }
    events = validator_gap_events(discovery, at_us=NOW_US)
    assert len(events) == 1
    assert events[0]["type"] == "validator.profile_missing"

    enqueued: list[dict] = []

    def fake_enqueue(payload: dict) -> dict:
        enqueued.append(payload)
        return {"created": True, "task": {"task_id": "tsk_probe_1", "queue_name": payload["queue"]}}

    reactor = Reactor(tmp_path / "reactor.sqlite", STREAM, lambda: NOW_US, Limits(lease=60))
    res = process_autonomy_incidents(
        reactor,
        events,
        grant=_grant_for_allowed,
        harness=cotutorial_probe_harness(fake_enqueue),
    )
    assert res["steps"] == 1
    assert res["states"][events[0]["id"]] == "done"
    assert len(enqueued) == 1
    assert enqueued[0]["kind"] == "probe"
    assert enqueued[0]["queue"] == "live:autonomy"

    # Re-ingesting the same gap event must be deduplicated cleanly by Reactor.
    res2 = process_autonomy_incidents(
        reactor,
        events,
        grant=_grant_for_allowed,
        harness=cotutorial_probe_harness(fake_enqueue),
    )
    assert res2["accepted"][0]["accept"] == "repeated"
    assert res2["steps"] == 0
    assert len(enqueued) == 1


def test_uribus_and_onedev_drift_route_to_planfile_proposals_without_merge(tmp_path: Path) -> None:
    ev_eff = uribus_invalid_effect_event(
        effect="merge",
        target_uri="pr://exef-pl/pay-exef-pl#2",
        at_us=NOW_US,
    )
    ev_cfg = onedev_config_drift_event(
        policy_path="workspace-ci.registry.policy",
        onedev_config="subactor/onedev-agent/.subactor/recovery/x/pr-coordinator.private.toml",
        at_us=NOW_US,
    )
    assert ev_eff["data"]["target_repository"] == "uritime/urtlog"
    assert ev_cfg["data"]["target_repository"] == "wellmanifest/registry"

    route = autonomy_incident_route(destination="proposal")
    plan_eff = route(ev_eff)
    assert plan_eff is not None and plan_eff["uri"] == PROPOSAL_URI
    assert plan_eff["payload"]["schema"] == "planfile.ticket-proposal.v1"
    assert plan_eff["payload"]["target_repository"] == "uritime/urtlog"

    seen: list[dict] = []

    def fake_propose(plan: dict, _key: str) -> dict:
        seen.append(plan)
        return {"status": "done", "result": {"ticket": "ticket-999", "created": True}}

    reactor = Reactor(tmp_path / "proposals.sqlite", STREAM, lambda: NOW_US, Limits(lease=60))
    res = process_autonomy_incidents(
        reactor,
        [ev_eff, ev_cfg],
        grant=_grant_for_allowed,
        harness=fake_propose,
        destination="proposal",
    )
    assert res["steps"] == 2
    assert all(st == "done" for st in res["states"].values())
    assert {p["payload"]["target_repository"] for p in seen} == {"uritime/urtlog", "wellmanifest/registry"}


def test_policy_and_harness_fail_closed_on_secrets_wrong_uri_and_unknown_errors(tmp_path: Path) -> None:
    bad_event = {
        "schema": "uritime.urireactor/event/v1alpha1",
        "id": "urn:urireactor:incident:merge:1",
        "source": "urn:test:src",
        "type": "pr.merge",
        "scope": "scope://github.com/exef-pl/pay-exef-pl",
        "subject": "urn:github:repo:exef-pl:pay-exef-pl",
        "at": instant(NOW_US),
        "expires_at": instant(NOW_US + 60_000_000),
        "data": {"target_repository": "exef-pl/pay-exef-pl"},
    }
    assert autonomy_incident_policy(bad_event) == "deny"
    assert (
        autonomy_incident_policy(
            {
                "type": "uribus.invalid_effect",
                "data": {"target_repository": "uritime/urtlog", "api_key": "x"},
            }
        )
        == "deny"
    )
    from urireactor.autonomy_bridge import _build_event

    with pytest.raises(ValueError, match="secret-bearing"):
        _build_event(
            incident_type="uribus.invalid_effect",
            source="urn:test:src",
            repository="uritime/urtlog",
            subject_key="k",
            data={"target_repository": "uritime/urtlog", "access_token": "x"},
            at_us=NOW_US,
        )

    harness = cotutorial_probe_harness(lambda _p: (_ for _ in ()).throw(RuntimeError("boom")))
    assert harness({"uri": "pr://exef-pl/pay-exef-pl#2", "mode": "execute", "payload": {"kind": "probe"}}, "k")["status"] == "failed"
    assert harness({"uri": PROBE_URI, "mode": "execute", "payload": {"kind": "shell"}}, "k")["status"] == "failed"
    assert harness({"uri": PROBE_URI, "mode": "execute", "payload": {"kind": "probe", "title": "x"}}, "k")["status"] == "unclear"

    # Missing grant stays in gap state (event is not a permission).
    ev = uribus_invalid_effect_event(effect="merge", target_uri="pr://exef-pl/pay-exef-pl#2", at_us=NOW_US)
    reactor = Reactor(tmp_path / "gap.sqlite", STREAM, lambda: NOW_US, Limits(lease=60))
    res = process_autonomy_incidents(
        reactor,
        [ev],
        grant=lambda _e, _p: None,
        harness=cotutorial_probe_harness(lambda _p: {"created": True, "task": {"task_id": "tsk_never"}}),
    )
    assert res["states"][ev["id"]] == "gap"
