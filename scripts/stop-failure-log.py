#!/usr/bin/env python3
"""StopFailure hook: record a turn that ended on an API error, so the coordinator can restart it.

A session that stops on a usage limit or a server error waits until someone types "continue".
A transcript review on 14 Dec 2026 counted 98 such "continue" messages from the user in three
weeks, 41 after a usage limit. Claude Code runs StopFailure when a turn ends on an API error
and ignores its exit code (https://code.claude.com/docs/en/hooks.md), so this hook can only
record the stop: one JSON line in ~/.claude/logs/stop-failures.jsonl with the session and the
error type. The coordinator's cos-sweep reads it and names the thread to continue.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

LOG_LINE_MAX = 4000  # one append under 4 KB is written whole (same reason as review-request-check.py)


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    line = json.dumps({"ts": datetime.now(timezone.utc).timestamp(), "session_id": event.get("session_id"),
                       "error_type": str(event.get("error") or "unknown")[:60]})
    path = Path.home() / ".claude" / "logs" / "stop-failures.jsonl"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, (line[:LOG_LINE_MAX] + "\n").encode())
        finally:
            os.close(fd)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
