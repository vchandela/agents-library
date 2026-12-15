#!/usr/bin/env python3
"""Record one papercut: a moment where a tool, recipe, connector or doc got in the way.

    papercut.py --tried "<what you did>" --expected "<what should have happened>" \
                --got "<what happened>" --fix "<what would stop it next time>"

Appends one JSON line to ~/.claude/logs/papercuts.jsonl with the time, the working directory and
the session's name when one is set. The coordinator groups the lines on review day: the same
papercut twice becomes a fix or a rule (skills/chief-of-staff/SKILL.md, "Weekly focus").

Why: on 15 Dec 2026 three gateway probe scripts failed in a row on the same kind of mistake (a
parser that dropped plain JSON, a wrong mount path, a tool missing from the allowlist), and each
lesson stayed in one session until the coordinator noticed the pattern. Uber's always-on
log-papercut skill does the same at company scale ("How Uber Evals 1 Million Agent Skill
Invocations a Month", 23 Nov 2026).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

LOG = Path.home() / ".claude" / "logs" / "papercuts.jsonl"
FIELD_MAX = 1000  # one line stays well under the 4 KB atomic-append size used by the other logs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for field in ("tried", "expected", "got", "fix"):
        parser.add_argument(f"--{field}", required=True)
    args = parser.parse_args(argv)
    entry = {"at": int(time.time()), "cwd": os.getcwd(), "session": os.environ.get("CLAUDE_SESSION_NAME", "")}
    entry.update({k: getattr(args, k).strip()[:FIELD_MAX] for k in ("tried", "expected", "got", "fix")})
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"papercut logged to {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
