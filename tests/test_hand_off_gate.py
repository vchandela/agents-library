"""The hand-off gate in scripts/review-request-check.py, run the way Claude Code runs a hook.

The gate logs a "not ready" line when work that reaches the user has red or running CI, a change
request, or an unresolved review thread. Every test runs the real script with the hook input as
JSON on stdin, HOME and CC_SOCKS_DIR in temporary folders, and a stand-in `gh` first on PATH
(tests/fixtures/bin/gh) that prints an answer shaped like the real GraphQL one: the real query,
run on a real PR, returns reviewDecision, reviewThreads.nodes[].isResolved and
commits.nodes[0].commit.statusCheckRollup.state (null when a PR has no checks).
All names are placeholders.
"""

import contextlib
import importlib.util
import io
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "review-request-check.py"
FAKE_GH = ROOT / "tests" / "fixtures" / "bin"
PR7, PR8 = "https://github.com/acme/shop/pull/7", "https://github.com/acme/api/pull/8"
GOOD_REQUEST = ("[ship topic] plan v1 round 1: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds.\n"
                "Industry: two vendors require the target on every call (https://example.com/mcp-server-docs).\n"
                "Plan: https://claude.ai/code/artifact/0f3a9c2e-plan")
ART = "\nSpec: https://claude.ai/code/artifact/0f3a9c2e-spec"


def pr(ci="SUCCESS", unresolved=0, decision=None, head="h2", reviews=()):
    rollup = {"state": ci} if ci else None
    return {"pullRequest": {"reviewDecision": decision, "headRefOid": head,
                            "reviews": {"nodes": [{"author": {"login": who}, "commit": {"oid": oid}} for who, oid in reviews]},
                            "reviewThreads": {"pageInfo": {"hasNextPage": False},
                                              "nodes": [{"isResolved": False}] * unresolved + [{"isResolved": True}]},
                            "commits": {"nodes": [{"commit": {"statusCheckRollup": rollup}}]}}}


def cos(verdict, *links, needs="none"):
    return f"[cos] topic pr v1 round 2: {verdict}; heads {' '.join(links)}; needs user: {needs}"


class Rig:
    """A temporary HOME, socket folder and gh answer for one gate run."""

    def __init__(self, answers=None, coordinator=("uds:{socks}/42.sock", "admin"), live=True):
        self.tmp = tempfile.TemporaryDirectory()
        self.socks = tempfile.mkdtemp(dir="/tmp")  # a short path: Unix socket paths are limited to about 100 characters
        self.home = Path(self.tmp.name)
        self.keep = []
        if coordinator:
            (self.home / ".claude" / "cos").mkdir(parents=True)
            address, name = coordinator
            (self.home / ".claude" / "cos" / "coordinator").write_text(address.format(socks=self.socks) + "\n" + name + "\n")
        if live:
            server = socket.socket(socket.AF_UNIX)
            server.bind(f"{self.socks}/42.sock")
            self.keep.append(server)
        answer = {f"p{i}": a for i, a in enumerate(answers or [])}
        self.answer = self.home / "answer.json"
        self.answer.write_text(json.dumps({"data": answer}))
        self.calls = self.home / "calls.txt"
        self.calls.touch()

    def env(self, **extra):
        return {"HOME": str(self.home), "CC_SOCKS_DIR": self.socks, "PATH": f"{FAKE_GH}:/usr/bin:/bin",
                "GH_ANSWER": str(self.answer), "GH_CALLS": str(self.calls), **extra}

    def run(self, event, **extra):
        started = time.monotonic()
        done = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True,
                              capture_output=True, env=self.env(**extra))
        self.seconds = time.monotonic() - started
        return done.returncode, done.stderr

    def log(self):
        path = self.home / ".claude" / "logs" / "handoff-gate.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def gh_calls(self):
        return len(self.calls.read_text().splitlines())

    def close(self):
        for server in self.keep:
            server.close()
        self.tmp.cleanup()


def send(to, message):
    return {"hook_event_name": "PreToolUse", "tool_name": "SendMessage", "session_id": "s1",
            "tool_input": {"to": to, "message": message}}


def stop(text, active=False):
    return {"hook_event_name": "Stop", "session_id": "s1", "last_assistant_message": text, "stop_hook_active": active}


class GateTest(unittest.TestCase):
    def rig(self, *args, **kw):
        rig = Rig(*args, **kw)
        self.addCleanup(rig.close)
        return rig


class WhatIsAHandOff(GateTest):
    def test_a_review_request_to_the_reviewer_with_a_pending_link_passes_untouched(self):
        rig = self.rig([pr("PENDING")])
        self.assertEqual(rig.run(send("review ag-k8s", f"{GOOD_REQUEST}\n{PR7}"))[0], 0)
        self.assertEqual(rig.log(), [])
        self.assertEqual(rig.gh_calls(), 0)

    def test_a_status_line_to_the_coordinator_while_ci_is_red_passes_untouched(self):
        rig = self.rig([pr("FAILURE")])
        self.assertEqual(rig.run(send("admin", cos("changes", PR7)))[0], 0)
        self.assertEqual(rig.log(), [])

    def test_an_approve_line_to_the_coordinator_is_checked_by_name_and_by_address(self):
        for to in ("admin", "uds:{socks}/42.sock"):
            with self.subTest(to=to):
                rig = self.rig([pr("PENDING")])
                code, _ = rig.run(send(to.format(socks=rig.socks), cos("approve", PR7)))
                self.assertEqual(code, 2)
                self.assertEqual([(e["pr"], e["verdict"]) for e in rig.log()], [("acme/shop#7", "not ready")])

    def test_a_line_that_asks_the_user_to_review_counts_as_ready_for_them(self):
        rig = self.rig([pr("PENDING")])
        rig.run(send("admin", cos("changes", PR7, needs="review the PRs")))
        self.assertEqual([e["verdict"] for e in rig.log()], ["not ready"])

    def test_the_pr_is_found_in_the_heads_form_as_well_as_a_link(self):
        rig = self.rig([pr("PENDING")])
        rig.run(send("admin", cos("approve", "acme/shop#7@abc1234")))
        self.assertEqual([e["pr"] for e in rig.log()], ["acme/shop#7"])

    def test_the_documented_line_that_asks_the_user_to_review_is_checked(self):
        rig = self.rig([pr("PENDING")])
        code, _ = rig.run(send("admin", "[cos] topic pr: please review and merge; heads acme/shop#7@abc1234"))
        self.assertEqual(code, 2)
        self.assertEqual([(e["pr"], e["verdict"]) for e in rig.log()], [("acme/shop#7", "not ready")])

    def test_the_documented_line_that_asks_the_user_to_merge_a_ready_pr_passes(self):
        rig = self.rig([pr()])
        code, _ = rig.run(send("admin", f"[cos] topic pr: merge the stack, bottom first; heads {PR7}"))
        self.assertEqual(code, 0)
        self.assertEqual([e["verdict"] for e in rig.log()], ["ready"])

    def test_a_documented_line_that_asks_no_review_or_merge_passes_untouched(self):
        for ask in ("GO for one experiment run", "blocked: the review bot is down"):
            with self.subTest(ask=ask):
                rig = self.rig([pr("FAILURE")])
                self.assertEqual(rig.run(send("admin", f"[cos] topic pr: {ask}; heads acme/shop#7@abc1234"))[0], 0)
                self.assertEqual(rig.log(), [])

    def test_a_documented_line_that_names_no_pr_passes_untouched(self):
        rig = self.rig([])
        self.assertEqual(rig.run(send("admin", "[cos] topic plan: please review the plan doc"))[0], 0)
        self.assertEqual(rig.log(), [])

    def test_a_send_to_anyone_else_passes_untouched(self):
        rig = self.rig([pr("PENDING")])
        rig.run(send("someone-else", cos("approve", PR7)))
        self.assertEqual(rig.log(), [])


class WhatMakesAPrNotReady(GateTest):
    def verdicts(self, *answers, message=None):
        rig = self.rig(list(answers))
        links = [PR7, PR8][:len(answers)]
        rig.run(send("admin", message or cos("approve", *links)))
        return [(e["pr"], e["verdict"], e.get("reasons")) for e in rig.log()]

    def test_green_ci_with_no_open_thread_is_ready(self):
        self.assertEqual(self.verdicts(pr("SUCCESS")), [("acme/shop#7", "ready", [])])

    def test_ci_that_is_failing_or_still_running_is_not_ready(self):
        for state in ("FAILURE", "ERROR", "PENDING"):
            with self.subTest(state=state):
                self.assertEqual(self.verdicts(pr(state)), [("acme/shop#7", "not ready", [f"CI {state}"])])

    def test_a_pr_with_no_checks_at_all_is_ready_because_nothing_is_red_or_running(self):
        self.assertEqual(self.verdicts(pr(None)), [("acme/shop#7", "ready", [])])

    def test_any_unresolved_thread_makes_it_not_ready_whoever_wrote_it(self):
        self.assertEqual(self.verdicts(pr("SUCCESS", unresolved=2)),
                         [("acme/shop#7", "not ready", ["2 unresolved review threads"])])

    def test_a_change_request_makes_it_not_ready(self):
        self.assertEqual(self.verdicts(pr("SUCCESS", decision="CHANGES_REQUESTED")),
                         [("acme/shop#7", "not ready", ["changes requested"])])

    def test_two_links_in_two_repos_make_one_call_and_one_line_each_and_name_only_the_one_not_ready(self):
        rig = self.rig([pr("SUCCESS"), pr("FAILURE")])
        rig.run(send("admin", cos("approve", PR7, PR8)))
        self.assertEqual(rig.gh_calls(), 1)
        self.assertEqual([(e["pr"], e["verdict"]) for e in rig.log()],
                         [("acme/shop#7", "ready"), ("acme/api#8", "not ready")])

    def test_one_prs_open_thread_does_not_leak_into_the_next_green_pr(self):
        """Found by running the gate on two real PRs: both were green, only the first had an open thread."""
        rig = self.rig([pr("SUCCESS", unresolved=1), pr("SUCCESS")])
        rig.run(send("admin", cos("approve", PR7, PR8)))
        self.assertEqual([(e["pr"], e["verdict"], e["reasons"]) for e in rig.log()],
                         [("acme/shop#7", "not ready", ["1 unresolved review thread"]), ("acme/api#8", "ready", [])])


class TheFinalReply(GateTest):
    def test_a_final_reply_that_only_mentions_a_red_pr_is_logged_and_not_refused(self):
        rig = self.rig([pr("FAILURE")])
        code, _ = rig.run(stop(f"Done. {PR7}"))
        self.assertEqual(code, 0)
        self.assertEqual([(e["event"], e["verdict"]) for e in rig.log()], [("Stop", "not ready")])

    def test_a_stop_event_that_is_already_continuing_still_logs_once_and_exits_zero(self):
        rig = self.rig([pr("FAILURE")])
        self.assertEqual(rig.run(stop(f"Done. {PR7}", active=True))[0], 0)
        self.assertEqual(len(rig.log()), 1)

    def test_a_final_reply_with_no_link_logs_nothing(self):
        rig = self.rig([])
        rig.run(stop("All done, nothing to review."))
        self.assertEqual(rig.log(), [])


class AFinalReplyThatCallsAPrReady(GateTest):
    """A reply that tells the user a PR is ready goes back to the agent when it is not.

    Built from a real moment (14 Dec 2026 review): a thread told the user a PR was ready and
    "the bot has not reviewed it at all"; the bot then posted two warnings, and the user asked
    how many times he would have to say it.
    """

    def bots(self, rig, mapping):
        (rig.home / ".claude").mkdir(exist_ok=True)
        (rig.home / ".claude" / "review-bots.json").write_text(json.dumps(mapping))

    def test_ready_with_an_open_thread_is_sent_back_with_the_reason(self):
        rig = self.rig([pr("SUCCESS", unresolved=1)])
        code, err = rig.run(stop(f"{PR7} is ready for your review and merge."))
        self.assertEqual(code, 2)
        self.assertIn("1 unresolved review thread", err)

    def test_merge_about_something_other_than_the_pr_is_not_a_claim(self):
        rig = self.rig([pr("SUCCESS", unresolved=1)])
        self.assertEqual(rig.run(stop(f"Tag Thomas on {PR7}. Separately, merge the 6 related memory pairs."))[0], 0)

    def test_calling_it_safe_to_merge_is_a_claim(self):
        rig = self.rig([pr("SUCCESS", unresolved=1)])
        self.assertEqual(rig.run(stop(f"{PR7} is safe to merge."))[0], 2)

    def test_saying_it_is_not_ready_passes(self):
        rig = self.rig([pr("SUCCESS", unresolved=1)])
        self.assertEqual(rig.run(stop(f"{PR7} is not ready yet: one thread is open."))[0], 0)

    def test_the_turn_the_hook_already_sent_back_is_not_sent_back_again(self):
        rig = self.rig([pr("SUCCESS", unresolved=1)])
        self.assertEqual(rig.run(stop(f"{PR7} is ready.", active=True))[0], 0)

    def test_a_pr_that_could_not_be_checked_does_not_trap_the_turn(self):
        rig = self.rig([pr("SUCCESS")])
        self.assertEqual(rig.run(stop(f"{PR7} is ready."), GH_FAIL="1")[0], 0)
        self.assertEqual([e["verdict"] for e in rig.log()], ["unchecked"])

    def test_a_bot_that_reviewed_only_an_older_commit_leaves_it_not_ready(self):
        rig = self.rig([pr("SUCCESS", head="h2", reviews=[("bot1", "h1")])])
        self.bots(rig, {"acme/shop": ["bot1"]})
        code, err = rig.run(stop(f"{PR7} is ready, 0 open threads."))
        self.assertEqual(code, 2)
        self.assertIn("review bot bot1 has not reviewed head h2", err)

    def test_a_reply_that_says_the_bot_has_not_reviewed_the_head_passes(self):
        """The bot reruns only when asked, so nobody waits for it; the user just needs to be told."""
        rig = self.rig([pr("SUCCESS", head="h2", reviews=[("bot1", "h1")])])
        self.bots(rig, {"acme/shop": ["bot1"]})
        self.assertEqual(rig.run(stop(f"{PR7} is ready. The bot last reviewed h1, not the head."))[0], 0)

    def test_naming_the_bot_does_not_excuse_an_open_thread(self):
        rig = self.rig([pr("SUCCESS", unresolved=1, head="h2", reviews=[("bot1", "h1")])])
        self.bots(rig, {"acme/shop": ["bot1"]})
        code, err = rig.run(stop(f"{PR7} is ready. The bot last reviewed h1."))
        self.assertEqual(code, 2)
        self.assertIn("1 unresolved review thread", err)
        self.assertNotIn("review bot", err)

    def test_a_bot_that_reviewed_the_head_lets_it_through(self):
        rig = self.rig([pr("SUCCESS", head="h2", reviews=[("bot1", "h1"), ("bot1", "h2")])])
        self.bots(rig, {"acme/shop": ["bot1"]})
        self.assertEqual(rig.run(stop(f"{PR7} is ready."))[0], 0)

    def test_a_repo_with_no_bot_listed_needs_no_bot_review(self):
        rig = self.rig([pr("SUCCESS")])
        self.bots(rig, {"acme/other": ["bot1"]})
        self.assertEqual(rig.run(stop(f"{PR7} is ready."))[0], 0)


class WhenItCannotCheck(GateTest):
    def test_a_stale_coordinator_file_logs_unchecked_and_asks_gh_nothing(self):
        rig = self.rig([pr("FAILURE")], live=False)
        self.assertEqual(rig.run(send("admin", cos("approve", PR7)))[0], 0)
        self.assertEqual([e["verdict"] for e in rig.log()], ["unchecked"])
        self.assertIn("socket", rig.log()[0]["reasons"][0])
        self.assertEqual(rig.gh_calls(), 0)

    def test_a_stale_file_does_not_stop_a_review_request_to_the_reviewer(self):
        rig = self.rig([pr("FAILURE")], live=False)
        self.assertEqual(rig.run(send("review ag-k8s", f"{GOOD_REQUEST}\n{PR7}"))[0], 0)
        self.assertEqual(rig.log(), [])

    def test_a_gh_call_that_takes_too_long_logs_unchecked_within_six_seconds_and_refuses_the_send(self):
        rig = self.rig([pr("SUCCESS")])
        code, _ = rig.run(send("admin", cos("approve", PR7)), GH_SLEEP="10")
        self.assertEqual(code, 2)
        self.assertLess(rig.seconds, 6)
        self.assertEqual([e["verdict"] for e in rig.log()], ["unchecked"])

    def test_a_gh_call_that_fails_logs_unchecked_with_the_error(self):
        rig = self.rig([pr("SUCCESS")])
        rig.run(send("admin", cos("approve", PR7)), GH_FAIL="1")
        self.assertEqual([e["verdict"] for e in rig.log()], ["unchecked"])
        self.assertIn("Bad credentials", rig.log()[0]["reasons"][0])


class TodaysReviewRequestCheck(GateTest):
    """The check this script already did, unchanged."""

    def test_a_ship_review_request_with_no_principles_check_is_refused(self):
        rig = self.rig([])
        code, err = rig.run(send("review ag-k8s", "[ship topic] plan v1 round 1: review request\nplease look"))
        self.assertEqual(code, 2)
        self.assertIn("Principles check", err)

    def test_one_with_a_principles_check_and_a_citation_passes(self):
        self.assertEqual(self.rig([]).run(send("review ag-k8s", GOOD_REQUEST))[0], 0)

    def test_any_other_message_passes(self):
        self.assertEqual(self.rig([]).run(send("anyone", "hello"))[0], 0)


class IndustryLine(GateTest):
    """A spec, plan or design review request carries an Industry line with an outside link (core rule 10)."""

    NO_INDUSTRY = "[ship topic] spec v1 round 1: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds."

    def test_a_spec_request_with_no_industry_line_is_refused(self):
        code, err = self.rig([]).run(send("review ag-k8s", self.NO_INDUSTRY))
        self.assertEqual(code, 2)
        self.assertIn("Industry", err)

    def test_an_industry_line_with_no_link_is_refused(self):
        code, _ = self.rig([]).run(send("review ag-k8s", self.NO_INDUSTRY + "\nIndustry: most vendors do this."))
        self.assertEqual(code, 2)

    def test_an_industry_line_with_a_link_passes(self):
        msg = self.NO_INDUSTRY + "\nIndustry: two vendors require it (https://example.com/docs)." + ART
        self.assertEqual(self.rig([]).run(send("review ag-k8s", msg))[0], 0)

    def test_a_spec_request_with_a_local_path_and_no_artifact_link_is_refused(self):
        msg = (self.NO_INDUSTRY + "\nIndustry: two vendors require it (https://example.com/docs)."
               "\nSpec: ~/.claude/flows/artm-2197/spec.md")
        code, err = self.rig([]).run(send("review size check", msg))
        self.assertEqual(code, 2)
        self.assertIn("artifact link", err)

    def test_a_pr_review_request_needs_no_artifact_link(self):
        msg = "[ship topic] PR round 2: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds."
        self.assertEqual(self.rig([]).run(send("review ag-k8s", msg))[0], 0)


class LocalDocInReply(GateTest):
    """A final reply hands a spec or plan over as an artifact link, never a local path (code-ship step 5)."""

    def test_a_reply_naming_a_local_plan_file_goes_back_once(self):
        code, err = self.rig([]).run(stop("The plan is approved: ~/.claude/flows/artm-2197/plan.md. Can you look?"))
        self.assertEqual(code, 2)
        self.assertIn("plan.md", err)

    def test_a_scratchpad_spec_path_goes_back_too(self):
        text = "Spec: /private/tmp/claude-502/x/abc/scratchpad/artm2199-spec.md"
        self.assertEqual(self.rig([]).run(stop(text))[0], 2)

    def test_the_same_reply_with_the_artifact_link_passes(self):
        text = "Plan: https://claude.ai/code/artifact/0f3a9c2e (source ~/.claude/flows/artm-2197/plan.md)"
        self.assertEqual(self.rig([]).run(stop(text))[0], 0)

    def test_the_turn_the_hook_already_sent_back_passes(self):
        self.assertEqual(self.rig([]).run(stop("~/.claude/flows/x/plan.md", active=True))[0], 0)

    def test_a_local_file_that_is_not_a_spec_or_plan_passes(self):
        self.assertEqual(self.rig([]).run(stop("Notes in ~/.claude/flows/x/pre-sync-lists.md"))[0], 0)

    def test_a_pr_review_request_needs_no_industry_line(self):
        msg = "[ship topic] PR round 2: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds."
        self.assertEqual(self.rig([]).run(send("review ag-k8s", msg))[0], 0)


    def test_a_topic_that_contains_plan_at_the_pr_stage_needs_no_industry_line(self):
        msg = "[ship billing-plan] PR v1 round 1: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds."
        self.assertEqual(self.rig([]).run(send("review ag-k8s", msg))[0], 0)

    def test_a_plan_stage_request_is_still_found_after_the_bracket(self):
        msg = "[ship billing] Plan v2 round 1: review request\nPrinciples check:\n- reuse: scripts/lint-skills.py:27 holds."
        self.assertEqual(self.rig([]).run(send("review ag-k8s", msg))[0], 2)


class TheLog(GateTest):
    def test_two_processes_appending_200_lines_each_leave_400_whole_json_lines(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        code = ("import importlib.util, sys\n"
                f"s = importlib.util.spec_from_file_location('gate', {str(SCRIPT)!r})\n"
                "m = importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
                "for i in range(200): m.append_log({'pr': 'acme/shop#7', 'verdict': 'ready', 'i': i, 'who': sys.argv[1], 'pad': 'x' * 300})\n")
        procs = [subprocess.Popen([sys.executable, "-c", code, who], env={"HOME": tmp.name, "PATH": "/usr/bin:/bin"}) for who in "ab"]
        for proc in procs:
            self.assertEqual(proc.wait(), 0)
        lines = (Path(tmp.name) / ".claude" / "logs" / "handoff-gate.jsonl").read_text().splitlines()
        self.assertEqual(len(lines), 400)
        self.assertEqual(sum(1 for line in lines if json.loads(line)["who"] == "a"), 200)


class InRefuseMode(GateTest):
    """MODE is "refuse" since 14 Dec 2026: the gate refuses a not-ready send to the coordinator."""

    def gate(self):
        spec = importlib.util.spec_from_file_location("review_request_check", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.MODE = "refuse"
        return module

    def run_in_process(self, rig, event):
        with mock.patch.dict(os.environ, rig.env()), mock.patch("pathlib.Path.home", return_value=rig.home), \
                contextlib.redirect_stderr(io.StringIO()):
            return self.gate().hand_off_gate(event)

    def test_a_not_ready_approve_line_is_refused(self):
        rig = self.rig([pr("PENDING")])
        self.assertEqual(self.run_in_process(rig, send("admin", cos("approve", PR7))), 2)

    def test_a_ready_approve_line_passes(self):
        rig = self.rig([pr("SUCCESS")])
        self.assertEqual(self.run_in_process(rig, send("admin", cos("approve", PR7))), 0)

    def test_an_unchecked_approve_line_is_refused_too(self):
        rig = self.rig([pr("SUCCESS")])
        with mock.patch.dict(os.environ, {"GH_FAIL": "1"}):
            self.assertEqual(self.run_in_process(rig, send("admin", cos("approve", PR7))), 2)

    def test_a_final_reply_that_claims_nothing_is_not_refused(self):
        rig = self.rig([pr("FAILURE")])
        self.assertEqual(self.run_in_process(rig, stop(f"Done. {PR7}")), 0)


if __name__ == "__main__":
    unittest.main()
