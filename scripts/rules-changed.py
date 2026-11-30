#!/usr/bin/env python3
"""UserPromptSubmit hook: tell a running session once when the shared rules changed under it.

A session loads ~/.claude/rules/core.md and tech-index.md when it starts, and Claude Code
re-injects them only after a compaction. A rule changed in between never reaches a session
that runs for days. On 30 Nov 2026 run-limit worked on the older rules 3 and 4 until a
coordinator message arrived. This hook keeps a hash of those files per session. The first
prompt only records it. Later, when the hash differs, it prints one line, which Claude Code
adds to the session's context, and records the new hash, so the line appears once per change.

It prints no rule text, so references/core.md stays the rules' only home. It always exits 0.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

RULES = Path.home() / ".claude" / "rules"
SEEN = Path.home() / ".claude" / "state" / "rules-seen"
LINE = "The shared rules changed since you loaded them. Re-read ~/.claude/rules/core.md before your next reply."


def rules_hash() -> str:
    digest = hashlib.sha256()
    for path in sorted(RULES.glob("*.md")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def main() -> int:
    try:
        session = re.sub(r"[^\w.-]", "_", str(json.load(sys.stdin).get("session_id") or ""))
        if not session or not RULES.is_dir():
            return 0
        now = rules_hash()
        SEEN.mkdir(parents=True, exist_ok=True)
        seen = SEEN / session
        before = seen.read_text().strip() if seen.exists() else None
        seen.write_text(now + "\n")
        if before is not None and before != now:
            print(LINE)
    except (OSError, ValueError):
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
