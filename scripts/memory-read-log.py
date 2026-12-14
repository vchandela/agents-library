#!/usr/bin/env python3
"""PostToolUse hook on Read: log each time a session opens an auto-memory file.

Nothing recorded which memories sessions use: on 14 Dec 2026 a scan of every transcript found only
29 of 199 memory files ever opened, and the transcripts are the only record. This hook appends
{ts, session, file} to ~/.claude/logs/memory-reads.jsonl for every Read of a file in the
auto-memory folder (from `autoMemoryDirectory` in ~/.claude/settings.json, else ~/.claude/memory),
so scripts/memory-audit.py can list the memories nobody opened. A session that acts on the index
line alone (MEMORY.md is loaded at start, not read) leaves no row, so an unopened memory is a
candidate to check, not proof it is unused. It never blocks: any error is swallowed and exit is 0.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


def folder() -> Path:
    try:
        configured = json.loads((Path.home() / ".claude" / "settings.json").read_text()).get("autoMemoryDirectory")
    except (OSError, ValueError):
        configured = None
    return Path(os.path.expanduser(configured or "~/.claude/memory"))


def main() -> int:
    try:
        event = json.load(sys.stdin)
        if event.get("tool_name") != "Read":
            return 0
        path = Path(os.path.expanduser((event.get("tool_input") or {}).get("file_path", "")))
        if path.parent.resolve() != folder().resolve() or path.suffix != ".md":
            return 0
        log = Path.home() / ".claude" / "logs" / "memory-reads.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a") as out:
            out.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                  "session": event.get("session_id", ""), "file": path.name}) + "\n")
    except Exception:  # noqa: BLE001 - a logging hook must never break a Read
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
