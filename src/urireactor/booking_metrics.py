# SPDX-License-Identifier: Apache-2.0
"""Read-only Booking Bridge cohort measurements, in milliseconds and PLN grosz.

One row per synthetic intent (including nonresponders), not per message.
The host supplies verified service receipts independently of URI Bus booking
observations. The retrospective may recommend review but never execute it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from statistics import median
from typing import Iterable, Mapping

COSTS = (
    "number",
    "inbound",
    "outbound",
    "minutes",
    "media",
    "llm",
    "stt",
    "tts",
    "infrastructure",
    "psp",
    "refund_fees",
)
FLAGS = ("conflict", "manual", "opt_out", "unknown", "cancelled", "no_show")


@dataclass(frozen=True, repr=False)
class Intent:
    token: str
    intake_ms: int
    first_reply_ms: int | None = None
    first_offer_ms: int | None = None
    booked_ms: int | None = None
    booking_id: str | None = None
    flags: frozenset[str] = frozenset()


@dataclass(frozen=True, repr=False)
class Completion:
    booking_id: str
    receipt: str
    completed_ms: int
    verified: bool


def _time(value):
    return type(value) is int and value >= 0


def _key(value):
    return (
        type(value) is str
        and re.fullmatch(r"(?:DEMO-[A-Za-z0-9_-]{1,75}|[0-9a-f]{64})", value)
        is not None
    )


def _latency(values):
    series = sorted(values)
    count = len(series)
    return {
        "n": count,
        "p50_ms": median(series) if count else None,
        "p95_ms": series[(95 * count + 99) // 100 - 1] if count else None,
    }


def _per(total, n):
    return total / n if n and total is not None else None


def measure(
    intents: Iterable[Intent],
    outcomes: Iterable[Mapping],
    receipts: Iterable[Completion],
    costs: Mapping[str, int | None],
) -> dict:
    """Use BookingProjection.outcomes() and a separate verified completion ledger.

    Missing, unpriced costs are never zero. p50 uses the median and p95 the
    nearest rank. Fail closed on ambiguous correlation or duplicated credits.
    """
    if set(costs) - set(COSTS) or any(
        v is not None and not _time(v) for v in costs.values()
    ):
        raise ValueError("invalid cohort cost")
    missing = [key for key in COSTS if costs.get(key) is None]
    total = None if missing else sum(costs.values())
    rows = {}
    for item in intents:
        if (
            not _key(item.token)
            or item.token in rows
            or not _time(item.intake_ms)
            or not isinstance(item.flags, frozenset)
            or item.flags.difference(FLAGS)
            or (item.booking_id is None) != (item.booked_ms is None)
            or (
                item.booking_id is not None
                and (not _key(item.booking_id) or item.first_offer_ms is None)
            )
        ):
            raise ValueError("invalid intent or duplicate")
        for t in (item.first_reply_ms, item.first_offer_ms, item.booked_ms):
            if t is not None and (not _time(t) or t < item.intake_ms):
                raise ValueError("invalid event time")
        if item.booked_ms is not None and item.booked_ms < item.first_offer_ms:
            raise ValueError("booking before offer")
        rows[item.token] = item

    booked = {}
    observed = set()
    for event in outcomes:
        token = event["request_id"]
        key = event["booking_id"]
        if token not in rows or not _key(key) or key in observed:
            raise ValueError("uncorrelated booking or replay")
        observed.add(key)
        if event["status"] != "BOOKED":
            continue
        row = rows[token]
        if (
            row.booking_id != key
            or row.flags.intersection({"cancelled", "unknown"})
            or event.get("payment") not in ("NONE", "PAID")
        ):
            raise ValueError("conflicting booking evidence")
        booked[key] = row

    completed = set()
    proofs = set()
    for receipt in receipts:
        if receipt.verified is not True:
            continue
        key = receipt.booking_id
        if (
            key not in booked
            or key in completed
            or not _key(receipt.receipt)
            or receipt.receipt in proofs
            or "no_show" in booked[key].flags
            or not _time(receipt.completed_ms)
            or receipt.completed_ms < booked[key].booked_ms
        ):
            raise ValueError("unmatched or conflicting completion evidence")
        completed.add(key)
        proofs.add(receipt.receipt)

    n = len(rows)
    delays = {
        label: _latency(
            getattr(row, field) - row.intake_ms
            for row in group
            if getattr(row, field) is not None
        )
        for label, field, group in [
            ("reply", "first_reply_ms", rows.values()),
            ("offer", "first_offer_ms", rows.values()),
            ("booked", "booked_ms", booked.values()),
        ]
    }
    flags = {name: sum(name in row.flags for row in rows.values()) for name in FLAGS}
    unmatched = sum(
        row.booking_id is not None and row.booking_id not in observed
        for row in rows.values()
    )
    return {
        "schema": "urireactor.booking.metrics/v1",
        "synthetic": True,
        "execution_authority": False,
        "intents": n,
        "options": delays["offer"]["n"],
        "booked": len(booked),
        "completed": len(completed),
        "option_rate": _per(delays["offer"]["n"], n),
        "completed_rate": _per(len(completed), n),
        "automatic_booking_share": _per(
            sum("manual" not in row.flags for row in booked.values()), len(booked)
        ),
        "latency": delays,
        "flags": flags,
        "unmatched": unmatched,
        "cost_minor": {
            "currency": "PLN",
            "missing": missing,
            "total": total,
            "per_intent": _per(total, n),
            "per_completed": _per(total, len(completed)),
        },
    }


def retrospective_tasks(intents: Iterable[Intent]) -> dict:
    """Independent synthetic paths for bottlenecks.pipeline.analyze_pipeline.

    Only measured consecutive stages travel. Omit unobserved intervals rather
    than feeding zeroes to the critical-path calculation. Never export IDs.
    """
    tasks = []
    for number, row in enumerate(intents):
        if row.first_offer_ms is None:
            continue
        previous = row.intake_ms
        deps = []
        for name, value in (("offer", row.first_offer_ms), ("booking", row.booked_ms)):
            if value is None:
                break
            if not _time(previous) or not _time(value) or value < previous:
                raise ValueError("invalid event time")
            label = f"{name}-{number}"
            tasks.append(
                {"name": label, "duration": (value - previous) / 1000, "deps": deps}
            )
            previous = value
            deps = [label]
    return {"tasks": tasks}
