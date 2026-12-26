"""Synthetic intent and grant owners. State, workers, URI Bus and the local Planfile store are real."""

import importlib.util
import json
import multiprocessing
import os
import sys
import tempfile
import unittest
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor import (
    Limits,
    Reactor,
    ReactorError,
    bus_harness,
    instant,
    planfile_harness,
)
from urireactor.effects import EffectIntent, accept_effect, plan_digest, step_effect
from urireactor.reactor import EVENT

T = 1_800_000_000_000_000
SECOND = 1_000_000
END = instant(T + 600 * SECOND)
STREAM = "urn:fixture:effects"
REQUEST = {"uri": "proc://example/local/propose", "mode": "execute", "cost": 1, "payload": {"gap": "one"}}
INTENT = EffectIntent("urn:fixture:effect:1", "scope://example.com/demo/project", "urn:fixture:task:1", "rev-2",
                      "urn:fixture:issuer", "gap.found", instant(T), END, "a" * 64, "b" * 64, "c" * 64,
                      "urn:fixture:project:one", plan_digest(REQUEST))


def message(number, **changes):
    return {"schema": EVENT, "id": f"urn:fixture:delivery:{number}", "source": INTENT.source,
            "scope": INTENT.scope, "subject": INTENT.subject, "type": INTENT.event_type, "at": instant(T),
            "expires_at": END, "data": {"plan_id": number, "grant": "untrusted", "secret": "private"}, **changes}


def permit(intent, plan):
    return {"id": "urn:fixture:grant", "uri": plan["uri"], "mode": "execute",
            "expires_at": END, "intent_sha256": intent.digest}


def worker(path, gate, number):
    engine = Reactor(path, STREAM, lambda: T)
    gate.wait(timeout=45)
    accept_effect(engine, message(number), lambda _: INTENT)

    def simulate_loss(_plan, key):
        with path.with_suffix(".calls").open("a") as log:
            log.write(key + "\n")
        raise TimeoutError

    step_effect(engine, lambda _: "allow", lambda _: REQUEST, permit, simulate_loss)


def die_after_write(path):
    engine = Reactor(path, STREAM, lambda: T, Limits(lease=5))

    def die(_plan, key):
        path.with_suffix(".calls").write_text(key)
        os._exit(7)

    step_effect(engine, lambda _: "allow", lambda _: REQUEST, permit, die)


class EffectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.now = Path(folder.name), T
        self.path = self.root / "effects.sqlite"
        self.restart()
        self.call = Mock(return_value={"status": "done", "result": {"confirmed": True}})

    def restart(self):
        self.engine = Reactor(self.path, STREAM, lambda: self.now, Limits(lease=5))

    def submit(self, n=1, intent=INTENT, **fields):
        return accept_effect(self.engine, message(n, **fields), lambda _: intent)

    def run_step(self, policy=lambda _: "allow", route=lambda _: REQUEST, grant=permit, harness=None):
        return step_effect(self.engine, policy, route, grant, harness or self.call)

    def test_confirmed_effect_survives_different_transport_ids_and_restarts(self):
        key, disposition = self.submit()
        self.assertEqual((key, disposition), (INTENT.event_id, "accepted"))
        self.assertEqual(self.run_step()["data"]["state"], "done")
        records = self.engine.records()
        self.assertEqual([r["type"] for r in records], ["reaction.accepted", "reaction.started", "reaction.receipt"])
        self.assertNotIn("private", json.dumps(records))
        self.restart()
        self.now += SECOND
        self.assertEqual(self.submit(2, at=instant(self.now)), (key, "repeated"))
        self.assertIsNone(self.run_step())
        self.call.assert_called_once_with(REQUEST, key)
        self.assertEqual(self.engine.records(), records)
        other = replace(INTENT, effect_id="urn:fixture:effect:2")
        self.assertEqual(self.submit(3, other), (other.event_id, "accepted"))
        self.assertEqual(self.run_step()["data"]["state"], "done")

    def test_conflicts_never_make_a_new_key_or_dispatch(self):
        self.submit()
        for change in ({"scope": "scope://example.com/demo/other"}, {"subject": "urn:example:other"},
                       {"source": "urn:example:second"}, {"event_type": "gap.closed"}, {"revision": "rev-3"},
                       {"policy_sha256": "1" * 64}, {"profile_sha256": "2" * 64}, {"artifact_sha256": "3" * 64},
                       {"target": "urn:fixture:project:two"}, {"at": instant(T - SECOND)},
                       {"expires_at": instant(T + 100 * SECOND)}, {"plan_sha256": "4" * 64}):
            changed = replace(INTENT, **change)
            with self.subTest(change=change), self.assertRaisesRegex(ReactorError, "REACTOR-CONFLICT"):
                self.submit(2, changed, source=changed.source, type=changed.event_type, scope=changed.scope,
                            subject=changed.subject)
        self.assertEqual(len(self.engine.records()), 1)
        self.call.assert_not_called()

    def test_no_trust_in_json_aliases_errors_or_unbounded_time(self):
        for fields in ({"type": "another"}, {"source": "urn:other:issuer"}, {"scope": "scope://example.com/x/y"},
                       {"subject": "urn:other:task"}, {"at": instant(T - 1)}, {"at": instant(T + 1)},
                       {"expires_at": instant(T + SECOND)}):
            with self.subTest(fields=fields), self.assertRaises(ReactorError):
                self.submit(**fields)
        for binding in (vars(INTENT), None, True, {"approved": True}):
            with self.subTest(binding=binding), self.assertRaises(ReactorError):
                self.submit(intent=binding)
        for change in ({"effect_id": ""}, {"revision": " "}, {"target": "bad"}, {"profile_sha256": "yes"}):
            with self.assertRaises(ReactorError):
                replace(INTENT, **change)
        with self.assertRaises(ReactorError) as error:
            accept_effect(self.engine, message(1), Mock(side_effect=RuntimeError("private")))
        self.assertNotIn("private", str(error.exception))
        self.now += 600 * SECOND
        with self.assertRaises(ReactorError):
            self.submit()
        self.assertEqual(self.engine.records(), [])

    def test_only_the_protected_plan_and_fresh_grant_can_start(self):
        changes = ({"policy": lambda _: "deny"}, {"route": lambda _: dict(REQUEST, cost=2)},
                   {"route": lambda _: dict(REQUEST, mode="read")}, {"route": lambda _: dict(REQUEST, payload={})},
                   {"grant": lambda *_: None}, {"grant": lambda i, p: dict(permit(i, p), intent_sha256="b" * 64)},
                   {"grant": lambda i, p: dict(permit(i, p), expires_at=instant(T))},
                   {"grant": lambda i, p: dict(permit(i, p), expires_at=instant(T + 601 * SECOND))})
        for n, change in enumerate(changes):
            self.submit(n, replace(INTENT, effect_id=f"urn:fixture:subject:{n}"))
            with self.subTest(n=n):
                self.assertEqual(self.run_step(**change)["data"]["state"], "denied" if n == 0 else "gap")
        self.engine.accept(message(99))
        self.assertEqual(self.run_step()["data"]["state"], "gap")
        self.call.assert_not_called()

    def test_retry_uses_the_same_budget_and_rechecks_grant(self):
        key, _ = self.submit()
        self.call.return_value = {"status": "again", "result": None}
        self.assertEqual(self.run_step()["data"]["state"], "waiting")
        self.restart()
        self.assertEqual(self.submit(2), (key, "repeated"))
        self.assertIsNone(self.run_step())
        self.now += SECOND
        self.assertEqual(self.run_step(grant=lambda *_: None)["data"]["state"], "gap")
        self.call.assert_called_once_with(REQUEST, key)

    def test_delivery_cannot_renew_lease_or_expired_intent(self):
        key, _ = self.submit()
        self.now += 600 * SECOND
        with self.assertRaises(ReactorError):
            self.submit(2, at=END, expires_at=instant(self.now + SECOND))
        self.assertEqual(self.run_step()["data"]["state"], "expired")
        self.assertEqual(self.engine.state(key), "expired")
        self.call.assert_not_called()

    def test_decision_isolated_from_callback_mutations(self):
        key, _ = self.submit()

        def mutate(intent, plan):
            plan["payload"]["gap"] = "modified"
            return permit(intent, plan)

        self.assertEqual(self.run_step(grant=mutate)["data"]["state"], "done")
        self.call.assert_called_once_with(REQUEST, key)
        self.assertEqual(REQUEST["payload"], {"gap": "one"})

    def test_clock_rollback_in_grant_cannot_start_execution(self):
        self.submit()

        def rollback(intent, plan):
            self.now = T - 1
            return permit(intent, plan)

        self.assertEqual(self.run_step(grant=rollback)["data"]["state"], "gap")
        self.assertFalse(any(r["type"] == "reaction.started" for r in self.engine.records()))
        self.call.assert_not_called()

    def test_window_rechecked_after_slow_ledger_commit(self):
        self.submit()
        write = self.engine._write

        def commit(change):
            result = write(change)
            if self.engine.state(INTENT.event_id) == "running":
                self.now = T + SECOND
            return result

        def short_grant(intent, plan):
            return dict(permit(intent, plan), expires_at=instant(T + SECOND))

        with patch.object(self.engine, "_write", side_effect=commit):
            self.assertEqual(self.run_step(grant=short_grant)["data"]["state"], "waiting")
        self.call.assert_not_called()

    def test_process_loss_at_the_lease_boundary_does_not_repeat_the_write(self):
        key, _ = self.submit()
        process = multiprocessing.get_context("spawn").Process(target=die_after_write, args=(self.path,))
        process.start()
        process.join(60)
        self.assertEqual(process.exitcode, 7)
        self.assertEqual(self.path.with_suffix(".calls").read_text(), key)
        self.restart()
        self.now += 5 * SECOND - 1
        self.assertEqual(self.submit(2), (key, "repeated"))
        self.assertIsNone(self.run_step())
        self.assertEqual(self.engine.state(key), "running")
        self.now += 1
        self.assertIsNone(self.run_step())
        self.assertEqual(self.engine.state(key), "unknown")
        self.engine.resolve(key, True, "urn:fixture:verified:target-receipt")
        self.assertEqual(self.submit(3), (key, "repeated"))
        self.assertIsNone(self.run_step())
        self.assertEqual(self.engine.state(key), "done")
        self.assertEqual(sum(r["type"] == "reaction.started" for r in self.engine.records()), 1)
        self.call.assert_not_called()

    def test_two_processes_one_unknown_effect_and_one_receipt(self):
        context = multiprocessing.get_context("spawn")
        gate = context.Barrier(2)
        workers = [context.Process(target=worker, args=(self.path, gate, n)) for n in range(2)]
        for process in workers:
            process.start()
        for process in workers:
            process.join(60)
            self.assertEqual(process.exitcode, 0)
        self.restart()
        self.assertEqual(self.path.with_suffix(".calls").read_text().splitlines(), [INTENT.event_id])
        self.assertEqual(self.submit(3), (INTENT.event_id, "repeated"))
        self.assertIsNone(self.run_step())
        self.assertEqual(self.engine.state(INTENT.event_id), "unknown")
        self.assertEqual(len(self.engine.records()), 3)
        self.call.assert_not_called()

    @unittest.skipUnless(importlib.util.find_spec("uribus") and importlib.util.find_spec("planfile")
                         and importlib.util.find_spec("planfile.proposals"), "requires URI Bus and Planfile proposals")
    def test_lost_bus_response_after_native_proposal_is_not_a_second_proposal(self):
        from planfile import Planfile
        from planfile.proposals import admit
        from uribus import UriBus, UrtLogStore

        proposal = {"schema": "planfile.ticket-proposal.v1", "proposal_id": "example/1", "dedupe_key": "test:gap",
                    "name": "Check the gap", "source": {"tool": "urireactor", "finding_id": INTENT.subject}}
        request = dict(REQUEST, payload=proposal)
        intent = replace(INTENT, plan_sha256=plan_digest(request))
        calls = []
        with patch.dict(os.environ, PLANFILE_MIRROR_WRITE="0", PLANFILE_OPERATIONAL_STORE="0"):
            store = Planfile(str(self.root / "project"))
            propose = planfile_harness(store, admit)

            def lose_answer(args, _command):
                calls.append(propose({"mode": "execute", "payload": dict(args)}, None))
                raise TimeoutError

            with closing(UrtLogStore(self.root / "bus")) as log, closing(UriBus(log, register_builtins=False)) as bus:
                bus.register_handler(request["uri"], lose_answer, allowed_roles=("reactor",), placement_mode="local-only")
                key, _ = self.submit(1, intent)
                result = self.run_step(route=lambda _: request, harness=bus_harness(bus, "reactor", ["reactor"]))
            self.assertEqual(result["data"]["state"], "unknown")
            self.restart()
            self.assertEqual(self.submit(2, intent), (key, "repeated"))
            self.assertIsNone(self.run_step(route=lambda _: request))
            (ticket,) = Planfile(str(self.root / "project")).list_tickets()
            self.assertEqual(calls, [{"status": "done", "result": {"ticket": ticket.id, "created": True}}])
            self.assertEqual(ticket.source.context["finding_id"], INTENT.subject)
            self.assertEqual(self.engine.state(key), "unknown")
            self.call.assert_not_called()
