"""scripts/papercut.py appends one JSON line per papercut. All values are placeholders."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "papercut.py"
ARGS = ["--tried", "call the gateway", "--expected", "tool output", "--got", "empty", "--fix", "print raw replies"]


def run(home, *args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                          env={"HOME": home, "PATH": "/usr/bin:/bin", "CLAUDE_SESSION_NAME": "tool gaps"})


class Papercut(unittest.TestCase):
    def test_two_papercuts_make_two_lines_with_every_field(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertEqual(run(home, *ARGS).returncode, 0)
            self.assertEqual(run(home, *ARGS).returncode, 0)
            lines = (Path(home) / ".claude" / "logs" / "papercuts.jsonl").read_text().splitlines()
            self.assertEqual(len(lines), 2)
            entry = json.loads(lines[0])
            self.assertEqual((entry["tried"], entry["got"], entry["session"]), ("call the gateway", "empty", "tool gaps"))

    def test_a_missing_field_is_refused_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertNotEqual(run(home, "--tried", "x").returncode, 0)
            self.assertFalse((Path(home) / ".claude" / "logs" / "papercuts.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
