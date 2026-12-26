import contextlib
import importlib.util
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from urireactor import Reactor, ReactorError, instant, micros
from urireactor.matching import lesson, match, matching_route
from urireactor.measure import Policy, Review, facts, sample_digest, summary

spec = importlib.util.spec_from_file_location("coding_agent_runs", ROOT / "examples/coding_agent_runs.py")
example = importlib.util.module_from_spec(spec)
spec.loader.exec_module(example)

T0 = micros("urt:v1:instant:2026-12-26T10:00:00Z")
UNTIL = instant(T0 + 3600 * 1_000_000)
A, RUNNER, EDIT = "urn:example:executor:a", "urn:example:runner:1", "urn:example:capability:edit"


def said(value, by=RUNNER):
    return {"value": value, "by": by}


def run(number, passed=True, **changes):
    return {"id": f"run-{number}", "executor": A, "version": "1.0", "type": "repair", "outcome": "done",
            "passed": None if passed is None else said(passed), "cost": said(number), "seconds": said(10 * number),
            **changes}


NEED = {"goal": "urn:example:goal:1", "type": "repair", "scope": "scope://example.com/lab/light", "mode": "read",
        "capabilities": [EDIT], "max_cost": 100, "max_seconds": 100}
WHO = {"id": A, "version": "1.0", "uri": "proc://example/a", "facts": []}
POLICY = Policy("a" * 40, "b" * 64, EDIT, RUNNER, 1, 50)


def review_for(runs, policy=POLICY, **changes):
    review = Review(RUNNER, sample_digest(runs, NEED, WHO, policy), "c" * 64, T0, micros(UNTIL), 9, 90)
    return replace(review, **changes)


def measured(runs, minimum=1, percent=50, **changes):
    policy = replace(POLICY, minimum=minimum, percent=percent)
    review = review_for(runs, policy, **changes)
    return {f["about"]: f for f in facts(runs, NEED, WHO, policy, review, T0)}


class Counting(unittest.TestCase):
    def test_each_run_is_counted_once_in_the_right_place(self):
        runs = [run(1), run(1), run(2, False), run(3, None), run(4, passed=None, outcome="failed"),
                run(5, outcome="unavailable"), run(6, version="2.0"), run(7, type="translate"),
                run(8, executor="urn:example:executor:b"), run(9, passed=None) | {"passed": said(True, A)}]
        self.assertEqual({"runs": 6, "unavailable": 1, "tried": 5, "passed": 1, "not_passed": 2, "unchecked": 2},
                         summary(runs, A, "1.0", "repair"))

    def test_a_failed_run_never_passed(self):
        self.assertEqual(1, summary([run(1, outcome="failed")], A, "1.0", "repair")["not_passed"])

    def test_runs_without_a_version_can_be_counted(self):
        self.assertEqual(1, summary([run(1, version=None)], A, None, "repair")["runs"])


    def test_summary_excludes_target_mark_when_given_its_uri(self):
        item = run(1) | {"passed": said(True, WHO["uri"])}
        counted = summary([item], A, "1.0", "repair", target=WHO["uri"])
        self.assertEqual((0, 1), (counted["passed"], counted["unchecked"]))

    def test_streaming_reader_can_reuse_a_row_and_nested_measurements(self):
        def samples(change_id):
            item = run(1, False)
            yield item
            if change_id:
                item["id"] = "run-2"
            item["passed"]["value"] = True
            yield item
        with self.assertRaises(ReactorError):
            summary(samples(False), A, "1.0", "repair")
        counts = summary(samples(True), A, "1.0", "repair")
        self.assertEqual((1, 1), (counts["passed"], counts["not_passed"]))
        policy = replace(POLICY, minimum=2, percent=100)
        verified = review_for(samples(True), policy)
        result = facts(samples(True), NEED, WHO, policy, verified, T0)
        self.assertFalse(next(f["value"] for f in result if f["about"] == "capability"))


class Facts(unittest.TestCase):
    def test_bound_must_cover_all_observed_values(self):
        found = measured([run(3), run(9), run(5)])
        self.assertEqual((True, 9, 90), tuple(found[name]["value"] for name in ("capability", "cost", "seconds")))
        self.assertEqual({RUNNER}, {item["by"] for item in found.values()})

    def test_an_unavailable_run_changes_nothing_but_the_evidence(self):
        self.assertEqual(9, measured([run(9), run(99, False, outcome="unavailable")])["cost"]["value"])

    def test_too_few_runs_give_no_facts(self):
        self.assertEqual({}, measured([run(1), run(2, outcome="unavailable")], minimum=2))
        self.assertEqual(3, len(measured([run(1), run(2)], minimum=2)))

    def test_unchecked_runs_leave_the_capability_open(self):
        self.assertTrue(measured([run(1), run(2, None)])["capability"]["value"])
        self.assertNotIn("capability", measured([run(1), run(2, None), run(3, None)]))
        self.assertFalse(measured([run(1, False), run(2, False), run(3, None)])["capability"]["value"])

    def test_one_missing_measurement_removes_that_fact_only(self):
        found = measured([run(1), run(2, cost=None)])
        self.assertEqual({"capability", "seconds"}, set(found))

    def test_executor_and_unrelated_actors_cannot_supply_a_resource_bound(self):
        for by in (A, WHO["uri"], "urn:example:unrelated"):
            with self.subTest(by):
                found = measured([run(1) | {"passed": said(True, by)}, run(2, None, cost=said(2, by))])
                self.assertEqual({"seconds"}, set(found))
                result = match(NEED, [{**WHO, "facts": list(found.values())}], T0)
                self.assertEqual({"cost", "permission", "capability " + EDIT}, {m["need"] for m in result["missing"]})
                self.assertIsNone(result["chosen"])

    def test_derived_values_need_a_separate_bound_and_do_not_create_permission(self):
        runs = [run(1), run(2)]
        for limit in (None, 1):
            with self.subTest(limit):
                self.assertEqual({"capability"}, set(measured(runs, max_cost=limit, max_seconds=None)))
        for limit in (True, 1.3, "9", -1, float("nan"), []):
            self.assertEqual({}, measured(runs, max_cost=limit))
        found = measured(runs)
        self.assertEqual(9, found["cost"]["value"])
        who = {**WHO, "facts": list(found.values())}
        result = match(NEED, [who], T0)
        self.assertEqual("unknown", result["status"])
        self.assertEqual(["permission"], [v["need"] for v in result["missing"]])
        permission = {**found["cost"], "about": "permission", "of": NEED["scope"], "value": ["read"],
                      "evidence": "urn:example:receipt:permission"}
        who["facts"].append(permission)
        self.assertEqual("fit", match(NEED, [who], T0)["status"])
        self.assertEqual("unknown", match(NEED, [who], micros(UNTIL))["status"])
        self.assertEqual("no_fit", match(NEED, [{**WHO, "facts": list(measured([run(1, False)]).values())}], T0)["status"])

    def test_wrong_or_stale_reviews_add_no_facts(self):
        runs = [run(1)]
        review = review_for(runs)
        for value in (None, vars(review), replace(review, by=A), replace(review, by="urn:example:untrusted"),
                      replace(review, issued_at=T0 + 1), replace(review, expires_at=T0), replace(review, issued_at=True),
                      replace(review, expires_at=10 ** 30), replace(review, evidence_sha256="wrong")):
            with self.subTest(value):
                self.assertEqual([], facts(runs, NEED, WHO, POLICY, value, T0))

    def test_sample_is_bound_to_the_actual_need_policy_target_revision_and_evidence(self):
        runs = [run(1)]
        review = review_for(runs)
        for need in [NEED | {key: value} for key, value in (
            ("mode", "execute"), ("goal", "urn:example:goal:2"), ("max_seconds", 200), ("type", "other"),
            ("scope", "scope://example.com/lab/door"), ("capabilities", [EDIT, "urn:example:more"]))]:
            self.assertEqual([], facts(runs, need, WHO, POLICY, review, T0))
        for key, value in (("id", "urn:example:other"), ("uri", "proc://example/b"), ("version", "1.1")):
            self.assertEqual([], facts(runs, NEED, WHO | {key: value}, POLICY, review, T0))
        for key, value in (("minimum", 2), ("percent", 100), ("artifact_sha256", "d" * 64), ("revision", "e" * 40)):
            self.assertEqual([], facts(runs, NEED, WHO, replace(POLICY, **{key: value}), review, T0))
        self.assertEqual([], facts([run(1, False)], NEED, WHO, POLICY, review, T0))
        self.assertNotEqual(measured(runs), measured(runs, evidence_sha256="e" * 64))

    def test_mutation_of_target_during_collection_is_rejected(self):
        who = WHO.copy()

        def records():
            yield run(1)
            who["uri"] = "proc://example/b"
        with self.assertRaises(ReactorError):
            sample_digest(records(), NEED, who, POLICY)

    def test_the_evidence_names_exactly_these_runs(self):
        def evidence(runs):
            return measured(runs)["cost"]["evidence"]
        self.assertEqual(evidence([run(1), run(2)]), evidence([run(2), run(1), run(1), run(3, version="2.0")]))
        self.assertNotEqual(evidence([run(1), run(2)]), evidence([run(1), run(2, False)]))

    def test_wrong_input_is_refused(self):
        for runs in ([{}], [run(1, note=1)], [run(1, outcome="ok")], [run(1, cost=said(1.5))], [run(1, cost=5)],
                     [run(1, seconds=said(True))], [run(1) | {"passed": said(1)}], [run(1), run(1, False)]):
            with self.subTest(runs), self.assertRaises(ReactorError):
                measured(runs)
        for changes in ({"checker": A}, {"checker": WHO["uri"]}, {"minimum": 0}, {"percent": 0}, {"percent": 101},
                        {"percent": True}, {"revision": "main"}, {"artifact_sha256": "abc"},
                        {"capability": "edit"}, {"capability": "urn:example:capability:other"}):
            with self.subTest(changes), self.assertRaises(ReactorError):
                sample_digest([run(1)], NEED, WHO, replace(POLICY, **changes))
        self.assertEqual(64, len(sample_digest([], NEED, {**WHO, "version": "1.2.3-beta+build.2"}, POLICY)))
        for version in (None, "latest", "*", "stable", "main", "1.x", "1.0 ", "1.2.3-..", "1.2.3+.."):
            with self.subTest(version), self.assertRaises(ReactorError):
                sample_digest([], NEED, {**WHO, "version": version}, POLICY)


class ReviewedMatching(unittest.TestCase):
    def test_exact_reviewed_attempt_and_readback_are_both_required_after_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "reactor.sqlite"
            stream = "urn:example:stream:measured"
            reactor = Reactor(path, stream, lambda: T0)
            runs = [run(1), run(2)]
            reviewed = review_for(runs)
            permission = {"about": "permission", "of": NEED["scope"], "value": ["read"], "version": WHO["version"],
                          "by": "urn:example:permissions", "evidence": "urn:example:receipt:permission", "until": UNTIL}
            candidate = {**WHO, "facts": [permission, *facts(runs, NEED, WHO, POLICY, reviewed, T0)]}
            reports = []
            route = matching_route(lambda event: NEED, lambda event, choice: {}, lambda: [candidate], lambda: T0,
                                   report=lambda event, result: reports.append(result["decision"]))
            event = {"schema": "uritime.urireactor/event/v1alpha1", "id": "urn:example:event:measured",
                     "source": "urn:example:sensor:1", "type": NEED["type"], "scope": NEED["scope"],
                     "subject": NEED["goal"], "at": instant(T0), "expires_at": UNTIL, "data": {}}
            reactor.accept(event)
            receipt = reactor.step(lambda event: "allow", route, lambda event, plan: {
                "id": "urn:example:grant:1", "uri": plan["uri"], "mode": "read", "expires_at": UNTIL
            }, lambda plan, key: {"status": "failed", "result": None})
            restarted = Reactor(path, stream, lambda: T0)
            rows = {r["type"].split(".")[-1]: r for r in restarted.records()}

            def readback(source, identifier, attempt):
                self.assertEqual((stream, event["id"], 1), (source, identifier, attempt))
                return {**rows, "decisions": reports}

            self.assertEqual("failed", restarted.state(event["id"]))
            with self.assertRaises(ReactorError):
                lesson(receipt, NEED, candidate, readback=lambda *args: {**rows, "decisions": []})
            with self.assertRaises(ReactorError):
                lesson(receipt, NEED | {"goal": "urn:example:other"}, candidate, readback=readback)
            gap = lesson(receipt, NEED, candidate, readback=readback)
            self.assertEqual("unknown", match(NEED, [candidate], T0, lessons=[gap])["status"])
            self.assertEqual("repeated", restarted.accept(event))
            self.assertEqual(1, sum(row["type"] == "reaction.started" for row in restarted.records()))


@unittest.skipUnless(hasattr(os, "O_NOFOLLOW"), "requires descriptor-relative file operations")
class Example(unittest.TestCase):
    project = "secret-owner/secret-project"

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.good = {"executor": "opencode", "model": "secret model", "outcome": "succeeded"}
        self.root = Path(folder.name).resolve()
        self.now = T0 * 1000

    def record(self, number, attempts=None, exit_code=0, project=None):
        attempts = attempts or [self.good]
        folder = self.root / (project or self.project) / f".subactor/sessions/job-{number}/artifacts/T-{number}"
        folder.mkdir(parents=True)
        for name, text, delta in (
            ("worktree-overlap-preflight.json", "{}", -100),
            ("tests.log", f"secret output\n\nEXIT={exit_code}\n", 1)
        ):
            if name == "tests.log" and exit_code is None:
                continue
            (folder / name).write_text(text)
            os.utime(folder / name, ns=(self.now + delta * 10**9,) * 2)
        final = attempts[-1] if attempts[-1]["outcome"] == "succeeded" else {}
        routing = {"schema": "subactor.coding-agent.executor-routing/v1",
                   "configured_executors": [a["executor"] for a in attempts], "attempts": attempts,
                   "selected_executor": final.get("executor"), "selected_model": final.get("model")}
        (folder / "executor-routing.json").write_text(json.dumps(routing))
        os.utime(folder / "executor-routing.json", ns=(self.now, self.now))
        return folder

    def observe(self, *, repos=None, with_cost=False):
        return example.read(self.root, repos or [self.project], 0, now_ns=self.now + 10**10, with_cost=with_cost)

    def test_distinct_projects_and_attempts_only_count_once(self):
        other = "secret-copy/secret-project"
        unavailable = {**self.good, "executor": "subllm-aider", "outcome": "unavailable"}
        self.record(1, [unavailable, self.good])
        self.record(1, project=other)
        self.record(2, exit_code=1)
        self.record(3, [{**self.good, "outcome": "failed", "reason": "requires more credits"}], exit_code=None)
        self.record(4, [{**self.good, "outcome": "rejected", "executor": "agy"}, self.good])
        report = self.observe(repos=[other, self.project, other])
        self.assertEqual(report, self.observe(repos=[self.project, other]))
        self.assertNotIn("secret", json.dumps(report))
        self.assertEqual((2, 7), (report["projects_selected"], report["attempts"]))
        data = {x["executor"]: x for x in report["executors"]}
        self.assertEqual(1, data["subllm-aider"]["unavailable"])
        self.assertEqual(1, data["agy"]["routes"]["rejected"])
        mine = data["opencode"]
        self.assertEqual((5, 0, 1, 4), tuple(mine[k] for k in ("runs", "passed", "not_passed", "unchecked")))
        self.assertEqual({"nonzero": 1, "zero": 3}, mine["last_exit"])
        self.assertEqual((100, 3), (mine["longest_window_seconds"], mine["window_samples"]))
        self.assertEqual(6, self.observe()["attempts"])
        self.assertFalse(report["authority"])
        self.assertFalse(report["execution_allowed"])
        self.assertEqual([], report["facts"])

    def test_older_future_and_ambiguous_evidence_is_never_reclassified(self):
        item = self.record(1)
        log = item / "tests.log"
        for text, delta in (("EXIT=0\nRUNNER_ERROR=secret\n", 1), ("EXIT=0\n", -1), ("EXIT=0\n", 100)):
            log.write_text(text)
            os.utime(log, ns=(self.now + delta * 10**9,) * 2)
            observed = self.observe()["executors"][0]
            self.assertEqual({"unknown": 1}, observed["last_exit"])
            self.assertEqual(0, observed["passed"])
        os.utime(item / "worktree-overlap-preflight.json", ns=(self.now + 5,) * 2)
        self.assertIsNone(self.observe()["executors"][0]["longest_window_seconds"])
        for begin, end in [(0, self.now - 1), (self.now + 1, self.now + 2)]:
            self.assertEqual({"outside_window": 1}, example.read(self.root, [self.project], begin, now_ns=end)["skipped"])

    def test_refuse_tampering_malformed_and_oversized_routes(self):
        item = self.record(1)
        name = item / "executor-routing.json"
        original = json.loads(name.read_text())
        for wrong in ("{}", '{"attempts": [], "attempts": []}', "?" * 262145, json.dumps(original | {"schema": "other"}),
                      json.dumps(original | {"selected_executor": "agy"}), json.dumps(original | {"selected_model": None}),
                      json.dumps(original | {"attempts": [self.good, self.good]}),
                      json.dumps(original | {"attempts": [self.good | {"outcome": "maybe"}]})):
            name.write_text(wrong)
            os.utime(name, ns=(self.now,) * 2)
            result = self.observe()
            self.assertEqual((0, {"unusable_routing": 1}), (result["attempts"], result["skipped"]))

    def test_selection_rejects_escape_and_does_not_follow_links(self):
        item = self.record(1)
        for invalid in ("../project", "/tmp/repo", "owner/..", "./name", "a/.worktrees/b", ""):
            with self.subTest(invalid), self.assertRaises(ValueError):
                self.observe(repos=[invalid])
        target = self.root / "other"
        target.symlink_to(self.root / "secret-owner", target_is_directory=True)
        self.assertEqual(0, self.observe(repos=["other/secret-project"])["attempts"])
        routing = item / "executor-routing.json"
        external = routing.rename(self.root / "detached")
        for create in (routing.symlink_to, routing.hardlink_to, lambda _external: os.mkfifo(routing)):
            create(external)
            self.assertEqual(0, self.observe()["attempts"])
            routing.unlink()

    def test_optional_db_is_disabled_by_default_and_rejects_invalid_or_active_data(self):
        item = self.record(1)
        path = item / "opencode.db"
        path.write_text("invalid")
        os.utime(path, ns=(self.now,) * 2)
        with mock.patch.object(example, "_session", side_effect=AssertionError):
            self.assertIsNone(self.observe()["executors"][0]["reported_version"])
        self.assertIsNone(self.observe(with_cost=True)["executors"][0]["reported_version"])
        path.unlink()
        if not hasattr(sqlite3.Connection, "deserialize") or sqlite3.sqlite_version_info < (3, 37, 0):
            return
        with contextlib.closing(sqlite3.connect(path)) as base, base:
            base.execute("create table session (version text, cost real)")
            base.execute("insert into session values ('1.2.3', 0.0050718)")
        os.utime(path, ns=(self.now,) * 2)
        observed = self.observe(with_cost=True)["executors"][0]
        self.assertEqual(("1.2.3", 5072), (observed["reported_version"], observed["reported_max_micro_usd"]))
        os.utime(path, ns=(self.now - 101 * 10**9,) * 2)
        self.assertIsNone(self.observe(with_cost=True)["executors"][0]["reported_version"])
        os.utime(path, ns=(self.now,) * 2)
        sidecar = item / "opencode.db-wal"
        sidecar.touch()
        self.assertIsNone(self.observe(with_cost=True)["executors"][0]["reported_version"])
        sidecar.unlink()
        for version in ("secret", "1.2.3\0more", "١.٢.٣"):
            with contextlib.closing(sqlite3.connect(path)) as base, base:
                base.execute("update session set version = ?, cost = -1", (version,))
            os.utime(path, ns=(self.now,) * 2)
            result = self.observe(with_cost=True)
            self.assertNotIn("secret", json.dumps(result))
            self.assertIsNone(result["executors"][0]["reported_version"])

    def test_main_prints_only_aggregate_observations(self):
        self.record(1, exit_code=None)
        with contextlib.redirect_stdout(io.StringIO()) as text, mock.patch.object(example.time, "time_ns", return_value=self.now):
            example.main([str(self.root), "--repo", self.project, "--since", "2026-12-01"])
        report = json.loads(text.getvalue())
        self.assertEqual({"missing": 1}, report["executors"][0]["last_exit"])
        self.assertEqual([], report["facts"])
        self.assertNotIn("secret", text.getvalue())


if __name__ == "__main__":
    unittest.main()
