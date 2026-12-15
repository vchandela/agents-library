"""scripts/verified-trailer-log.py, run the way Claude Code runs a hook.

A `git commit` whose message has no "Verified:" line is logged, never blocked. Every test runs the
real script with the hook input as JSON on stdin and HOME in a temporary folder. All names are
placeholders.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "verified-trailer-log.py"


def run(command: str) -> tuple[int, list[dict]]:
    with tempfile.TemporaryDirectory() as home:
        event = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": "/repo"}
        p = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True,
                           capture_output=True, env={"HOME": home, "PATH": "/usr/bin:/bin"})
        log = Path(home) / ".claude" / "logs" / "verified-trailer.jsonl"
        lines = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
        return p.returncode, lines


class VerifiedTrailerLog(unittest.TestCase):
    def test_a_commit_without_the_trailer_is_logged_and_passes(self):
        code, lines = run('git commit -m "cart: total includes tax"')
        self.assertEqual(code, 0)
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0]["verdict"], "missing")

    def test_a_commit_with_the_trailer_is_logged_with_its_value(self):
        code, lines = run('git commit -m "cart: total includes tax\n\nVerified: pytest tests/test_cart.py (green)"')
        self.assertEqual(code, 0)
        self.assertEqual(lines[0]["verdict"], "present")
        self.assertIn("pytest tests/test_cart.py", lines[0]["verified"])

    def test_verified_none_counts_as_present(self):
        _, lines = run('git commit -m "docs: typo\n\nVerified: none"')
        self.assertEqual(lines[0]["verified"], "none")

    def test_a_heredoc_message_is_read(self):
        _, lines = run("git commit -F - <<'EOF'\ncart: fix\n\nVerified: ruff check (clean)\nEOF")
        self.assertEqual(lines[0]["verdict"], "present")

    def test_any_other_command_writes_nothing(self):
        self.assertEqual(run("git status"), (0, []))

    def test_an_amend_with_no_message_writes_nothing(self):
        self.assertEqual(run("git commit --amend --no-edit"), (0, []))


if __name__ == "__main__":
    unittest.main()
