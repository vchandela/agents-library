"""scripts/memory-duplicate-check.py, run the way Claude Code runs a PreToolUse hook on Write.

A new memory file whose name and description share most of their words with an existing memory is
sent back once, naming the close match, so the session updates that file instead of adding a copy.
The second try of the same file in the same session passes, so a real new memory is never
blocked. Every test runs the real script with HOME in a temporary folder. All names are
placeholders.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "memory-duplicate-check.py"


def memory(name, description):
    return f"---\nname: {name}\ndescription: {description}\nmetadata:\n  type: feedback\n---\n\nBody.\n"


class Rig:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.folder = self.home / ".claude" / "memory"
        self.folder.mkdir(parents=True)
        (self.folder / "MEMORY.md").write_text("- index\n")
        (self.folder / "no-task-dates-order-by-impact.md").write_text(
            memory("no-task-dates-order-by-impact", "no task dates or slots; order work by impact; dates only for waits on data"))
        (self.folder / "pr-link-on-own-line.md").write_text(
            memory("pr-link-on-own-line", "every PR mentioned gets its full URL on its own line"))

    def write(self, name, description, session="s1"):
        env = {**os.environ, "HOME": str(self.home)}
        event = {"hook_event_name": "PreToolUse", "session_id": session, "tool_name": "Write",
                 "tool_input": {"file_path": str(self.folder / f"{name}.md"), "content": memory(name, description)}}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), env=env,
                           capture_output=True, text=True)
        return p.returncode, p.stderr


class ANewMemoryFile(unittest.TestCase):
    def setUp(self):
        self.rig = Rig()

    def test_a_near_copy_of_an_existing_memory_is_sent_back_naming_the_match(self):
        code, err = self.rig.write("no-dates-order-by-impact", "no task dates; order work by impact and bandwidth; dates only when waiting on data")
        self.assertEqual(code, 2)
        self.assertIn("no-task-dates-order-by-impact.md", err)

    def test_the_second_try_of_the_same_file_in_the_same_session_passes(self):
        self.rig.write("no-dates-order-by-impact", "no task dates; order work by impact; dates only when waiting on data")
        code, _ = self.rig.write("no-dates-order-by-impact", "no task dates; order work by impact; dates only when waiting on data")
        self.assertEqual(code, 0)

    def test_another_session_writing_the_same_copy_is_still_sent_back(self):
        self.rig.write("no-dates-order-by-impact", "no task dates; order work by impact; dates only when waiting on data")
        code, _ = self.rig.write("no-dates-order-by-impact", "no task dates; order work by impact; dates only when waiting on data", session="s2")
        self.assertEqual(code, 2)

    def test_an_unrelated_new_memory_passes(self):
        code, _ = self.rig.write("slack-drafts-lowercase", "slack drafts are lowercase and quote the line replied to in italics")
        self.assertEqual(code, 0)

    def test_rewriting_an_existing_memory_file_is_not_checked(self):
        code, _ = self.rig.write("no-task-dates-order-by-impact", "no task dates or slots; order work by impact; dates only for waits on data")
        self.assertEqual(code, 0)

    def test_the_index_and_files_outside_the_memory_folder_are_not_checked(self):
        env = {**os.environ, "HOME": str(self.rig.home)}
        for path in (self.rig.folder / "MEMORY.md", self.rig.home / "notes" / "no-task-dates.md"):
            event = {"session_id": "s1", "tool_name": "Write",
                     "tool_input": {"file_path": str(path), "content": memory("no-task-dates", "no task dates order by impact")}}
            p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), env=env, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, path)


if __name__ == "__main__":
    unittest.main()
