"""Read-only registration and terminal record checks, with no fixture repositories."""

import copy
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_readiness import END, NOW, snapshot

from urireactor import registrations as reg
from urireactor.scope_readback import digest

PRIMARY, HEAD, OTHER, MERGE = (c * 40 for c in "abcd")
REPO = "private/repo"
TICKET = "ticket-123"
BRANCH = "refs/heads/ticket/123-private-subject"
TARGET = "main"
ROW = {"headSha": HEAD, "terminalSha": MERGE, "targetBranch": TARGET, "ticket": TICKET, "outcome": "merged",
       "receiptRef": "receipt:github-pr:private/repo:18", "occurredAt": "2026-07-26T14:00:00Z"}


def observation(head=HEAD, registry=None):
    return PRIMARY, TARGET, {TICKET: [(head, BRANCH)]}, [ROW] if registry is None else registry


class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.snap = snapshot()
        self.project = self.snap["projects"][0]
        self.project.update(alias=False, checkout=REPO, head=PRIMARY, registered=[{"head": HEAD, "ticket": TICKET}])
        self.snap["summary"]["registered_tickets"] = 1
        self.pin = digest(self.snap)
        # A parent process may be running a Git hook. Tests use an explicit, unredirected environment.
        env = patch.dict(os.environ, {}, clear=True)
        env.start()
        self.addCleanup(env.stop)

    def compare(self, **kw):
        args = {"workspace": Path.cwd(), "now": lambda: NOW, "expected_sha256": digest(self.snap)}
        return reg.compare(self.snap, **dict(args, **kw))

    def test_exact_record_replay_and_privacy(self):
        original = copy.deepcopy(self.snap)
        with (patch.object(reg, "_observe", return_value=observation()) as read,
              patch.object(reg, "_ancestor", side_effect=["INCLUDED", "OUTSIDE"] * 2)):
            value = self.compare()
            self.assertEqual(value, self.compare())
            self.assertEqual(read.call_count, 4)
        self.assertEqual(original, self.snap)
        self.assertEqual(value["receipt_id"], self.snap["receipt_id"])
        self.assertEqual(value["snapshot_sha256"], self.pin)
        self.assertEqual(value["bindings"], {"MATCH": 1})
        self.assertEqual(value["ancestry"], {"OUTSIDE": 1})
        self.assertEqual(value["terminals"], {"SAME_HEAD": 1})
        self.assertEqual(value["items"][0]["merge_in_primary"], "INCLUDED")
        self.assertIs(value["authority"], False)
        self.assertIs(value["execution_allowed"], False)
        for hidden in (BRANCH, "private-subject", str(Path.cwd()), "receipt:github-pr"):
            self.assertNotIn(hidden, json.dumps(value))

    def test_read_requires_pin_clock_and_unchanged_snapshot(self):
        with patch.object(reg, "_observe", return_value=observation()), patch.object(reg, "_ancestor"):
            for times in ((END, END), (NOW, END), (NOW, NOW - 1)):
                with self.subTest(times=times), self.assertRaises(ValueError):
                    self.compare(now=iter(times).__next__)
            with self.assertRaises(ValueError):
                self.compare(expected_sha256="f" * 64)
            self.snap["summary"]["registered_tickets"] = 0
            with self.assertRaises(ValueError):
                self.compare()
            with self.assertRaises(ValueError):
                self.compare(expected_sha256=self.pin)

    def test_bad_rows_cannot_supply_a_path_or_revision(self):
        for row in (None, {}, {"ticket": TICKET, "head": None}, {"ticket": None, "head": HEAD},
                    {"ticket": TICKET, "head": 10}, {"ticket": "ticket-1234/..", "head": HEAD},
                    {"ticket": TICKET, "head": "HEAD"}, {"ticket": TICKET, "head": HEAD, "branch": BRANCH}):
            self.project["registered"] = [row]
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.compare()

    def test_alias_or_other_checkout_is_never_queried(self):
        with patch.object(reg, "_observe", side_effect=AssertionError):
            for alias, checkout in ((True, REPO), (0, REPO), (False, "other/repo"), (None, None)):
                self.project.update(alias=alias, checkout=checkout)
                with self.subTest(alias=alias):
                    self.assertEqual(self.compare()["bindings"], {"CONFIRM_OWNER": 1})

    def test_no_detail_after_a_change_or_ambiguous_link(self):
        initial = observation()
        for before, after, reason in (
                (initial, observation(OTHER), "CHANGED_DURING_READ"),
                (initial, observation(registry=[]), "CHANGED_DURING_READ"),
                (initial, (OTHER, *initial[1:]), "CHANGED_DURING_READ"),
                ((OTHER, *initial[1:]), initial, "PRIMARY_CHANGED"),
                (observation(OTHER), initial, "RECHECK_REGISTRATION"),
                ((PRIMARY, TARGET, {TICKET: [None]}, [ROW]), initial, "RECHECK_REGISTRATION"),
                ((PRIMARY, TARGET, {}, [ROW]), initial, "RECHECK_REGISTRATION"),
                ((PRIMARY, TARGET, {TICKET: [(HEAD, BRANCH), None]}, [ROW]), initial, "AMBIGUOUS")):
            with (self.subTest(reason=reason), patch.object(reg, "_ancestor", return_value="INCLUDED"),
                  patch.object(reg, "_observe", side_effect=[before, after if before == initial else before])):
                result = self.compare()
                self.assertEqual(result["bindings"], {reason: 1})
                self.assertFalse(result["ancestry"] or result["terminals"])
                self.assertEqual(set(result["items"][0]), {"ticket", "head", "repo", "binding"})

    def test_repeated_input_ticket_is_never_resolved_by_order(self):
        self.project["registered"].append({"ticket": TICKET, "head": OTHER})
        self.snap["summary"]["registered_tickets"] = 2
        with patch.object(reg, "_observe", return_value=observation()):
            self.assertEqual(self.compare()["bindings"], {"AMBIGUOUS": 2})

    def test_unavailable_or_out_of_time(self):
        for exc, reason in ((ValueError(), "UNAVAILABLE"), (OSError(), "UNAVAILABLE"),
                            (TimeoutError(), "BUDGET_EXHAUSTED"),
                            (subprocess.TimeoutExpired("git", 1), "BUDGET_EXHAUSTED")):
            with self.subTest(reason=reason), patch.object(reg, "_observe", side_effect=exc):
                self.assertEqual(self.compare()["bindings"], {reason: 1})
        with (patch.object(reg.time, "monotonic", side_effect=[1, 2]),
              patch.object(reg, "_observe", side_effect=AssertionError)):
            self.assertEqual(self.compare(budget_seconds=1)["bindings"], {"BUDGET_EXHAUSTED": 1})
        with (patch.object(reg.time, "monotonic", side_effect=[1, 1, 2]),
              patch.object(reg, "_observe", return_value=observation()), patch.object(reg, "_ancestor")):
            self.assertEqual(self.compare(budget_seconds=1)["bindings"], {"BUDGET_EXHAUSTED": 1})
        for limit in (True, 0, 0.1, 301):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                self.compare(budget_seconds=limit)

    def test_git_uses_a_single_deadline_and_fixed_environment(self):
        with patch.dict(os.environ, {"GIT_DIR": "other"}), self.assertRaises(ValueError):
            self.compare()
        with (patch.object(reg.time, "monotonic", return_value=2.75),
              patch.object(subprocess, "run") as run):
            reg._git(Path.cwd(), 3, "worktree", "list", "--porcelain", "-z")
            args, kw = run.call_args
            self.assertEqual(kw["timeout"], .25)
            self.assertIn("--no-lazy-fetch", args[0])
            self.assertIn("--no-replace-objects", args[0])
            self.assertEqual(kw["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertEqual(kw["env"]["GIT_CONFIG_GLOBAL"], os.devnull)
            with self.assertRaises(TimeoutError):
                reg._git(Path.cwd(), 2.75, "unused")
            run.assert_called_once()

    def test_terminal_ancestry_needs_both_answers(self):
        for head, ancestors, expected in (
                (HEAD, [], "SAME_HEAD"), (MERGE, [], "MERGE_COMMIT"),
                (OTHER, ["INCLUDED", "OUTSIDE"], "AFTER_HEAD"), (OTHER, ["OUTSIDE", "INCLUDED"], "BEFORE_HEAD"),
                (OTHER, ["OUTSIDE", "OUTSIDE"], "OTHER_HEAD"), (OTHER, ["UNKNOWN", "UNKNOWN"], "UNKNOWN"),
                (OTHER, ["UNKNOWN", "OUTSIDE"], "UNKNOWN"), (OTHER, ["INCLUDED", "INCLUDED"], "UNKNOWN")):
            with self.subTest(expected=expected), patch.object(reg, "_ancestor", side_effect=ancestors + ["UNKNOWN"]):
                value = reg._terminal(None, 0, [ROW], REPO, TARGET, TICKET, head, PRIMARY, NOW)
                self.assertEqual(value["terminal"], expected)
                self.assertEqual(value["pull_request"], 18)
                self.assertEqual(value["merge_in_primary"], "UNKNOWN")

    def test_incomplete_or_foreign_receipts_never_yield_a_pull_request(self):
        for rows, reason in ((None, "INVALID"), ([], "NOT_OBSERVED"), ([ROW, ROW], "AMBIGUOUS"),
                             ([dict(ROW, receiptRef="receipt:github-pr:other/repo:18")], "INVALID"),
                             ([dict(ROW, receiptRef="receipt:github-pr:private/repo:018")], "INVALID"),
                             ([dict(ROW, occurredAt="2200-01-01T00:00:00Z")], "INVALID"),
                             ([dict(ROW, occurredAt="2026-07-26T14:00:00-00:00")], "INVALID"),
                             ([dict(ROW, occurredAt="2026-02-31T14:00:00Z")], "INVALID"),
                             ([dict(ROW, outcome="no-change")], "OTHER_OUTCOME_OR_TARGET"),
                             ([dict(ROW, targetBranch="other")], "OTHER_OUTCOME_OR_TARGET")):
            with self.subTest(reason=reason):
                result = reg._terminal(None, 0, rows, REPO, TARGET, TICKET, HEAD, PRIMARY, NOW)
                self.assertEqual(result, {"terminal": reason})

    def test_registry_shape_repository_and_unique_references(self):
        registry = {"schema": "new-project.terminal-receipt-registry/v1", "repositoryRef": "git@github.com:" + REPO,
                    "receipts": [ROW]}
        with patch.object(reg, "_read", return_value=registry):
            self.assertEqual(reg._registry(Path.cwd(), REPO), [ROW])
        invalid = [dict(registry, extra=True), dict(registry, schema="other"),
                   dict(registry, repositoryRef="git@github.com:someone/repo"),
                   dict(registry, repositoryRef="https://user@github.com/" + REPO),
                   dict(registry, receipts=[ROW, dict(ROW, ticket="ticket-124")])]
        for field in ROW:
            invalid.append(dict(registry, receipts=[dict(ROW, **{field: None})]))
        invalid.append(dict(registry, receipts=[dict(ROW, extra=True)]))
        for index, value in enumerate(invalid):
            with self.subTest(index=index), patch.object(reg, "_read", return_value=value):
                self.assertIsNone(reg._registry(Path.cwd(), REPO))
        with patch.object(reg, "_read", side_effect=FileNotFoundError):
            self.assertEqual(reg._registry(Path.cwd(), REPO), [])

    def test_local_input_is_bounded_and_unambiguous(self):
        with TemporaryDirectory() as path:
            source = Path(path).resolve() / "data.json"
            source.write_text(json.dumps({"a": 1}), encoding="utf-8")
            self.assertEqual(reg._read(source, 8), {"a": 1})
            with self.assertRaises(ValueError):
                reg._read(source, 7)
            link = source.with_name("link")
            link.symlink_to(source)
            with self.assertRaises(ValueError):
                reg._read(link, 100)
            source.write_text('{"a":1,"a":2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                reg._read(source, 100)

    def test_git_index_includes_competing_noncanonical_branches(self):
        root = Path.cwd()
        dest = root / ".worktrees" / "ticket-123--private-subject"
        row = f"worktree {dest}\0HEAD {HEAD}\0branch {BRANCH}\0"
        other = row.replace(str(dest), str(root / "legacy")).replace(HEAD, OTHER)
        duplicate = row + "\0" + other + "\0"
        with patch.object(reg, "_value", return_value=duplicate), patch.object(reg, "_linked", return_value=True):
            self.assertEqual(reg._index(root, 1), {TICKET: [(HEAD, BRANCH), None]})
        for variant in ("ticket/0123-copy", "ticket-123-previous", "archive/Ticket_123", "ticket123"):
            alias = row + "\0" + other.replace(BRANCH, "refs/heads/" + variant) + "\0"
            with patch.object(reg, "_value", return_value=alias), patch.object(reg, "_linked", return_value=True):
                self.assertEqual(reg._index(root, 1), {TICKET: [(HEAD, BRANCH), None]})
        for record in (row + "locked owner\0", row + "prunable\0", other, row.replace(BRANCH, BRANCH + "_")):
            with self.subTest(record=record), patch.object(reg, "_value", return_value=record + "\0"):
                self.assertEqual(reg._index(root, 1), {TICKET: [None]})
        for malformed in (row, row + "HEAD " + HEAD + "\0\0"):
            with patch.object(reg, "_value", return_value=malformed), self.assertRaises(ValueError):
                reg._index(root, 1)

    def test_links_must_point_back_to_the_same_checkout(self):
        root = Path.cwd()
        checkout = root / ".worktrees" / "ticket-123--private-subject"
        admin = root / ".git/worktrees" / "checkout"
        files = {checkout / ".git": b"gitdir: ../../.git/worktrees/checkout\n",
                 admin / "commondir": b"../..\n",
                 admin / "gitdir": b"../../../.worktrees/ticket-123--private-subject/.git\n"}
        with patch.object(reg, "_raw", side_effect=lambda path, _: files[path]):
            self.assertTrue(reg._linked(root, checkout))
            for path, target in list(files.items()):
                with self.subTest(field=path.name):
                    files[path] = b"other\n"
                    self.assertFalse(reg._linked(root, checkout))
                    files[path] = target

    def test_git_failures_preserve_uncertainty(self):
        for failed in (OSError("unavailable"), subprocess.TimeoutExpired("git", 1)):
            with patch.object(reg, "_git", side_effect=failed):
                self.assertEqual(reg._ancestor(None, 0, HEAD, PRIMARY), "UNKNOWN")
        for code, expected in ((0, "INCLUDED"), (1, "OUTSIDE"), (128, "UNKNOWN")):
            with patch.object(reg, "_git", return_value=subprocess.CompletedProcess([], code)):
                self.assertEqual(reg._ancestor(None, 0, HEAD, PRIMARY), expected)


if __name__ == "__main__":
    unittest.main()
