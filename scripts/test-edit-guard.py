#!/usr/bin/env python3
"""PreToolUse hook on Edit, MultiEdit and Write: while fix mode is on, existing tests only grow.

A bug fix can make a red test green two ways: fix the code, or weaken the test. The second looks
the same in CI. While fix mode is on for a checkout (scripts/fix-mode.py on), this hook refuses an
edit that changes or deletes lines of an existing test file, and a Write that replaces one. It
allows a new test file, an edit that only adds lines (the old text kept whole), and any path
fix-mode.py was told to allow. With fix mode off it does nothing.

A test file is one under a `tests/` or `test/` folder, or named `test_*.py`, `*_test.py`,
`*_test.go`, `*.test.*` or `*.spec.*`. Exit 2 blocks the call and shows the reason to the agent,
as the Claude Code hooks docs describe.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

_TEST = re.compile(r"(^|/)(tests?)/|(^|/)test_[^/]+\.py$|_test\.(py|go)$|\.(test|spec)\.[a-z]+$")


def state(path: Path) -> dict | None:
    out = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=path.parent,
                         capture_output=True, text=True)
    if out.returncode != 0:
        return None
    file = Path(out.stdout.strip()) / "fix-mode.json"
    return json.loads(file.read_text()) if file.exists() else None


def only_adds(tool: str, tool_input: dict) -> bool:
    if tool == "Edit":
        return tool_input.get("old_string", "") in tool_input.get("new_string", "")
    if tool == "MultiEdit":
        return all(e.get("old_string", "") in e.get("new_string", "") for e in tool_input.get("edits", []))
    return False


def main() -> int:
    event = json.load(sys.stdin)
    tool, tool_input = event.get("tool_name"), event.get("tool_input") or {}
    if tool not in ("Edit", "MultiEdit", "Write"):
        return 0
    path = Path(tool_input.get("file_path", "")).expanduser()
    if not path.exists() or not _TEST.search(path.as_posix()) or not path.parent.exists():
        return 0
    mode = state(path)
    if mode is None or str(path.resolve()) in mode.get("allowed", []) or only_adds(tool, tool_input):
        return 0
    print(f"test-edit-guard: fix mode is on, and this edit changes the existing test {path.name}. "
          "Fix the code, not the test. If the plan says this test itself is wrong, run "
          f"`python3 {Path(__file__).resolve().parent / 'fix-mode.py'} allow {path}` and say why in the PR. "
          "Adding new tests is always allowed.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
