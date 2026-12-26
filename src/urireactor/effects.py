"""Bind repeated deliveries to one existing Reactor record (docs/EFFECTS.md)."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass

from .reactor import _URI, EVENT, ReactorError, _digest, _event, _text, micros

_SHA = re.compile(r"[0-9a-f]{64}")


def _require(condition):
    if not condition:
        raise ReactorError("REACTOR-EFFECT", "missing or inconsistent protected effect binding")


def plan_digest(plan):
    """Digest the full executable plan. Transport and scheduling hints belong outside the plan."""
    _require(type(plan) is dict and set(plan) == {"uri", "mode", "cost", "payload"}
             and plan["mode"] == "execute" and isinstance(plan["uri"], str) and _URI.fullmatch(plan["uri"])
             and type(plan["cost"]) is int and plan["cost"] >= 0 and type(plan["payload"]) is dict)
    raw = _text(plan)
    _require(json.loads(raw) == plan)
    return _digest(raw)


@dataclass(frozen=True)
class EffectIntent:
    """An authenticated intent from the protected owner. Never construct from incoming event data."""

    effect_id: str
    scope: str
    subject: str
    revision: str
    source: str
    event_type: str
    at: str
    expires_at: str
    policy_sha256: str
    profile_sha256: str
    artifact_sha256: str
    target: str
    plan_sha256: str

    def __post_init__(self):
        _require(all(type(v) is str and v.isprintable() and 0 < len(v) <= 2000 and v == v.strip()
                     for v in vars(self).values()))
        _require(_URI.fullmatch(self.effect_id) and _URI.fullmatch(self.target))
        _require(all(_SHA.fullmatch(v) for v in (self.policy_sha256, self.profile_sha256, self.artifact_sha256,
                                                self.plan_sha256)))
        _event(self._canonical())

    @property
    def event_id(self):
        # Changes to any other field must conflict with the original record, never bypass it.
        return "urn:urireactor:effect:" + _digest(self.effect_id)

    @property
    def digest(self):
        return _digest(_text(asdict(self)))

    def _canonical(self):
        return {"schema": EVENT, "id": self.event_id, "scope": self.scope, "subject": self.subject,
                "source": self.source, "type": self.event_type, "at": self.at, "expires_at": self.expires_at,
                "data": {"intent": asdict(self)}}


def accept_effect(reactor, delivery, resolve):
    """Return (canonical event ID, accepted or repeated) after trusted, transport-specific verification.

    The resolver independently authenticates the complete delivery and maps its ID to an existing protected
    intent. No other part of the adapter forwards delivery IDs, data or credentials to a plan.
    """
    raw = _event(delivery)
    message = json.loads(raw)
    try:
        intent = resolve(json.loads(raw))
    except Exception:  # noqa: BLE001 - avoid exposing authentication or transport details.
        raise ReactorError("REACTOR-EFFECT", "could not authenticate the delivery") from None
    _require(type(intent) is EffectIntent)
    event = intent._canonical()
    _require(all(message[k] == event[k] for k in ("scope", "subject", "source", "type")))
    _require(micros(intent.at) <= micros(message["at"]) <= reactor._clock() < micros(intent.expires_at)
             <= micros(message["expires_at"]))
    return intent.event_id, reactor.accept(event)


def _bound(event):
    intent = EffectIntent(**event["data"]["intent"])
    _require(intent._canonical() == event)
    return intent


def step_effect(reactor, policy, route, grant, harness):
    """Use only with a dedicated stream. Recheck the protected intent on each attempt, including retries.

    Policy and route receive the intent. The grant owner receives the intent and a detached copy of the exact
    plan, and must independently confirm the current intent digest. The core rechecks grant expiry at start.
    """
    window = None

    def decide(event):
        intent = _bound(event)
        if reactor._clock() < micros(intent.at):
            return None
        return policy(intent)

    def plan_for(event):
        intent = _bound(event)
        plan = route(intent)
        _require(plan_digest(plan) == intent.plan_sha256)
        return json.loads(_text(plan))

    def authorize(event, plan):
        nonlocal window
        intent = _bound(event)
        _require(plan_digest(plan) == intent.plan_sha256)
        permission = grant(intent, json.loads(_text(plan)))
        if type(permission) is not dict or permission.get("intent_sha256") != intent.digest:
            return None
        permission = permission.copy()
        start, end = micros(intent.at), micros(permission["expires_at"])
        if not start <= reactor._clock() < end <= micros(intent.expires_at):
            return None
        window = (intent.event_id, start, end)
        return permission

    def dispatch(plan, key):
        # A slow SQLite commit or wall-clock correction can invalidate a previously valid grant.
        if window is None or key != window[0] or not window[1] <= reactor._clock() < window[2]:
            return {"status": "again", "result": {"reason": "outside the approved window before dispatch"}}
        return harness(plan, key)

    return reactor.step(decide, plan_for, authorize, dispatch)
