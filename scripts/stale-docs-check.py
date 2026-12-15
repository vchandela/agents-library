#!/usr/bin/env python3
"""PreToolUse hook on Bash: refuse a `git push` that leaves a doc naming something the code dropped.

Every PR checks whether a doc went stale with its change (user, 15 Dec 2026: "every PR we merge,
should check if any docs are stale corresponding to the change"). The miss it prevents: k8s-mcp-server
#81 made `grafana=` required, and a parallel PR (#82) still gave the same kind of argument a default,
because nothing pointed either author at the docs that described the old behaviour.

How it decides. Over the pushed range (merge-base with the remote default branch to HEAD), it takes
every name that a non-doc file's removed lines held and no added line or remaining code file still
holds: a function, a flag, an env var, a default value. A name counts only when it looks like code
(it has `_`, `-`, a digit or an inner capital, or starts with `--`), so plain English words do not
trigger. Every doc in the repo is searched for those names: README, AGENTS.md, CLAUDE.md, docs/,
runbooks, prompt files, skills, every *.md, *.mdx and *.rst except changelogs. A doc that names one
and was not changed in the range blocks the push. The way through is to update the doc, or to add a
`Docs:` trailer to a pushed commit saying why it stays as it is.

Exit 2 blocks the call and shows the reason to the agent, as the Claude Code hooks docs describe.
A repo it cannot read (no git, no remote) is not judged.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

_PUSH = re.compile(r"(^|[\s;&|(])git\s+(-C\s+\S+\s+)?push\b")
_NAME = re.compile(r"--[a-z][a-z0-9-]{2,}|[A-Za-z_][A-Za-z0-9_\-]{3,}")
_DOC_SUFFIXES = {".md", ".mdx", ".rst"}
_SKIP_DOCS = re.compile(r"(^|/)(CHANGELOG|CHANGES|HISTORY)[^/]*$", re.IGNORECASE)
_TRAILER = re.compile(r"^Docs:\s*\S", re.MULTILINE)
SHOW_MAX = 12  # names and docs listed in the refusal; the rest are counted, so the message stays readable


def looks_like_code(name: str) -> bool:
    if name.startswith("--"):
        return True
    core = name.strip("_-")
    return bool(re.search(r"[_\-0-9]", core) or re.search(r"[a-z][A-Z]", core))


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True, timeout=20).stdout


def base_of(cwd: Path) -> str | None:
    for ref in ("origin/HEAD", "origin/main", "origin/master"):
        try:
            return git(cwd, "merge-base", "HEAD", ref).strip()
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            continue
    return None


def is_doc(path: str) -> bool:
    return Path(path).suffix.lower() in _DOC_SUFFIXES and not _SKIP_DOCS.search(path)


def dropped_names(cwd: Path, base: str) -> set[str]:
    removed: set[str] = set()
    added: set[str] = set()
    for path in git(cwd, "diff", "--name-only", f"{base}..HEAD").split():
        if is_doc(path):
            continue
        for line in git(cwd, "diff", "-U0", f"{base}..HEAD", "--", path).splitlines():
            if line.startswith(("---", "+++")):
                continue
            target = removed if line.startswith("-") else added if line.startswith("+") else None
            if target is not None:
                target.update(n for n in _NAME.findall(line[1:]) if looks_like_code(n))
    gone = removed - added
    if not gone:
        return gone
    still = set()
    code_files = [p for p in git(cwd, "ls-files").split() if not is_doc(p)]
    for name in gone:
        try:
            if subprocess.run(["git", "grep", "-q", "-F", "-w", name, "--", *code_files], cwd=cwd,
                              capture_output=True, timeout=20).returncode == 0:
                still.add(name)
        except subprocess.TimeoutExpired:
            still.add(name)
    return gone - still


def judge(cwd: Path) -> str | None:
    base = base_of(cwd)
    if not base:
        return None
    if _TRAILER.search(git(cwd, "log", "--format=%B", f"{base}..HEAD")):
        return None
    names = dropped_names(cwd, base)
    if not names:
        return None
    touched = set(git(cwd, "diff", "--name-only", f"{base}..HEAD").split())
    docs = [p for p in git(cwd, "ls-files").split() if is_doc(p) and p not in touched]
    hits: dict[str, list[str]] = {}
    for doc in docs:
        try:
            text = (cwd / doc).read_text(errors="ignore")
        except OSError:
            continue
        found = sorted(n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text))
        if found:
            hits[doc] = found
    if not hits:
        return None
    lines = [f"  {doc}: {', '.join(found[:SHOW_MAX])}" for doc, found in sorted(hits.items())[:SHOW_MAX]]
    more = len(hits) - SHOW_MAX
    if more > 0:
        lines.append(f"  and {more} more docs")
    return ("stale-docs-check: this push removes names from the code that these docs still use, and the push "
            "does not touch them:\n" + "\n".join(lines) + "\nUpdate each doc in this push, or, if a doc is right "
            "as it is, add a trailer line to a commit message: `Docs: <why it stays>`. Every PR checks its docs "
            "for staleness (references/shipping.md).")


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    command = str((event.get("tool_input") or {}).get("command") or "")
    if not _PUSH.search(command):
        return 0
    cwd = Path(event.get("cwd") or ".")
    try:
        parts = shlex.split(command)
        if "-C" in parts:
            cwd = (cwd / parts[parts.index("-C") + 1]).resolve()
    except (ValueError, IndexError):
        pass
    try:
        reason = judge(cwd)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError):
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
