"""scripts/quiet-turn-log.py, run the way Claude Code runs a Stop hook: JSON on stdin, HOME in a
temporary folder. All names are placeholders."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "quiet-turn-log.py"
PEER = "<cross-session-message from=\"uds:/tmp/x.sock\">[cos] reviewer approved</cross-session-message>"
LONG = " ".join(["progress"] * 60)
SHORT = "Recorded; nothing needed from you."


class QuietTurnLog(unittest.TestCase):
    def run_hook(self, user_text: str, reply: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as home:
            transcript = Path(home) / "t.jsonl"
            transcript.write_text(json.dumps({"type": "user", "message": {"content": user_text}}) + "\n")
            event = {"hook_event_name": "Stop", "session_id": "s1", "transcript_path": str(transcript),
                     "last_assistant_message": reply}
            done = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True,
                                  env={**os.environ, "HOME": home}, capture_output=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            log = Path(home) / ".claude" / "logs" / "quiet-turns.jsonl"
            return [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []

    def test_long_progress_reply_to_a_peer_is_logged(self):
        rows = self.run_hook(PEER, LONG)
        self.assertEqual([r["words"] for r in rows], [60])

    def test_one_short_line_is_not_logged(self):
        self.assertEqual(self.run_hook(PEER, SHORT), [])

    def test_a_long_reply_that_asks_the_user_is_not_logged(self):
        self.assertEqual(self.run_hook(PEER, LONG + "\nWaiting on you\n1. Approve it?"), [])

    def test_a_long_reply_to_the_user_is_not_logged(self):
        self.assertEqual(self.run_hook("please explain the plan", LONG), [])


if __name__ == "__main__":
    unittest.main()
