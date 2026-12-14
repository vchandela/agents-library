#!/usr/bin/env python3
"""Turn fix mode on or off for the git checkout you are in.

    fix-mode.py on            # starting a bug fix: existing tests are now protected
    fix-mode.py allow <path>  # the plan says this test itself is wrong; it may change
    fix-mode.py off           # the fix is done

The state lives in the checkout's own git folder (`git rev-parse --git-dir`/fix-mode.json), so it is
never committed and each worktree has its own. scripts/test-edit-guard.py reads it: while fix mode
is on, an edit that changes or removes lines of an existing test file is refused, unless the path
was allowed. Adding new tests is always fine. Anthropic's AI-native SDLC playbook (2026) uses the
same hook: "If a test fails, fix the code, not the test."
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def state_file(cwd: str = ".") -> Path:
    git_dir = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=cwd,
                             capture_output=True, text=True, check=True).stdout.strip()
    return Path(git_dir) / "fix-mode.json"


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("on", "off", "allow"):
        print(__doc__, file=sys.stderr)
        return 1
    path = state_file()
    if sys.argv[1] == "off":
        path.unlink(missing_ok=True)
        print("fix mode off")
        return 0
    state = json.loads(path.read_text()) if path.exists() else {"allowed": []}
    if sys.argv[1] == "allow":
        if len(sys.argv) < 3:
            print("fix-mode: allow needs a path", file=sys.stderr)
            return 1
        target = str(Path(sys.argv[2]).resolve())
        if target not in state["allowed"]:
            state["allowed"].append(target)
    path.write_text(json.dumps(state))
    print(f"fix mode on; tests that may change: {state['allowed'] or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
