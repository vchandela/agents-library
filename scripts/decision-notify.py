#!/usr/bin/env python3
"""Stop hook: send one desktop notification when a reply asks the user for something, and none otherwise.

The user wants to hear from a session only when it is blocked on them: a decision, a merge, an access,
or steering when it is confused (user, 15 Dec 2026: "if they're unblocked and progressing well, I don't
want to hear everything's ok"). Warp lit a tab on every finished agent turn, so a reviewer's or a peer's
message produced a dot even for a one-line status. With Warp's "agent task completed" notification off,
this hook is the only interrupt, and it fires on the ask, not on the turn.

The tag is core.md rule 4's "Waiting on you" list (or "ready for your review", "needs you"). A scan of
1 to 15 Dec 2026 found 454 of about 484 real asks carried it. The other ~30 used the phrases in
SAFETY_NET, so those notify too and are logged as safety-net catches, which the coordinator reads to
tell the session to use the tag. Log: ~/.claude/logs/decision-notify.jsonl.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TAG = re.compile(r"waiting on you\b|needs you\b|ready for your (review|merge|approval)", re.IGNORECASE)
SAFETY_NET = re.compile(
    r"waiting for you|your yes|waits? (on|for) your|do you want|want me to|should i\b|\bA or B\b"
    r"|please (hold|merge|review|run|approve|queue)",
    re.IGNORECASE,
)
# "Nothing needs you right now" is a status line, not an ask; it pinged the user twice on 16 Dec 2026.
# A tag counts only when no negating word sits earlier in its own clause.
NEGATION = re.compile(r"\b(nothing|no one|nobody|not|never|no longer)\b|n't\b", re.IGNORECASE)
EMPTY = re.compile(r"(nothing|none|n/a)\b", re.IGNORECASE)
LOG = Path.home() / ".claude" / "logs" / "decision-notify.jsonl"


def session_name(session_id: str) -> str:
    for record in (Path.home() / ".claude" / "sessions").glob("*.json"):
        try:
            data = json.loads(record.read_text())
        except (OSError, ValueError):
            continue
        if data.get("sessionId") == session_id:
            return str(data.get("name") or "")
    return ""


def asked(pattern: re.Pattern[str], reply: str) -> bool:
    for match in pattern.finditer(reply):
        clause = re.split(r"[.;:!?\n]", reply[: match.start()])[-1]
        # An empty list ("**Waiting on you**\n1. Nothing right now.") is a status line too.
        after = re.sub(r"^[\s*#:_\-\d.)]+", "", reply[match.end():])
        if not NEGATION.search(clause) and not EMPTY.match(after):
            return True
    return False


def classify(reply: str) -> str | None:
    if asked(TAG, reply):
        return "tag"
    last = reply.strip().splitlines()[-1] if reply.strip() else ""
    if asked(SAFETY_NET, reply) or last.rstrip(" *_`").endswith("?"):
        return "safety net"
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    reply = str(event.get("last_assistant_message") or "")
    matched = classify(reply)
    if not matched:
        return 0
    name = session_name(str(event.get("session_id") or "")) or "a session"
    first = next((ln.strip(" *#") for ln in reply.splitlines() if ln.strip()), "")[:120]
    message = first.replace("\\", " ").replace('"', "'")
    title = f"Claude: {name} needs you".replace('"', "'")
    try:
        subprocess.run(["osascript", "-e", f'display notification "{message}" with title "{title}" sound name "Glass"'],
                       capture_output=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        row = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session": name,
               "matched": matched, "head": first}
        with LOG.open("a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
