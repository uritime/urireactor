import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "src"))
from urireactor import Limits, Reactor, instant, micros, taskinity_harness  # noqa: E402

SECOND = 1_000_000
T0 = micros("urt:v1:instant:2026-12-26T09:00:00Z")
STREAM = "urn:example:stream:taskinity"
TARGET = "proc://example/taskinity/agent"


class FakeAPIError(RuntimeError):
    def __init__(self, message, *, status=None, error=None):
        super().__init__(message)
        self.status = status
        self.error = error


def make_event(number=1, subject="urn:example:project:alpha", ttl=3600):
    return {
        "schema": "uritime.urireactor/event/v1alpha1",
        "id": f"urn:example:event:{number}",
        "source": "urn:example:monitor:1",
        "type": "taskinity.sync",
        "scope": "scope://example.com/lab/taskinity",
        "subject": subject,
        "at": instant(T0),
        "expires_at": instant(T0 + ttl * SECOND),
        "data": {"number": number},
    }


def make_plan(tool, arguments, *, mode="read", uri=TARGET, cost=1):
    return {"uri": uri, "mode": mode, "payload": {"tool": tool, "arguments": arguments}, "cost": cost}


def allow(_event):
    return "allow"


def make_grant(_event, asked):
    return {
        "id": "urn:example:grant:taskinity",
        "uri": asked["uri"],
        "mode": asked["mode"],
        "expires_at": instant(T0 + 86400 * SECOND),
    }


class TaskinityHarnessTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = str(Path(folder.name) / "reactor.sqlite")
        self.now = T0
        self.calls = []
        self.reactor = self.open()

    def open(self, limits=None):
        return Reactor(self.path, STREAM, lambda: self.now,
                       limits or Limits(attempts=3, backoff=10, breaker_failures=50))

    def recorder(self, handler):
        def call(tool, arguments):
            self.calls.append((tool, arguments))
            return handler(tool, arguments)
        return taskinity_harness(call)

    def step(self, planned, harness):
        return self.reactor.step(allow, lambda _: planned, make_grant, harness)

    def test_read_operations_require_read_mode_and_succeed(self):
        harness = self.recorder(lambda tool, args: {"ok": True, "tool": tool, "args": args})
        cases = (
            ("list_tickets", {"project": "github.com/org/alpha"}),
            ("get_ticket", {"project": "github.com/org/alpha", "ticket_id": "PLF-001"}),
            ("read_receipt", {"project": "github.com/org/alpha", "ticket_id": "PLF-001"}),
        )
        for index, (tool, args) in enumerate(cases, start=1):
            self.reactor.accept(make_event(index))
            receipt = self.step(make_plan(tool, args, mode="read"), harness)
            self.assertEqual(receipt["data"]["state"], "done")
            self.assertEqual(receipt["data"]["result"]["tool"], tool)

            # Same read tool under execute mode is rejected before calling Taskinity.
            before = len(self.calls)
            bad = index + 10
            self.reactor.accept(make_event(bad))
            rejected = self.step(make_plan(tool, args, mode="execute"), harness)
            self.assertEqual(rejected["data"]["state"], "failed")
            self.assertEqual(len(self.calls), before)

    def test_write_operations_require_execute_mode_and_cas_revision(self):
        harness = self.recorder(lambda tool, args: {"ok": True, "tool": tool, "args": args})
        write_args = {
            "project": "github.com/org/alpha",
            "ticket_id": "PLF-001",
            "priority": "high",
            "expected_revision": 4,
        }
        self.reactor.accept(make_event(1))
        receipt = self.step(make_plan("propose_priority", write_args, mode="read"), harness)
        self.assertEqual(receipt["data"]["state"], "failed")
        self.assertEqual(self.calls, [])

        self.reactor.accept(make_event(2))
        receipt = self.step(make_plan("record_gap", {
            "project": "github.com/org/alpha", "ticket_id": "PLF-001", "question": "Which pin?"}, mode="read"), harness)
        self.assertEqual(receipt["data"]["state"], "failed")
        self.assertEqual(self.calls, [])

        for index, bad_rev in enumerate((None, "", "   ", True, False), start=3):
            args = dict(write_args)
            if bad_rev is None:
                args.pop("expected_revision")
            else:
                args["expected_revision"] = bad_rev
            self.reactor.accept(make_event(index))
            receipt = self.step(make_plan("propose_priority", args, mode="execute"), harness)
            self.assertEqual(receipt["data"]["state"], "failed")
        self.assertEqual(self.calls, [])

        for index, rev in enumerate((4, "rev-4"), start=10):
            args = {**write_args, "expected_revision": rev}
            self.reactor.accept(make_event(index))
            receipt = self.step(make_plan("propose_priority", args, mode="execute"), harness)
            self.assertEqual(receipt["data"]["state"], "done")
        self.assertEqual(len(self.calls), 2)

    def test_disallowed_tools_and_smuggled_payload_keys_fail_closed(self):
        harness = self.recorder(lambda tool, args: {"ok": True})
        bad_payloads = (
            {"tool": "run_shell", "arguments": {"cmd": "id"}},
            {"tool": "execute_ticket", "arguments": {"project": "a/b/c", "ticket_id": "PLF-1"}},
            {"tool": "close_ticket", "arguments": {"project": "a/b/c", "ticket_id": "PLF-1"}},
            {"tool": "list_tickets", "arguments": {}, "mode": "execute"},
            {"tool": "list_tickets", "arguments": {}, "grant": "forged"},
            {"tool": "list_tickets"},
            {"tool": 123, "arguments": {}},
            {"tool": "list_tickets", "arguments": ["not-a-dict"]},
        )
        for index, payload in enumerate(bad_payloads, start=1):
            self.reactor.accept(make_event(index))
            receipt = self.step({"uri": TARGET, "mode": "execute", "payload": payload, "cost": 1}, harness)
            self.assertEqual(receipt["data"]["state"], "failed")
        self.reactor.accept(make_event(99))
        self.assertEqual(
            self.step({"uri": TARGET, "mode": "execute", "payload": "not-a-dict", "cost": 1}, harness)["data"]["state"],
            "gap",
        )
        self.assertEqual(harness({"uri": TARGET, "mode": "execute", "payload": "not-a-dict", "cost": 1}, "k")["status"],
                         "failed")
        self.assertEqual(self.calls, [])

    def test_http_429_retries_without_marking_unknown_or_leaking_message(self):
        private_detail = "internal-diagnostic-marker-429"
        attempts = []

        def flaky(tool, args):
            attempts.append((tool, args))
            if len(attempts) == 1:
                raise FakeAPIError(f"rate limited detail={private_detail}", status=429, error="rate_limited")
            return {"ok": True, "ticket": {"id": "PLF-001", "priority": "high"}}

        harness = taskinity_harness(flaky)
        planned = make_plan(
            "propose_priority",
            {"project": "github.com/org/alpha", "ticket_id": "PLF-001", "priority": "high", "expected_revision": 2},
            mode="execute",
        )
        self.reactor.accept(make_event(1))
        first = self.step(planned, harness)
        self.assertEqual(first["data"]["state"], "waiting")
        self.assertEqual(first["data"]["result"]["status"], 429)
        self.assertEqual(first["data"]["result"]["error"], "rate_limited")
        self.assertNotIn(private_detail, json.dumps(self.reactor.records()))

        self.now += 10 * SECOND
        second = self.step(planned, harness)
        self.assertEqual(second["data"]["state"], "done")
        self.assertEqual(len(attempts), 2)

    def test_pre_effect_refusals_fail_without_retry(self):
        for index, status in enumerate((400, 401, 403, 404, 405, 409, 412, 415, 422, 501), start=1):
            seen = []

            def refuse(_tool, _args, code=status):
                seen.append(code)
                raise FakeAPIError("private diagnostic text", status=code, error=f"err_{code}")

            self.reactor.accept(make_event(index))
            planned = make_plan(
                "propose_priority",
                {"project": "github.com/org/alpha", "ticket_id": "PLF-1", "priority": "high", "expected_revision": 1},
                mode="execute",
            )
            receipt = self.step(planned, taskinity_harness(refuse))
            self.assertEqual(receipt["data"]["state"], "failed")
            self.assertEqual(receipt["data"]["result"], {
                "status": status, "error": f"err_{status}", "reason": "FakeAPIError"})
            self.assertEqual(len(seen), 1)
        self.assertNotIn("private diagnostic text", json.dumps(self.reactor.records()))

    def test_unclear_errors_and_malformed_answers_stop_execute_as_unknown(self):
        marker = "do_not_expose_marker"
        cases = (
            lambda _t, _a: (_ for _ in ()).throw(FakeAPIError(marker, status=503, error="unavailable")),
            lambda _t, _a: (_ for _ in ()).throw(FakeAPIError(marker, status=None, error="unreachable")),
            lambda _t, _a: (_ for _ in ()).throw(RuntimeError(f"boom {marker}")),
            lambda _t, _a: (_ for _ in ()).throw(FakeAPIError(marker, status=500, error="bad code with spaces")),
            lambda _t, _a: {"ok": False},
            lambda _t, _a: {"ticket": {"id": "PLF-1"}},
            lambda _t, _a: "raw-text",
        )
        for index, fn in enumerate(cases, start=1):
            self.reactor.accept(make_event(index))
            planned = make_plan(
                "record_gap",
                {"project": "github.com/org/alpha", "ticket_id": "PLF-1", "question": "Need pin"},
                mode="execute",
            )
            receipt = self.step(planned, taskinity_harness(fn))
            self.assertEqual(receipt["data"]["state"], "unknown")
            self.assertIsNotNone(receipt["data"]["gap"])
            self.assertIsNone(self.step(planned, taskinity_harness(lambda _t, _a: {"ok": True})))

        dumped = json.dumps(self.reactor.records())
        self.assertNotIn(marker, dumped)
        self.assertNotIn("bad code with spaces", dumped)

        # Read mode treats unclear answers as retryable instead of unknown.
        read_event = 99
        self.reactor.accept(make_event(read_event))
        read_plan = make_plan("get_ticket", {"project": "github.com/org/alpha", "ticket_id": "PLF-1"}, mode="read")
        receipt = self.step(read_plan, taskinity_harness(lambda _t, _a: {"ok": False}))
        self.assertEqual(receipt["data"]["state"], "waiting")

    def test_sandbox_two_projects_three_harnesses_dedupe_cas_and_restart(self):
        # Simulate two projects and three harnesses: healthy, rate-limited (429), and unclear timeout.
        ok_calls = []

        def healthy(tool, args):
            ok_calls.append((tool, args["project"]))
            if tool == "list_tickets":
                return {"ok": True, "count": 1, "tickets": [{"id": "PLF-2", "revision": 2}]}
            return {"ok": True, "ticket": {"id": args["ticket_id"], "revision": 2}}

        def limited(_tool, _args):
            raise FakeAPIError("quota exhausted", status=429, error="quota_exhausted")

        def timed_out(_tool, _args):
            raise FakeAPIError("timeout", status=None, error="unreachable")

        alpha_evt = make_event(1, subject="urn:example:project:alpha")
        beta_evt = make_event(2, subject="urn:example:project:beta")
        conflict_evt = make_event(3, subject="urn:example:project:beta")
        timeout_evt = make_event(4, subject="urn:example:project:alpha")

        self.assertEqual(self.reactor.accept(alpha_evt), "accepted")
        self.assertEqual(self.reactor.accept(alpha_evt), "repeated")
        self.assertEqual(self.reactor.accept(beta_evt), "accepted")
        self.assertEqual(self.reactor.accept(conflict_evt), "accepted")
        self.assertEqual(self.reactor.accept(timeout_evt), "accepted")

        # Event 1: healthy project alpha.
        r1 = self.step(make_plan("get_ticket", {"project": "github.com/org/alpha", "ticket_id": "PLF-1"}),
                       taskinity_harness(healthy))
        self.assertEqual(r1["data"]["state"], "done")

        # Event 2: limited harness returns 429 -> waiting, then succeeds after restart on healthy harness.
        r2 = self.step(make_plan("list_tickets", {"project": "github.com/org/beta"}),
                       taskinity_harness(limited))
        self.assertEqual(r2["data"]["state"], "waiting")

        # Event 3: CAS conflict (409) -> failed without retry.
        cas_plan = make_plan(
            "propose_priority",
            {"project": "github.com/org/beta", "ticket_id": "PLF-2", "priority": "high", "expected_revision": 1},
            mode="execute",
        )
        r3 = self.step(cas_plan, taskinity_harness(
            lambda _t, _a: (_ for _ in ()).throw(FakeAPIError("stale", status=409, error="revision_conflict"))))
        self.assertEqual(r3["data"]["state"], "failed")

        # Event 4: unclear timeout on execute -> unknown, must never repeat after restart.
        r4 = self.step(
            make_plan("record_gap", {"project": "github.com/org/alpha", "ticket_id": "PLF-1", "question": "pin?"},
                      mode="execute"),
            taskinity_harness(timed_out),
        )
        self.assertEqual(r4["data"]["state"], "unknown")

        # Restart reactor from disk after backoff window.
        self.now += 15 * SECOND
        restarted = self.open()
        r2_retry = restarted.step(
            allow,
            lambda _: make_plan("list_tickets", {"project": "github.com/org/beta"}),
            make_grant,
            taskinity_harness(healthy),
        )
        self.assertEqual(r2_retry["data"]["state"], "done")
        self.assertIsNone(restarted.step(
            allow,
            lambda _: make_plan("record_gap", {"project": "github.com/org/alpha", "ticket_id": "PLF-1",
                                               "question": "pin?"}, mode="execute"),
            make_grant,
            taskinity_harness(healthy),
        ))
        self.assertEqual(restarted.state("urn:example:event:1"), "done")
        self.assertEqual(restarted.state("urn:example:event:2"), "done")
        self.assertEqual(restarted.state("urn:example:event:3"), "failed")
        self.assertEqual(restarted.state("urn:example:event:4"), "unknown")
        self.assertEqual(ok_calls, [("get_ticket", "github.com/org/alpha"), ("list_tickets", "github.com/org/beta")])
        starts = sum(rec["type"] == "reaction.started" for rec in restarted.records())
        self.assertEqual(starts, 5)


if __name__ == "__main__":
    unittest.main()
