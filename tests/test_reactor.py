import importlib.util
import json
import multiprocessing
import os
import sys
import tempfile
import unittest
import warnings
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "src"))
from urireactor import (Limits, Reactor, ReactorError, binding_harness, bus_harness, instant, micros,  # noqa: E402
                        planfile_harness)

SECOND = 1_000_000
T0 = micros("urt:v1:instant:2026-12-25T10:00:00Z")
STREAM, TARGET = "urn:example:stream:1", "proc://example/light/set"
PROOF = "urn:example:evidence:1"


def _has(name):
    try:
        return importlib.util.find_spec(name) is not None
    except ModuleNotFoundError:
        return False


def event(number=1, ttl=3600, **changes):
    return {"schema": "uritime.urireactor/event/v1alpha1", "id": f"urn:example:event:{number}",
            "source": "urn:example:sensor:1", "type": "light.requested", "scope": "scope://example.com/lab/light",
            "subject": "urn:example:light:1", "at": instant(T0), "expires_at": instant(T0 + ttl * SECOND),
            "data": {"on": True}, **changes}


def plan(_event=None, **changes):
    return {"uri": TARGET, "mode": "execute", "payload": {"on": True}, "cost": 1, **changes}


def grant(_event, asked, **changes):
    return {"id": "urn:example:grant:1", "uri": asked["uri"], "mode": asked["mode"],
            "expires_at": instant(T0 + 90000 * SECOND), **changes}


def allow(_event):
    return "allow"


def die(path):
    """Act and end the process before the receipt is written."""
    def harness(_plan, _key):
        Path(path + ".acted").write_text("yes")
        os._exit(7)
    Reactor(path, STREAM, lambda: T0).step(allow, plan, grant, harness)


def work(path, gate):
    """React to everything and write down each effect."""
    def harness(_plan, key):
        with open(path + ".effects", "a") as file:
            file.write(key + "\n")
        return {"status": "done", "result": None}
    reactor = Reactor(path, STREAM, lambda: T0)
    gate.wait()
    while reactor.step(allow, plan, grant, harness):
        pass


class Base(unittest.TestCase):
    limits = Limits()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = str(Path(folder.name) / "reactor.sqlite")
        self.now, self.calls = T0, []
        self.reactor = self.open()

    def open(self, limits=None):
        return Reactor(self.path, STREAM, lambda: self.now, limits or self.limits)

    def harness(self, status="done", result=None):
        def call(asked, key):
            self.calls.append((asked, key))
            return {"status": status, "result": result}
        return call

    def step(self, status="done", policy=allow, route=plan, grant=grant, harness=None):
        return self.reactor.step(policy, route, grant, harness or self.harness(status))

    def state(self, number=1):
        return self.reactor.state(f"urn:example:event:{number}")

    def raises(self, code, call, *args):
        with self.assertRaises(ReactorError) as caught:
            call(*args)
        self.assertEqual(caught.exception.code, code)

    def types(self):
        return [record["type"] for record in self.reactor.records()]


class EventTests(Base):
    def test_event_leads_to_one_effect_and_a_receipt(self):
        self.assertEqual(self.reactor.accept(event()), "accepted")
        receipt = self.step()
        self.assertEqual((self.state(), self.calls), ("done", [(plan(), "urn:example:event:1")]))
        self.assertEqual((receipt["data"]["state"], receipt["data"]["attempt"], receipt["data"]["plan"]), ("done", 1, plan()))
        self.assertEqual(self.types(), ["reaction.accepted", "reaction.started", "reaction.receipt"])
        self.assertEqual(self.reactor.records(1)[0]["data"]["grant"], "urn:example:grant:1")
        self.assertIsNone(self.step())

    def test_repeated_event_is_ignored_also_after_a_restart(self):
        self.reactor.accept(event())
        self.step()
        self.reactor = self.open()
        self.assertEqual(self.reactor.accept(event()), "repeated")
        self.assertIsNone(self.step())
        self.assertEqual((len(self.calls), len(self.types())), (1, 3))

    def test_same_id_with_other_content_is_refused(self):
        self.reactor.accept(event())
        self.raises("REACTOR-CONFLICT", self.reactor.accept, event(data={"on": False}))

    def test_wrong_events_are_refused(self):
        extra = event() | {"grant": "urn:example:grant:1"}
        less = event()
        del less["data"]
        wrong = [None, extra, less, event(schema="other"), event(id="no uri"), event(id=5), event(source=""),
                 event(subject="x"), event(scope="scope://example.com"), event(scope="scope://a..b/c/d"), event(scope=None),
                 event(type=" "), event(type=1), event(data=[]), event(data={"x": float("nan")}), event(data={"x": {1}}),
                 event(at="2026-12-25"), event(at=5), event(at="urt:v1:instant:2026-13-25T10:00:00Z"),
                 event(expires_at=instant(T0)), event(id="urn:x:" + "a" * 2000)]
        for value in wrong:
            with self.subTest(value=value):
                self.raises("REACTOR-EVENT", self.reactor.accept, value)
        self.assertEqual(self.types(), [])

    def test_old_event_expires_without_a_decision(self):
        self.reactor.accept(event(ttl=10))
        self.now += 10 * SECOND
        asked = []
        receipt = self.step(policy=asked.append)
        self.assertEqual((receipt["data"]["state"], self.calls, asked), ("expired", [], []))

    def test_event_that_waits_longest_goes_first(self):
        for number in (2, 1):
            self.reactor.accept(event(number))
            self.now += SECOND
        self.step(), self.step()
        self.assertEqual([key[-1] for _, key in self.calls], ["2", "1"])

    def test_event_that_expires_during_the_decision_has_no_effect(self):
        def slow(_event):
            self.now += 20 * SECOND
            return "allow"
        self.reactor.accept(event(ttl=10))
        self.assertEqual(self.step(policy=slow)["data"]["state"], "expired")
        self.assertEqual(self.calls, [])

    def test_file_belongs_to_one_stream(self):
        self.raises("REACTOR-STREAM", Reactor, self.path, "urn:example:stream:2", None)
        for stream in ("no uri", None):
            self.raises("REACTOR-STREAM", Reactor, self.path + ".new", stream, None)

    def test_time_survives_a_round_trip(self):
        for at in (T0, T0 + 1, T0 + 500_000):
            self.assertEqual(micros(instant(at)), at)

    def test_step_emits_no_sqlite_deprecation_warning(self):
        self.reactor.accept(event())
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", DeprecationWarning)
            receipt = self.step()
        self.assertEqual(receipt["data"]["state"], "done")
        self.assertEqual([w for w in caught if issubclass(w.category, DeprecationWarning)], [])


class DecisionTests(Base):
    def setUp(self):
        super().setUp()
        self.reactor.accept(event())

    def gap(self, what, **changes):
        receipt = self.step(**changes)
        self.assertEqual((receipt["data"]["state"], self.state(), self.calls), ("gap", "gap", []))
        self.assertEqual(receipt["data"]["gap"]["property"], f"reaction.{what}")
        return receipt

    def test_policy_can_say_no(self):
        self.assertEqual(self.step(policy=lambda _: "deny")["data"]["state"], "denied")
        self.assertEqual(self.calls, [])

    def test_missing_or_wrong_policy_is_a_gap(self):
        for policy in (lambda _: None, lambda _: True, lambda _: 1 / 0):
            self.gap("policy", policy=policy)
            self.reactor.reopen("urn:example:event:1", PROOF)

    def test_missing_or_wrong_route_is_a_gap(self):
        for route in (lambda _: None, lambda _: {}, lambda _: "x", lambda _: plan(uri="x"), lambda _: plan(uri=1),
                      lambda _: plan(mode="other"), lambda _: plan(payload=None), lambda _: plan(payload={"x": {1}})):
            self.gap("route", route=route)
            self.reactor.reopen("urn:example:event:1", PROOF)

    def test_missing_or_too_high_cost_is_a_gap(self):
        for cost in (None, -1, True, 1001):
            self.gap("cost", route=lambda _, cost=cost: plan(cost=cost))
            self.reactor.reopen("urn:example:event:1", PROOF)

    def test_missing_or_wrong_grant_is_a_gap(self):
        for changes in ({"uri": "proc://example/other/set"}, {"mode": "read"}, {"expires_at": instant(T0)},
                        {"expires_at": None}, {"id": ""}, {"id": None}):
            self.gap("grant", grant=lambda e, p, changes=changes: grant(e, p, **changes))
            self.reactor.reopen("urn:example:event:1", PROOF)
        for answer in (None, {}, "yes"):
            self.gap("grant", grant=lambda *_, answer=answer: answer)
            self.reactor.reopen("urn:example:event:1", PROOF)

    def test_event_cannot_bring_its_own_grant(self):
        self.reactor.accept(event(2, data={"grant": grant(None, plan())}))
        for _ in range(2):
            self.step(grant=lambda *_: None)
        self.assertEqual((self.state(2), self.calls), ("gap", []))

    def test_answered_gap_is_decided_again(self):
        self.gap("grant", grant=lambda *_: None)
        self.assertIsNone(self.step())
        self.raises("REACTOR-EVIDENCE", self.reactor.reopen, "urn:example:event:1", "trust me")
        self.assertEqual(self.reactor.reopen("urn:example:event:1", PROOF)["data"]["evidence"], PROOF)
        self.assertEqual(self.step()["data"]["state"], "done")
        self.raises("REACTOR-STATE", self.reactor.reopen, "urn:example:event:1", PROOF)
        self.raises("REACTOR-UNKNOWN", self.reactor.reopen, "urn:example:event:9", PROOF)

    @unittest.skipUnless(_has("jsonschema"), "jsonschema is not installed")
    def test_gaps_follow_the_urg_schema(self):
        from jsonschema import Draft202012Validator

        check = Draft202012Validator(json.loads((HERE / "fixtures" / "urg-gap.schema.json").read_text()))
        first = self.gap("grant", grant=lambda *_: None)["data"]["gap"]
        self.reactor.reopen("urn:example:event:1", PROOF)
        second = self.step("lost")["data"]["gap"]
        for gap in (first, second):
            self.assertEqual(list(check.iter_errors(gap)), [])
        self.assertNotEqual(first["id"], second["id"])


class EffectTests(Base):
    limits = Limits(attempts=3, backoff=2, backoff_max=3, lease=60, breaker_failures=99)

    def setUp(self):
        super().setUp()
        self.reactor.accept(event())

    def test_failure_without_an_effect_is_tried_again_later_and_less_often(self):
        pauses = []
        for _ in range(2):
            receipt = self.step("again")
            pauses.append((micros(receipt["data"]["next_at"]) - self.now) // SECOND)
            self.assertIsNone(self.step())
            self.assertEqual(self.reactor.next_at(), self.now + pauses[-1] * SECOND)
            self.now = self.reactor.next_at()
        self.assertEqual(pauses, [2, 3])
        self.assertEqual(self.step("again")["data"]["state"], "failed")
        self.assertEqual(len(self.calls), 3)
        self.assertIsNone(self.reactor.next_at())

    def test_final_failure_is_not_tried_again(self):
        self.assertEqual(self.step("failed")["data"]["state"], "failed")

    def test_waiting_retry_can_expire(self):
        self.reactor.accept(event(2, ttl=1))
        self.step("again"), self.step("again")
        self.assertEqual(self.reactor.next_at(), self.now + SECOND)  # it expires before the retry is due
        self.now += SECOND
        self.assertEqual(self.step()["data"]["state"], "expired")
        self.assertEqual((self.state(1), self.state(2)), ("waiting", "expired"))

    def test_unclear_effect_is_never_repeated(self):
        for number, harness in enumerate((lambda *_: 1 / 0, lambda *_: None, lambda *_: {"status": "maybe"},
                                          lambda *_: {"status": "done"}, lambda *_: {"status": "done", "result": {1}}), 1):
            self.reactor.accept(event(number))
            receipt = self.step(harness=harness)
            self.assertEqual(receipt["data"]["gap"]["property"], "reaction.effect")
            self.assertEqual(self.state(number), "unknown")
        self.now += 60 * SECOND
        self.assertIsNone(self.step())

    def test_unclear_read_is_tried_again(self):
        self.assertEqual(self.step(route=lambda _: plan(mode="read"), harness=lambda *_: 1 / 0)["data"]["state"], "waiting")

    def test_unknown_effect_needs_evidence(self):
        key = "urn:example:event:1"
        self.step("lost")
        for happened, evidence in ((True, "trust me"), (1, PROOF), (True, None)):
            self.raises("REACTOR-EVIDENCE", self.reactor.resolve, key, happened, evidence)
        self.reactor.resolve(key, False, PROOF)
        self.step("lost")
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.reactor.resolve(key, True, PROOF)["data"]["state"], "done")
        self.assertIsNone(self.step())
        self.raises("REACTOR-STATE", self.reactor.resolve, key, True, PROOF)

    def test_late_answer_is_recorded_and_changes_nothing(self):
        def slow(asked, key):
            self.now += 60 * SECOND
            self.assertEqual(self.reactor.recover()[0]["data"]["state"], "unknown")
            return {"status": "done", "result": "on"}
        late = self.step(harness=slow)
        self.assertEqual((late["type"], late["data"]["outcome"], late["data"]["result"]), ("reaction.late", "done", "on"))
        self.assertEqual(self.state(), "unknown")

    def test_lost_read_is_tried_again(self):
        def slow(asked, key):
            self.now += 60 * SECOND
            self.reactor.recover()
            return {"status": "done", "result": None}
        self.step(route=lambda _: plan(mode="read"), harness=slow)
        self.assertEqual(self.state(), "waiting")

    def test_running_attempt_is_not_started_again(self):
        def nested(asked, key):
            self.now += 59 * SECOND
            self.assertIsNone(self.step())
            self.assertEqual(self.reactor.next_at(), self.now + SECOND)
            return {"status": "done", "result": None}
        self.assertEqual(self.step(harness=nested)["data"]["state"], "done")

    def test_decision_about_an_event_taken_by_another_worker_is_dropped(self):
        def slow(_event):
            if not self.calls:
                self.step()
            return "allow"
        self.assertIsNone(self.step(policy=slow))
        self.assertEqual(len(self.calls), 1)


class LimitTests(Base):
    limits = Limits(attempts=1, window=100, starts=2, cost=10, breaker_failures=2, breaker_pause=50, lease=30)

    def accept(self, *numbers):
        for number in numbers:
            self.reactor.accept(event(number))

    def test_number_of_starts_is_limited_also_after_a_restart(self):
        self.accept(1, 2, 3)
        self.step()
        self.now += 10 * SECOND
        self.step()
        self.reactor = self.open()
        receipt = self.step()
        self.assertEqual((receipt["data"]["state"], len(self.calls)), ("waiting", 2))
        self.assertEqual(receipt["data"]["next_at"], instant(T0 + 100 * SECOND))
        self.assertIsNone(self.step())
        self.now = T0 + 100 * SECOND
        self.assertEqual(self.step()["data"]["state"], "done")

    def test_cost_is_limited(self):
        self.accept(1, 2)
        self.step(route=lambda _: plan(cost=6))
        receipt = self.step(route=lambda _: plan(cost=5))
        self.assertEqual((receipt["data"]["state"], receipt["data"]["reason"]), ("waiting", "the budget is used up"))
        self.now = self.reactor.next_at()
        self.step(route=lambda _: plan(cost=10))
        self.assertEqual(len(self.calls), 2)

    def test_whole_budget_can_be_used(self):
        self.accept(1, 2)
        self.step(route=lambda _: plan(cost=10)), self.step(route=lambda _: plan(cost=0))
        self.assertEqual(len(self.calls), 2)

    def test_limits_must_be_positive_integers(self):
        for value in (0, -1, 1.5, True):
            self.raises("REACTOR-LIMIT", lambda value=value: Limits(attempts=value))


class BreakerTests(Base):
    limits = Limits(attempts=1, breaker_failures=2, breaker_pause=50, lease=30)

    def setUp(self):
        super().setUp()
        for number in range(1, 7):
            self.reactor.accept(event(number))

    def test_breaker_stops_one_target_and_then_lets_one_trial_through(self):
        self.step("lost"), self.step("failed")
        receipt = self.step()
        self.assertEqual((receipt["data"]["reason"], len(self.calls)), ("the circuit breaker is open", 2))
        self.assertEqual(self.step(route=lambda _: plan(uri="proc://example/other/set"))["data"]["state"], "done")

        self.now += 50 * SECOND

        def trial(asked, key):
            self.assertEqual(self.step()["data"]["reason"], "the circuit breaker is open")
            return {"status": "failed", "result": None}
        self.assertEqual(self.step(harness=trial)["data"]["state"], "failed")
        self.assertEqual((self.step()["data"]["state"], len(self.calls)), ("waiting", 3))

        self.now += 50 * SECOND
        self.assertEqual(self.step()["data"]["state"], "done")
        self.assertEqual(self.step()["data"]["state"], "done")

    def test_success_clears_earlier_failures(self):
        for status in ("failed", "done", "failed", "done"):
            self.step(status)
        self.assertEqual(len(self.calls), 4)


class ProcessTests(Base):
    limits = Limits(starts=100)

    def test_killed_executor_leaves_an_unknown_effect(self):
        self.reactor.accept(event())
        process = multiprocessing.get_context("spawn").Process(target=die, args=(self.path,))
        process.start()
        process.join(30)
        self.assertEqual((process.exitcode, Path(self.path + ".acted").read_text()), (7, "yes"))
        self.reactor = self.open()
        self.assertEqual((self.state(), self.step()), ("running", None))
        self.now += 300 * SECOND
        self.assertIsNone(self.step())
        self.assertEqual((self.state(), self.calls), ("unknown", []))

    def test_several_processes_cause_each_effect_once(self):
        for number in range(20):
            self.reactor.accept(event(number))
        context = multiprocessing.get_context("spawn")
        gate = context.Barrier(4)
        workers = [context.Process(target=work, args=(self.path, gate)) for _ in range(4)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(50)
        self.assertEqual([worker.exitcode for worker in workers], [0] * 4)
        effects = Path(self.path + ".effects").read_text().split()
        self.assertEqual((len(effects), len(set(effects))), (20, 20))
        self.assertEqual([record["seq"] for record in self.reactor.records()], list(range(1, 61)))


class OutboxTests(Base):
    def test_records_are_sent_in_order_and_survive_a_restart(self):
        self.reactor.accept(event())
        self.step()
        sent = []
        self.assertEqual(self.reactor.flush(lambda record: record["seq"] != 2 and (sent.append(record) or True)), 1)
        self.reactor = self.open()
        self.assertEqual(self.reactor.flush(lambda record: sent.append(record) or True), 2)
        self.assertEqual(sent, self.reactor.records())
        self.assertEqual(self.reactor.flush(lambda _: self.fail("nothing is waiting")), 0)

    @unittest.skipUnless(_has("uribus"), "uribus is not installed")
    def test_harness_and_outbox_work_with_the_real_bus(self):
        from uribus import InMemoryUriTransport, UriBus, UrtLogStore

        effects, seen, transport = [], [], InMemoryUriTransport()
        transport.subscribe("reaction.>", lambda _subject, record: seen.append(record))
        with closing(UrtLogStore(self.path + ".bus")) as store, closing(UriBus(store)) as bus:
            bus.register_handler(TARGET, lambda args, _: effects.append(dict(args)) or {"on": args["on"]},
                                 allowed_roles=("reactor",))
            harness = bus_harness(bus, "reactor", ["reactor"])
            self.reactor.accept(event())
            receipt = self.step(harness=harness)
        self.assertEqual((receipt["data"]["state"], receipt["data"]["result"], effects), ("done", {"on": True}, [{"on": True}]))
        self.assertEqual(self.reactor.flush(lambda record: transport.publish(record["type"], record)), 3)
        self.assertEqual(seen, self.reactor.records())


class AdapterTests(Base):
    limits = Limits(breaker_failures=99)

    @unittest.skipUnless(_has("uribus"), "uribus is not installed")
    def test_unclear_bus_answers_are_not_repeated(self):
        from uribus import UriBus, UrtLogStore

        effects = []

        def raises(_args, _):
            effects.append("raises")
            raise RuntimeError("after the effect")

        def nested(_args, _):
            effects.append("nested")
            return bus.call("proc://example/private/run", {}, actor="reactor", roles=("reactor",), idempotency_key="n")
        with closing(UrtLogStore(self.path + ".bus")) as store, closing(UriBus(store)) as bus:
            for name, handler, role in (("raises", raises, "reactor"), ("nested", nested, "reactor"),
                                        ("private", raises, "owner")):
                bus.register_handler(f"proc://example/{name}/run", handler, allowed_roles=(role,))
            harness = bus_harness(bus, "reactor", ["reactor"])
            for number, name in enumerate(("raises", "nested", "private", "missing")):
                self.reactor.accept(event(number))
                self.step(route=lambda _, name=name: plan(uri=f"proc://example/{name}/run"), harness=harness)
                self.assertEqual(self.state(number), "unknown")
            self.assertIsNone(self.step(harness=harness))
        self.assertEqual(effects, ["raises", "nested"])

    def binding(self, receipt, **changes):
        asked = []

        class Registry:
            def invoke(self, uri, **options):
                asked.append((uri, options))
                return receipt
        answer = binding_harness(Registry())(plan(**changes), "key")
        return answer, asked

    def test_binding_gets_only_the_granted_mode(self):
        answer, asked = self.binding({"status": "ok", "executed": True, "result": 5})
        self.assertEqual(answer, {"status": "done", "result": 5})
        self.assertEqual(asked, [(TARGET, {"mode": "execute", "payload": {"on": True},
                                           "grants": {TARGET: {"execute"}}, "policy_allowed": True})])
        answer, asked = self.binding(None, payload={"mode": "execute"}, mode="read")
        self.assertEqual((answer["status"], asked), ("failed", []))

    def test_binding_without_execution_is_a_final_failure(self):
        for status in ("denied", "no-fit"):
            answer, _ = self.binding({"status": status, "executed": False, "reason": "why"})
            self.assertEqual(answer, {"status": "failed", "result": {"reason": "why"}})

    def test_unclear_binding_answer_stays_unclear(self):
        for receipt in ({"status": "ok", "executed": None}, {"status": "other", "executed": True}):
            self.assertEqual(self.binding(receipt)[0]["status"], "unclear")

    @unittest.skipUnless(
        _has("uri_control.capability_binding"),
        "uri_control.capability_binding is not installed",
    )
    def test_real_binding_registry(self):
        from uri_control.capability_binding import CapabilityBinding, CapabilityBindingRegistry

        registry, seen = CapabilityBindingRegistry(), []
        registry.register_declaration(CapabilityBinding(TARGET, lambda args: seen.append(args) or 1,
                                                        supports_execute=True))
        for number, (uri, state) in enumerate(((TARGET, "done"), ("proc://example/other/set", "failed"))):
            self.reactor.accept(event(number))
            self.step(route=lambda _, uri=uri: plan(uri=uri), harness=binding_harness(registry))
            self.assertEqual(self.state(number), state)
        self.assertEqual(seen, [{"mode": "execute", "on": True}])

    PROPOSAL = {"schema": "planfile.ticket-proposal.v1", "proposal_id": "example/1", "dedupe_key": "example:light",
                "name": "Check the light", "source": {"tool": "urireactor", "finding_id": "urn:example:event:1",
                                                       "artifact_digest": "0" * 64}}

    def test_read_grant_cannot_create_a_ticket(self):
        harness = planfile_harness(None, lambda *_: self.calls.append(1))
        self.assertEqual(harness(plan(mode="read", payload=self.PROPOSAL), "key")["status"], "failed")
        self.assertEqual(self.calls, [])

    @unittest.skipUnless(_has("planfile.proposals"), "this planfile takes no proposals")
    def test_real_planfile_gets_one_ticket_for_review(self):
        from planfile import Planfile
        from planfile.proposals import admit

        store = Planfile(self.path + ".project")
        harness = planfile_harness(store, admit)
        for number in (1, 2):
            self.reactor.accept(event(number))
        results = [self.step(route=lambda _: plan(payload=self.PROPOSAL), harness=harness)["data"] for _ in range(2)]
        self.assertEqual([(data["state"], data["result"]["created"]) for data in results], [("done", True), ("done", False)])
        (ticket,) = store.list_tickets()
        self.assertEqual({data["result"]["ticket"] for data in results}, {ticket.id})
        self.assertIn("needs-human", ticket.labels)

        self.reactor.accept(event(3))
        self.step(route=lambda _: plan(payload={**self.PROPOSAL, "executor": "shell"}), harness=harness)
        self.assertEqual((self.state(3), len(store.list_tickets())), ("unknown", 1))


if __name__ == "__main__":
    unittest.main()
