#!/usr/bin/env python3
"""Run a test suite in one of a few shared slots, with a capped worker count, so parallel agent
sessions do not drown the laptop.

    suite-slot.py [--wait-seconds N] -- <test command ...>

Each slot is a file lock under ~/.claude/state/suite-slots/. The run takes a free slot, or waits
for one (printing who holds each), then runs the command with PYTEST_XDIST_AUTO_NUM_WORKERS set,
which pytest-xdist reads for `-n auto` (xdist/plugin.py). The lock is the operating system's, so a
crashed run frees its slot by itself. Exit code is the command's, or 75 when no slot freed within
--wait-seconds.

Settings come from ~/.claude/suite-slots.json ({"slots": 4, "keep_free": 2}); the defaults are
those. Workers per run = (cores - keep_free) // slots, at least 1. On 14 Dec 2026, with 18 cores,
three full suites ran at once with `-n auto` (about 54 workers) and the 15-minute load average
reached 27.5; the user picked 4 slots of 4 workers, leaving 2 cores for the sessions.
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULTS = {"slots": 4, "keep_free": 2}
POLL_SECONDS = 10


def settings() -> dict[str, int]:
    try:
        found = json.loads((Path.home() / ".claude" / "suite-slots.json").read_text())
    except (OSError, ValueError):
        found = {}
    return {**DEFAULTS, **{k: int(v) for k, v in found.items() if k in DEFAULTS}}


def workers(conf: dict[str, int]) -> int:
    return max(1, ((os.cpu_count() or 1) - conf["keep_free"]) // conf["slots"])


def try_slot(folder: Path, slots: int, holder: str):
    for i in range(slots):
        handle = open(folder / f"slot-{i}.lock", "a+")
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.close()
            continue
        handle.seek(0)
        handle.truncate()
        handle.write(holder)
        handle.flush()
        return i, handle
    return None, None


def holders(folder: Path, slots: int) -> list[str]:
    out = []
    for i in range(slots):
        path = folder / f"slot-{i}.lock"
        out.append(f"slot {i}: {path.read_text().strip() if path.exists() else 'free'}")
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--wait-seconds", type=float, default=3600)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("give the test command after --")
    conf = settings()
    folder = Path.home() / ".claude" / "state" / "suite-slots"
    folder.mkdir(parents=True, exist_ok=True)
    holder = json.dumps({"since": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "cwd": os.getcwd(), "pid": os.getpid(), "command": " ".join(command)[:200]})
    deadline = time.monotonic() + args.wait_seconds
    told = False
    while True:
        slot, handle = try_slot(folder, conf["slots"], holder)
        if handle is not None:
            break
        if not told:
            print(f"suite-slot: all {conf['slots']} slots busy, waiting:\n  "
                  + "\n  ".join(holders(folder, conf["slots"])), file=sys.stderr)
            told = True
        if time.monotonic() >= deadline:
            print(f"suite-slot: no slot freed within {args.wait_seconds:g} s", file=sys.stderr)
            return 75
        time.sleep(min(POLL_SECONDS, max(0.1, deadline - time.monotonic())))
    n = workers(conf)
    print(f"suite-slot: slot {slot} of {conf['slots']}, {n} workers", file=sys.stderr)
    env = {**os.environ, "PYTEST_XDIST_AUTO_NUM_WORKERS": str(n)}
    try:
        return subprocess.run(command, env=env).returncode
    finally:
        handle.seek(0)
        handle.truncate()
        handle.close()


if __name__ == "__main__":
    sys.exit(main())
