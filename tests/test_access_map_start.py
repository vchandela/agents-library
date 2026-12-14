"""The SessionStart hook scripts/access-map-start.py: it prints the access map so a session sees
the standing yeses before it asks the user.

Built from a real moment (14 Dec 2026 review): a thread asked the user to run a terraform
apply by hand and waited about 170 minutes, though a standing yes for it was already recorded.
Each test runs the real script with HOME in a temporary folder.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "scripts" / "access-map-start.py"


def run(home):
    event = {"hook_event_name": "SessionStart", "source": "startup", "session_id": "s1"}
    done = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), text=True,
                          capture_output=True, env={"HOME": str(home), "PATH": "/usr/bin:/bin"})
    return done.returncode, done.stdout


class TheAccessMapAtStart(unittest.TestCase):
    def home(self, text=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        if text is not None:
            (Path(tmp.name) / ".claude" / "cos").mkdir(parents=True)
            (Path(tmp.name) / ".claude" / "cos" / "access-map.md").write_text(text)
        return tmp.name

    def test_a_standing_yes_in_the_map_reaches_the_session(self):
        code, out = run(self.home("## Standing yes\n- terraform plan and apply: no ask needed (user, 30 Nov)\n"))
        self.assertEqual(code, 0)
        self.assertIn("terraform plan and apply: no ask needed", out)
        self.assertIn("check this access map", out)

    def test_no_map_prints_nothing(self):
        self.assertEqual(run(self.home()), (0, ""))

    def test_a_huge_map_is_cut_with_a_note(self):
        code, out = run(self.home("x" * 40_000))
        self.assertEqual(code, 0)
        self.assertLess(len(out), 17_000)
        self.assertIn("[cut at 16000 bytes", out)


if __name__ == "__main__":
    unittest.main()
