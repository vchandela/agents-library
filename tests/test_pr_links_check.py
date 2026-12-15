"""scripts/pr-links-check.py, fed real reply shapes."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "pr-links-check.py"


def run(text: str, active: bool = False) -> int:
    event = {"hook_event_name": "Stop", "last_assistant_message": text, "stop_hook_active": active}
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event), text=True,
                          capture_output=True).returncode


class PrLinksCheck(unittest.TestCase):
    def test_a_bare_pr_number_is_sent_back(self):
        self.assertEqual(run("Runbook merges will ask you about #340 in its tab."), 2)

    def test_a_linked_pr_passes(self):
        self.assertEqual(run("Merge [artemis #2616](https://github.com/acme/artemis/pull/2616) next."), 0)

    def test_a_number_inside_a_url_or_code_passes(self):
        self.assertEqual(run("See https://github.com/acme/x/pull/84 and `git show #123`."), 0)

    def test_channel_names_and_single_digits_pass(self):
        self.assertEqual(run("It posts to #artemis-alerts, and step #3 checks it."), 0)

    def test_the_rewrite_turn_passes(self):
        self.assertEqual(run("About #340.", active=True), 0)


if __name__ == "__main__":
    unittest.main()
