# SPDX-License-Identifier: Apache-2.0
"""Conformance tests for operations/dockuri.json read-only catalog manifest."""

from __future__ import annotations

import importlib
import json
import re
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "operations" / "dockuri.json"
SECRET_RE = re.compile(
    r"(?:ghp_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}|sk-[A-Za-z0-9_-]{12,}"
    r"|AKIA[0-9A-Z]{16}|Bearer\s+[A-Za-z0-9._\-]{8,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)


def _load_strict(path: Path) -> dict[str, Any]:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(token: str) -> Any:
        raise ValueError(f"invalid JSON constant: {token}")

    data = json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
    )
    if not isinstance(data, dict):
        raise TypeError("manifest must be a JSON object")
    return data


class UrireactorDockuriManifestTests(unittest.TestCase):
    def test_manifest_is_strict_read_only_and_secret_free(self) -> None:
        raw = MANIFEST_PATH.read_text(encoding="utf-8")
        self.assertNotIn("/home/", raw)
        self.assertNotIn("/Users/", raw)
        self.assertIsNone(SECRET_RE.search(raw))

        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "uritime-urireactor")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertGreaterEqual(len(ops), 6)
        self.assertEqual(len({op["id"] for op in ops}), len(ops))
        self.assertEqual(len({op["uri"] for op in ops}), len(ops))

        for op in ops:
            self.assertTrue(op["uri"].startswith("proc://uritime-urireactor/"))
            self.assertTrue(op["effects"])
            self.assertTrue(set(op["effects"]).issubset({"read", "pure"}))
            self.assertNotIn("write", op["effects"])
            self.assertNotIn("exec", op["effects"])
            self.assertNotIn("network", op["effects"])
            self.assertIn("inputSchema", op)
            self.assertIn("outputSchema", op)

            rel_path, fn_name = op["runtimeRef"].split(":", 1)
            self.assertTrue((ROOT / rel_path).is_file(), rel_path)
            mod_name = rel_path.removeprefix("src/").removesuffix(".py").replace("/", ".")
            module = importlib.import_module(mod_name)
            self.assertTrue(callable(getattr(module, fn_name)), op["runtimeRef"])

    def test_manifest_declares_all_six_r1_to_r4_callables(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        expected = {
            "verify_process_graph": "src/urireactor/evidence_qualification.py:verify_process_graph",
            "qualify_evidence": "src/urireactor/evidence_qualification.py:qualify_evidence",
            "compare_benchmark_arms": "src/urireactor/soak_comparability.py:compare_benchmark_arms",
            "qualify_continuity_soak": "src/urireactor/soak_comparability.py:qualify_continuity_soak",
            "audit_soak_window": "src/urireactor/soak_audit.py:audit_soak_window",
            "build_uribench_signals": "src/urireactor/soak_audit.py:build_uribench_signals",
        }
        actual = {op["id"]: op["runtimeRef"] for op in manifest["operations"]}
        self.assertTrue(expected.items() <= actual.items())

    def test_manifest_declares_nxdo_advisory_readback_callables(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        ops = manifest["operations"]
        self.assertGreaterEqual(len(ops), 8)
        actual = {op["id"]: op["runtimeRef"] for op in ops}
        expected_nxdo = {
            "qualify_nxdo_advisory_proposal": (
                "src/urireactor/nxdo_advisory_readback.py:qualify_nxdo_advisory_proposal"
            ),
            "render_nxdo_advisory_proposal_markdown": (
                "src/urireactor/nxdo_advisory_readback.py:render_nxdo_advisory_proposal_markdown"
            ),
        }
        self.assertTrue(expected_nxdo.items() <= actual.items())

    def test_qualify_nxdo_advisory_proposal_accepts_prior_item_dedupe_keys_two_snapshot(
        self,
    ) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        op = next(
            o for o in manifest["operations"] if o["id"] == "qualify_nxdo_advisory_proposal"
        )
        input_schema = op["inputSchema"]
        self.assertIs(input_schema["additionalProperties"], False)
        self.assertNotIn("prior_item_dedupe_keys", input_schema["required"])
        self.assertEqual(
            input_schema["properties"]["prior_item_dedupe_keys"],
            {"type": "array", "items": {"type": "string"}},
        )

        import sys

        src_dir = str(ROOT / "src")
        if src_dir not in sys.path:
            sys.path.insert(0, src_dir)
        from urireactor.nxdo_advisory_readback import qualify_nxdo_advisory_proposal

        now = "2026-12-29T18:30:00Z"
        r1 = {
            "grant_ref": "grant:urireactor:nxdo-r668-test",
            "snapshot_digest": "sha256:" + ("a" * 64),
            "strategy_digest": "sha256:" + ("b" * 64),
            "policy_digest": "sha256:" + ("c" * 64),
            "producer_digest": "sha256:" + ("d" * 64),
            "observed_at": "2026-12-29T18:25:00Z",
            "ttl_seconds": 600,
            "effect": "read_only",
            "items": [
                {
                    "dedupe_key": "wellmanifest/scope:item-1",
                    "repository": "wellmanifest/scope",
                    "target_ref": "ticket-049",
                    "strategy_rank": 1,
                    "backlog_state": "OPEN",
                    "source_reasons": ["verified gap in contract"],
                }
            ],
        }
        q1 = qualify_nxdo_advisory_proposal(ranking_report=r1, now_utc=now)
        self.assertEqual(q1["status"], "QUALIFIED")
        self.assertEqual(len(q1["proposals"]), 1)
        self.assertEqual(q1["production_gate"], "HOLD")

        r2 = {
            **r1,
            "snapshot_digest": "sha256:" + ("e" * 64),
            "items": [
                r1["items"][0],
                {
                    "dedupe_key": "wellmanifest/uriprocess:item-2",
                    "repository": "wellmanifest/uriprocess",
                    "target_ref": "ticket-028",
                    "strategy_rank": 2,
                    "backlog_state": "OPEN",
                    "source_reasons": ["new verified gap"],
                },
            ],
        }
        payload_2 = {
            "ranking_report": r2,
            "now_utc": now,
            "prior_proposal_digests": [q1["proposal_dedupe_key"]],
            "prior_item_dedupe_keys": ["wellmanifest/scope:item-1"],
        }
        try:
            from jsonschema import Draft202012Validator

            self.assertEqual(list(Draft202012Validator(input_schema).iter_errors(payload_2)), [])
        except ImportError:
            self.assertTrue(set(payload_2).issubset(input_schema["properties"]))

        q2 = qualify_nxdo_advisory_proposal(**payload_2)
        self.assertEqual(q2["status"], "QUALIFIED")
        self.assertIs(q2["suppressed_duplicate"], False)
        self.assertEqual(
            [item["dedupe_key"] for item in q2["proposals"]],
            ["wellmanifest/uriprocess:item-2"],
        )
        self.assertEqual(q2["counts"]["skipped_protected"], 1)
        self.assertEqual(q2["production_gate"], "HOLD")

        replay = qualify_nxdo_advisory_proposal(
            ranking_report=r1,
            now_utc=now,
            prior_proposal_digests=[q1["proposal_dedupe_key"]],
            prior_item_dedupe_keys=["wellmanifest/scope:item-1"],
        )
        self.assertEqual(replay["status"], "DUPLICATE_PROPOSAL")
        self.assertIs(replay["suppressed_duplicate"], True)
        self.assertEqual(replay["proposals"], [])
        self.assertEqual(replay["production_gate"], "HOLD")

    def test_all_eight_output_schemas_are_closed_and_validate_live_outputs(self) -> None:
        import sys
        import tempfile

        src_dir = str(ROOT / "src")
        if src_dir not in sys.path:
            sys.path.insert(0, src_dir)
        tests_dir = str(ROOT / "tests")
        if tests_dir not in sys.path:
            sys.path.insert(0, tests_dir)
        from test_soak_audit import _make_fixture

        from urireactor.evidence_qualification import (
            ArtifactClaim,
            qualify_evidence,
            verify_process_graph,
        )
        from urireactor.nxdo_advisory_readback import (
            qualify_nxdo_advisory_proposal,
            render_nxdo_advisory_proposal_markdown,
        )
        from urireactor.nxdo_plan_adapter import (
            adapt_nxdo_plan_to_ranking_report,
            qualify_nxdo_intent_risk_plan,
        )
        from urireactor.pr_flow_health import (
            build_twin_graph_projection,
            project_pr_flow_health,
        )
        from urireactor.pr_flow_retrospective import evaluate_pr_flow_retrospective
        from urireactor.soak_audit import audit_soak_window, build_uribench_signals
        from urireactor.soak_comparability import (
            compare_benchmark_arms,
            qualify_continuity_soak,
        )

        def _validate_schema(schema: dict[str, Any], payload: dict[str, Any]) -> list[str]:
            try:
                from jsonschema import Draft202012Validator

                return [err.message for err in Draft202012Validator(schema).iter_errors(payload)]
            except ImportError:
                errors: list[str] = []
                if not isinstance(payload, dict):
                    return ["payload must be object"]
                if schema.get("additionalProperties") is False:
                    extra = set(payload) - set(schema.get("properties", {}))
                    if extra:
                        errors.append(f"unexpected keys: {sorted(extra)}")
                missing = set(schema.get("required", ())) - set(payload)
                if missing:
                    errors.append(f"missing keys: {sorted(missing)}")
                for key, prop in schema.get("properties", {}).items():
                    if key in payload and "const" in prop and payload[key] != prop["const"]:
                        errors.append(f"const mismatch on {key}")
                return errors

        manifest = _load_strict(MANIFEST_PATH)
        ops = manifest["operations"]
        self.assertGreaterEqual(len(ops), 8)
        for op in ops:
            out_schema = op["outputSchema"]
            self.assertEqual(out_schema["type"], "object", op["id"])
            self.assertIs(out_schema["additionalProperties"], False, op["id"])

        claim = ArtifactClaim(
            task_id="T-1",
            criterion_id="C-1",
            kind="documentation",
            artifact_digest="sha256:" + ("a" * 64),
            source_revision="b" * 40,
            producer_actor="agent:test",
            native_status="EVIDENCE_BOUND",
        )
        with tempfile.TemporaryDirectory() as tmp:
            state_dir, log_dir = _make_fixture(Path(tmp), slots=3)
            nxdo_q = qualify_nxdo_advisory_proposal(
                ranking_report={},
                now_utc="2026-12-29T20:00:00Z",
            )
            pr_flow_base_report = project_pr_flow_health(
                [
                    {
                        "repository": "uritime/urireactor",
                        "pr_reference": 149,
                        "observed_at": "2026-12-30T11:49:30Z",
                        "queued_at": "2026-12-30T11:48:00Z",
                        "started_at": "2026-12-30T11:49:00Z",
                        "source_identity": "github:api",
                        "head_revision": "a" * 40,
                        "check_status": "RUNNING",
                        "review_status": "REVIEW_PENDING",
                    }
                ],
                as_of="2026-12-30T11:50:00Z",
                snapshot_id="dockuri-base-test",
                cohort_id="cohort-dockuri-test",
            )
            pr_flow_report = project_pr_flow_health(
                [
                    {
                        "repository": "uritime/urireactor",
                        "pr_reference": 149,
                        "observed_at": "2026-12-30T11:53:16Z",
                        "source_identity": "github:api",
                        "head_revision": "a" * 40,
                        "check_status": "SUCCESS",
                        "review_status": "APPROVED",
                        "merged_at": "2026-12-30T11:53:16Z",
                        "merged_by": "app/ifuri-validator-agent",
                        "merge_provenance": "autonomous-validator-proof",
                        "evidence_reference": "review:6559789785",
                    }
                ],
                as_of="2026-12-30T11:55:00Z",
                snapshot_id="dockuri-test",
                cohort_id="cohort-dockuri-test",
            )
            pr_flow_retro_report = evaluate_pr_flow_retrospective(
                pr_flow_base_report,
                pr_flow_report,
                wait_threshold_multiplier=1.5,
            )
            tg_proj = build_twin_graph_projection(
                pr_flow_report,
                graph_id="pr-flow",
                revision="r6.82",
            )
            live_outputs: dict[str, Any] = {
                "verify_process_graph": verify_process_graph(nodes=(), edges=()),
                "qualify_evidence": qualify_evidence(claim=claim, proof=None, now_us=1000),
                "compare_benchmark_arms": compare_benchmark_arms(arms=()),
                "qualify_continuity_soak": qualify_continuity_soak(history={}),
                "audit_soak_window": audit_soak_window(state_dir, log_dir, min_seq=240),
                "build_uribench_signals": build_uribench_signals(
                    soak_result={"qualified": False, "findings": []},
                    metrics={},
                ),
                "qualify_nxdo_advisory_proposal": nxdo_q,
                "render_nxdo_advisory_proposal_markdown": render_nxdo_advisory_proposal_markdown(
                    nxdo_q
                ),
                "adapt_nxdo_plan_to_ranking_report": adapt_nxdo_plan_to_ranking_report(
                    intent_risk_report={},
                    grant_ref="grant:urireactor:dockuri-test",
                    repository="uritime/urireactor",
                    snapshot_digest="sha256:" + ("a" * 64),
                    strategy_digest="sha256:" + ("b" * 64),
                    policy_digest="sha256:" + ("c" * 64),
                    observed_at="2026-12-29T20:00:00Z",
                ),
                "qualify_nxdo_intent_risk_plan": qualify_nxdo_intent_risk_plan(
                    intent_risk_report={},
                    grant_ref="grant:urireactor:dockuri-test",
                    repository="uritime/urireactor",
                    snapshot_digest="sha256:" + ("a" * 64),
                    strategy_digest="sha256:" + ("b" * 64),
                    policy_digest="sha256:" + ("c" * 64),
                    observed_at="2026-12-29T20:00:00Z",
                    now_utc="2026-12-29T20:05:00Z",
                ),
                "project_pr_flow_health": pr_flow_report,
                "build_twin_graph_projection": tg_proj,
                "evaluate_pr_flow_retrospective": pr_flow_retro_report,
            }

        for op in ops:
            op_id = op["id"]
            out_schema = op["outputSchema"]
            roundtripped = json.loads(json.dumps(live_outputs[op_id]))
            self.assertEqual(_validate_schema(out_schema, roundtripped), [], op_id)
            self.assertTrue(
                _validate_schema(out_schema, {**roundtripped, "extra_key": True}),
                f"{op_id} accepted extra_key",
            )
            for key, bad_val in (
                ("execution_allowed", True),
                ("grants_execution_authority", True),
                ("acceptance_granted", True),
                ("production_gate", "PASS"),
            ):
                if key in roundtripped:
                    self.assertTrue(
                        _validate_schema(out_schema, {**roundtripped, key: bad_val}),
                        f"{op_id} accepted forged {key}={bad_val!r}",
                    )

    def test_all_schemas_are_recursively_closed(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        issues: list[str] = []
        forbidden_ref_keys = ("$ref", "$recursiveRef", "$dynamicRef")

        def _scan(schema: Any, path: str) -> None:
            if not isinstance(schema, dict):
                return
            for ref_key in forbidden_ref_keys:
                if ref_key in schema:
                    issues.append(
                        f"{path}: forbidden {ref_key} for CoTutorial repo-registry compatibility"
                    )
            raw_type = schema.get("type")
            if isinstance(raw_type, list):
                types = [t for t in raw_type if isinstance(t, str)]
            elif isinstance(raw_type, str):
                types = [raw_type]
            else:
                types = []
            if "object" in types:
                additional = schema.get("additionalProperties")
                typed_map = isinstance(additional, dict) and bool(additional.get("type"))
                if additional is not False and not typed_map:
                    issues.append(f"{path}: open object additionalProperties={additional!r}")
                for prop_name, prop_schema in (schema.get("properties") or {}).items():
                    _scan(prop_schema, f"{path}.properties.{prop_name}")
                if isinstance(additional, dict) and additional.get("type") == "object":
                    _scan(additional, f"{path}.additionalProperties")
            if "array" in types:
                items = schema.get("items")
                if not isinstance(items, dict):
                    issues.append(f"{path}: array missing items schema")
                else:
                    _scan(items, f"{path}.items")
            for branch_key in ("anyOf", "oneOf", "allOf"):
                for idx, branch in enumerate(schema.get(branch_key) or []):
                    _scan(branch, f"{path}.{branch_key}[{idx}]")

        for op in manifest["operations"]:
            _scan(op["inputSchema"], f"{op['id']}.inputSchema")
            _scan(op["outputSchema"], f"{op['id']}.outputSchema")

        self.assertEqual(issues, [])


if __name__ == "__main__":
    unittest.main()
