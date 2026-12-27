import hashlib
import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from urireactor.calibration_readback import calibration_observation

SEEN = int(datetime(2026, 12, 25, 2, tzinfo=timezone.utc).timestamp()) * 1_000_000
TTL = 60_000_000
LEFT_OUT = ("open", "late", "unproven", "not_completed", "unmeasured", "no_estimate")


def record(inside=8, below=0, above=2, deviation=30, **changes):
    """The default equals examples/forecast.json of conversation-protocol at abd68c9."""
    measured = inside + below + above
    return {
        "schema": "wellmanifest.conversation/calibration/v1alpha1", "cohort": "review",
        "from": "started", "to": "finished", "at": "2026-12-25T02:00:00Z",
        "state": "usable" if measured >= 9 else "insufficient", "measured": measured,
        "counts": {"inside": inside, "below": below, "above": above, **dict.fromkeys(LEFT_OUT, 0)},
        "middle_deviation_seconds": deviation,
    } | changes


def read(doc, **options):
    raw = doc if isinstance(doc, bytes) else json.dumps(doc).encode()
    args = {"expected_sha256": hashlib.sha256(raw).hexdigest(), "cohort": "review", "start": "started",
            "end": "finished", "now": SEEN + 1, "max_age_us": TTL}
    return calibration_observation(raw, **(args | options))


class CalibrationTests(unittest.TestCase):
    def refuse(self, doc, **options):
        with self.assertRaisesRegex(ValueError, "^invalid or unbound forecast calibration$"):
            read(doc, **options)

    def test_current_usable_record(self):
        view = read(record())
        self.assertEqual((view["state"], view["history"], view["usable"]), ("CURRENT", "usable", True))
        self.assertEqual((view["measured"], view["counts"]["above"], view["middle_deviation_seconds"]), (10, 2, 30))
        self.assertEqual(view["observed_at"], "urt:v1:instant:2026-12-25T02:00:00Z")
        self.assertIs(view["execution_allowed"], False)
        self.assertEqual(read(record()), view)

    def test_minimum_history(self):
        for inside, usable in ((8, False), (9, True)):
            view = read(record(inside, 0, 0, 5))
            self.assertEqual((view["usable"], view["middle_deviation_seconds"]), (usable, 5 if usable else None))
            self.assertEqual(view["measured"], inside)
        view = read(record(0, 0, 0, None))
        self.assertEqual((view["history"], view["middle_deviation_seconds"]), ("insufficient", None))

    def test_left_out_work_stays_visible(self):
        doc = record()
        doc["counts"].update(open=4, not_completed=3)
        view = read(doc)
        self.assertEqual((view["counts"]["open"], view["counts"]["not_completed"], view["measured"]), (4, 3, 10))

    def test_age_boundaries_withhold_the_result(self):
        for now, state in ((SEEN - 1, "FUTURE"), (SEEN, "CURRENT"), (SEEN + TTL - 1, "CURRENT"), (SEEN + TTL, "STALE")):
            view = read(record(), now=now)
            self.assertEqual((view["state"], view["usable"]), (state, state == "CURRENT"))
            self.assertEqual(view["middle_deviation_seconds"], 30 if state == "CURRENT" else None)

    def test_identity_is_chosen_by_the_caller(self):
        for options in ({"cohort": "build"}, {"start": "issued"}, {"end": "delivered"}, {"cohort": "Review"},
                        {"cohort": None}, {"start": ["started"]}, {"expected_sha256": "0" * 64},
                        {"expected_sha256": None}, {"now": -1}, {"now": True}, {"now": 1.0}, {"max_age_us": 0},
                        {"max_age_us": True}, {"max_age_us": 10**30}):
            with self.subTest(options):
                self.refuse(record(), **options)

    def test_contradictory_counts(self):
        for changes in ({"measured": 9}, {"measured": 10.0}, {"measured": True}, {"state": "insufficient"},
                        {"state": "good"}, {"counts": {}}, {"counts": None}, {"extra": 1}, {"schema": "other/v1"},
                        {"middle_deviation_seconds": None}, {"middle_deviation_seconds": True},
                        {"middle_deviation_seconds": 1.5}):
            with self.subTest(changes):
                self.refuse(record(**changes))
        for value in (-1, 1.0, True, "1", None):
            doc = record()
            doc["counts"]["open"] = value
            with self.subTest(value):
                self.refuse(doc)
        self.refuse(record(8, 0, 0, 5) | {"state": "usable"})
        self.refuse(record(0, 0, 0, 0))

    def test_deviation_sign_follows_the_majority(self):
        for doc in (record(0, 5, 4, 1), record(4, 0, 5, -1), record(4, 0, 5, 0), record(0, 10, 0, 0),
                    record(4, 0, 6, 0)):
            with self.subTest(doc["counts"]):
                self.refuse(doc)
        # Four of nine on one side leave the median free, and so do five of ten above it.
        for doc in (record(5, 4, 0, 7), record(5, 0, 4, -7), record(5, 0, 5, -7), record(0, 5, 5, -1)):
            with self.subTest(doc["counts"]):
                self.assertTrue(read(doc)["usable"])

    def test_malformed_bytes(self):
        text = json.dumps(record())
        duplicate = text.replace('"measured": 10', '"measured": 10, "measured": 10').encode()
        for raw in (b"", b"[]", b"null", b"{", b"\xff", b"[" * 9000, duplicate, text.encode() + b" " * 16_384):
            with self.subTest(raw[:12]):
                self.refuse(raw)
        self.assertNotEqual(duplicate, text.encode())
        with self.assertRaises(ValueError):
            calibration_observation(text, expected_sha256=hashlib.sha256(text.encode()).hexdigest(), cohort="review",
                                    start="started", end="finished", now=SEEN, max_age_us=TTL)

    def test_time_must_exist(self):
        for at in ("2026-02-30T00:00:00Z", "2026-12-25T02:00:00+00:00", "2026-12-25", "1969-12-31T23:59:59Z", 0, None):
            with self.subTest(at):
                self.refuse(record(at=at))


if __name__ == "__main__":
    unittest.main()
