#!/usr/bin/env python3
"""PreToolUse hook on Bash: log whether a `git commit` says how the change was verified.

Every commit carries a trailer line `Verified: <the command that showed it works and its result>`,
or `Verified: none` when nothing was run (skills/code-ship/SKILL.md). One query over the history
then lists the commits nobody checked. The Claude Code team stamps every commit this way, "none"
included (claude.dev, "How the Claude Code team thinks about verification", 16 Nov 2026).

Log only: this hook never blocks. Each `git commit` with a message appends one line to
~/.claude/logs/verified-trailer.jsonl with verdict "present" or "missing", so the miss rate can be
read before anyone decides to refuse. A commit with no message on the command line (`--no-edit`,
an editor) is not judged.
"""

from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

_COMMIT = re.compile(r"(^|[\s;&|(])git\s+(-C\s+\S+\s+)?commit\b")
_HAS_MESSAGE = re.compile(r"\s(-m|--message|-F|--file)(\s|=)")
_TRAILER = re.compile(r"^\s*Verified:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
LOG_LINE_MAX = 4000  # one append under 4 KB is written whole, as in review-request-check.py


def judge(command: str) -> dict | None:
    if not _COMMIT.search(command) or not _HAS_MESSAGE.search(command):
        return None
    # The command text holds the message (-m "..." or a heredoc); its escaped newlines count too.
    text = command.replace("\\n", "\n")
    found = _TRAILER.search(text)
    return {"verdict": "present", "verified": found.group(1).strip("\"'")} if found else {"verdict": "missing"}


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command = str((event.get("tool_input") or {}).get("command") or "")
    result = judge(command)
    if result is None:
        return 0
    entry = {"at": int(time.time()), "cwd": event.get("cwd", ""), **result}
    log = Path.home() / ".claude" / "logs" / "verified-trailer.jsonl"
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as f:
            f.write(json.dumps(entry)[:LOG_LINE_MAX] + "\n")
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
