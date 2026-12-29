# SPDX-License-Identifier: Apache-2.0
"""Feed the adapter a report made by the real NXDO code, not one built here.

``tests/fixtures/nxdo-intent-risk-v0.2.json`` is a byte-identical copy of the vector
in ``semcod/nxdo``, where a test rebuilds it from the producer code. All values
are fictional.
"""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from typing import Any

from urireactor.nxdo_plan_adapter import qualify_nxdo_intent_risk_plan

VECTOR = Path(__file__).parent / "fixtures" / "nxdo-intent-risk-v0.2.json"


class NxdoNativeVectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.report: dict[str, Any] = json.loads(VECTOR.read_text(encoding="utf-8"))

    def _qualify(self, report: dict[str, Any], **overrides: str) -> dict[str, Any]:
        arguments = {
            "repository": "semcod/demo",
            "observed_at": "2026-12-29T22:00:00Z",
            "now_utc": "2026-12-29T22:05:00Z",
            **overrides,
        }
        return qualify_nxdo_intent_risk_plan(
            intent_risk_report=report,
            grant_ref="urn:example:grant:1",
            snapshot_digest="sha256:" + "a" * 64,
            strategy_digest="sha256:" + "b" * 64,
            policy_digest="sha256:" + "c" * 64,
            **arguments,
        )

    def test_native_report_qualifies(self) -> None:
        result = self._qualify(self.report)
        self.assertEqual(result["status"], "QUALIFIED", result["findings"])

    def test_other_time_or_repository_is_held(self) -> None:
        cases = {
            "observed_at_mismatch": {"observed_at": "2026-12-29T22:04:00Z"},
            "repository_mismatch": {"repository": "semcod/other"},
            "stale_report": {"now_utc": "2027-01-28T22:00:00Z"},
        }
        for finding, overrides in cases.items():
            with self.subTest(finding=finding):
                result = self._qualify(self.report, **overrides)
                self.assertEqual(result["status"], "HOLD")
                self.assertIn(finding, result["findings"])

    def test_every_digest_bound_field_is_checked(self) -> None:
        unbound = {"report_digest", "authority", "mutates_tickets", "mutates_owners"}
        for field in sorted(set(self.report) - unbound):
            with self.subTest(field=field):
                changed = copy.deepcopy(self.report)
                del changed[field]
                self.assertEqual(self._qualify(changed)["status"], "HOLD")


if __name__ == "__main__":
    unittest.main()
