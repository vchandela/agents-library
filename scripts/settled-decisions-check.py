#!/usr/bin/env python3
"""PreToolUse hook on Agent and SendMessage: refuse a brief that does not carry the
user's settled decisions.

The rule is references/agent-prompts.md, "Settled decisions travel with every brief".
A helper or a reviewer that does not know what the user already decided will re-pick
it. On 21 Dec 2026 a thread overturned the user's settled choice twice in one
afternoon, because its briefs to a research agent and to its reviewer did not name it.

What is checked:
1. An Agent call that starts a fresh helper. Its prompt needs a line starting
   "Settled decisions:" (a list under it, or "none"). A fork inherits the whole
   conversation, and a lookup agent (search, docs, a web page) decides nothing, so
   those pass untouched.
2. A ship review request (SendMessage whose first line starts with "[ship" and says
   "review request", the same test as review-request-check.py). It needs the same line.

Every other call passes. Exit 2 blocks the call and shows the reason to the agent, as
the Claude Code hooks docs describe for PreToolUse.
"""

from __future__ import annotations

import json
import re
import sys

# Lookups that decide nothing, plus a fork, which already holds the conversation.
EXEMPT_AGENT_TYPES = {"fork", "explore", "claude-code-guide", "web-fetch", "statusline-setup"}
_REQUEST = re.compile(r"^\[ship [^\]]*\].*review request", re.IGNORECASE)
_SETTLED = re.compile(r"^\s*[-*#>]*\s*\**\s*settled decisions\b[^\n]*:", re.IGNORECASE | re.MULTILINE)

REASON = (
    "Blocked: a brief to a helper or a reviewer needs a 'Settled decisions:' line, with "
    "every decision the user has already settled for this work copied from your state "
    "file (or 'Settled decisions: none'). The helper must design within them; when a new "
    "need clashes with one, it looks for a design that keeps both, and only then asks the "
    "user (references/agent-prompts.md). Add it and send again."
)


def needs_settled(event: dict) -> str | None:
    tool = event.get("tool_name")
    data = event.get("tool_input") or {}
    if tool == "Agent":
        kind = str(data.get("subagent_type") or "general-purpose").lower()
        if kind in EXEMPT_AGENT_TYPES:
            return None
        return str(data.get("prompt") or "")
    if tool == "SendMessage":
        message = str(data.get("message") or "")
        first_line = message.strip().splitlines()[0] if message.strip() else ""
        return message if _REQUEST.search(first_line) else None
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    text = needs_settled(event)
    if text is None or _SETTLED.search(text):
        return 0
    print(REASON, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
