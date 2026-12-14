#!/usr/bin/env python3
"""PreToolUse hook on Write: send a new memory file back once when it looks like a copy of one
that already exists.

The memory instructions say to check for an existing file before saving, but that is a prompt,
and it slipped: on 10 Dec 2026 two files holding the same rule (no task dates; order by impact)
were written a minute apart. This hook compares a NEW file in the auto-memory folder with every
existing one, by the words of its name and description (stop words and words under 3 letters
dropped), and when the overlap (shared words over all words) reaches SIMILAR it exits 2 once,
naming the closest files, so the session updates one of them instead.

SIMILAR is 0.25, calibrated on the 199 memories of 14 Dec 2026 with this file's own word rule: the
known duplicate pair scores 0.28, six other pairs score 0.25 to 0.30 and are related rules worth a
look (two about Notion hub links, two about gap rows), and the next pair down, at 0.24, is unrelated. The match is on words, so it can flag two memories that only sound alike;
that is why it sends back once per file per session instead of refusing. A second try of the same
file in the same session passes. Rewriting an existing memory, the index (MEMORY.md) and files
outside the folder are never checked. Each send-back is logged to
~/.claude/logs/memory-duplicate-check.jsonl.
"""

from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SIMILAR = 0.25
SHOW = 3
STOP = set("a an the and or of to in on for with by is are be it its at as from that this not no "
           "never his her their we our my me".split())


def folder() -> Path:
    try:
        configured = json.loads((Path.home() / ".claude" / "settings.json").read_text()).get("autoMemoryDirectory")
    except (OSError, ValueError):
        configured = None
    return Path(os.path.expanduser(configured or "~/.claude/memory"))


def words(text: str) -> set[str]:
    name = re.search(r"^name:\s*(.*)$", text, re.M)
    desc = re.search(r'^description:\s*"?(.*?)"?\s*$', text, re.M)
    raw = ((name.group(1) if name else "").replace("-", " ") + " " + (desc.group(1) if desc else "")).lower()
    return {w for w in re.findall(r"[a-z0-9]+", raw) if w not in STOP and len(w) > 2}


def main() -> int:
    event = json.load(sys.stdin)
    if event.get("tool_name") != "Write":
        return 0
    tool_input = event.get("tool_input") or {}
    path = Path(os.path.expanduser(tool_input.get("file_path", "")))
    home = folder()
    if path.parent.resolve() != home.resolve() or path.name == "MEMORY.md" or path.exists():
        return 0
    new = words(tool_input.get("content", ""))
    if not new:
        return 0
    log = Path.home() / ".claude" / "logs" / "memory-duplicate-check.jsonl"
    session = event.get("session_id", "")
    if log.exists():
        for line in log.read_text().splitlines():
            row = json.loads(line)
            if row.get("session") == session and row.get("file") == path.name:
                return 0
    scored = []
    for other in home.glob("*.md"):
        if other.name == "MEMORY.md":
            continue
        old = words(other.read_text(errors="replace"))
        if old:
            scored.append((len(new & old) / len(new | old), other.name))
    close = sorted((s for s in scored if s[0] >= SIMILAR), reverse=True)[:SHOW]
    if not close:
        return 0
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a") as out:
        out.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                              "session": session, "file": path.name,
                              "matches": [[name, round(score, 2)] for score, name in close]}) + "\n")
    names = ", ".join(f"{name} ({score:.2f})" for score, name in close)
    print(f"memory-duplicate-check: {path.name} looks close to {names}. Read the closest one: if it "
          "holds the same fact, update it instead of adding a file. If this is a different fact, "
          "write the file again and it will pass.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
