"""skills/merge-risk/scripts/merge-risk.py, run as a thread runs it at a hand-off and as the coordinator runs the
outcome check.

`record` reads one PR from GitHub, applies the always-human rules from
~/.claude/merge-risk-gates.json, turns the model's five verdicts into a grade with Warp's weights,
and appends one line to ~/.claude/logs/merge-risk.jsonl. `outcomes` reads that log and, in one
GraphQL call, looks for what happened to each merged PR afterwards. Every test runs the real script
with HOME in a temporary folder and the stand-in `gh` (tests/fixtures/bin/gh) printing an answer
shaped like the real GraphQL one. All names are placeholders.
"""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "merge-risk" / "scripts" / "merge-risk.py"
FAKE_GH = ROOT / "tests" / "fixtures" / "bin"
GATES = {"acme/shop": {"always_human": [r"^deploy/", r"^db/schema\.py$"], "max_lines": 1000, "max_files": 100}}
CALM = "alignment=good,impact=small,verification=good,rollback=low,errors=na"


def pr_answer(paths, additions=10, deletions=2, head="abc1234def"):
    return {"data": {"repository": {"pullRequest": {
        "headRefOid": head, "additions": additions, "deletions": deletions, "changedFiles": len(paths),
        "files": {"nodes": [{"path": p} for p in paths]}}}}}


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / ".claude").mkdir()
        (self.home / ".claude" / "merge-risk-gates.json").write_text(json.dumps(GATES))
        self.answer = self.home / "answer.json"
        self.calls = self.home / "calls.txt"

    def run(self, *args, answer=None):
        if answer is not None:
            self.answer.write_text(json.dumps(answer))
        env = {**os.environ, "HOME": str(self.home), "PATH": f"{FAKE_GH}:{os.environ['PATH']}",
               "GH_ANSWER": str(self.answer), "GH_CALLS": str(self.calls)}
        p = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr

    def log(self):
        path = self.home / ".claude" / "logs" / "merge-risk.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


class ARecordedPr(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()

    def test_a_calm_pr_off_every_gate_path_is_low_and_logged_with_its_head(self):
        code, out = self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", "A two-file view change with tests.",
                                 answer=pr_answer(["app/views.py", "tests/test_views.py"]))
        self.assertEqual(code, 0, out)
        self.assertIn("merge risk: low", out)
        (row,) = self.rig.log()
        self.assertEqual((row["repo"], row["pr"], row["head"], row["grade"], row["gates"], row["mode"]),
                         ("acme/shop", 7, "abc1234def", "low", [], "log"))

    def test_a_pr_touching_an_always_human_path_names_the_gate_whatever_the_verdicts(self):
        _, out = self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", "A two-file view change with tests.",
                              answer=pr_answer(["app/views.py", "deploy/main.tf"]))
        (row,) = self.rig.log()
        self.assertEqual(row["gates"], ["path deploy/main.tf matches ^deploy/"])
        self.assertFalse(row["eligible"])
        self.assertIn("always yours", out)

    def test_a_pr_over_the_line_cap_is_not_eligible(self):
        self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", "A two-file view change with tests.",
                     answer=pr_answer(["app/views.py"], additions=900, deletions=200))
        (row,) = self.rig.log()
        self.assertEqual(row["gates"], ["1100 lines changed, over 1000"])

    def test_the_grade_uses_warps_weights_so_two_heavy_axes_at_decent_make_it_medium(self):
        # impact medium (2 x 2.0) and verification decent (2 x 2.0), the rest 1: 11.5 / 7.5 = 1.53.
        self.rig.run("record", "acme/shop", "7", "--verdicts",
                     "alignment=good,impact=medium,verification=decent,rollback=low,errors=good", "--reason", "r",
                     answer=pr_answer(["app/views.py"]))
        (row,) = self.rig.log()
        self.assertEqual((row["grade"], row["score"]), ("medium", 1.53))

    def test_a_poor_verification_and_a_one_way_door_make_it_high(self):
        self.rig.run("record", "acme/shop", "7", "--verdicts",
                     "alignment=good,impact=medium,verification=poor,rollback=high,errors=decent", "--reason", "r",
                     answer=pr_answer(["app/views.py"]))
        self.assertEqual(self.rig.log()[0]["grade"], "high")

    def test_a_missing_or_unknown_verdict_is_refused_and_nothing_is_logged(self):
        code, out = self.rig.run("record", "acme/shop", "7", "--verdicts", "alignment=good,impact=tiny", "--reason", "r",
                                 answer=pr_answer(["app/views.py"]))
        self.assertEqual(code, 1)
        self.assertIn("verdicts", out)
        self.assertEqual(self.rig.log(), [])

    def test_a_repo_with_no_gate_entry_is_still_graded_and_says_it_has_no_rules(self):
        _, out = self.rig.run("record", "acme/other", "3", "--verdicts", CALM, "--reason", "A two-file view change with tests.", answer=pr_answer(["a.py"]))
        self.assertEqual(self.rig.log()[0]["gates"], [])
        self.assertIn("no always-human rules", out)


def outcome_answer(merged_at="2026-11-01T10:00:00Z", reviews=(), later=()):
    return {"data": {
        "p0": {"pullRequest": {"state": "MERGED", "mergedAt": merged_at,
                               "reviews": {"nodes": [{"state": s, "author": {"login": who}} for who, s in reviews]}}},
        "s0": {"nodes": [{"number": n, "title": t, "mergedAt": m} for n, t, m in later]}}}


def load_module():
    spec = importlib.util.spec_from_file_location("merge_risk", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ThePrDescription(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.mr = load_module()

    def test_record_edits_the_pr_description_after_reading_it(self):
        self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", "A view change with tests.",
                     answer=pr_answer(["app/views.py"]))
        self.assertEqual(self.rig.calls.read_text().splitlines(), ["api graphql", "api -X"])

    def test_a_record_with_no_reason_is_refused_before_anything_is_read(self):
        code, out = self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", " ",
                                 answer=pr_answer(["app/views.py"]))
        self.assertEqual(code, 1)
        self.assertIn("--reason", out)
        self.assertFalse(self.rig.calls.exists())

    def test_the_section_carries_the_grade_the_reason_the_verdicts_the_rules_and_the_head(self):
        block = self.mr.section("low", "A view change with tests.", self.mr.parse_verdicts(CALM),
                                [], "abc1234def")
        self.assertIn("### Merge risk: low (log only)", block)
        self.assertIn("A view change with tests.", block)
        self.assertIn("error detection n/a", block)
        self.assertIn("Always-human rules: none fired.", block)
        self.assertIn("`abc1234de`", block)

    def test_a_second_run_replaces_the_section_and_keeps_the_rest_of_the_body(self):
        first = self.mr.with_section("## What\nIt lists.", "<!-- merge-risk -->old<!-- /merge-risk -->")
        second = self.mr.with_section(first, "<!-- merge-risk -->new<!-- /merge-risk -->")
        self.assertEqual(second, "## What\nIt lists.\n\n<!-- merge-risk -->new<!-- /merge-risk -->\n")


class TheOutcomeCheck(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()
        self.rig.run("record", "acme/shop", "7", "--verdicts", CALM, "--reason", "A two-file view change with tests.", answer=pr_answer(["app/views.py"]))

    def test_a_low_pr_merged_long_ago_with_no_revert_counts_toward_the_bar(self):
        code, out = self.rig.run("outcomes", answer=outcome_answer())
        self.assertEqual(code, 0, out)
        self.assertIn("1 low PRs settled, 0 misses", out)
        self.assertIn("bar not met (1 of 100)", out)

    def test_a_revert_within_14_days_is_a_miss_with_its_pr(self):
        _, out = self.rig.run("outcomes", answer=outcome_answer(
            later=[(9, 'Revert "views: faster list" (#7)', "2026-11-03T10:00:00Z")]))
        self.assertIn("1 low PRs settled, 1 misses", out)
        self.assertIn("acme/shop#7 reverted by #9", out)

    def test_a_change_request_from_a_person_is_a_miss(self):
        _, out = self.rig.run("outcomes", answer=outcome_answer(reviews=[("owner", "CHANGES_REQUESTED")]))
        self.assertIn("acme/shop#7 changes requested by owner", out)

    def test_a_fix_pr_naming_it_is_listed_to_check_not_counted(self):
        _, out = self.rig.run("outcomes", answer=outcome_answer(
            later=[(10, "views: fix the empty list after #7", "2026-11-05T10:00:00Z")]))
        self.assertIn("0 misses", out)
        self.assertIn("to check: acme/shop#7 named by fix #10", out)

    def test_a_pr_merged_under_14_days_ago_is_not_settled_yet(self):
        _, out = self.rig.run("outcomes", answer=outcome_answer(merged_at="2999-01-01T00:00:00Z"))
        self.assertIn("0 low PRs settled", out)
        self.assertIn("1 waiting", out)


if __name__ == "__main__":
    unittest.main()
