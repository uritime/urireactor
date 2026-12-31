# SPDX-License-Identifier: Apache-2.0
import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.booking_metrics import (
    COSTS,
    Completion,
    Intent,
    measure,
    retrospective_tasks,
)

FEES = dict.fromkeys(COSTS, 10)
ROW = Intent("DEMO-A", 1000, 1500, 2000, 3000, "DEMO-BOOKING")
EVENT = dict(
    request_id=ROW.token, booking_id=ROW.booking_id, status="BOOKED", payment="NONE"
)
DONE = Completion(ROW.booking_id, "DEMO-RECEIPT", 5000, True)


class BookingMetricsTest(unittest.TestCase):
    def test_full_cohort_and_no_identity_export(self):
        other = Intent("DEMO-B", 1000, flags=frozenset({"opt_out", "unknown"}))
        result = measure([ROW, other], [EVENT], [DONE], FEES)
        assert (
            result["intents"],
            result["options"],
            result["booked"],
            result["completed"],
        ) == (2, 1, 1, 1)
        assert result["completed_rate"] == result["option_rate"] == 0.5
        assert result["flags"]["unknown"] == result["flags"]["opt_out"] == 1
        assert result["cost_minor"]["per_intent"] == sum(FEES.values()) / 2
        assert result["cost_minor"]["per_completed"] == sum(FEES.values())
        assert result["latency"]["booked"] == {"n": 1, "p50_ms": 2000, "p95_ms": 2000}
        assert "DEMO-" not in json.dumps(result) and not result["execution_authority"]

    def test_payments_or_missing_receipts_are_not_completion(self):
        for status in [
            "PAYMENT_CONFIRMED",
            "PAYMENT_RECONCILE",
            "CANCELLED",
            "EXPIRED",
            "PROVIDER_CONFIRMED",
        ]:
            with self.subTest(case=(status)):
                result = measure([ROW], [EVENT | dict(status=status)], [], FEES)
                assert result["booked"] == result["completed"] == 0
                assert result["cost_minor"]["per_completed"] is None
                with self.assertRaises(ValueError):
                    measure([ROW], [EVENT | dict(status=status)], [DONE], FEES)

    def test_no_show_manual_and_unverified(self):
        r = measure(
            [replace(ROW, flags=frozenset({"manual", "no_show"}))],
            [EVENT],
            [replace(DONE, verified=1)],
            FEES,
        )
        assert (
            r["booked"] == 1
            and r["completed"] == 0
            and r["automatic_booking_share"] == 0
        )
        assert r["flags"]["no_show"] == 1
        with self.assertRaises(ValueError):
            measure([replace(ROW, flags=frozenset({"no_show"}))], [EVENT], [DONE], FEES)

    def test_bad_order_or_duplicate_never_credited(self):
        for rows, events, receipts in [
            ([ROW, ROW], [EVENT], []),
            ([ROW], [EVENT, EVENT], []),
            ([ROW], [EVENT], [DONE, DONE]),
            ([ROW], [EVENT], [replace(DONE, completed_ms=2999)]),
            ([ROW], [], [DONE]),
            ([replace(ROW, first_offer_ms=4000)], [EVENT], []),
            ([replace(ROW, intake_ms=True)], [EVENT], []),
            ([ROW], [EVENT | dict(request_id="DEMO-unrelated")], []),
            ([ROW], [EVENT | dict(payment="FAILED")], []),
            ([ROW], [EVENT | dict(booking_id="DEMO-wrong")], []),
        ]:
            with self.subTest(case=(rows, events, receipts)):
                with self.assertRaises(ValueError):
                    measure(rows, events, receipts, FEES)

    def test_cost_units(self):
        for fees in [{"tip": 10}, {"minutes": True}, {"inbound": -1}, {"tts": 1.5}]:
            with self.subTest(case=(fees)):
                with self.assertRaises(ValueError):
                    measure([], [], [], fees)

    def test_nulls_and_missing_evidence_are_explicit(self):
        result = measure([], [], [], {})
        assert (
            result["option_rate"] is None
            and result["latency"]["reply"]["p50_ms"] is None
        )
        r = measure([ROW], [], [], FEES | dict(media=None))
        assert r["cost_minor"]["total"] is None and r["cost_minor"]["missing"] == [
            "media"
        ]
        assert r["unmatched"] == 1 and r["booked"] == 0

    def test_percentiles_keep_the_tail_and_nonresponders(self):
        rows = [Intent(f"DEMO-{n}", 0, first_offer_ms=n) for n in range(1, 21)]
        result = measure(rows + [Intent("DEMO-X", 0)], [], [], {})
        assert result["latency"]["offer"] == dict(n=20, p50_ms=10.5, p95_ms=19)
        assert result["option_rate"] == 20 / 21

    def test_bottlenecks_paths_do_not_guess_missing_steps(self):
        tasks = retrospective_tasks([ROW, Intent("DEMO-X", 0)])["tasks"]
        assert tasks == [
            dict(name="offer-0", duration=1.0, deps=[]),
            dict(name="booking-0", duration=1.0, deps=["offer-0"]),
        ]
        with self.assertRaises(ValueError):
            retrospective_tasks([replace(ROW, booked_ms=1000)])

    def test_native_uri_bus_opaque_references_are_not_raw_demo_tokens(self):
        row = replace(ROW, token="a" * 64, booking_id="b" * 64)
        event = EVENT | dict(request_id=row.token, booking_id=row.booking_id)
        proof = replace(DONE, booking_id=row.booking_id)
        summary = measure([row], [event], [proof], FEES)
        assert summary["completed"] == 1 and row.token not in json.dumps(summary)
        for malformed in ("a" * 63, "A" * 64, "a" * 65, "DEMO-free text"):
            with self.assertRaises(ValueError):
                measure([replace(row, token=malformed)], [], [], {})
