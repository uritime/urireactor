# SPDX-License-Identifier: Apache-2.0
"""Read-only R4 live soak audit runner and UriBench anomaly signal projection.

Audits trailing observer windows of arbitrary slot count (including ``97+`` slots
for ``>= 24.0 h`` windows) without modifying ``monitor_history.py`` (``MAX_SLOTS = 96``)
or mutating any ledger, log, or snapshot. Never grants execution, acceptance, or
production authority.
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import sqlite3
import stat
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .scope_readback import digest
from .soak_comparability import (
    OBSERVATION_ONLY_AUTHORITY,
    ObserverContinuity,
    qualify_continuity_soak,
)

SOAK_AUDIT_SCHEMA = "urireactor.r4.soak-audit/v1"
_MAX_LOG_BYTES = 16 * 1024 * 1024
_DEFAULT_MAX_P95_LATENCY_S = 60.0
_DEFAULT_INVOCATION_WINDOW_S = 120.0
_INSTANT_PREFIX = "urt:v1:instant:"


def _read_regular_text(path: Path) -> str:
    if path.is_symlink():
        raise ValueError(f"symlink rejected: {path.name}")
    try:
        st = path.lstat()
    except OSError as exc:
        raise ValueError(f"cannot inspect {path.name}: {exc}") from exc
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"non-regular file rejected: {path.name}")
    if st.st_size > _MAX_LOG_BYTES:
        raise ValueError(f"file exceeds size limit ({_MAX_LOG_BYTES} bytes): {path.name}")
    return path.read_text(encoding="utf-8")


def _parse_instant(raw: Any) -> datetime.datetime:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("timestamp must be a non-empty string")
    text = raw.strip()
    if text.startswith(_INSTANT_PREFIX):
        text = text[len(_INSTANT_PREFIX):]
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    dt = datetime.datetime.fromisoformat(text)
    if dt.tzinfo is None:
        raise ValueError(f"naive timestamp rejected: {raw!r}")
    return dt.astimezone(datetime.timezone.utc)


def _percentile(sorted_values: list[float], p: float) -> float:
    if not sorted_values:
        return 0.0
    pos = (len(sorted_values) - 1) * p
    lo = int(pos)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def _read_sqlite_metrics(db_path: Path) -> dict[str, Any]:
    if db_path.is_symlink():
        raise ValueError(f"symlink rejected: {db_path.name}")
    try:
        st = db_path.lstat()
    except OSError as exc:
        raise ValueError(f"cannot inspect {db_path.name}: {exc}") from exc
    if not stat.S_ISREG(st.st_mode):
        raise ValueError(f"non-regular file rejected: {db_path.name}")

    uri = f"file:{db_path.resolve()}?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    try:
        r_total, r_done, r_min, r_max = con.execute(
            "SELECT COUNT(*), SUM(CASE WHEN state = 'done' THEN 1 ELSE 0 END), "
            "MIN(attempts), MAX(attempts) FROM reactions"
        ).fetchone()
        breakers = con.execute("SELECT COUNT(*) FROM breakers").fetchone()[0]
        outbox = con.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    finally:
        con.close()

    total_i = int(r_total or 0)
    done_i = int(r_done or 0)
    return {
        "reactions_total": total_i,
        "reactions_done": done_i,
        "reactions_attempts_min": int(r_min) if r_min is not None else 0,
        "reactions_attempts_max": int(r_max) if r_max is not None else 0,
        "breakers_count": int(breakers or 0),
        "outbox_count": int(outbox or 0),
    }


def _parse_invocations(invocations_log: Path | None) -> list[datetime.datetime]:
    if invocations_log is None or not invocations_log.exists():
        return []
    text = _read_regular_text(invocations_log)
    starts: list[datetime.datetime] = []
    for line in text.splitlines():
        parts = line.split()
        if parts:
            starts.append(_parse_instant(parts[0]))
    return starts


def _parse_observer_window(
    observer_log: Path,
    invocations_log: Path | None,
    *,
    min_seq: int,
    seq_step: int,
) -> dict[str, Any]:
    text = _read_regular_text(observer_log)
    inv_starts = _parse_invocations(invocations_log)

    entries: list[tuple[int, datetime.datetime, dict[str, Any]]] = []
    seen_seqs: set[int] = set()
    repeated_entries = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("{"):
            continue
        record = json.loads(stripped)
        receipt = str(record.get("receipt", ""))
        if ":" not in receipt:
            raise ValueError(f"observer record missing sequence in receipt: {receipt!r}")
        seq = int(receipt.rsplit(":", 1)[1])
        if seq < min_seq:
            continue
        if seq in seen_seqs:
            repeated_entries += 1
            continue
        seen_seqs.add(seq)
        obs_ts = _parse_instant(record.get("observed_at"))
        entries.append((seq, obs_ts, record))

    if not entries:
        raise ValueError(f"no observer entries found for min_seq={min_seq}")

    entries.sort(key=lambda item: item[0])
    first_seq, first_ts, _ = entries[0]
    last_seq, last_ts, _ = entries[-1]
    unique_slots = len(entries)
    expected_slots = ((last_seq - first_seq) // seq_step) + 1
    absent_slots = max(0, expected_slots - unique_slots)
    elapsed_us = max(0, int(round((last_ts - first_ts).total_seconds() * 1_000_000)))

    expired_count = 0
    budget_exhausted_count = 0
    read_errors_count = 0
    incomplete_slots = 0
    latencies: list[float] = []

    for _, obs_ts, record in entries:
        is_expired = bool(record.get("expired"))
        act = record.get("summary", {}).get("activity_states", {})
        has_budget = int(act.get("BUDGET_EXHAUSTED", 0) or 0) > 0
        has_read_err = int(act.get("READ_ERROR", 0) or 0) > 0
        if is_expired:
            expired_count += 1
        if has_budget:
            budget_exhausted_count += 1
        if has_read_err:
            read_errors_count += 1
        if is_expired or has_budget or has_read_err:
            incomplete_slots += 1
        if inv_starts:
            cands = [
                (obs_ts - its).total_seconds()
                for its in inv_starts
                if 0.0 <= (obs_ts - its).total_seconds() <= _DEFAULT_INVOCATION_WINDOW_S
            ]
            if cands:
                latencies.append(min(cands))

    if latencies:
        sl = sorted(latencies)
        latency_summary = {
            "samples": len(sl),
            "min_s": round(sl[0], 2),
            "p50_s": round(_percentile(sl, 0.5), 2),
            "p95_s": round(_percentile(sl, 0.95), 2),
            "max_s": round(sl[-1], 2),
            "last_s": round(latencies[-1], 2),
        }
    else:
        latency_summary = {
            "samples": 0,
            "min_s": 0.0,
            "p50_s": 0.0,
            "p95_s": 0.0,
            "max_s": 0.0,
            "last_s": 0.0,
        }

    return {
        "window": f":{first_seq}..:{last_seq}",
        "first_seq": first_seq,
        "last_seq": last_seq,
        "first_observed_at": first_ts.isoformat(),
        "last_observed_at": last_ts.isoformat(),
        "unique_slots": unique_slots,
        "expected_slots": expected_slots,
        "absent_slots": absent_slots,
        "repeated_entries": repeated_entries,
        "elapsed_us": elapsed_us,
        "elapsed_hours": round(elapsed_us / 3_600_000_000.0, 4),
        "expired_count": expired_count,
        "budget_exhausted_count": budget_exhausted_count,
        "read_errors_count": read_errors_count,
        "incomplete_slots": incomplete_slots,
        "latency_s": latency_summary,
    }


def build_uribench_signals(
    soak_result: Mapping[str, Any],
    metrics: Mapping[str, Any],
) -> dict[str, Any]:
    """Project soak audit metrics onto wellmanifest.uribench/anomaly-classification/v1 signals."""
    findings = tuple(soak_result.get("findings", ()))
    status = soak_result.get("status")
    read_errors = int(metrics.get("read_errors_count", 0) or 0)
    breakers = int(metrics.get("breakers_count", 0) or 0)
    expired = int(metrics.get("expired_count", 0) or 0)
    unsuccessful = max(0, int(metrics.get("reactions_total", 0) or 0) - int(metrics.get("reactions_done", 0) or 0))

    halt_reasons: list[str] = []
    if status == "REJECTED":
        halt_reasons.extend(str(f) for f in findings)
    if read_errors > 0:
        halt_reasons.append(f"read_errors:{read_errors}")
    if breakers > 0:
        halt_reasons.append(f"breakers:{breakers}")
    halt_reasons = sorted(set(halt_reasons))

    env_unevaluable = bool(halt_reasons)
    contract_drift = any(
        f in findings for f in ("authority_violation", "self_attestation_forbidden")
    )
    schema_errors = 1 if "invalid_history_fields" in findings else 0

    return {
        "environment_unevaluable": env_unevaluable,
        "contract_drift": contract_drift,
        "schema_errors": schema_errors,
        "failing_tests": unsuccessful + expired,
        "halt_reasons": halt_reasons,
    }


def audit_soak_window(
    state_dir: Path,
    log_dir: Path,
    *,
    min_seq: int = 240,
    seq_step: int = 3,
    target_hours: int = 24,
    max_p95_latency_s: float = _DEFAULT_MAX_P95_LATENCY_S,
    producer_actor: str = "service:urireactor-atlas-r6182",
    verifier_actor: str | None = None,
    require_independent_verifier: bool = True,
) -> dict[str, Any]:
    """Audit one live observer continuity window read-only and qualify it via R4."""
    if type(min_seq) is not int or min_seq < 1:
        raise ValueError("min_seq must be a positive integer")
    if type(seq_step) is not int or seq_step < 1:
        raise ValueError("seq_step must be a positive integer")
    if type(target_hours) is not int or target_hours < 1:
        raise ValueError("target_hours must be a positive integer")
    if isinstance(max_p95_latency_s, bool) or not math.isfinite(float(max_p95_latency_s)) or float(max_p95_latency_s) <= 0:
        raise ValueError("max_p95_latency_s must be a finite positive number")

    latest_path = state_dir / "latest.json"
    db_path = state_dir / "monitor.sqlite"
    observer_log = log_dir / "observer.log"
    invocations_log = log_dir / "invocations.log"

    latest = json.loads(_read_regular_text(latest_path))
    if not isinstance(latest, Mapping) or latest.get("execution_allowed") is not False:
        raise ValueError("latest.json must be a mapping with execution_allowed=false")

    sqlite_metrics = _read_sqlite_metrics(db_path)
    window = _parse_observer_window(
        observer_log,
        invocations_log if invocations_log.exists() or invocations_log.is_symlink() else None,
        min_seq=min_seq,
        seq_step=seq_step,
    )

    unsuccessful = max(0, sqlite_metrics["reactions_total"] - sqlite_metrics["reactions_done"])
    has_degradation = (
        window["expired_count"] > 0
        or window["read_errors_count"] > 0
        or window["budget_exhausted_count"] > 0
        or window["absent_slots"] > 0
        or window["incomplete_slots"] > 0
        or sqlite_metrics["breakers_count"] > 0
        or unsuccessful > 0
    )
    history = {
        "authority": False,
        "execution_allowed": False,
        "state": "DEGRADED" if has_degradation else "CURRENT",
        "elapsed_us": window["elapsed_us"],
        "requested_slots": window["expected_slots"],
        "complete_slots": max(0, window["unique_slots"] - window["incomplete_slots"]),
        "incomplete_slots": window["incomplete_slots"],
        "unsuccessful_slots": unsuccessful,
        "absent_slots": window["absent_slots"],
        "before_baseline": 0,
        "slots_with_unread_projects": 0,
        "slots_with_activity_errors": window["read_errors_count"] + window["budget_exhausted_count"],
        "late_commits": 0,
        "late_observations": window["expired_count"],
    }

    observer = ObserverContinuity(
        expected_reactions=sqlite_metrics["reactions_total"],
        observed_reactions=sqlite_metrics["reactions_done"],
        p95_latency_s=window["latency_s"]["p95_s"],
        max_p95_latency_s=float(max_p95_latency_s),
    )
    r4 = qualify_continuity_soak(
        history,
        target_hours=target_hours,
        observer=observer,
        producer_actor=producer_actor,
        verifier_actor=verifier_actor,
        require_independent_verifier=require_independent_verifier,
    )

    combined_metrics = {
        **sqlite_metrics,
        "expired_count": window["expired_count"],
        "budget_exhausted_count": window["budget_exhausted_count"],
        "read_errors_count": window["read_errors_count"],
        "latest_receipt_id": latest.get("receipt_id"),
    }
    signals = build_uribench_signals(r4, combined_metrics)
    r4_serial = {
        **r4,
        "findings": list(r4["findings"]),
    }
    record = {
        "schema": SOAK_AUDIT_SCHEMA,
        "window": window,
        "metrics": combined_metrics,
        "r4_qualification": r4_serial,
        "uribench_signals": signals,
    }
    return {
        **record,
        "authority": OBSERVATION_ONLY_AUTHORITY,
        "grants_execution_authority": False,
        "execution_allowed": False,
        "acceptance_granted": False,
        "production_gate": "HOLD",
        "audit_digest": "sha256:" + digest(record),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--log-dir", required=True, type=Path)
    parser.add_argument("--min-seq", type=int, default=240)
    parser.add_argument("--seq-step", type=int, default=3)
    parser.add_argument("--target-hours", type=int, default=24)
    parser.add_argument("--max-p95-latency-s", type=float, default=_DEFAULT_MAX_P95_LATENCY_S)
    parser.add_argument("--producer-actor", default="service:urireactor-atlas-r6182")
    parser.add_argument("--verifier-actor", default=None)
    parser.add_argument("--no-require-independent-verifier", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = audit_soak_window(
            args.state_dir,
            args.log_dir,
            min_seq=args.min_seq,
            seq_step=args.seq_step,
            target_hours=args.target_hours,
            max_p95_latency_s=args.max_p95_latency_s,
            producer_actor=args.producer_actor,
            verifier_actor=args.verifier_actor,
            require_independent_verifier=not args.no_require_independent_verifier,
        )
    except (OSError, sqlite3.Error, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(json.dumps({"schema": SOAK_AUDIT_SCHEMA, "error": str(exc)}, sort_keys=True))
        return 1

    print(json.dumps(result, sort_keys=True))
    status = result["r4_qualification"]["status"]
    if status == "QUALIFIED_OBSERVATION":
        return 0
    if status in ("INCOMPLETE_DURATION", "UNKNOWN"):
        return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
