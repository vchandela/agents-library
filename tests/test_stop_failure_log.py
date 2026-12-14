"""The StopFailure hook scripts/stop-failure-log.py records a turn that ended on an API error.

Built from the 14 Dec 2026 review: the user typed "continue" 98 times in three weeks, 41 of
them after a usage limit. The input shape is the one Claude Code sends for StopFailure
(hook_event_name, session_id, error, error_details, last_assistant_message).
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "scripts" / "stop-failure-log.py"


class TheStopFailureLog(unittest.TestCase):
    def test_a_rate_limit_stop_is_one_line_with_the_session_and_the_error(self):
        with tempfile.TemporaryDirectory() as home:
            event = {"hook_event_name": "StopFailure", "session_id": "s1", "error": "rate_limit",
                     "error_details": "limit reached", "last_assistant_message": ""}
            done = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), text=True,
                                  capture_output=True, env={"HOME": home, "PATH": "/usr/bin:/bin"})
            self.assertEqual(done.returncode, 0)
            lines = (Path(home) / ".claude" / "logs" / "stop-failures.jsonl").read_text().splitlines()
            self.assertEqual(len(lines), 1)
            row = json.loads(lines[0])
            self.assertEqual((row["session_id"], row["error_type"]), ("s1", "rate_limit"))

    def test_bad_input_exits_zero_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as home:
            done = subprocess.run([sys.executable, str(HOOK)], input="not json", text=True,
                                  capture_output=True, env={"HOME": home, "PATH": "/usr/bin:/bin"})
            self.assertEqual(done.returncode, 0)
            self.assertFalse((Path(home) / ".claude" / "logs" / "stop-failures.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
