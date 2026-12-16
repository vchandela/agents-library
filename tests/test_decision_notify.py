"""scripts/decision-notify.py, run the way Claude Code runs a Stop hook.

A reply that asks the user something sends one desktop notification; any other reply sends nothing.
The notifier is replaced by a stand-in `osascript` that records its arguments. All names are placeholders.
"""

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "decision-notify.py"


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.calls = self.home / "calls.txt"
        fake = self.bin / "osascript"
        fake.write_text(f"#!/bin/sh\necho \"$@\" >> {self.calls}\n")
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)

    def stop(self, reply):
        event = {"hook_event_name": "Stop", "session_id": "s1", "last_assistant_message": reply}
        env = {"HOME": str(self.home), "PATH": f"{self.bin}:/usr/bin:/bin"}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True,
                           capture_output=True, env=env)
        sent = self.calls.read_text().strip().splitlines() if self.calls.exists() else []
        log = self.home / ".claude" / "logs" / "decision-notify.jsonl"
        rows = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return p.returncode, sent, rows


class DecisionNotify(unittest.TestCase):
    def test_a_waiting_on_you_list_notifies(self):
        code, sent, rows = Rig().stop("The PR is green.\n\n**Waiting on you**\n1. Merge #12?")
        self.assertEqual((code, len(sent)), (0, 1))
        self.assertEqual(rows[0]["matched"], "tag")

    def test_ready_for_your_review_notifies(self):
        self.assertEqual(len(Rig().stop("#12 is ready for your review.")[1]), 1)

    def test_a_status_reply_sends_nothing(self):
        code, sent, rows = Rig().stop("The suite is running; I'll fix the bot's two threads next.")
        self.assertEqual((code, sent, rows), (0, [], []))

    def test_a_missed_phrase_notifies_and_is_logged_as_a_safety_net_catch(self):
        code, sent, rows = Rig().stop("#2443 is still waiting for you to re-queue it.")
        self.assertEqual(len(sent), 1)
        self.assertEqual(rows[0]["matched"], "safety net")

    def test_a_question_at_the_end_notifies(self):
        self.assertEqual(len(Rig().stop("Two routes exist. Do we keep the pragmatic one?")[1]), 1)

    def test_a_question_inside_the_reply_but_not_at_the_end_sends_nothing(self):
        self.assertEqual(Rig().stop("Why did it fail? The cache key was stale. Fixed in abc123.")[1], [])

    def test_a_negated_tag_sends_nothing(self):
        # 16 Dec 2026: "Nothing needs you right now." pinged the user twice.
        for reply in ("Nothing needs you right now. The check is green.",
                      "No one is waiting on you; the thread fixes it.",
                      "This does not need you."):
            self.assertEqual(Rig().stop(reply)[1], [], reply)

    def test_a_real_list_after_a_negated_line_still_notifies(self):
        reply = "Nothing needs you for the deploy.\n\n**Waiting on you**\n1. Merge #12?"
        self.assertEqual(len(Rig().stop(reply)[1]), 1)


    def test_an_empty_waiting_on_you_list_sends_nothing(self):
        # 16 Dec 2026: a second brain reply ended "**Waiting on you**\n1. Nothing right now." and pinged.
        for reply in ("Notes written.\n\n**Waiting on you**\n1. Nothing right now.",
                      "Done.\n\nWaiting on you: none.",
                      "Done.\n\n## Waiting on you\n- Nothing."):
            self.assertEqual(Rig().stop(reply)[1], [], reply)

    def test_a_reminder_of_an_earlier_ask_sends_nothing(self):
        # 16 Dec 2026: a peer-woken turn ended "I'm waiting on your answers to questions 1 to 6 above."
        # and pinged again for an ask already sent. A new ask carries the "Waiting on you" list.
        self.assertEqual(Rig().stop("Nothing changes. I'm waiting on your answers to questions 1 to 6 above.")[1], [])

if __name__ == "__main__":
    unittest.main()
