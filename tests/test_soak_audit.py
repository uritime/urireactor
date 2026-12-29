# SPDX-License-Identifier: Apache-2.0
"""Tests for the read-only R4 live soak audit runner and UriBench signal projection."""

from __future__ import annotations

import datetime
import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from urireactor.soak_audit import SOAK_AUDIT_SCHEMA, audit_soak_window, main

_ALLOWED_URIBENCH_KEYS = frozenset({
    "environment_unevaluable",
    "tool_missing",
    "dependency_error",
    "complexity_smuggled",
    "contract_drift",
    "missing_tests",
    "unreproduced_defect",
    "schema_errors",
    "out_of_scope_files",
    "failing_tests",
    "cyclomatic_complexity_max",
    "ruff_delta",
    "complexity_delta",
    "duplicate_blocks_delta",
    "coupling_delta",
    "halt_reasons",
})


def _make_fixture(
    root: Path,
    *,
    slots: int,
    step: int = 3,
    start_seq: int = 240,
    interval_s: int = 900,
    skip_seqs: set[int] | None = None,
    execution_allowed: bool = False,
    expired_seq: int | None = None,
    read_error_seq: int | None = None,
    breakers: int = 0,
    reactions_total: int = 10,
    reactions_done: int = 10,
    latency_s: float = 10.0,
) -> tuple[Path, Path]:
    state_dir = root / "observer"
    log_dir = root / "logs"
    state_dir.mkdir()
    log_dir.mkdir()

    base = datetime.datetime(2026, 12, 28, 11, 0, 0, tzinfo=datetime.timezone.utc)
    inv_lines: list[str] = []
    obs_lines: list[str] = []
    last_seq = start_seq
    for idx in range(slots):
        seq = start_seq + idx * step
        if skip_seqs and seq in skip_seqs:
            continue
        last_seq = seq
        inv_ts = base + datetime.timedelta(seconds=idx * interval_s)
        obs_ts = inv_ts + datetime.timedelta(seconds=latency_s)
        inv_lines.append(f"{inv_ts.isoformat().replace('+00:00', 'Z')} {'a' * 32} r6.24")
        act = {"EMPTY": 90, "OBSERVED": 10}
        if read_error_seq == seq:
            act["READ_ERROR"] = 1
        rec = {
            "accept": "accepted",
            "receipt": f"urn:urireactor:monitor:test:{seq}",
            "expired": expired_seq == seq,
            "observed_at": "urt:v1:instant:" + obs_ts.isoformat().replace("+00:00", "Z"),
            "summary": {"activity_states": act},
        }
        obs_lines.append(json.dumps(rec))

    # Add a duplicate entry of the first slot to verify deduplication.
    if obs_lines:
        obs_lines.insert(1, obs_lines[0])

    (log_dir / "invocations.log").write_text("\n".join(inv_lines) + "\n", encoding="utf-8")
    (log_dir / "observer.log").write_text("\n".join(obs_lines) + "\n", encoding="utf-8")
    (state_dir / "latest.json").write_text(
        json.dumps({
            "receipt_id": f"urn:urireactor:monitor:test:{last_seq}",
            "execution_allowed": execution_allowed,
        }),
        encoding="utf-8",
    )

    con = sqlite3.connect(state_dir / "monitor.sqlite")
    con.execute("CREATE TABLE reactions (id TEXT, state TEXT, attempts INT)")
    con.execute("CREATE TABLE breakers (uri TEXT, failures INT, closed_until INT)")
    con.execute("CREATE TABLE outbox (seq INT, body TEXT, sent INT)")
    for i in range(reactions_total):
        st = "done" if i < reactions_done else "pending"
        con.execute("INSERT INTO reactions VALUES (?, ?, 1)", (f"r-{i}", st))
    for i in range(breakers):
        con.execute("INSERT INTO breakers VALUES (?, 1, 999)", (f"u-{i}",))
    con.execute("INSERT INTO outbox VALUES (1, '{}', 1)")
    con.commit()
    con.close()
    return state_dir, log_dir


class TestSoakAudit(unittest.TestCase):
    def test_incomplete_clean_window_and_uribench_signals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir, log_dir = _make_fixture(Path(tmp), slots=10)
            res = audit_soak_window(
                state_dir, log_dir, min_seq=240, target_hours=24, verifier_actor="app/ifuri-validator-agent"
            )
            self.assertEqual(res["schema"], SOAK_AUDIT_SCHEMA)
            self.assertEqual(res["window"]["unique_slots"], 10)
            self.assertEqual(res["window"]["repeated_entries"], 1)
            self.assertEqual(res["r4_qualification"]["status"], "INCOMPLETE_DURATION")
            self.assertTrue(res["r4_qualification"]["clean_window"])
            self.assertEqual(res["production_gate"], "HOLD")
            self.assertFalse(res["execution_allowed"])
            self.assertLessEqual(set(res["uribench_signals"]), _ALLOWED_URIBENCH_KEYS)
            self.assertFalse(res["uribench_signals"]["environment_unevaluable"])
            self.assertEqual(res["uribench_signals"]["failing_tests"], 0)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main([
                    "--state-dir", str(state_dir),
                    "--log-dir", str(log_dir),
                    "--verifier-actor", "app/ifuri-validator-agent",
                ])
            self.assertEqual(rc, 2)

    def test_97_slot_24h_window_exceeds_monitor_history_cap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir, log_dir = _make_fixture(Path(tmp), slots=97)
            res = audit_soak_window(
                state_dir, log_dir, min_seq=240, target_hours=24, verifier_actor="app/ifuri-validator-agent"
            )
            self.assertEqual(res["window"]["unique_slots"], 97)
            self.assertEqual(res["window"]["elapsed_hours"], 24.0)
            self.assertEqual(res["r4_qualification"]["status"], "QUALIFIED_OBSERVATION")
            self.assertTrue(res["r4_qualification"]["qualified"])
            self.assertEqual(res["production_gate"], "HOLD")
            self.assertFalse(res["acceptance_granted"])

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main([
                    "--state-dir", str(state_dir),
                    "--log-dir", str(log_dir),
                    "--verifier-actor", "app/ifuri-validator-agent",
                ])
            self.assertEqual(rc, 0)

    def test_missing_verifier_and_self_attestation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir, log_dir = _make_fixture(Path(tmp), slots=97)
            missing = audit_soak_window(state_dir, log_dir, min_seq=240, target_hours=24, verifier_actor=None)
            self.assertEqual(missing["r4_qualification"]["status"], "UNKNOWN")

            self_att = audit_soak_window(
                state_dir, log_dir, min_seq=240, target_hours=24,
                producer_actor="agent:same", verifier_actor="agent:same",
            )
            self.assertEqual(self_att["r4_qualification"]["status"], "REJECTED")
            self.assertTrue(self_att["uribench_signals"]["contract_drift"])
            self.assertTrue(self_att["uribench_signals"]["environment_unevaluable"])

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main([
                    "--state-dir", str(state_dir),
                    "--log-dir", str(log_dir),
                    "--producer-actor", "agent:same",
                    "--verifier-actor", "agent:same",
                ])
            self.assertEqual(rc, 1)

    def test_degraded_conditions(self) -> None:
        cases = [
            ("gap", {"skip_seqs": {243}}, "DEGRADED"),
            ("expired", {"expired_seq": 243}, "DEGRADED"),
            ("read_error", {"read_error_seq": 243}, "DEGRADED"),
            ("breaker", {"breakers": 1}, "DEGRADED"),
            ("reaction_pending", {"reactions_total": 10, "reactions_done": 9}, "DEGRADED"),
            ("latency_exceeded", {"latency_s": 90.0}, "DEGRADED"),
        ]
        for label, kwargs, expected_status in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    state_dir, log_dir = _make_fixture(Path(tmp), slots=5, **kwargs)
                    res = audit_soak_window(
                        state_dir, log_dir, min_seq=240, target_hours=24,
                        verifier_actor="app/ifuri-validator-agent",
                    )
                    self.assertEqual(res["r4_qualification"]["status"], expected_status)
                    if label == "read_error":
                        self.assertTrue(res["uribench_signals"]["environment_unevaluable"])
                    if label == "breaker":
                        self.assertTrue(res["uribench_signals"]["environment_unevaluable"])
                    if label == "reaction_pending":
                        self.assertEqual(res["uribench_signals"]["failing_tests"], 1)

    def test_security_symlink_and_authority_rejections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            state_dir, log_dir = _make_fixture(Path(tmp), slots=4, execution_allowed=True)
            with self.assertRaisesRegex(ValueError, "execution_allowed=false"):
                audit_soak_window(state_dir, log_dir, verifier_actor="app/ifuri-validator-agent")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state_dir, log_dir = _make_fixture(root, slots=4)
            target = log_dir / "real.log"
            (log_dir / "observer.log").rename(target)
            (log_dir / "observer.log").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink rejected"):
                audit_soak_window(state_dir, log_dir, verifier_actor="app/ifuri-validator-agent")
