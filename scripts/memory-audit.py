#!/usr/bin/env python3
"""The weekly memory audit: what to merge, what nobody opens, and what points at something gone.

    memory-audit.py [--days 30]

An offline pass over the auto-memory folder, the "dreaming" step Anthropic's agent-memory article
(6 Nov 2026) describes: notes written in a session drift, duplicate and go stale unless something
checks them between sessions. It prints three lists for the coordinator to act on:

1. Near-duplicates: pairs whose name and description share most words, scored with
   memory-duplicate-check.py's own rule and threshold (one home for both).
2. Not opened in --days days, from ~/.claude/logs/memory-reads.jsonl (memory-read-log.py). Until the
   log is that old the list is withheld and says when it will be ready. An unopened memory may
   still work through its index line, so this is a list to check, not to delete.
3. Dead references: a backticked path in a memory body that exists in none of the roots. A path
   starting with ~ or / is checked as it is; any other path is looked up under each root listed
   in ~/.claude/memory-audit.json ({"roots": ["~/code/app", ...]}), which keeps repo locations
   off this public repo; a git root is checked against its default branch, since a local
   checkout can be stale. Only paths to files count (the last part has an extension): branch
   names, owner/repo slugs, secret names and routes are skipped, and so are scratch and /tmp
   paths, which are temporary by design. With no roots file, only ~ and / paths are checked.

4. Unchecked facts: a project or reference memory (facts about the world, which drift, unlike
   the user's own rules) with no "Checked: YYYY-MM-DD" line, or one older than --days. Re-check
   it and update the line, or delete the memory if it is no longer true.

It changes nothing. The coordinator merges, fixes or deletes, and brings any change to a rule the
user gave to the user first.
"""

from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "memory_duplicate_check", Path(__file__).resolve().parent / "memory-duplicate-check.py")
dup = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dup)

_PATH = re.compile(r"`((?:~/|/)?[\w.-]+(?:/[\w.-]+)+|[\w.-]+\.(?:py|md|sh|ts|tsx|mjs|yaml|yml|json|go))`")


def memories(home: Path) -> dict[str, str]:
    return {p.name: p.read_text(errors="replace") for p in sorted(home.glob("*.md")) if p.name != "MEMORY.md"}


def duplicates(texts: dict[str, str]) -> list[tuple[float, str, str]]:
    words = {name: dup.words(text) for name, text in texts.items()}
    pairs = []
    for a, b in itertools.combinations(sorted(words), 2):
        if words[a] and words[b]:
            score = len(words[a] & words[b]) / len(words[a] | words[b])
            if score >= dup.SIMILAR:
                pairs.append((round(score, 2), a, b))
    return sorted(pairs, reverse=True)


def unopened(texts: dict[str, str], days: int) -> tuple[list[str] | None, str]:
    log = Path.home() / ".claude" / "logs" / "memory-reads.jsonl"
    rows = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    if not rows:
        return None, "no reads logged yet"
    first = min(datetime.fromisoformat(r["ts"]) for r in rows)
    ready = first + timedelta(days=days)
    if datetime.now(timezone.utc) < ready:
        return None, f"read log starts {first:%d %b %Y}; ready on {ready:%d %b %Y}"
    since = datetime.now(timezone.utc) - timedelta(days=days)
    seen = {r["file"] for r in rows if datetime.fromisoformat(r["ts"]) >= since}
    return [name for name in texts if name not in seen], ""


def _tree(root: Path) -> set[str] | None:
    """The default branch's files for a git root (a local checkout may be stale), else None."""
    import subprocess
    out = subprocess.run(["git", "-C", str(root), "ls-tree", "-r", "--name-only", "origin/HEAD"],
                         capture_output=True, text=True)
    return set(out.stdout.splitlines()) if out.returncode == 0 and out.stdout else None


def _is_file_ref(ref: str) -> bool:
    """A path to a file: its last part has an extension. Branches (origin/main), repo slugs
    (owner/repo), secret names and API routes have none. Scratch and /tmp paths are temporary
    by design, so they never count."""
    last = ref.rstrip("/").rsplit("/", 1)[-1]
    return "." in last.strip(".") and not ref.startswith(("/tmp", "scratchpad")) and "..." not in ref


def dead_references(texts: dict[str, str]) -> list[tuple[str, str]]:
    try:
        roots = [Path(os.path.expanduser(r)) for r in
                 json.loads((Path.home() / ".claude" / "memory-audit.json").read_text()).get("roots", [])]
    except (OSError, ValueError):
        roots = []
    trees = {root: _tree(root) for root in roots}

    def exists(root: Path, ref: str) -> bool:
        tree = trees[root]
        return ref in tree if tree is not None else (root / ref).exists()

    dead = []
    for name, text in texts.items():
        body = text.split("---", 2)[-1]
        for ref in sorted(set(_PATH.findall(body))):
            if not _is_file_ref(ref):
                continue
            if ref.startswith(("~", "/")):
                if not Path(os.path.expanduser(ref)).exists():
                    dead.append((name, ref))
            elif roots and "/" in ref and not any(exists(root, ref) for root in roots):
                dead.append((name, ref))
    return dead


_CHECKED = re.compile(r"^\**Checked:?\**:?\s*(\d{4}-\d{2}-\d{2})", re.M)
_TYPE = re.compile(r"^\s*type:\s*(\w+)", re.M)


def unchecked(texts: dict[str, str], days: int) -> list[tuple[str, str]]:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).date()
    out = []
    for name, text in texts.items():
        kind = _TYPE.search(text)
        if not kind or kind.group(1) not in ("project", "reference"):
            continue
        dates = _CHECKED.findall(text)
        if not dates:
            out.append((name, "never checked"))
        elif max(datetime.strptime(d, "%Y-%m-%d").date() for d in dates) < cutoff:
            out.append((name, f"last checked {max(dates)}"))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()
    home = dup.folder()
    texts = memories(home)
    print(f"{len(texts)} memories in {home}")
    pairs = duplicates(texts)
    print(f"\n1. near-duplicates ({len(pairs)}):")
    for score, a, b in pairs:
        print(f"  {score:.2f}  {a}  <->  {b}")
    names, why = unopened(texts, args.days)
    print(f"\n2. not opened in {args.days} days: " + (why if names is None else f"{len(names)}"))
    for name in names or []:
        print(f"  {name}")
    dead = dead_references(texts)
    print(f"\n3. dead references ({len(dead)}):")
    for name, ref in dead:
        print(f"  {name}: {ref}")
    stale = unchecked(texts, args.days)
    print(f"\n4. unchecked facts ({len(stale)}):")
    for name, why in stale:
        print(f"  {name}: {why}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
