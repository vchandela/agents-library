"""scripts/rules-changed.py, run the way Claude Code runs a UserPromptSubmit hook: JSON on stdin,
HOME in a temporary folder with a rules folder. All names are placeholders."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "rules-changed.py"


class RulesChanged(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        (self.home / ".claude" / "rules").mkdir(parents=True)
        (self.home / ".claude" / "rules" / "core.md").write_text("rule one\n")

    def tearDown(self):
        self.tmp.cleanup()

    def prompt(self, session="s1") -> str:
        done = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps({"session_id": session}), text=True,
                              env={**os.environ, "HOME": str(self.home)}, capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def test_the_first_prompt_only_records_the_rules(self):
        self.assertEqual(self.prompt(), "")

    def test_unchanged_rules_print_nothing(self):
        self.prompt()
        self.assertEqual(self.prompt(), "")

    def test_changed_rules_print_one_line_once(self):
        self.prompt()
        (self.home / ".claude" / "rules" / "core.md").write_text("rule one, rewritten\n")
        self.assertIn("shared rules changed", self.prompt())
        self.assertEqual(self.prompt(), "")

    def test_each_session_is_told_separately(self):
        self.prompt("a")
        self.prompt("b")
        (self.home / ".claude" / "rules" / "core.md").write_text("changed\n")
        self.assertIn("changed", self.prompt("a"))
        self.assertIn("changed", self.prompt("b"))


if __name__ == "__main__":
    unittest.main()
