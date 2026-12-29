# SPDX-License-Identifier: Apache-2.0
"""Read-only Reactor R1 graph contract and R2 independent evidence qualification.

Pure metadata verification (Python 3.10+ stdlib). Executes no runtime_ref or
process code and never grants execution, acceptance, or production authority.
"""

from __future__ import annotations

import re
from collections import deque
from dataclasses import asdict, dataclass
from typing import Any

from .scope_readback import digest

R1_SCHEMA = "urireactor.r1.graph-qualification/v1"
R2_SCHEMA = "urireactor.r2.evidence-qualification/v1"
_URI_RE = re.compile(r"^[a-z][a-z0-9+.-]*://\S+$")
_URN_RE = re.compile(r"^urn:[a-z0-9][a-z0-9-]{0,31}:\S+$")
_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_SEMVER_RE = re.compile(r"^(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[A-Za-z0-9.]+)?$")
_REVISION_RE = re.compile(r"^[a-f0-9]{40}(?:[a-f0-9]{24})?$")
_CLAIM_KINDS = frozenset({"documentation", "computation"})
_PROOF_OUTCOMES = frozenset({"PASS", "FAIL", "UNKNOWN"})
_HARD_REJECTIONS = frozenset({
    "self_attestation_forbidden", "criterion_mismatch", "artifact_digest_mismatch",
    "source_revision_mismatch", "invalid_validity_window", "future_proof_timestamp",
})


@dataclass(frozen=True)
class ContractNode:
    """Versioned process-graph node described strictly by metadata and digests."""

    node_id: str
    process_uri: str
    inputs_urn: str
    logic_urn: str
    outputs_urn: str
    input_type: str
    output_type: str
    contract_version: str
    runtime_ref: str
    artifact_digest: str


@dataclass(frozen=True)
class ContractEdge:
    """Directed continuity edge connecting two contract nodes."""

    source: str
    target: str


@dataclass(frozen=True)
class ArtifactClaim:
    """Unprivileged claim about a documentation or computation deliverable."""

    task_id: str
    criterion_id: str
    kind: str
    artifact_digest: str
    source_revision: str
    producer_actor: str
    native_status: str


@dataclass(frozen=True)
class IndependentProof:
    """Independently produced verification receipt bound to one exact claim."""

    criterion_id: str
    artifact_digest: str
    source_revision: str
    verifier_actor: str
    outcome: str
    observed_at_us: int
    expires_at_us: int
    receipt_digest: str


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_nonneg_int(value: Any) -> bool:
    return type(value) is int and value >= 0


def _match(pattern: re.Pattern[str], value: Any) -> bool:
    return isinstance(value, str) and bool(pattern.fullmatch(value))


def _has_cycle(node_ids: list[str], adj: dict[str, list[str]], indeg: dict[str, int]) -> bool:
    queue = deque(nid for nid in node_ids if indeg[nid] == 0)
    visited = 0
    while queue:
        cur = queue.popleft()
        visited += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    return visited != len(node_ids)


def verify_process_graph(
    nodes: tuple[ContractNode, ...],
    edges: tuple[ContractEdge, ...],
) -> dict[str, Any]:
    """Verify R1 process-graph contract metadata, version consistency, and edge transitions."""
    if not isinstance(nodes, tuple) or not isinstance(edges, tuple):
        raise TypeError("nodes and edges must be tuples")
    findings: list[str] = []
    if not nodes:
        findings.append("empty_graph")

    by_id: dict[str, ContractNode] = {}
    uri_versions: dict[str, tuple[str, str]] = {}
    for node in nodes:
        if type(node) is not ContractNode:
            raise TypeError("nodes must contain ContractNode instances")
        if not _is_nonempty_str(node.node_id):
            findings.append("invalid_node_id")
            continue
        if node.node_id in by_id:
            findings.append(f"duplicate_node_id:{node.node_id}")
            continue
        by_id[node.node_id] = node
        if not _match(_URI_RE, node.process_uri):
            findings.append(f"invalid_process_uri:{node.node_id}")
        for urn_field in ("inputs_urn", "logic_urn", "outputs_urn"):
            if not _match(_URN_RE, getattr(node, urn_field)):
                findings.append(f"invalid_{urn_field}:{node.node_id}")
        if not _match(_SEMVER_RE, node.contract_version):
            findings.append(f"invalid_contract_version:{node.node_id}")
        if not (_match(_URN_RE, node.runtime_ref) or _match(_SHA256_RE, node.runtime_ref)):
            findings.append(f"invalid_runtime_ref:{node.node_id}")
        if not _match(_SHA256_RE, node.artifact_digest):
            findings.append(f"invalid_artifact_digest:{node.node_id}")
        for tfield in ("input_type", "output_type"):
            tval = getattr(node, tfield)
            if not _is_nonempty_str(tval) or tval.strip().upper() == "UNKNOWN":
                findings.append(f"invalid_{tfield}:{node.node_id}")
        binding = (node.contract_version, node.artifact_digest)
        prev = uri_versions.setdefault(node.process_uri, binding)
        if prev != binding:
            findings.append(f"contract_version_conflict:{node.process_uri}")

    adj: dict[str, list[str]] = {nid: [] for nid in by_id}
    indeg: dict[str, int] = dict.fromkeys(by_id, 0)
    for edge in edges:
        if type(edge) is not ContractEdge:
            raise TypeError("edges must contain ContractEdge instances")
        if edge.source not in by_id or edge.target not in by_id:
            findings.append(f"unknown_edge_endpoint:{edge.source}->{edge.target}")
            continue
        if edge.source == edge.target:
            findings.append(f"self_loop:{edge.source}")
        adj[edge.source].append(edge.target)
        indeg[edge.target] += 1
        src, dst = by_id[edge.source], by_id[edge.target]
        if src.output_type != dst.input_type:
            findings.append(f"type_transition_mismatch:{edge.source}->{edge.target}")
        if src.outputs_urn != dst.inputs_urn:
            findings.append(f"urn_transition_mismatch:{edge.source}->{edge.target}")

    if by_id and _has_cycle(list(by_id), adj, indeg):
        findings.append("graph_cycle_detected")

    payload = {"nodes": [asdict(n) for n in nodes], "edges": [asdict(e) for e in edges]}
    return {
        "schema": R1_SCHEMA, "qualified": not findings,
        "status": "QUALIFIED" if not findings else "REJECTED",
        "node_count": len(nodes), "edge_count": len(edges),
        "findings": tuple(findings), "graph_digest": "sha256:" + digest(payload),
        "metadata_only": True, "execution_allowed": False,
        "acceptance_granted": False, "production_gate": "HOLD",
    }


def _validate_claim(claim: ArtifactClaim) -> None:
    if type(claim) is not ArtifactClaim:
        raise TypeError("claim must be an ArtifactClaim instance")
    if not (_is_nonempty_str(claim.task_id) and _is_nonempty_str(claim.criterion_id)):
        raise ValueError("claim requires non-empty task_id and criterion_id")
    if claim.kind not in _CLAIM_KINDS:
        raise ValueError(f"unsupported claim kind: {claim.kind!r}")
    if not _match(_SHA256_RE, claim.artifact_digest):
        raise ValueError("claim artifact_digest must be a sha256 digest")
    if not _match(_REVISION_RE, claim.source_revision):
        raise ValueError("claim source_revision must be a hex commit SHA")
    if not (_is_nonempty_str(claim.producer_actor) and _is_nonempty_str(claim.native_status)):
        raise ValueError("claim requires non-empty producer_actor and native_status")


def _validate_proof(proof: IndependentProof) -> None:
    if type(proof) is not IndependentProof:
        raise TypeError("proof must be an IndependentProof instance")
    if not _is_nonempty_str(proof.verifier_actor):
        raise ValueError("proof requires non-empty verifier_actor")
    if not _match(_SHA256_RE, proof.receipt_digest):
        raise ValueError("proof receipt_digest must be a sha256 digest")
    if proof.outcome not in _PROOF_OUTCOMES:
        raise ValueError(f"unsupported proof outcome: {proof.outcome!r}")
    if not (_is_nonneg_int(proof.observed_at_us) and _is_nonneg_int(proof.expires_at_us)):
        raise ValueError("proof timestamps must be non-negative integers")


def qualify_evidence(
    claim: ArtifactClaim,
    proof: IndependentProof | None,
    *,
    now_us: int,
) -> dict[str, Any]:
    """Qualify R2 independent evidence for a documentation or computation claim."""
    if not _is_nonneg_int(now_us):
        raise ValueError("now_us must be a non-negative integer")
    _validate_claim(claim)

    findings: list[str] = []
    if proof is None:
        findings.append("missing_independent_proof")
        status = "UNKNOWN"
    else:
        _validate_proof(proof)
        if proof.verifier_actor.strip() == claim.producer_actor.strip():
            findings.append("self_attestation_forbidden")
        if proof.criterion_id != claim.criterion_id:
            findings.append("criterion_mismatch")
        if proof.artifact_digest != claim.artifact_digest:
            findings.append("artifact_digest_mismatch")
        if proof.source_revision != claim.source_revision:
            findings.append("source_revision_mismatch")
        if proof.expires_at_us <= proof.observed_at_us:
            findings.append("invalid_validity_window")
        elif proof.observed_at_us > now_us:
            findings.append("future_proof_timestamp")
        elif now_us >= proof.expires_at_us:
            findings.append("stale_proof")
        if proof.outcome == "UNKNOWN":
            findings.append("outcome_unknown")
        elif proof.outcome == "FAIL":
            findings.append("outcome_failed")

        if not findings and proof.outcome == "PASS":
            status = "QUALIFIED"
        elif any(f in _HARD_REJECTIONS for f in findings):
            status = "REJECTED"
        elif "stale_proof" in findings:
            status = "STALE"
        elif "outcome_failed" in findings:
            status = "FAILED"
        else:
            status = "UNKNOWN"

    record = {
        "claim": asdict(claim),
        "proof": asdict(proof) if proof is not None else None,
        "now_us": now_us,
        "status": status,
        "findings": findings,
    }
    return {
        "schema": R2_SCHEMA,
        "qualified": status == "QUALIFIED",
        "status": status,
        "task_id": claim.task_id,
        "criterion_id": claim.criterion_id,
        "native_status": claim.native_status,
        "findings": tuple(findings),
        "qualification_digest": "sha256:" + digest(record),
        "execution_allowed": False,
        "acceptance_granted": False,
        "production_gate": "HOLD",
    }
