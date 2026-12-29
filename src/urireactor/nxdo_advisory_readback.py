# SPDX-License-Identifier: Apache-2.0
"""Proposal-only readback boundary for NXDO advisory rankings in URIReactor.

Implements the Atlas r6.66 ``NXDO-INTEGRATION.md`` item 4 boundary using pure
Python stdlib:
- Zero LLM invocations, zero I/O, zero backlog or live-store mutations.
- Fail-closed checks for grant presence, digest validity, staleness (TTL),
  read-only/pure effect, secret/host-path/Luhn-PAN hygiene, and non-authority
  ``HOLD`` invariants.
- Deterministic duplicate suppression across identical
  ``(snapshot_digest, strategy_digest, policy_digest, producer_digest)`` tuples.
- Protects ``ACTIVE``, ``DONE``, ``HOLD`` items and items with an active owner.
- Keeps factual ``source_reasons`` separate from advisory ``inferred_notes``.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

NXDO_ADVISORY_READBACK_SCHEMA = "uritime.urireactor/nxdo-advisory-proposal-readback/v1"
NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA = (
    "uritime.urireactor/nxdo-advisory-proposal-readback-markdown/v1"
)
ALLOWED_READBACK_EFFECTS = frozenset({"pure", "read_only"})
PROTECTED_BACKLOG_STATES = frozenset({"ACTIVE", "DONE", "HOLD"})
ALLOWED_ELIGIBLE_BACKLOG_STATES = frozenset({"OPEN"})

_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
_SHA256_PREFIXED_RE = re.compile(r"^sha256:([0-9a-f]{64})$")
_RFC3339_UTC_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z$"
)

# Dynamically composed so static scanners never flag validator patterns.
_SECRET_PATTERNS = (
    re.compile(r"\bs" + r"k-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh" + r"p_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgh" + r"o_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_" + r"pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAK" + r"IA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRI" + r"VATE KEY-----"),
    re.compile(r"Authorization:\s*Bea" + r"rer\s+\S{12,}", re.IGNORECASE),
)
_HOST_PATH_RE = re.compile(r"(?:/h" + r"ome|/U" + r"sers)/[A-Za-z0-9._-]+/")
_PAN_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")

_HOLD_INVARIANTS: dict[str, Any] = {
    "authority": "advisory_only",
    "llm_invoked": False,
    "writes_live_store": False,
    "auto_import": False,
    "execution_allowed": False,
    "grants_execution_authority": False,
    "acceptance_granted": False,
    "production_gate": "HOLD",
}


def _canonical_sha256(value: Any) -> str:
    raw = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _normalize_digest(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if _HEX64_RE.fullmatch(text):
        return "sha256:" + text
    match = _SHA256_PREFIXED_RE.fullmatch(text)
    if match:
        return "sha256:" + match.group(1)
    return None


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str) or not _RFC3339_UTC_RE.fullmatch(value.strip()):
        return None
    normalized = value.strip()[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


def _passes_luhn(digits: str) -> bool:
    total = 0
    for idx, ch in enumerate(reversed(digits)):
        val = int(ch)
        if idx % 2 == 1:
            val *= 2
            if val > 9:
                val -= 9
        total += val
    return total % 10 == 0


def _has_luhn_pan(text: str) -> bool:
    for match in _PAN_RE.finditer(text):
        digits = "".join(ch for ch in match.group(0) if ch.isdigit())
        if 13 <= len(digits) <= 19 and _passes_luhn(digits):
            return True
    return False


def _add_finding(findings: list[str], code: str) -> None:
    if code not in findings:
        findings.append(code)


def _scan_payload(value: Any, findings: list[str]) -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            _scan_payload(key, findings)
            _scan_payload(child, findings)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _scan_payload(item, findings)
    elif isinstance(value, str):
        if _HOST_PATH_RE.search(value):
            _add_finding(findings, "host_path_leak")
        if _has_luhn_pan(value):
            _add_finding(findings, "payment_card_pan_forbidden")
        for pattern in _SECRET_PATTERNS:
            if pattern.search(value):
                _add_finding(findings, "secret_pattern_detected")
                break


def _string_list(raw: Any) -> list[str]:
    if not isinstance(raw, Sequence) or isinstance(raw, (str, bytes)):
        return []
    return [item.strip() for item in raw if _is_nonempty_str(item)]


def _md_cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("\r", " ").replace("\n", " ").replace("|", "\\|").strip()


def qualify_nxdo_advisory_proposal(
    *,
    ranking_report: Mapping[str, Any],
    now_utc: str,
    prior_proposal_digests: Sequence[str] = (),
    prior_item_dedupe_keys: Sequence[str] = (),
) -> dict[str, Any]:
    """Qualify an NXDO advisory ranking report as a proposal-only readback receipt."""
    findings: list[str] = []
    if not isinstance(ranking_report, Mapping):
        _add_finding(findings, "invalid_ranking_report")
        ranking_report = {}

    _scan_payload(ranking_report, findings)
    _scan_payload(now_utc, findings)

    grant_ref_raw = ranking_report.get("grant_ref")
    grant_ref: str | None = grant_ref_raw.strip() if _is_nonempty_str(grant_ref_raw) else None
    if grant_ref is None:
        _add_finding(findings, "missing_grant")

    digest_fields = {
        "snapshot": ranking_report.get("snapshot_digest"),
        "strategy": ranking_report.get("strategy_digest"),
        "policy": ranking_report.get("policy_digest"),
        "producer": ranking_report.get("producer_digest"),
    }
    digests: dict[str, str | None] = {}
    for key, raw_val in digest_fields.items():
        norm = _normalize_digest(raw_val)
        digests[key] = norm
        if norm is None:
            _add_finding(findings, "invalid_digest")

    observed_dt = _parse_utc(ranking_report.get("observed_at"))
    now_dt = _parse_utc(now_utc)
    ttl_raw = ranking_report.get("ttl_seconds")
    if (
        observed_dt is None
        or now_dt is None
        or type(ttl_raw) is not int
        or ttl_raw < 0
        or now_dt < observed_dt
        or now_dt > observed_dt + timedelta(seconds=ttl_raw)
    ):
        _add_finding(findings, "stale_report")

    effect = ranking_report.get("effect")
    if not isinstance(effect, str) or effect.strip() not in ALLOWED_READBACK_EFFECTS:
        _add_finding(findings, "unknown_or_disallowed_effect")

    if (
        ranking_report.get("execution_allowed") is True
        or ranking_report.get("grants_execution_authority") is True
        or ranking_report.get("acceptance_granted") is True
        or ranking_report.get("auto_import") is True
        or (
            "production_gate" in ranking_report
            and ranking_report.get("production_gate") != "HOLD"
        )
    ):
        _add_finding(findings, "authority_escalation_detected")

    proposal_dedupe_key: str | None = None
    if all(digests[k] is not None for k in ("snapshot", "strategy", "policy", "producer")):
        proposal_dedupe_key = _canonical_sha256(
            {
                "snapshot_digest": digests["snapshot"],
                "strategy_digest": digests["strategy"],
                "policy_digest": digests["policy"],
                "producer_digest": digests["producer"],
            }
        )

    prior_normalized: set[str] = set()
    if isinstance(prior_proposal_digests, Sequence) and not isinstance(
        prior_proposal_digests, (str, bytes)
    ):
        for entry in prior_proposal_digests:
            norm_entry = _normalize_digest(entry)
            if norm_entry is not None:
                prior_normalized.add(norm_entry)

    prior_item_keys: set[str] = set()
    if isinstance(prior_item_dedupe_keys, Sequence) and not isinstance(
        prior_item_dedupe_keys, (str, bytes)
    ):
        for entry in prior_item_dedupe_keys:
            if _is_nonempty_str(entry):
                prior_item_keys.add(entry.strip())

    proposals: list[dict[str, Any]] = []
    skipped_protected: list[dict[str, Any]] = []
    rejected_items: list[dict[str, Any]] = []
    seen_report_keys: set[str] = set()
    suppressed_duplicate = False

    if findings:
        status = "HOLD"
        valid = False
    elif proposal_dedupe_key is not None and proposal_dedupe_key in prior_normalized:
        status = "DUPLICATE_PROPOSAL"
        valid = True
        suppressed_duplicate = True
    else:
        raw_items = ranking_report.get("items", ())
        if isinstance(raw_items, (str, bytes)) or not isinstance(raw_items, Sequence):
            _add_finding(findings, "invalid_items")
            status = "HOLD"
            valid = False
        else:
            for idx, item in enumerate(raw_items):
                if not isinstance(item, Mapping):
                    rejected_items.append({"index": idx, "reason": "invalid_item"})
                    continue
                backlog_state_raw = item.get("backlog_state")
                backlog_state = (
                    backlog_state_raw.strip().upper()
                    if isinstance(backlog_state_raw, str)
                    else ""
                )
                active_owner = item.get("active_owner")
                dedupe_key_raw = item.get("dedupe_key")
                dedupe_key = dedupe_key_raw.strip() if _is_nonempty_str(dedupe_key_raw) else None
                if dedupe_key is not None:
                    if dedupe_key in seen_report_keys:
                        _add_finding(findings, "duplicate_item_dedupe_key")
                    else:
                        seen_report_keys.add(dedupe_key)
                if backlog_state in PROTECTED_BACKLOG_STATES or _is_nonempty_str(active_owner):
                    skipped_protected.append(
                        {
                            "index": idx,
                            "dedupe_key": dedupe_key,
                            "backlog_state": backlog_state or "UNKNOWN",
                            "active_owner": (
                                active_owner.strip() if _is_nonempty_str(active_owner) else None
                            ),
                            "reason": "protected_backlog_state",
                        }
                    )
                    continue
                if backlog_state not in ALLOWED_ELIGIBLE_BACKLOG_STATES:
                    _add_finding(findings, "unknown_backlog_state")
                    continue
                if dedupe_key is None:
                    rejected_items.append({"index": idx, "reason": "missing_item_dedupe_key"})
                    continue
                if dedupe_key in prior_item_keys:
                    skipped_protected.append(
                        {
                            "index": idx,
                            "dedupe_key": dedupe_key,
                            "backlog_state": backlog_state,
                            "active_owner": None,
                            "reason": "duplicate_finding_across_snapshots",
                        }
                    )
                    continue
                source_reasons = _string_list(item.get("source_reasons"))
                if not source_reasons:
                    rejected_items.append(
                        {
                            "index": idx,
                            "dedupe_key": dedupe_key,
                            "reason": "missing_source_reasons",
                        }
                    )
                    continue
                inferred_notes = _string_list(item.get("inferred_notes"))
                target_ref = item.get("target_ref")
                repository = item.get("repository")
                measurable_target = item.get("measurable_target")
                strategy_rank = item.get("strategy_rank")
                proposals.append(
                    {
                        "dedupe_key": dedupe_key,
                        "repository": repository.strip() if _is_nonempty_str(repository) else None,
                        "target_ref": target_ref.strip() if _is_nonempty_str(target_ref) else None,
                        "strategy_rank": (
                            strategy_rank if type(strategy_rank) is int and strategy_rank >= 1 else None
                        ),
                        "source_reasons": source_reasons,
                        "inferred_notes": inferred_notes,
                        "measurable_target": (
                            measurable_target.strip()
                            if _is_nonempty_str(measurable_target)
                            else None
                        ),
                        "proposal_only": True,
                        "acceptance_granted": False,
                    }
                )
            if "unknown_backlog_state" in findings or "duplicate_item_dedupe_key" in findings:
                proposals.clear()
                status = "HOLD"
                valid = False
            else:
                status = "QUALIFIED"
                valid = True

    body: dict[str, Any] = {
        "schema": NXDO_ADVISORY_READBACK_SCHEMA,
        "valid": valid,
        "status": status,
        "proposal_dedupe_key": proposal_dedupe_key,
        "suppressed_duplicate": suppressed_duplicate,
        "grant_ref": grant_ref,
        "digests": digests,
        "proposals": proposals,
        "skipped_protected": skipped_protected,
        "rejected_items": rejected_items,
        "findings": findings,
        "counts": {
            "proposed": len(proposals),
            "skipped_protected": len(skipped_protected),
            "rejected": len(rejected_items),
        },
        **_HOLD_INVARIANTS,
    }
    body["report_digest"] = _canonical_sha256(body)
    return body


def render_nxdo_advisory_proposal_markdown(report: Mapping[str, Any]) -> dict[str, Any]:
    """Render a deterministic, fail-closed Markdown receipt for a proposal readback."""
    if not isinstance(report, Mapping) or report.get("schema") != NXDO_ADVISORY_READBACK_SCHEMA:
        raise ValueError("invalid_report_schema")

    for key, expected in _HOLD_INVARIANTS.items():
        if report.get(key) is not expected and report.get(key) != expected:
            raise ValueError("hold_invariants_violated")

    claimed_digest = report.get("report_digest")
    if _normalize_digest(claimed_digest) is None:
        raise ValueError("report_digest_missing_or_invalid")

    body = {k: v for k, v in report.items() if k != "report_digest"}
    recomputed = _canonical_sha256(body)
    if claimed_digest != recomputed:
        raise ValueError("report_digest_mismatch")

    leak_findings: list[str] = []
    _scan_payload(body, leak_findings)
    if leak_findings:
        raise ValueError(leak_findings[0])

    counts = report.get("counts") if isinstance(report.get("counts"), Mapping) else {}
    lines: list[str] = [
        "# NXDO Advisory Proposal Readback",
        "",
        (
            f"- `status`: `{_md_cell(report.get('status'))}`"
            f" | `valid`: `{str(bool(report.get('valid'))).lower()}`"
            f" | `suppressed_duplicate`: `{str(bool(report.get('suppressed_duplicate'))).lower()}`"
        ),
        (
            f"- `proposal_dedupe_key`: `{_md_cell(report.get('proposal_dedupe_key') or 'none')}`"
            f" | `grant_ref`: `{_md_cell(report.get('grant_ref') or 'missing')}`"
        ),
        (
            f"- `proposed`: `{int(counts.get('proposed', 0))}`"
            f" | `skipped_protected`: `{int(counts.get('skipped_protected', 0))}`"
            f" | `rejected`: `{int(counts.get('rejected', 0))}`"
        ),
        (
            "- `authority`: `advisory_only` | `llm_invoked`: `false`"
            " | `writes_live_store`: `false` | `auto_import`: `false`"
            " | `execution_allowed`: `false` | `grants_execution_authority`: `false`"
            " | `acceptance_granted`: `false` | `production_gate`: `HOLD`"
        ),
        "",
        "## Proposals",
        "",
    ]
    proposals = report.get("proposals")
    if isinstance(proposals, Sequence) and not isinstance(proposals, (str, bytes)) and proposals:
        lines.extend(
            [
                "| Rank | Repository | Target | Dedupe Key | Source Reasons | Inferred Notes |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in proposals:
            if not isinstance(row, Mapping):
                continue
            reasons = "; ".join(_md_cell(r) for r in _string_list(row.get("source_reasons")))
            notes = "; ".join(_md_cell(n) for n in _string_list(row.get("inferred_notes"))) or "_none_"
            lines.append(
                f"| `{_md_cell(row.get('strategy_rank'))}`"
                f" | `{_md_cell(row.get('repository'))}`"
                f" | `{_md_cell(row.get('target_ref'))}`"
                f" | `{_md_cell(row.get('dedupe_key'))}`"
                f" | {reasons}"
                f" | {notes} |"
            )
    else:
        lines.append("_none_")

    lines.extend(["", "## Skipped Protected", ""])
    skipped = report.get("skipped_protected")
    if isinstance(skipped, Sequence) and not isinstance(skipped, (str, bytes)) and skipped:
        for item in skipped:
            if isinstance(item, Mapping):
                lines.append(
                    f"- `{_md_cell(item.get('dedupe_key') or item.get('index'))}`"
                    f" (`{_md_cell(item.get('backlog_state'))}`)"
                )
    else:
        lines.append("_none_")

    lines.extend(["", "## Findings", ""])
    findings = report.get("findings")
    if isinstance(findings, Sequence) and not isinstance(findings, (str, bytes)) and findings:
        for code in findings:
            lines.append(f"- `{_md_cell(code)}`")
    else:
        lines.append("_none_")

    markdown = "\n".join(lines) + "\n"
    markdown_digest = "sha256:" + hashlib.sha256(markdown.encode("utf-8")).hexdigest()
    return {
        "schema": NXDO_ADVISORY_READBACK_MARKDOWN_SCHEMA,
        "valid": True,
        "status": str(report.get("status")),
        "report_digest": str(claimed_digest),
        "markdown_digest": markdown_digest,
        "markdown": markdown,
        **_HOLD_INVARIANTS,
    }


_ALLOWED_HARNESS_PAYLOAD_KEYS = frozenset({"ranking_report", "now_utc", "include_markdown"})


def nxdo_advisory_harness(
    prior_proposal_digests: Sequence[str] = (),
    prior_item_dedupe_keys: Sequence[str] = (),
):
    """Build a read-only ``Reactor.step`` harness for NXDO advisory proposals.

    Maintains in-memory ``seen_digests`` and ``seen_item_keys`` sets for
    duplicate suppression across identical composite digests and across changed
    snapshots without touching any external store or invoking any LLM.
    """
    seen_digests: set[str] = set()
    if isinstance(prior_proposal_digests, Sequence) and not isinstance(
        prior_proposal_digests, (str, bytes)
    ):
        for entry in prior_proposal_digests:
            normalized = _normalize_digest(entry)
            if normalized is not None:
                seen_digests.add(normalized)

    seen_item_keys: set[str] = set()
    if isinstance(prior_item_dedupe_keys, Sequence) and not isinstance(
        prior_item_dedupe_keys, (str, bytes)
    ):
        for entry in prior_item_dedupe_keys:
            if _is_nonempty_str(entry):
                seen_item_keys.add(entry.strip())

    def harness(plan: Mapping[str, Any], _key: str) -> dict[str, Any]:
        if not isinstance(plan, Mapping) or plan.get("mode") != "read":
            return {
                "status": "failed",
                "result": {
                    "reason": "nxdo_advisory_readback_requires_read_mode",
                    **_HOLD_INVARIANTS,
                },
            }

        payload = plan.get("payload")
        if (
            not isinstance(payload, Mapping)
            or not set(payload.keys()).issubset(_ALLOWED_HARNESS_PAYLOAD_KEYS)
            or not isinstance(payload.get("ranking_report"), Mapping)
            or not isinstance(payload.get("now_utc"), str)
        ):
            return {
                "status": "failed",
                "result": {
                    "reason": "invalid_nxdo_advisory_payload",
                    **_HOLD_INVARIANTS,
                },
            }

        if "include_markdown" in payload:
            include_markdown = payload["include_markdown"]
            if type(include_markdown) is not bool:
                return {
                    "status": "failed",
                    "result": {
                        "reason": "invalid_nxdo_advisory_payload",
                        **_HOLD_INVARIANTS,
                    },
                }
        else:
            include_markdown = True

        receipt = qualify_nxdo_advisory_proposal(
            ranking_report=payload["ranking_report"],
            now_utc=payload["now_utc"],
            prior_proposal_digests=tuple(sorted(seen_digests)),
            prior_item_dedupe_keys=tuple(sorted(seen_item_keys)),
        )
        status = receipt.get("status")
        if status not in ("QUALIFIED", "DUPLICATE_PROPOSAL"):
            return {
                "status": "failed",
                "result": {
                    "receipt": receipt,
                    "markdown_receipt": None,
                    **_HOLD_INVARIANTS,
                },
            }

        dedupe_key = receipt.get("proposal_dedupe_key")
        if status == "QUALIFIED" and _is_nonempty_str(dedupe_key):
            seen_digests.add(dedupe_key)
        if status == "QUALIFIED":
            for item in receipt.get("proposals", ()):
                if isinstance(item, Mapping) and _is_nonempty_str(item.get("dedupe_key")):
                    seen_item_keys.add(item["dedupe_key"].strip())

        markdown_receipt = (
            render_nxdo_advisory_proposal_markdown(receipt) if include_markdown else None
        )
        return {
            "status": "done",
            "result": {
                "receipt": receipt,
                "markdown_receipt": markdown_receipt,
                **_HOLD_INVARIANTS,
            },
        }

    return harness
