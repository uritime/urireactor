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
        self.assertEqual(len(ops), 8)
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


if __name__ == "__main__":
    unittest.main()
