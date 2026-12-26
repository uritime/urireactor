import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from urireactor.scope_readback import (
    GATES,
    Inventory,
    Task,
    UnsupportedPlanfile,
    checkout_map,
    load_inventory,
    report,
)

REPO = "example/app"
KEY = REPO + "/change"
TASK = Task(KEY, "first", "P1", (), "b" * 64, ("Test me",))
INDEX = "project-planfile-index.json"
PROPOSALS = f"github.com/{REPO}/docs/planfile/proposals.json"


class ReportTests(unittest.TestCase):
    def test_done_is_not_runtime_evidence(self):
        inventory = Inventory("a" * 64, {REPO: (TASK,)}, {"first": ["CI"]})
        native = {"binding": "SINGLE", "ticket": "PLF-004", "status": "done",
                  "same_criteria": False, "same_proposal": False, "same_register": False}
        result = report(inventory, [{
            "repo": REPO, "state": "READ", "bindings": {KEY: native}, "alias": True,
            "worker": {"state": "WAITING_INPUT", "waiting_ticket": native["ticket"]},
            "board": {"state": "NOT_OBSERVED"},
        }])
        task, = result["tasks"]
        self.assertEqual(task["action"], "HOLD_FOR_READBACK")
        self.assertEqual(task["effect"], "UNKNOWN")
        self.assertFalse(result["execution_allowed"])
        self.assertEqual(result["summary"]["done_criteria_changed"], 1)
        self.assertEqual(result["gates"][0]["evidence"], "UNKNOWN")
        self.assertEqual(task["checks_needed"], ["CONFIRM_OWNER", "COMPARE_CRITERIA", "RECONCILE_REVISION",
                                                 "VERIFY_EVIDENCE"])
        self.assertEqual(result["projects"][0]["worker"]["state"], "WAITING_INPUT")

    def test_aliases_are_explicit_and_unambiguous(self):
        projects = {REPO, "other/repo"}
        self.assertEqual(checkout_map(projects, [f"{REPO}=other/.github"]), {REPO: "other/.github"})
        for value in ("unknown/project=org/app", f"{REPO}=other/repo", f"{REPO}=../app",
                      f"{REPO}=org/..", f"{REPO}=/etc/hosts", f"{REPO}=org/app/sub"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                checkout_map(projects, [value])


native_proposals = unittest.skipUnless(
    importlib.util.find_spec("planfile") and importlib.util.find_spec("planfile.proposals"),
    "requires Planfile with proposal validation",
)


class InventoryTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        task = {"id": KEY, "repo": REPO, "priority": "P1", "depends_on": [], "acceptance": "Test me",
                "amendments": [{"acceptance": "Extra"}]}
        self.write("task-register.json", {"schema": "scope-reconciliation/v1-proposal", "tasks": [task]})
        self.pin = hashlib.sha256((self.root / "task-register.json").read_bytes()).hexdigest()
        self.index = {"task_register_sha256": self.pin, "no_admission": True, "project_count": 2,
                      "proposal_count": 1, "projects": [{"repo": repo, "scope": f"scope://github.com/{repo}",
                                                       "task_count": n} for repo, n in [(REPO, 1), ("org/docs", 0)]]}
        self.gates = {"schema": "scope.reactor-rollout/v1-proposal", "task_register_sha256": self.pin,
                      "execution_allowed": False, "stages": [{"stage": "first", "checks": ["CI"],
                                                            "task_ids": [KEY], "task_count": 1}]}
        self.proposal = {"schema": "planfile.ticket-proposal.v1", "proposal_id": KEY, "name": "Simple task",
                         "source": {"tool": "scope-project-projection", "finding_id": KEY,
                                    "artifact_digest": self.pin},
                         "acceptance_criteria": ["Test me", "Extra"], "dedupe_key": "scope:" + KEY}
        self.write(INDEX, self.index)
        self.write(GATES, self.gates)
        self.write(PROPOSALS, [self.proposal])

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data), encoding="utf-8")

    def load(self):
        return load_inventory(self.root, self.pin)

    def test_no_sdk_cannot_bypass_native_proposal_validation(self):
        with patch.dict(sys.modules, {"planfile.proposals": None}), self.assertRaises(UnsupportedPlanfile):
            self.load()

    def test_binding_of_validated_model_still_requires_exact_provenance(self):
        proposal = SimpleNamespace(proposal_id=KEY, dedupe_key="scope:" + KEY, proposal_hash=TASK.proposal_hash,
                                   source=SimpleNamespace(**self.proposal["source"]),
                                   acceptance_criteria=("Test me", "Extra"))
        with patch("urireactor.scope_readback._validated_bundle", return_value=[proposal]) as validate:
            inventory = self.load()
            validate.assert_called_once_with([self.proposal])
            self.assertEqual(inventory.projects["org/docs"], ())
            self.assertEqual(inventory.projects[REPO][0].criteria, proposal.acceptance_criteria)
            proposal.source.artifact_digest = "0" * 64
            with self.assertRaisesRegex(ValueError, "unbound"):
                self.load()
            proposal.source.artifact_digest = self.pin
            proposal.acceptance_criteria = ("Test me",)
            with self.assertRaisesRegex(ValueError, "criteria differ"):
                self.load()

    @native_proposals
    def test_native_model_and_zero_task_owners(self):
        inventory = self.load()
        self.assertEqual(inventory.projects["org/docs"], ())
        self.assertEqual(inventory.projects[REPO][0].criteria, ("Test me", "Extra"))
        self.assertEqual(inventory.fingerprint(), self.load().fingerprint())

    def test_unsafe_inventory_never_controls_paths(self):
        self.index["projects"][0].update(repo="../app", scope="scope://github.com/../app")
        self.write(INDEX, self.index)
        with self.assertRaises(ValueError):
            self.load()

    def test_redirected_file_or_duplicate_key(self):
        (self.root / INDEX).rename(self.root / "alternate")
        (self.root / INDEX).symlink_to(self.root / "alternate")
        with self.assertRaises(ValueError):
            self.load()
        (self.root / INDEX).unlink()
        (self.root / INDEX).write_text('{"no_admission":false,"no_admission":true}')
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            self.load()

    def test_pin_admission_gate_coverage_and_no_effects(self):
        with self.assertRaises(ValueError):
            load_inventory(self.root, "0" * 64)
        for k, v in (("execution_allowed", True), ("task_register_sha256", "0" * 64),
                     ("stages", []), ("stages", self.gates["stages"] * 2)):
            self.write(GATES, {**self.gates, k: v})
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.load()
        self.write(GATES, self.gates)
        self.index["no_admission"] = False
        self.write(INDEX, self.index)
        with self.assertRaises(ValueError):
            self.load()

    @native_proposals
    def test_mismatched_malformed_and_duplicate_proposals(self):
        for k, v in (("proposal_id", "other/repo/change"), ("dedupe_key", "forged"),
                     ("source", {**self.proposal["source"], "artifact_digest": "0" * 64}),
                     ("acceptance_criteria", ["Test me"]), ("execute", True)):
            self.write(PROPOSALS, [{**self.proposal, k: v}])
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.load()
        self.write(PROPOSALS, [self.proposal, self.proposal])
        with self.assertRaises(ValueError):
            self.load()
