"""scripts/memory-read-log.py and scripts/memory-audit.py, run as Claude Code and the coordinator run
them, with HOME in a temporary folder. The read log records an opened memory file and nothing else;
the audit lists near-duplicates, memories nobody opened once the log is old enough, and backticked
paths that exist nowhere. All names are placeholders.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGGER = ROOT / "scripts" / "memory-read-log.py"
AUDIT = ROOT / "scripts" / "memory-audit.py"


def memory(name, description, body="Body.", kind="feedback"):
    return f"---\nname: {name}\ndescription: {description}\nmetadata:\n  type: {kind}\n---\n\n{body}\n"


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.folder = self.home / ".claude" / "memory"
        self.folder.mkdir(parents=True)
        (self.folder / "MEMORY.md").write_text("- index\n")
        self.log = self.home / ".claude" / "logs" / "memory-reads.jsonl"

    def add(self, name, description, body="Body.", kind="feedback"):
        (self.folder / f"{name}.md").write_text(memory(name, description, body, kind))

    def env(self):
        return {**os.environ, "HOME": str(self.home)}

    def read(self, path, tool="Read"):
        event = {"session_id": "s1", "tool_name": tool, "tool_input": {"file_path": str(path)}}
        return subprocess.run([sys.executable, str(LOGGER)], input=json.dumps(event), env=self.env(),
                              capture_output=True, text=True).returncode

    def audit(self):
        p = subprocess.run([sys.executable, str(AUDIT)], env=self.env(), capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr


class TheReadLog(unittest.TestCase):
    def test_opening_a_memory_file_appends_one_row(self):
        rig = Rig()
        rig.add("pr-links", "every PR gets its full URL on its own line")
        self.assertEqual(rig.read(rig.folder / "pr-links.md"), 0)
        (row,) = [json.loads(line) for line in rig.log.read_text().splitlines()]
        self.assertEqual((row["session"], row["file"]), ("s1", "pr-links.md"))

    def test_other_files_and_other_tools_leave_no_row(self):
        rig = Rig()
        rig.read(rig.home / "notes.md")
        rig.read(rig.folder / "pr-links.md", tool="Write")
        self.assertFalse(rig.log.exists())


class TheAudit(unittest.TestCase):
    def test_a_near_duplicate_pair_is_listed_and_an_unrelated_memory_is_not(self):
        rig = Rig()
        rig.add("no-task-dates-order-by-impact", "no task dates or slots; order work by impact; dates only for waits on data")
        rig.add("no-dates-by-priority", "no task dates; order work by impact and bandwidth; dates only when waiting on data")
        rig.add("pr-links", "every PR gets its full URL on its own line")
        code, out = rig.audit()
        self.assertEqual(code, 0, out)
        self.assertIn("1. near-duplicates (1):", out)
        self.assertIn("no-dates-by-priority.md  <->  no-task-dates-order-by-impact.md", out)

    def test_the_unopened_list_waits_until_the_log_is_old_enough(self):
        rig = Rig()
        rig.add("pr-links", "every PR gets its full URL on its own line")
        rig.read(rig.folder / "pr-links.md")
        _, out = rig.audit()
        self.assertIn("read log starts", out)

    def test_with_an_old_enough_log_the_unopened_memories_are_listed(self):
        rig = Rig()
        rig.add("pr-links", "every PR gets its full URL on its own line")
        rig.add("slack-drafts", "slack drafts are lowercase")
        old = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat(timespec="seconds")
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        rig.log.parent.mkdir(parents=True)
        rig.log.write_text(json.dumps({"ts": old, "session": "s0", "file": "slack-drafts.md"}) + "\n"
                           + json.dumps({"ts": now, "session": "s1", "file": "pr-links.md"}) + "\n")
        _, out = rig.audit()
        self.assertIn("2. not opened in 30 days: 1", out)
        self.assertIn("  slack-drafts.md", out)

    def test_a_backticked_path_that_exists_nowhere_is_a_dead_reference(self):
        rig = Rig()
        repo = rig.home / "code" / "app"
        (repo / "src").mkdir(parents=True)
        (repo / "src" / "live.py").write_text("")
        (rig.home / ".claude" / "memory-audit.json").write_text(json.dumps({"roots": [str(repo)]}))
        rig.add("paths", "two paths", body="See `src/live.py`, `src/gone.py`, `~/.claude/nothing-here.md`, `origin/main`, `acme/app` and `scratchpad/tmp.py`.")
        _, out = rig.audit()
        self.assertIn("3. dead references (2):", out)
        self.assertIn("paths.md: src/gone.py", out)
        self.assertIn("paths.md: ~/.claude/nothing-here.md", out)
        dead = out.split("3. dead references")[1]
        for skipped in ("src/live.py", "origin/main", "acme/app", "scratchpad/tmp.py"):
            self.assertNotIn(skipped, dead)


class TheUncheckedFacts(unittest.TestCase):
    def test_project_and_reference_memories_need_a_recent_check_and_rules_do_not(self):
        rig = Rig()
        today = datetime.now(timezone.utc).date().isoformat()
        rig.add("alert-kept", "egress alert stays until the fix merges", kind="project")
        rig.add("dash-link", "the cost dashboard url", body="Checked: 2026-01-02, opened it.", kind="reference")
        rig.add("fresh-fact", "the gateway url", body=f"**Checked:** {today}, curl 200.", kind="reference")
        rig.add("never-post", "never post to slack", kind="feedback")
        _, out = rig.audit()
        part = out.split("4. unchecked facts")[1]
        self.assertIn("(2):", part)
        self.assertIn("alert-kept.md: never checked", part)
        self.assertIn("dash-link.md: last checked 2026-01-02", part)
        self.assertNotIn("fresh-fact", part)
        self.assertNotIn("never-post", part)


if __name__ == "__main__":
    unittest.main()
