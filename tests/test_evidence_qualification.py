# SPDX-License-Identifier: Apache-2.0
"""Tests for read-only Reactor R1 graph contract and R2 evidence qualification."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from urireactor.evidence_qualification import (
    R1_SCHEMA,
    R2_SCHEMA,
    ArtifactClaim,
    ContractEdge,
    ContractNode,
    IndependentProof,
    qualify_evidence,
    verify_process_graph,
)

DIGEST_A = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64
DIGEST_C = "sha256:" + "c" * 64
REV_1 = "1" * 40
REV_2 = "2" * 40
T0 = 1_800_000_000_000_000
T1 = T0 + 60_000_000
T2 = T0 + 120_000_000


def _doc_pipeline() -> tuple[tuple[ContractNode, ...], tuple[ContractEdge, ...]]:
    n1 = ContractNode(
        node_id="extract",
        process_uri="proc://docs/extract/v1",
        inputs_urn="urn:docs:input:markdown:v1",
        logic_urn="urn:docs:logic:extract:v1",
        outputs_urn="urn:docs:output:sections:v1",
        input_type="text/markdown",
        output_type="application/sections+json",
        contract_version="1.0.0",
        runtime_ref="urn:runtime:python:3.12",
        artifact_digest=DIGEST_A,
    )
    n2 = ContractNode(
        node_id="validate",
        process_uri="proc://docs/validate/v1",
        inputs_urn="urn:docs:output:sections:v1",
        logic_urn="urn:docs:logic:validate:v1",
        outputs_urn="urn:docs:output:receipt:v1",
        input_type="application/sections+json",
        output_type="application/receipt+json",
        contract_version="1.0.0",
        runtime_ref=DIGEST_B,
        artifact_digest=DIGEST_B,
    )
    return (n1, n2), (ContractEdge("extract", "validate"),)


def _compute_pipeline() -> tuple[tuple[ContractNode, ...], tuple[ContractEdge, ...]]:
    n1 = ContractNode(
        node_id="parse",
        process_uri="proc://pricing/parse/v1",
        inputs_urn="urn:pricing:input:raw:v1",
        logic_urn="urn:pricing:logic:parse:v1",
        outputs_urn="urn:pricing:output:rows:v1",
        input_type="application/json",
        output_type="application/rows+json",
        contract_version="2.1.0",
        runtime_ref="urn:runtime:node:20",
        artifact_digest=DIGEST_A,
    )
    n2 = ContractNode(
        node_id="sum",
        process_uri="proc://pricing/sum/v1",
        inputs_urn="urn:pricing:output:rows:v1",
        logic_urn="urn:pricing:logic:sum:v1",
        outputs_urn="urn:pricing:output:totals:v1",
        input_type="application/rows+json",
        output_type="application/totals+json",
        contract_version="2.1.0",
        runtime_ref="urn:runtime:python:3.12",
        artifact_digest=DIGEST_C,
    )
    return (n1, n2), (ContractEdge("parse", "sum"),)


class R1GraphContractTests(unittest.TestCase):
    def test_doc_and_computation_pipelines_qualify_without_authority(self) -> None:
        for nodes, edges in (_doc_pipeline(), _compute_pipeline()):
            with self.subTest(first_node=nodes[0].node_id):
                res = verify_process_graph(nodes, edges)
                self.assertEqual(res["schema"], R1_SCHEMA)
                self.assertTrue(res["qualified"])
                self.assertEqual(res["status"], "QUALIFIED")
                self.assertEqual(res["findings"], ())
                self.assertTrue(res["metadata_only"])
                self.assertFalse(res["execution_allowed"])
                self.assertFalse(res["acceptance_granted"])
                self.assertEqual(res["production_gate"], "HOLD")
                self.assertEqual(res, verify_process_graph(nodes, edges))

    def test_invalid_node_metadata_rejected(self) -> None:
        (n1, n2), edges = _doc_pipeline()
        cases = (
            ("invalid_process_uri", replace(n1, process_uri="not-a-uri")),
            ("invalid_inputs_urn", replace(n1, inputs_urn="http://wrong")),
            ("invalid_logic_urn", replace(n1, logic_urn="missing")),
            ("invalid_outputs_urn", replace(n1, outputs_urn="urn:")),
            ("invalid_contract_version", replace(n1, contract_version="v1")),
            ("invalid_runtime_ref", replace(n1, runtime_ref="python3")),
            ("invalid_artifact_digest", replace(n1, artifact_digest="md5:abc")),
            ("invalid_input_type", replace(n1, input_type="UNKNOWN")),
            ("invalid_output_type", replace(n1, output_type="")),
        )
        for prefix, bad_node in cases:
            with self.subTest(case=prefix):
                res = verify_process_graph((bad_node, n2), edges)
                self.assertFalse(res["qualified"])
                self.assertEqual(res["status"], "REJECTED")
                self.assertTrue(any(f.startswith(prefix) for f in res["findings"]), res["findings"])

    def test_transitions_cycles_and_version_conflicts_rejected(self) -> None:
        (n1, n2), edges = _doc_pipeline()
        self.assertIn(
            "type_transition_mismatch:extract->validate",
            verify_process_graph((n1, replace(n2, input_type="text/plain")), edges)["findings"],
        )
        self.assertIn(
            "urn_transition_mismatch:extract->validate",
            verify_process_graph((n1, replace(n2, inputs_urn="urn:docs:output:other:v1")), edges)["findings"],
        )
        self.assertIn(
            "unknown_edge_endpoint:extract->ghost",
            verify_process_graph((n1, n2), (ContractEdge("extract", "ghost"),))["findings"],
        )
        self.assertIn(
            "self_loop:extract",
            verify_process_graph((n1, n2), (ContractEdge("extract", "extract"),))["findings"],
        )
        self.assertIn(
            "graph_cycle_detected",
            verify_process_graph((n1, n2), (ContractEdge("extract", "validate"), ContractEdge("validate", "extract")))[
                "findings"
            ],
        )
        conflict_n2 = replace(n2, process_uri=n1.process_uri, contract_version="2.0.0")
        self.assertIn(
            f"contract_version_conflict:{n1.process_uri}",
            verify_process_graph((n1, conflict_n2), edges)["findings"],
        )
        self.assertIn("empty_graph", verify_process_graph((), ())["findings"])


class R2EvidenceQualificationTests(unittest.TestCase):
    def _claim(self, kind: str = "computation") -> ArtifactClaim:
        return ArtifactClaim(
            task_id="uritime/urireactor/re-01",
            criterion_id="re-01#c1",
            kind=kind,
            artifact_digest=DIGEST_A,
            source_revision=REV_1,
            producer_actor="agent:coder",
            native_status="done",
        )

    def _proof(self, **overrides: object) -> IndependentProof:
        base = IndependentProof(
            criterion_id="re-01#c1",
            artifact_digest=DIGEST_A,
            source_revision=REV_1,
            verifier_actor="app/ifuri-validator-agent",
            outcome="PASS",
            observed_at_us=T0,
            expires_at_us=T2,
            receipt_digest=DIGEST_B,
        )
        return replace(base, **overrides)  # type: ignore[arg-type]

    def test_independent_fresh_pass_qualifies_both_kinds(self) -> None:
        for kind in ("documentation", "computation"):
            with self.subTest(kind=kind):
                res = qualify_evidence(self._claim(kind), self._proof(), now_us=T1)
                self.assertEqual(res["schema"], R2_SCHEMA)
                self.assertTrue(res["qualified"])
                self.assertEqual(res["status"], "QUALIFIED")
                self.assertEqual(res["findings"], ())
                self.assertFalse(res["execution_allowed"])
                self.assertFalse(res["acceptance_granted"])
                self.assertEqual(res["production_gate"], "HOLD")

    def test_native_done_without_proof_stays_unknown(self) -> None:
        res = qualify_evidence(self._claim(), None, now_us=T1)
        self.assertFalse(res["qualified"])
        self.assertEqual(res["status"], "UNKNOWN")
        self.assertEqual(res["native_status"], "done")
        self.assertEqual(res["findings"], ("missing_independent_proof",))

    def test_self_attestation_and_mismatches_rejected(self) -> None:
        cases = (
            ("self_attestation_forbidden", {"verifier_actor": "agent:coder"}),
            ("criterion_mismatch", {"criterion_id": "re-01#c2"}),
            ("artifact_digest_mismatch", {"artifact_digest": DIGEST_C}),
            ("source_revision_mismatch", {"source_revision": REV_2}),
            ("future_proof_timestamp", {"observed_at_us": T2 - 1}),
            ("invalid_validity_window", {"observed_at_us": T1, "expires_at_us": T1}),
        )
        for finding, overrides in cases:
            with self.subTest(finding=finding):
                res = qualify_evidence(self._claim(), self._proof(**overrides), now_us=T1)
                self.assertFalse(res["qualified"])
                self.assertEqual(res["status"], "REJECTED")
                self.assertIn(finding, res["findings"])

    def test_stale_fail_unknown_and_bool_timestamps(self) -> None:
        stale = qualify_evidence(self._claim(), self._proof(), now_us=T2)
        self.assertFalse(stale["qualified"])
        self.assertEqual(stale["status"], "STALE")
        self.assertIn("stale_proof", stale["findings"])

        failed = qualify_evidence(self._claim(), self._proof(outcome="FAIL"), now_us=T1)
        self.assertFalse(failed["qualified"])
        self.assertEqual(failed["status"], "FAILED")

        unknown = qualify_evidence(self._claim(), self._proof(outcome="UNKNOWN"), now_us=T1)
        self.assertFalse(unknown["qualified"])
        self.assertEqual(unknown["status"], "UNKNOWN")

        for bad_ts in (True, False, -1):
            with self.subTest(now_us=bad_ts), self.assertRaises(ValueError):
                qualify_evidence(self._claim(), self._proof(), now_us=bad_ts)  # type: ignore[arg-type]
            with self.subTest(observed_at_us=bad_ts), self.assertRaises(ValueError):
                qualify_evidence(self._claim(), self._proof(observed_at_us=bad_ts), now_us=T1)


if __name__ == "__main__":
    unittest.main()
