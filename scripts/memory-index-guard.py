#!/usr/bin/env python3
"""PreToolUse hook on Write, Edit and Bash: keep the memory index small enough to load whole.

Claude Code loads only the first 200 lines or 25,000 bytes of the auto-memory index (MEMORY.md)
into each session; anything past that is silently cut. On 14 Dec 2026 the index had reached
27,228 bytes and the last 11 of its 129 lines were not loading. So this hook refuses:

- a Write or Edit that leaves the index over MAX_BYTES or MAX_LINES (below the loader's limits,
  so there is room to merge before anything is cut);
- a Write or Edit that adds an index line over MAX_LINE characters (the loader's advice). Lines
  already in the file are left alone, so an old long line never blocks a new short one;
- a shell command that writes to the index (`>>`, `>`, `tee`, `sed -i`), since its result
  cannot be checked. Use Edit instead.

The index is found from `autoMemoryDirectory` in ~/.claude/settings.json, else ~/.claude/memory.
Exit 2 blocks the call and shows the reason to the agent, as the Claude Code hooks docs describe.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

MAX_BYTES = 24_000
MAX_LINES = 190
MAX_LINE = 200
_SHELL_WRITE = re.compile(r"(>>?|\btee\b|\bsed\s+-i)[^|;&]*MEMORY\.md|MEMORY\.md[^|;&]*\bsed\s+-i")


def index_path() -> Path:
    home = Path.home()
    try:
        folder = json.loads((home / ".claude" / "settings.json").read_text()).get("autoMemoryDirectory")
    except (OSError, ValueError):
        folder = None
    return Path(os.path.expanduser(folder or "~/.claude/memory")) / "MEMORY.md"


def after(tool: str, tool_input: dict, current: str) -> str | None:
    if tool == "Write":
        return tool_input.get("content", "")
    old, new = tool_input.get("old_string", ""), tool_input.get("new_string", "")
    if old not in current:
        return None
    return current.replace(old, new) if tool_input.get("replace_all") else current.replace(old, new, 1)


def problems(before: str, result: str) -> list[str]:
    found = []
    size, lines = len(result.encode()), result.splitlines()
    if size > MAX_BYTES:
        found.append(f"the index would be {size} bytes, over {MAX_BYTES}")
    if len(lines) > MAX_LINES:
        found.append(f"the index would be {len(lines)} lines, over {MAX_LINES}")
    old = set(before.splitlines())
    for line in lines:
        if line not in old and len(line) > MAX_LINE:
            found.append(f"a new line is {len(line)} characters, over {MAX_LINE}: {line[:60]}...")
    return found


def main() -> int:
    event = json.load(sys.stdin)
    tool, tool_input = event.get("tool_name"), event.get("tool_input") or {}
    if tool == "Bash":
        if _SHELL_WRITE.search(tool_input.get("command", "")):
            print("memory-index-guard: write MEMORY.md with Edit, not a shell command, so its size "
                  "and line length can be checked.", file=sys.stderr)
            return 2
        return 0
    if tool not in ("Write", "Edit"):
        return 0
    target = index_path()
    path = Path(os.path.expanduser(tool_input.get("file_path", "")))
    if path.resolve() != target.resolve():
        return 0
    current = target.read_text() if target.exists() else ""
    result = after(tool, tool_input, current)
    if result is None:
        return 0
    found = problems(current, result)
    if not found:
        return 0
    print("memory-index-guard: the memory index loads only its first 200 lines or 25,000 bytes. "
          + "; ".join(found) + ". Shorten the entry to one plain line, or merge memories that say "
          "the same thing, then edit again.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
