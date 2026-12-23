#!/usr/bin/env python3
"""PreToolUse hook on Bash: a broad pytest run must go through suite-slot.py.

suite-slot.py caps how many test suites run at once on the laptop and how many workers each takes.
A run that skips it brings back the overload it exists to stop: on 14 Dec 2026 three suites at
`-n auto` put about 54 workers on 18 cores. So this hook refuses a pytest command that is broad,
meaning it names no single test file (`x.py`, `x.py::test`) and no `-k` selection, unless the
command already runs through suite-slot.py. A focused run, the fast tier from references/testing.md,
passes freely. It also refuses an explicit `-n <number>` above the per-run worker cap.

Exit 2 blocks the call and shows the reason to the agent, as the Claude Code hooks docs describe.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("suite_slot", HERE / "suite-slot.py")
slot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(slot)

_PYTEST = re.compile(r"(^|[\s/;&|(])pytest(\s|$)|-m\s+pytest\b")


def segments(command: str) -> list[list[str]]:
    out = []
    for part in re.split(r"&&|\|\||;|\|", command):
        try:
            out.append(shlex.split(part))
        except ValueError:
            out.append(part.split())
    return out


def runs_pytest(words: list[str]) -> bool:
    """pytest is the program: `pytest ...`, `.venv/bin/pytest`, `uv run pytest`, `python -m pytest`."""
    while words and ("=" in words[0] and not words[0].startswith("-") or words[0] in ("env", "nice", "time")):
        words = words[1:]
    if words[:1] == ["timeout"] and len(words) > 2:
        words = words[2:]
    if not words:
        return False
    if words[0].rsplit("/", 1)[-1] == "pytest":
        return True
    if words[:2] == ["uv", "run"] and "pytest" in words:
        return True
    return words[0].rsplit("/", 1)[-1].startswith("python") and words[1:3] == ["-m", "pytest"]


def problem(command: str) -> str | None:
    if not _PYTEST.search(command):
        return None
    cap = slot.workers(slot.settings())
    for words in segments(command):
        if not runs_pytest(words):
            continue
        for i, w in enumerate(words):
            if w == "-n" and i + 1 < len(words) and words[i + 1].isdigit() and int(words[i + 1]) > cap:
                return f"-n {words[i + 1]} is above the per-run cap of {cap} workers"
        focused = any(re.search(r"\.py(::|$)", w) for w in words) or "-k" in words
        if not focused:
            return "a broad pytest run (no single test file, no -k) must take a suite slot"
        # A focused run outside a slot still inherits a repo's `-n auto` addopts, which starts
        # one worker per core: on 23 Dec 2026 one such run put 18 workers beside a slotted suite
        # and the load average reached 36 on 18 cores. Outside a slot, cap it at FOCUSED_CAP.
        explicit = [words[i + 1] for i, w in enumerate(words) if w == "-n" and i + 1 < len(words)]
        if any(n.isdigit() and int(n) > FOCUSED_CAP for n in explicit):
            return f"-n {explicit[0]} is above the cap of {FOCUSED_CAP} workers for a run outside a slot"
        if not explicit and not _env_cap(command):
            return (f"a pytest run outside a slot needs a worker cap; add `-n {FOCUSED_CAP}` "
                    "(or `-n 0` for no workers), since the repo may default to -n auto")
    return None


FOCUSED_CAP = 2  # leaves the cores to slotted suites; a focused run is a few files


def _env_cap(command: str) -> bool:
    """The worker cap is already set, in this hook's environment or as a prefix on the command."""
    if os.environ.get("PYTEST_XDIST_AUTO_NUM_WORKERS"):
        return True
    return "PYTEST_XDIST_AUTO_NUM_WORKERS=" in command


def main() -> int:
    event = json.load(sys.stdin)
    if event.get("tool_name") != "Bash":
        return 0
    command = (event.get("tool_input") or {}).get("command", "")
    found = problem(command)
    if not found:
        return 0
    print(f"suite-slot-guard: {found}. Run it as: python3 {HERE / 'suite-slot.py'} -- <your pytest "
          "command>. It waits for one of the shared slots and caps the workers, so parallel "
          "sessions do not overload the laptop. A single test file or a -k selection runs freely.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
