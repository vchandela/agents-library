#!/usr/bin/env python3
"""Which files keep changing in the same commit, from git history: the evidence for a hidden link.

    co-change.py [--commits 400] [--top 15] [--max-files 12] [--same-folder] [-- <pathspec>...]

Reads the last N commits of the current branch, skips commits that touch more than --max-files
files (a rename or a sweep says nothing about design), and counts each pair of files changed in
the same commit. By default only pairs in different top-level folders are shown, because those are
the links the layout hides. Each line: times together, times file A changed, times file B changed,
then the two paths. "5 10 10 a <-> b" means half of each file's changes needed the other.
"""

from __future__ import annotations

import argparse
import collections
import itertools
import subprocess
import sys


def commits(n: int, pathspec: list[str]) -> list[list[str]]:
    out = subprocess.run(["git", "log", f"-{n}", "--name-only", "--format=format:@@", "--", *pathspec],
                         capture_output=True, text=True, check=True).stdout
    return [sorted({line for line in chunk.splitlines() if line.strip()}) for chunk in out.split("@@")]


def pairs(history: list[list[str]], max_files: int, same_folder: bool):
    together: collections.Counter = collections.Counter()
    alone: collections.Counter = collections.Counter()
    for files in history:
        if not files or len(files) > max_files:
            continue
        alone.update(files)
        for a, b in itertools.combinations(files, 2):
            if same_folder or a.split("/")[0] != b.split("/")[0]:
                together[(a, b)] += 1
    return together, alone


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--commits", type=int, default=400)
    parser.add_argument("--top", type=int, default=15)
    parser.add_argument("--max-files", type=int, default=12)
    parser.add_argument("--same-folder", action="store_true")
    parser.add_argument("pathspec", nargs="*")
    args = parser.parse_args()
    together, alone = pairs(commits(args.commits, args.pathspec), args.max_files, args.same_folder)
    for (a, b), n in together.most_common(args.top):
        if n < 2:
            break
        print(f"{n} {alone[a]} {alone[b]} {a} <-> {b}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
