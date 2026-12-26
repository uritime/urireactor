import copy
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "src"))
from urireactor import Reactor, ReactorError, instant, micros  # noqa: E402
from urireactor.matching import lesson, match, matching_route  # noqa: E402

SECOND = 1_000_000
T0 = micros("urt:v1:instant:2026-12-26T10:00:00Z")
LATER = instant(T0 + 3600 * SECOND)
SCOPE = "scope://example.com/lab/light"
EDIT, TEST = "urn:example:capability:edit", "urn:example:capability:test"
A, B = "urn:example:executor:a", "urn:example:executor:b"
JUDGE = "urn:example:judge:1"


def need(**changes):
    return {"goal": "urn:example:goal:1", "type": "repair", "scope": SCOPE, "mode": "execute",
            "capabilities": [EDIT, TEST], "max_cost": 10, "max_seconds": 60, **changes}


def fact(about, of, value, **changes):
    return {"about": about, "of": of, "value": value, "version": "1.0", "by": JUDGE,
            "evidence": f"urn:example:evidence:{about}", "until": LATER, **changes}


def executor(name=A, cost=5, seconds=30, more=(), **changes):
    return {"id": name, "version": "1.0", "uri": name.replace("urn:", "proc:"), "facts": [
        fact("capability", EDIT, True), fact("capability", TEST, True), fact("permission", SCOPE, ["read", "execute"]),
        fact("cost", "repair", cost), fact("seconds", "repair", seconds), *more], **changes}


def change(who, about, of, **changes):
    """The same executor with one fact changed, or removed when there are no changes."""
    who = copy.deepcopy(who)
    index = next(i for i, item in enumerate(who["facts"]) if (item["about"], item["of"]) == (about, of))
    if changes:
        who["facts"][index].update(changes)
    else:
        del who["facts"][index]
    return who


ROWS = {"capability " + EDIT: ("capability", EDIT, False), "capability " + TEST: ("capability", TEST, False),
        "permission": ("permission", SCOPE, ["read"]), "cost": ("cost", "repair", 11),
        "seconds": ("seconds", "repair", 61)}


class Matrix(unittest.TestCase):
    def test_one_fitting_executor_is_chosen(self):
        result = match(need(), [executor()], T0)
        self.assertEqual(("fit", A, 5), (result["status"], result["chosen"]["executor"], result["chosen"]["cost"]))
        self.assertEqual({"yes"}, {cell["answer"] for cell in result["matrix"][A].values()})
        self.assertEqual(set(ROWS), set(result["matrix"][A]))
        json.dumps(result, allow_nan=False)

    def test_each_need_can_rule_an_executor_out(self):
        for name, (about, of, value) in ROWS.items():
            with self.subTest(name):
                result = match(need(), [change(executor(), about, of, value=value)], T0)
                self.assertEqual(("no_fit", None, []), (result["status"], result["chosen"], result["missing"]))
                self.assertEqual([name], [key for key, cell in result["matrix"][A].items() if cell["answer"] == "no"])

    def test_the_limit_itself_still_fits(self):
        self.assertEqual("fit", match(need(), [executor(cost=10, seconds=60)], T0)["status"])

    def test_missing_data_is_named_and_never_counts_as_yes(self):
        changes = {"nobody has checked this": {}, "only the executor itself says so": {"by": A},
                   "checked for another version": {"version": "0.9"}, "the check is too old": {"until": instant(T0)}}
        for name, (about, of, _value) in ROWS.items():
            for reason, changed in changes.items():
                with self.subTest(name, reason=reason):
                    result = match(need(), [change(executor(), about, of, **changed)], T0)
                    self.assertEqual(("unknown", None), (result["status"], result["chosen"]))
                    self.assertEqual([{"executor": A, "need": name, "reason": reason}], result["missing"])

    def test_checks_that_contradict_each_other_are_unknown(self):
        result = match(need(), [executor(more=[fact("cost", "repair", 1, evidence="urn:example:evidence:2")])], T0)
        self.assertEqual("unknown", result["status"])
        self.assertEqual(["urn:example:evidence:2", "urn:example:evidence:cost"],
                         result["matrix"][A]["cost"]["evidence"])

    def test_facts_of_another_type_or_scope_do_not_help(self):
        self.assertEqual("unknown", match(need(type="translate"), [executor()], T0)["status"])
        self.assertEqual("unknown", match(need(scope="scope://example.com/lab/door"), [executor()], T0)["status"])

    def test_nothing_is_asked_about_an_executor_that_cannot_fit(self):
        weak = change(change(executor(), "capability", EDIT, value=False), "cost", "repair")
        self.assertEqual(("no_fit", []), tuple(match(need(), [weak], T0)[key] for key in ("status", "missing")))

    def test_no_executors_means_no_fit(self):
        self.assertEqual("no_fit", match(need(), [], T0)["status"])

    def test_an_unknown_executor_does_not_block_a_fitting_one(self):
        result = match(need(), [executor(), change(executor(B), "cost", "repair")], T0)
        self.assertEqual(("fit", A), (result["status"], result["chosen"]["executor"]))
        self.assertEqual([B], [item["executor"] for item in result["missing"]])


class Variants(unittest.TestCase):
    def test_two_fitting_executors_are_ambiguous_without_a_preference(self):
        result = match(need(), [executor(B, cost=1), executor(A)], T0)
        self.assertEqual(("ambiguous", None), (result["status"], result["chosen"]))
        self.assertEqual([A, B], [variant["executor"] for variant in result["variants"]])

    def test_a_preference_chooses_and_the_order_of_the_list_does_not(self):
        cheap, fast = executor(B, cost=1, seconds=50), executor(A, cost=9, seconds=2)
        for order in ([cheap, fast], [fast, cheap]):
            self.assertEqual(B, match(need(), order, T0, prefer=["cost"])["chosen"]["executor"])
            self.assertEqual(A, match(need(), order, T0, prefer=["seconds"])["chosen"]["executor"])

    def test_a_tie_stays_ambiguous_until_the_next_preference(self):
        pair = [executor(A, seconds=30), executor(B, seconds=20)]
        self.assertEqual("ambiguous", match(need(), pair, T0, prefer=["cost"])["status"])
        self.assertEqual(B, match(need(), pair, T0, prefer=["cost", "seconds"])["chosen"]["executor"])


class Wrong(unittest.TestCase):
    def test_wrong_input_is_refused(self):
        cases = [
            (need(extra=1), [executor()]), (need(capabilities=[]), [executor()]),
            (need(capabilities=[EDIT, EDIT]), [executor()]), (need(mode="admin"), [executor()]),
            (need(scope="example"), [executor()]), (need(max_cost=True), [executor()]),
            (need(max_seconds=-1), [executor()]), (need(type=" "), [executor()]),
            (need(), [executor(), executor()]), (need(), [executor(version="latest")]), (need(), [executor(note=1)]),
            (need(), [executor(more=[fact("mood", "repair", 1)])]),
            (need(), [executor(more=[fact("cost", "other", 1.5)])]),
            (need(), [executor(more=[fact("capability", "other", 1)])]),
            (need(), [executor(more=[fact("permission", "other", "execute")])]),
            (need(), [executor(more=[fact("cost", "other", 1, until="tomorrow")])]),
        ]
        for wanted, executors in cases:
            with self.subTest(wanted=wanted, executors=executors), self.assertRaises(ReactorError):
                match(wanted, executors, T0)
        with self.assertRaises(ReactorError):
            match(need(), [executor()], T0, prefer=["mood"])
        with self.assertRaises(ReactorError):
            match(need(), [executor()], T0, lessons=[{"id": "urn:example:gap:1"}])

    def test_another_gap_is_not_a_lesson(self):
        text = {"type": "text", "value": "x"}
        gap = {"schema": "wellmanifest.urg/gap/v1alpha2", "id": "urn:uritime:gap:1", "scope": SCOPE,
               "property": "executor.fit", "conditions": {"executor": text, "type": text}}
        self.assertEqual("fit", match(need(), [executor()], T0, [gap])["status"])
        with self.assertRaises(ReactorError):
            match(need(), [executor()], T0, [{**gap, "property": "reaction.route"}])


class WithReactor(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.now, self.known, self.lessons, self.seen, self.calls = T0, [executor()], [], [], []
        self.reactor = Reactor(Path(folder.name) / "reactor.sqlite", "urn:example:stream:1", lambda: self.now)
        self.route = matching_route(
            lambda event: need(), lambda event, variant: {"for": variant["executor"]}, lambda: self.known,
            lambda: self.now, lambda: self.lessons, report=lambda event, result: self.seen.append(result["status"]))

    def step(self, number, answer="done", granted=True):
        self.reactor.accept({
            "schema": "uritime.urireactor/event/v1alpha1", "id": f"urn:example:event:{number}",
            "source": "urn:example:sensor:1", "type": "repair", "scope": SCOPE, "subject": "urn:example:light:1",
            "at": instant(T0), "expires_at": instant(T0 + 9000 * SECOND), "data": {}})

        def harness(plan, _key):
            self.calls.append(plan)
            return {"status": answer, "result": None}
        return self.reactor.step(lambda event: "allow", self.route, lambda event, plan: {
            "id": "urn:example:grant:1", "uri": plan["uri"], "mode": plan["mode"], "expires_at": LATER
        } if granted else None, harness)

    def test_the_chosen_executor_is_started_with_its_confirmed_cost(self):
        self.assertEqual("done", self.step(1)["data"]["state"])
        self.assertEqual([{"uri": self.known[0]["uri"], "mode": "execute", "payload": {"for": A}, "cost": 5}],
                         self.calls)

    def test_a_permission_in_the_matrix_is_not_a_grant(self):
        self.assertEqual("reaction.grant", self.step(1, granted=False)["data"]["gap"]["property"])
        self.assertEqual((["fit"], []), (self.seen, self.calls))

    def test_no_choice_becomes_a_gap_and_starts_nothing(self):
        for number, known in enumerate(([], [change(executor(), "cost", "repair")], [executor(), executor(B)])):
            self.known = known
            self.assertEqual("reaction.route", self.step(number)["data"]["gap"]["property"])
        self.assertEqual((["no_fit", "unknown", "ambiguous"], []), (self.seen, self.calls))

    def test_a_failure_becomes_a_lesson_until_a_regression_run(self):
        for number, answer in enumerate(("failed", "unclear")):
            with self.subTest(answer):
                self.known, self.lessons = [executor()], []
                receipt = self.step(f"{number}-first", answer)
                self.lessons = [lesson(receipt, need(), self.known[0])]
                gap = self.lessons[0]["id"]
                self.assertEqual(self.lessons[0], lesson(receipt, need(), self.known[0]))
                self.assertEqual("gap", self.step(f"{number}-second")["data"]["state"])
                self.known = [executor(more=[fact("regression", gap, True, by=A)])]
                self.assertEqual("gap", self.step(f"{number}-third")["data"]["state"])
                self.known = [executor(more=[fact("regression", gap, True)])]
                self.assertEqual("done", self.step(f"{number}-fourth")["data"]["state"])
        self.assertEqual("unknown", self.reactor.state("urn:example:event:1-first"))  # nobody repeated the effect

    def test_a_lesson_counts_only_for_its_executor_type_and_scope(self):
        self.lessons = [lesson(self.step(1, "failed"), need(), self.known[0])]
        self.assertEqual("fit", match(need(), [executor(B)], T0, self.lessons)["status"])
        other = executor(more=[fact("cost", "translate", 1), fact("seconds", "translate", 1)])
        self.assertEqual("fit", match(need(type="translate"), [other], T0, self.lessons)["status"])
        door = "scope://example.com/lab/door"
        guest = executor(more=[fact("permission", door, ["execute"])])
        self.assertEqual("fit", match(need(scope=door), [guest], T0, self.lessons)["status"])
        failed = executor(more=[fact("regression", self.lessons[0]["id"], False)])
        self.assertEqual("no_fit", match(need(), [failed], T0, self.lessons)["status"])
        newer = executor(version="2.0")
        newer["facts"] = [{**item, "version": "2.0"} for item in newer["facts"]]
        self.assertEqual("unknown", match(need(), [newer], T0, self.lessons)["status"])

    def test_a_lesson_needs_a_failure_of_this_executor(self):
        done = self.step(1)
        failed = self.step(2, "failed")
        for receipt, who in ((done, executor()), (failed, executor(B)), ({}, executor()), (None, executor())):
            with self.subTest(receipt=receipt), self.assertRaises(ReactorError):
                lesson(receipt, need(), who)

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "jsonschema is not installed")
    def test_a_lesson_is_a_urg_gap(self):
        import jsonschema
        schema = json.loads((HERE / "fixtures/urg-gap.schema.json").read_text())
        jsonschema.Draft202012Validator(schema).validate(lesson(self.step(1, "failed"), need(), self.known[0]))


if __name__ == "__main__":
    unittest.main()
