#!/usr/bin/env python3
"""Stop hook, log only: note a turn another session woke that ends in more than a short line
with nothing for the user to decide.

The rule is core.md rule 8: a turn a peer, a reviewer or a task end woke ends with one short
line, because every word lands in the user's tab and none of it asks for anything. This hook
only measures. Stop cannot take back a reply the user already reads, and a block would make the
session write one more message. So it appends one line per offender to
~/.claude/logs/quiet-turns.jsonl, and the coordinator counts them at each brief.

A turn is woken by another session when the last user message in the transcript carries a
cross-session message, a task notification or an agent message. A reply counts as noise when it
has more than SHORT_WORDS words and no phrase that asks the user to decide or to approve.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# Two replies that obeyed the rule on 30 Nov 2026 had 29 and 30 words; the five that did not had
# 91 to 255. 40 sits between them.
SHORT_WORDS = 40
LOG = Path.home() / ".claude" / "logs" / "quiet-turns.jsonl"

_WOKEN = re.compile(r"<cross-session-message|task-notification|SYSTEM NOTIFICATION|agent-message")
_ASKS = re.compile(
    r"waiting on you|needs? (your|a) (yes|answer|call|pick|decision)|your (yes|call|answer|pick|approval)"
    r"|do you want|which (one|option|order)|should i|ready for you",
    re.IGNORECASE,
)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")


def last_user_text(transcript: Path) -> str:
    """The text of the newest user message that is not a tool result."""
    last = ""
    for line in transcript.read_text(errors="ignore").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
            continue
        content = (entry.get("message") or {}).get("content")
        if isinstance(content, list) and content and all(b.get("type") == "tool_result" for b in content):
            continue
        last = _text(content)
    return last


def main() -> int:
    event = json.load(sys.stdin)
    reply = str(event.get("last_assistant_message") or "").strip()
    path = event.get("transcript_path")
    if not reply or not path or not Path(path).is_file():
        return 0
    if len(reply.split()) <= SHORT_WORDS or _ASKS.search(reply):
        return 0
    if not _WOKEN.search(last_user_text(Path(path))):
        return 0
    LOG.parent.mkdir(parents=True, exist_ok=True)
    row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session": event.get("session_id"),
           "words": len(reply.split()), "head": reply[:160]}
    with LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
