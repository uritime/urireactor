"""One local sensor, a policy-filtered URTLog view and a fenced Reactor effect."""

import importlib.metadata
import importlib.util
import json
import multiprocessing
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "src" / "urireactor" / "__init__.py").is_file():
    raise unittest.SkipTest("NOT_RUN: the local Reactor source is unavailable")
sys.path.insert(0, str(ROOT / "src"))
from urireactor import Limits, Reactor, ReactorError, instant
from urireactor.effects import EffectIntent, accept_effect, plan_digest, step_effect
from urireactor.reactor import EVENT

T = 1_800_000_000_000_000
SECOND = 1_000_000
STOPPED = 73
PLAN = {"uri": "proc://example/local/record", "mode": "execute", "cost": 1, "payload": {}}
# Synthetic protected input. Never derive the grant or the intent from a sensor.
INTENT = EffectIntent(
    "urn:fixture:effect:1", "scope://example.com/demo/project", "urn:fixture:task:1", "rev-1",
    "urn:fixture:issuer", "gap.found", instant(T), instant(T + 60 * SECOND),
    "a" * 64, "b" * 64, "c" * 64, "urn:fixture:project:one", plan_digest(PLAN),
)
DELIVERY = {
    "schema": EVENT, "id": INTENT.event_id, "scope": INTENT.scope, "subject": INTENT.subject,
    "source": INTENT.source, "type": INTENT.event_type, "at": INTENT.at,
    "expires_at": INTENT.expires_at, "data": {"effect": INTENT.effect_id},
}


def publish(root):
    from uribus import UriBus, UrtLogStore

    with UrtLogStore(root / "sensor") as store:
        bus = UriBus(store)
        try:
            return bus.publish_sensor(
                "proc://example/local/observe", actor="fixture", event_id=DELIVERY["id"],
                readings=DELIVERY, placement_mode="local-only", sensitivity="public",
                evaluate_triggers=False,
            )["sensor"]
        finally:
            bus.close()


def project(root, rebuild=False):
    from urtlog import AccessContext, UrtEventRecord, UrtLogStore

    with UrtLogStore(root / ("rebuilt" if rebuild else "sensor")) as store:
        if rebuild:
            # Rebuild a fresh SQLite index from only the original local journal.
            with (root / "sensor" / "events.jsonl").open(encoding="utf-8") as journal:
                for line in journal:
                    store.append(UrtEventRecord.from_dict(json.loads(line)), strict=True)
        return store.query(AccessContext(principal="fixture"), kind="sensor", source="uribus")


def react(root, record, seconds, lose_ack=False):
    engine = Reactor(root / "reactor.sqlite", "urn:fixture:stream", lambda: T + seconds * SECOND, Limits(lease=5))
    delivery = record["metadata"]["readings"]

    def resolve(message):
        if message == DELIVERY and record["event_id"] == message["id"]:
            return INTENT

    def grant(intent, plan):
        return {"id": "urn:fixture:grant", "uri": plan["uri"], "mode": plan["mode"],
                "expires_at": intent.expires_at, "intent_sha256": intent.digest}

    def effect(_plan, key):
        with (root / "starts").open("a", encoding="utf-8") as starts:
            starts.write(key + "\n")
        if lose_ack:
            os._exit(STOPPED)  # Only this child dies, after dispatch and before saving a receipt.
        return {"status": "done", "result": {"confirmed": True}}

    try:
        key, disposition = accept_effect(engine, delivery, resolve)
    except ReactorError as exc:
        if exc.code != "REACTOR-EFFECT" or seconds < 60:
            raise
        key, disposition = INTENT.event_id, exc.code
    step_effect(engine, lambda _: "allow", lambda _: PLAN, grant, effect)
    return disposition, engine.state(key), engine.records(), engine.last_successful_receipt()


def run_stage(sender, stage, args):
    with sender:
        sender.send(stage(*args))


class CrossProcessFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        versions = {}
        for module, package in (("uribus", "uribus"), ("urtlog", "uritime-urtlog")):
            if importlib.util.find_spec(module) is None:
                raise unittest.SkipTest(f"NOT_RUN: {module} is unavailable")
            try:
                versions[package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                raise unittest.SkipTest(f"NOT_RUN: cannot identify {package}") from None
        if sys.version_info < (3, 11):
            raise unittest.SkipTest("NOT_RUN: the URI Bus SDK requires Python 3.11 or newer")
        import tomllib

        versions["urireactor"] = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["version"]
        print("Cross-process versions", json.dumps(versions, sort_keys=True), flush=True)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def stage(self, stage, *args, exitcode=0):
        ctx = multiprocessing.get_context("spawn")
        reader, writer = ctx.Pipe(duplex=False)
        child = ctx.Process(target=run_stage, args=(writer, stage, (self.root, *args)))
        with reader, writer:
            child.start()
            writer.close()
            try:
                self.assertTrue(reader.poll(45), f"{stage.__name__} timed out")
                try:
                    result = reader.recv() if not exitcode else None
                except EOFError:
                    child.join(10)
                    self.fail(f"{stage.__name__} returned no evidence (exit {child.exitcode})")
                child.join(10)
                self.assertEqual(child.exitcode, exitcode, stage.__name__)
                return result
            finally:
                if child.is_alive():
                    child.kill()
                    child.join()
                child.close()

    def flow(self, lost):
        published = self.stage(publish)
        view = self.stage(project)
        self.assertEqual(view, [published])
        self.assertEqual(published["event_id"], DELIVERY["id"])
        self.assertEqual(published["metadata"]["readings"], DELIVERY)
        if lost:
            self.stage(react, view[0], 0, True, exitcode=STOPPED)
            repeat, state, records, success = self.stage(react, view[0], 1)
            self.assertEqual((repeat, state, success), ("repeated", "running", None))
            self.assertEqual([r["type"] for r in records], ["reaction.accepted", "reaction.started"])
        else:
            accepted, state, _, _ = self.stage(react, view[0], 0)
            self.assertEqual((accepted, state), ("accepted", "done"))

        rebuilt = self.stage(project, True)
        self.assertEqual(rebuilt, view)
        repeat, state, records, success = self.stage(react, rebuilt[0], 6)
        self.assertEqual(repeat, "repeated")
        self.assertEqual([r["type"] for r in records], ["reaction.accepted", "reaction.started", "reaction.receipt"])
        self.assertEqual({r["event"] for r in records}, {DELIVERY["id"]})
        self.assertEqual(records[-1]["data"]["state"], state)
        if lost:
            self.assertEqual((state, success), ("unknown", None))
            gap = records[-1]["data"]["gap"]
            self.assertEqual((gap["target"], gap["frame"], gap["property"]),
                             (DELIVERY["subject"], DELIVERY["id"], "reaction.effect"))
        else:
            self.assertEqual((state, success), ("done", records[-1]))

        for at, expected in ((7, "repeated"), (61, "REACTOR-EFFECT")):
            self.assertEqual(self.stage(react, rebuilt[0], at), (expected, state, records, success))
        self.assertEqual((self.root / "starts").read_text(encoding="utf-8").splitlines(), [DELIVERY["id"]])

    def test_confirmed_effect(self):
        self.flow(lost=False)

    def test_lost_ack_keeps_effect_unknown_after_restart(self):
        self.flow(lost=True)
