import hashlib
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from test_readiness import SIGNAL, START, snapshot

from urireactor.queue_readback import queue_observation
from urireactor.reactor import instant
from urireactor.readiness import readiness
from urireactor.scope_readback import digest

TTL = 60_000_000
FAILED = "ticket_index_stale"
READY = "queue_ready"
LOST = "discovery_unreachable"
PIN = digest(snapshot())


def at(offset):
    return (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=START + offset)).isoformat()


def evidence(reason):
    status = {READY: 200, LOST: None}.get(reason, 503)
    return {"queue": "coding-agent", "state": "ready", "http_status": status, "reason": reason}


def sample(reason=FAILED, offset=10, run="a"):
    return {
        "event_type": "check.fact", "repository": "semcod/planfile", "operation": "ops.planfile-queue-discovery",
        "task_id": "central-coding-agent-ready", "failure_code": "queue-not-ready",
        "failure_category": reason, "evidence": evidence(reason), "status": "success" if reason == READY else "failure",
        "occurred_at": at(offset), "source_event_id": "monag-queue-" + run * 32 + "-" + at(offset),
        "summary": "Planfile queue discovery: " + reason, "_queue_recovery": {"seen_at": at(offset)},
    }


def pending(reason=FAILED):
    doc = sample(reason)
    doc["_queue_recovery"] = {"seen_at": at(20), "pending": {
        "invocation": "b" * 32, "observed_at": at(20), "evidence": evidence(READY),
    }}
    return doc


def raw(doc):
    return json.dumps(doc).encode()


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def read(doc, previous=None, **options):
    payload = raw(doc)
    args = {"expected_sha256": sha(payload), "snapshot_sha256": PIN, "max_age_us": TTL}
    if previous is not None:
        args.update(prior=raw(previous), prior_sha256=sha(raw(previous)), predecessor={"c" * 32: "b" * 32}.get)
    return queue_observation(payload, **(args | options))


def joined(item, now):
    return readiness(snapshot(), now=now, expected_sha256=PIN, central=[item, item])


class QueueTests(unittest.TestCase):
    def test_native_failure_is_a_separate_channel(self):
        item = read(sample())
        view = joined(item, START + 10)
        self.assertEqual(view["signal"], SIGNAL)
        self.assertFalse(view["execution_allowed"])
        self.assertEqual(view["central"]["coding-agent/ready"]["status"], "HTTP_503")
        self.assertEqual(view["central"]["coding-agent/pending"], {"state": "MISSING"})
        self.assertEqual(view["central"]["planfile/ready"], {"state": "MISSING"})
        self.assertEqual(item["evidence_sha256"], sha(raw(sample())))
        self.assertEqual(item["observed_at"], instant(START + 10))
        self.assertEqual(item["expires_at"], instant(START + 10 + TTL))

    def test_times_and_slot_boundary(self):
        for offset, state in ((9, "FUTURE"), (10, "CURRENT"), (10 + TTL - 1, "CURRENT"), (10 + TTL, "STALE")):
            with self.subTest(offset=offset):
                view = joined(read(sample()), START + offset)
                self.assertEqual(view["central"]["coding-agent/ready"]["state"], state)
                self.assertEqual(view["signal"], SIGNAL if state == "CURRENT" else None)
        before = joined(read(sample(offset=-1)), START + 10)
        self.assertEqual(before["central"]["coding-agent/ready"]["state"], "STALE")
        self.assertIsNone(before["signal"])

    def test_projection_binding(self):
        item = read(sample(), snapshot_sha256="1" * 64)
        view = joined(item, START + 10)
        self.assertEqual(view["central"]["coding-agent/ready"], {"state": "CONFLICT"})
        self.assertIsNone(view["signal"])

    def test_connection_loss_does_not_infer_a_server_response(self):
        item = read(sample(LOST))
        self.assertEqual(item["status"], "UNREACHABLE")
        self.assertIsNone(joined(item, START + 10)["signal"])
        self.assertEqual(read(pending(LOST))["status"], "UNREACHABLE")

    def test_repeated_fact_or_pending_success_cannot_refresh_an_incident(self):
        again = sample()
        again["_queue_recovery"]["seen_at"] = at(2 * TTL)
        for doc in (again, pending()):
            item = read(doc)
            self.assertEqual(item["observed_at"], instant(START + 10))
            self.assertEqual(item["status"], "HTTP_503")
            self.assertIsNone(joined(item, START + 2 * TTL)["signal"])

    def test_successful_response_is_not_a_recovery_pair(self):
        response = sample(READY, 30, "c")
        self.assertEqual(read(response)["status"], "HTTP_200")
        self.assertIsNone(joined(read(response), START + 30)["signal"])

    def test_recovery_requires_two_distinct_probes(self):
        current = sample(READY, 30, "c")
        for reason in (LOST, FAILED):
            first = pending(reason)
            item = read(current, first)
            self.assertEqual(item["status"], "READY_CONFIRMED")
            self.assertEqual(item["observed_at"], instant(START + 30))
            self.assertEqual(item["evidence_sha256"], digest([sha(raw(first)), sha(raw(current))]))
            self.assertEqual(item, read(current, first))
            view = joined(item, START + 30)
            self.assertIsNone(view["signal"])
            self.assertFalse(view["execution_allowed"])

    def test_intervening_invocation_or_missing_history(self):
        def unavailable(run):
            raise OSError("private diagnostic")

        current = sample(READY, 30, "c")
        for lookup in (None, {}, {}.get, unavailable, {"c" * 32: "f" * 32}.get, lambda run: True):
            with self.assertRaisesRegex(ValueError, "^invalid or unbound ready queue observation$"):
                read(current, pending(), predecessor=lookup)
        with self.assertRaises(ValueError):
            read(current, predecessor={}.get)

    def test_bad_pair_cannot_fall_back_to_success(self):
        current = sample(READY, 30, "c")
        repeat = sample(READY, 30, "c")
        repeat["_queue_recovery"]["seen_at"] = at(40)
        for prior in (sample(), sample(READY), current):
            with self.assertRaises(ValueError):
                read(current, prior)
        for second in (repeat, pending(), sample(), sample(READY, 30, "a"), sample(READY, 30, "b"),
                       sample(READY, 20, "c"), sample(READY, 19, "c")):
            with self.assertRaises(ValueError):
                read(second, pending())
        for options in ({"prior_sha256": "0" * 64}, {"prior": None}, {"prior_sha256": None}):
            with self.assertRaises(ValueError):
                read(current, pending(), **options)

    def test_exact_native_identity_and_no_extras(self):
        for key in sample():
            doc = sample()
            del doc[key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                read(doc)
        for key, value in (("task_id", "another"), ("repository", "other/project"), ("operation", "other"),
                           ("source_event_id", None), ("source_event_id", sample(FAILED, 11)["source_event_id"]),
                           ("status", "success"), ("failure_category", READY), ("summary", "other"),
                           ("extra", True), ("_queue_recovery", None), ("_queue_recovery", {"seen_at": at(9)})):
            with self.subTest(key=key), self.assertRaises(ValueError):
                read(sample() | {key: value})

    def test_ambiguous_queue_and_unusable_http_result(self):
        for key, value in (("queue", "another"), ("state", "pending"), ("http_status", True),
                           ("http_status", 503.0), ("http_status", 200), ("http_status", 500),
                           ("http_status", None), ("reason", READY), ("extra", "text")):
            doc = sample()
            doc["evidence"][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                read(doc)
        for status, reason in ((200, "discovery_response_mismatch"), (503, LOST), (503, "not a code")):
            doc = sample(reason)
            doc["evidence"]["http_status"] = status
            with self.assertRaises(ValueError):
                read(doc)

    def test_malformed_pending_cannot_confirm_or_refresh(self):
        for key, value in (("invocation", "a" * 32), ("invocation", None), ("observed_at", at(11)),
                           ("evidence", evidence(LOST)), ("evidence", evidence(READY) | {"http_status": 200.0}),
                           ("evidence", evidence(READY) | {"queue": "another"}), ("extra", True)):
            doc = pending()
            doc["_queue_recovery"]["pending"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                read(sample(READY, 30, "c"), doc)
        malformed = sample(READY)
        malformed["_queue_recovery"] = pending()["_queue_recovery"]
        with self.assertRaises(ValueError):
            read(malformed)

    def test_strict_original_bytes(self):
        doc = raw(sample())
        for data in (b"[]", b"{", b"\xff", doc + b" " * 16384, b"[" * 1500 + b"]" * 1500,
                     doc.replace(b'"http_status": 503', b'"http_status": 200, "http_status": 503')):
            with self.assertRaises(ValueError):
                queue_observation(data, expected_sha256=sha(data), snapshot_sha256=PIN, max_age_us=TTL)
        for options in ({"expected_sha256": sha(doc + b" ")}, {"snapshot_sha256": "bad"},
                        {"max_age_us": 0}, {"max_age_us": True}, {"max_age_us": 2**100}):
            with self.assertRaises(ValueError):
                read(sample(), **options)

    def test_time_requires_native_utc_precision(self):
        for bad in (at(10).replace("+00:00", ""), at(10).replace("+00:00", "-01:00"),
                    at(10).replace("+00:00", "1+00:00"), "1970-01-00T00:00:00+00:00", None):
            with self.assertRaises(ValueError):
                read(sample() | {"_queue_recovery": {"seen_at": bad}})

    def test_result_omits_invocation_and_detail(self):
        item = read(sample("some_private_code"))
        self.assertEqual(set(item), {"source", "snapshot_sha256", "evidence_sha256",
                                     "observed_at", "expires_at", "status"})
        for value in ("some_private_code", "monag-queue-", "semcod/planfile", "central-coding-agent-ready"):
            self.assertNotIn(value, json.dumps(item))
