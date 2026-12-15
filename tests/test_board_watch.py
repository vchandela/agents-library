"""skills/chief-of-staff/scripts/board-watch, run against stand-in gh and acli commands.

The first run records a fingerprint for every watched PR and ticket and reports nothing. A later
run prints one line per item whose fingerprint moved (a new comment, a status change, a merge), and
nothing when nothing moved. All names are placeholders.
"""

import json
import os
import stat
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "chief-of-staff" / "scripts" / "board-watch"

FAKE_GH = textwrap.dedent("""\
    #!/usr/bin/env python3
    import json, os, sys
    pr = json.load(open(os.environ["FAKE_PR"]))
    print(json.dumps({"data": {"repository": {"pullRequest": pr}}}))
""")
FAKE_ACLI = textwrap.dedent("""\
    #!/usr/bin/env python3
    import json, os
    print(open(os.environ["FAKE_TICKET"]).read())
""")


def pr(state="OPEN", comments=1, unresolved=0, ci="SUCCESS", bot_comments=0):
    nodes = ([{"author": {"login": "pat"}, "createdAt": f"2026-12-15T0{i}:00:00Z"} for i in range(comments)]
             + [{"author": {"__typename": "Bot", "login": "stategraph"}, "createdAt": "2026-12-15T09:00:00Z"}] * bot_comments)
    return {"state": state, "headRefOid": "abc1234567", "reviewDecision": None,
            "comments": {"nodes": nodes}, "reviews": {"nodes": []},
            "reviewThreads": {"nodes": [{"isResolved": False}] * unresolved},
            "mergeQueueEntry": None,
            "commits": {"nodes": [{"commit": {"statusCheckRollup": {"state": ci}}}]}}


def ticket(status="Submitted", comments=2):
    return {"fields": {"status": {"name": status}, "comment": {"total": comments}}}


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.bin = root / "bin"
        self.bin.mkdir()
        for name, body in (("gh", FAKE_GH), ("acli", FAKE_ACLI)):
            p = self.bin / name
            p.write_text(body)
            p.chmod(p.stat().st_mode | stat.S_IEXEC)
        self.watch = root / "watch.json"
        self.state = root / "watch-state.json"
        self.pr_file = root / "pr.json"
        self.ticket_file = root / "ticket.json"
        self.watch.write_text(json.dumps({"prs": ["acme/shop#7"], "jira": ["SHOP-1"]}))
        self.set(pr(), ticket())

    def set(self, p, t):
        self.pr_file.write_text(json.dumps(p))
        self.ticket_file.write_text(json.dumps(t))

    def run(self):
        env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}",
               "FAKE_PR": str(self.pr_file), "FAKE_TICKET": str(self.ticket_file)}
        p = subprocess.run([sys.executable, str(SCRIPT), "--watch", str(self.watch), "--state", str(self.state)],
                           capture_output=True, text=True, env=env, timeout=60)
        return p.returncode, p.stdout.strip()


class BoardWatch(unittest.TestCase):
    def test_the_first_run_records_and_reports_nothing(self):
        rig = Rig()
        self.assertEqual(rig.run(), (0, ""))
        self.assertTrue(rig.state.exists())

    def test_nothing_moved_reports_nothing(self):
        rig = Rig()
        rig.run()
        self.assertEqual(rig.run(), (0, ""))

    def test_a_new_pr_comment_is_reported(self):
        rig = Rig()
        rig.run()
        rig.set(pr(comments=2), ticket())
        code, out = rig.run()
        self.assertEqual(code, 0)
        self.assertIn("acme/shop#7", out)
        self.assertIn("last_comment 2026-12-15T00:00:00Z -> 2026-12-15T01:00:00Z", out)

    def test_a_merge_and_a_ticket_status_change_are_both_reported(self):
        rig = Rig()
        rig.run()
        rig.set(pr(state="MERGED"), ticket(status="In Progress"))
        out = rig.run()[1]
        self.assertIn("state OPEN -> MERGED", out)
        self.assertIn("SHOP-1", out)
        self.assertIn("status Submitted -> In Progress", out)

    def test_bot_comments_are_not_news(self):
        rig = Rig()
        rig.run()
        rig.set(pr(bot_comments=8), ticket())
        self.assertEqual(rig.run(), (0, ""))

    def test_a_change_is_reported_once(self):
        rig = Rig()
        rig.run()
        rig.set(pr(ci="FAILURE"), ticket())
        rig.run()
        self.assertEqual(rig.run(), (0, ""))

    def test_one_failed_read_waits_a_round_and_a_second_is_reported(self):
        rig = Rig()
        rig.run()
        rig.ticket_file.write_text("not json")
        self.assertEqual(rig.run(), (0, ""))
        code, out = rig.run()
        self.assertIn("unreadable twice in a row", out)
        rig.set(pr(), ticket())
        self.assertEqual(rig.run(), (0, ""))
        rig.ticket_file.write_text("not json")
        self.assertEqual(rig.run(), (0, ""))


if __name__ == "__main__":
    unittest.main()
