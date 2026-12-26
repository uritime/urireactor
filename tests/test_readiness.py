import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.readiness import readiness
from urireactor.reactor import instant
from urireactor.scope_readback import digest

SECOND = 1_000_000
START = 1_800_000_000 * SECOND
END = START + 900 * SECOND
NOW = START + 120 * SECOND + 7
STREAM = "urn:urireactor:monitor:" + "1" * 64
SIGNAL = "LOCAL_READS_AND_CENTRAL_FAILURE"


def snapshot():
    return {
        "schema": "uritime.urireactor/project-readback/v1",
        "register_sha256": "a" * 64, "profile_sha256": "b" * 64,
        "execution_allowed": False, "runtime_evidence": "UNKNOWN",
        "slot": START // SECOND, "event_id": f"{STREAM}:{START // SECOND}",
        "receipt_seq": 3, "receipt_id": f"{STREAM}:3",
        "started_at": instant(START + 1), "observed_at": instant(START + 2), "expires_at": instant(END),
        "projects": [{"repo": "private/repo", "state": "READ"}, {"repo": "other/repo", "state": "NO_TASKS"}],
        "summary": {"projects": 2, "project_states": {"READ": 1, "NO_TASKS": 1}},
        "tasks": [{"id": "private-task", "status": "done"}],
    }


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.snap = snapshot()
        self.pin = digest(self.snap)
        self.control = {
            "source": "willman.observation-cycle/v1", "status": "degraded",
            "snapshot_sha256": self.pin, "evidence_sha256": "c" * 64,
            "observed_at": instant(START - SECOND), "expires_at": instant(END + SECOND),
            "pending_count": 21, "blockers": 7, "sources": 7, "unhealthy_sources": 0,
            "backpressure_active": False,
        }
        self.failure = {
            "source": "planfile/ready", "status": "HTTP_503",
            "snapshot_sha256": self.pin, "evidence_sha256": "d" * 64,
            "observed_at": instant(NOW - 1), "expires_at": instant(END),
        }

    def read(self, **kwargs):
        return readiness(self.snap, **dict({"expected_sha256": self.pin, "now": NOW}, **kwargs))

    def test_exact_snapshot_and_independent_times_without_project_data_or_io(self):
        args = {"controller": self.control, "central": [self.failure]}
        before = copy.deepcopy((self.snap, args))
        with (patch("builtins.open", side_effect=AssertionError), patch("socket.socket", side_effect=AssertionError),
              patch("sqlite3.connect", side_effect=AssertionError), patch("subprocess.Popen", side_effect=AssertionError)):
            result = self.read(**args)
        self.assertEqual(before, (self.snap, args))
        self.assertEqual(result["snapshot_sha256"], self.pin)
        self.assertEqual(result["receipt_id"], self.snap["receipt_id"])
        self.assertEqual(result["local"]["reads"], 1)
        self.assertEqual(result["local"]["age_us"], NOW - START - 2)
        self.assertEqual(result["controller"]["status"], "degraded")
        self.assertEqual(result["central"]["planfile/ready"]["age_us"], 1)
        self.assertEqual(result["signal"], SIGNAL)
        self.assertIs(result["execution_allowed"], False)
        self.assertNotIn("private", json.dumps(result))
        self.assertNotIn("tasks", result)

    def test_wrong_digest_or_inconsistent_monitor_identity_never_binds(self):
        for changes in ({"event_id": STREAM + ":2"}, {"receipt_id": STREAM + ":5"}, {"receipt_seq": True},
                        {"observed_at": instant(START)}, {"started_at": instant(START - 1)},
                        {"expires_at": instant(START + 2)}, {"execution_allowed": 0},
                        {"runtime_evidence": "VERIFIED"}, {"profile_sha256": "a"},
                        {"schema": "other"}, {"summary": {"projects": 2, "project_states": {"READ": 2}}}):
            value = dict(self.snap, **changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                readiness(value, expected_sha256=digest(value), now=NOW)
        self.snap["tasks"][0]["status"] = "open"
        with self.assertRaises(ValueError):
            self.read()

    def test_local_requires_one_read_and_complete_coverage(self):
        for left, right in (("NO_TASKS", "NO_TASKS"), ("READ", "READ_ERROR")):
            value = snapshot()
            value["projects"][0]["state"] = left
            value["projects"][1]["state"] = right
            value["summary"]["project_states"] = {name: (left, right).count(name) for name in (left, right)}
            pin = digest(value)
            result = readiness(value, expected_sha256=pin, now=NOW, central=[dict(self.failure, snapshot_sha256=pin)])
            self.assertIsNone(result["signal"])
        self.snap["projects"][1]["repo"] = "private/repo"
        with self.assertRaises(ValueError):
            self.read(expected_sha256=digest(self.snap))

    def test_missing_and_mismatched_facts_keep_the_other_sources_visible(self):
        result = self.read()
        self.assertEqual(result["controller"]["state"], "MISSING")
        self.assertTrue(all(v["state"] == "MISSING" for v in result["central"].values()))
        self.assertIsNone(result["signal"])
        wrong = dict(self.failure, snapshot_sha256="e" * 64)
        result = self.read(controller=self.control, central=[wrong])
        self.assertEqual(result["central"]["planfile/ready"]["state"], "CONFLICT")
        self.assertEqual(result["controller"]["state"], "CURRENT")
        self.assertIsNone(result["signal"])

    def test_exclusive_deadlines_future_clocks_and_prior_slot(self):
        for now in (True, 1.0, -1):
            with self.assertRaises(ValueError):
                self.read(now=now)
        for t, expected in ((START + 1, "FUTURE"), (END - 1, "CURRENT"), (END, "STALE")):
            result = self.read(now=t, central=[self.failure])
            self.assertEqual(result["local"]["state"], expected)
            self.assertEqual(result["signal"], SIGNAL if expected == "CURRENT" else None)
        for changes, state in (({"observed_at": instant(NOW + 1)}, "FUTURE"),
                               ({"observed_at": instant(START - 1)}, "STALE"),
                               ({"expires_at": instant(NOW)}, "STALE"),
                               ({"expires_at": instant(NOW - 1)}, "INVALID")):
            result = self.read(central=[dict(self.failure, **changes)])
            self.assertEqual(result["central"]["planfile/ready"]["state"], state)
            self.assertIsNone(result["signal"])
        self.assertEqual(self.read(controller=dict(self.control, expires_at=instant(NOW)))["controller"]["state"],
                         "STALE")

    def test_one_fact_per_source_and_no_false_recovery(self):
        response = dict(self.failure, status="HTTP_200")
        self.assertEqual(self.read(central=[self.failure] * 2)["signal"], SIGNAL)
        for pair in ((self.failure, response), (response, self.failure)):
            result = self.read(central=pair)
            self.assertEqual(result["central"]["planfile/ready"]["state"], "CONFLICT")
            self.assertIsNone(result["signal"])
        pending = dict(response, source="coding-agent/pending", status="PENDING_CONFIRMED")
        ready = dict(response, source="coding-agent/ready")
        result = self.read(central=[pending, ready])
        self.assertEqual(result["central"]["coding-agent/ready"]["status"], "HTTP_200")
        self.assertEqual(result["central"]["coding-agent/pending"]["status"], "PENDING_CONFIRMED")
        self.assertEqual(result["central"]["planfile/ready"]["state"], "MISSING")
        self.assertIsNone(result["signal"])
        for bad in (dict(ready, status="PENDING_CONFIRMED"), dict(ready, status="success"),
                    dict(ready, evidence_sha256=""), dict(ready, token="private")):
            result = self.read(central=[bad])
            self.assertEqual(result["central"]["coding-agent/ready"]["state"], "INVALID")
            self.assertNotIn("private", json.dumps(result))

    def test_bad_controller_is_local_to_its_own_channel(self):
        for changes, expected in (({"blockers": True}, "INVALID"), ({"pending_count": -1}, "INVALID"),
                                  ({"status": "ok"}, "CONFLICT"), ({"status": "stale"}, "STALE"),
                                  ({"observed_at": instant(NOW + 1)}, "FUTURE"),
                                  ({"sources": 0}, "INVALID"), ({"unhealthy_sources": 8}, "INVALID"),
                                  ({"details": "private"}, "INVALID"), ({"snapshot_sha256": "e" * 64}, "CONFLICT")):
            result = self.read(controller=dict(self.control, **changes), central=[self.failure])
            self.assertEqual(result["controller"]["state"], expected)
            self.assertEqual(result["signal"], SIGNAL)
            self.assertNotIn("private", json.dumps(result))

    def test_clock_out_of_range_and_future_observation_before_a_future_slot(self):
        with self.assertRaises(ValueError):
            self.read(now=10**30)
        previous = dict(self.failure, observed_at=instant(START - 1))
        result = self.read(now=START - 2, central=[previous])
        self.assertEqual(result["local"]["state"], "FUTURE")
        self.assertEqual(result["central"]["planfile/ready"]["state"], "FUTURE")
        self.assertIsNone(result["signal"])

    def test_error_readback_is_specific_to_its_source(self):
        pending = dict(self.failure, source="coding-agent/pending", status="PENDING_CONFIRMED")
        paired = dict(self.failure, source="coding-agent/ready", status="READY_CONFIRMED")
        self.assertIsNone(self.read(central=[pending, paired])["signal"])
        unreachable = dict(paired, status="UNREACHABLE")
        self.assertIsNone(self.read(central=[unreachable])["signal"])
        failure = dict(pending, status="HTTP_503")
        out = self.read(central=[paired, failure, dict(self.failure, expires_at=instant(NOW))])
        self.assertEqual(out["central"]["planfile/ready"]["state"], "STALE")
        self.assertEqual(out["central"]["coding-agent/ready"]["status"], "READY_CONFIRMED")
        self.assertEqual(out["central"]["coding-agent/pending"]["status"], "HTTP_503")
        self.assertEqual(out["signal"], SIGNAL)
        for invalid in ([{"source": "other"}], [None], {}):
            with self.assertRaises(ValueError):
                self.read(central=invalid)
