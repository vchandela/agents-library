"""settled-decisions-check.py: a brief to a helper or a reviewer carries the settled decisions."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "settled-decisions-check.py"


def run(event: dict) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(event),
                          capture_output=True, text=True, check=False)


def agent(prompt: str, kind: str | None = None) -> dict:
    data = {"description": "x", "prompt": prompt}
    if kind:
        data["subagent_type"] = kind
    return {"tool_name": "Agent", "tool_input": data}


class SettledDecisionsCheck(unittest.TestCase):
    def test_helper_brief_without_settled_decisions_is_refused(self):
        result = run(agent("Research how vendors tag support issues and propose a design."))
        assert result.returncode == 2
        assert "Settled decisions:" in result.stderr

    def test_helper_brief_with_settled_list_passes(self):
        prompt = "Research tagging.\n\nSettled decisions:\n- keep the AI-prompt condition (user, 21 Dec)\n"
        assert run(agent(prompt)).returncode == 0

    def test_bold_label_and_none_pass(self):
        assert run(agent("Do X.\n**Settled decisions:** none")).returncode == 0

    def test_lookup_agents_and_forks_pass_untouched(self):
        for kind in ("Explore", "web-fetch", "claude-code-guide", "fork"):
            assert run(agent("find the file", kind)).returncode == 0

    def test_review_request_needs_the_line(self):
        message = "[ship infra] round 2 review request: plan v3\nPrinciples check: x.py:1"
        event = {"tool_name": "SendMessage", "tool_input": {"to": "r", "message": message}}
        assert run(event).returncode == 2
        event["tool_input"]["message"] = message + "\nSettled decisions: none"
        assert run(event).returncode == 0

    def test_other_messages_pass(self):
        event = {"tool_name": "SendMessage", "tool_input": {"to": "r", "message": "[cos] status: free"}}
        assert run(event).returncode == 0

    def test_a_mention_in_prose_is_not_the_line(self):
        assert run(agent("Keep the settled decisions in mind.")).returncode == 2


if __name__ == "__main__":
    unittest.main()
