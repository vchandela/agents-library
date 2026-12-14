#!/usr/bin/env python3
"""The merge-risk grade, computed by code, and the log that decides when it can be trusted.

The merge-risk skill has the model judge five axes. This script does the parts that must not rest
on the model's judgement:

1. `record <owner/repo> <pr> --verdicts alignment=...,impact=...,verification=...,rollback=...,errors=...`
   reads the PR's head, size and files in one `gh api graphql` call, applies the repo's
   always-human rules from ~/.claude/merge-risk-gates.json
   ({"owner/repo": {"always_human": [path regex, ...], "max_lines": N, "max_files": N}}),
   turns the verdicts into a grade with Warp's weights, and appends one line to
   ~/.claude/logs/merge-risk.jsonl. A PR that trips a rule is not eligible, whatever its grade.
   The rules live on the laptop, not in the repo, because they serve our own workflow.
   It also writes a "Merge risk" section into the PR description (between merge-risk markers,
   replaced on every run), with the grade, the one-line `--reason`, the verdicts, the rules that
   fired and the head, so the user can check the grade where they review the PR.

2. `outcomes` reads the log and, in one GraphQL call, asks what happened to each merged PR in the
   14 days after it merged: a revert or a person's change request is a miss; a later PR that names
   it with "fix" in the title is listed to check by hand. It prints how many low, eligible PRs have
   settled and whether the bar is met: 100 settled with zero misses (the size of Intercom's
   pilot, chosen with the user on 14 Dec 2026; no public source gives a sample size).

MODE is "log": the grade is recorded and shown, and the user still merges every PR. Moving to
auto-merge needs the bar met and the user's yes.

Weights and cut-offs are Warp's (warpdotdev/common-skills, .agents/skills/merge-risk/SKILL.md):
impact and verification 2.0, rollback 1.5, alignment and error detection 1.0; a verdict scores
1, 2 or 3; the weighted mean is low below 1.5, medium below 2.25, high from 2.25.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

MODE = "log"
BAR = 100
SETTLE = timedelta(days=14)
WEIGHTS = {"alignment": 1.0, "impact": 2.0, "verification": 2.0, "rollback": 1.5, "errors": 1.0}
SCORES = {
    "alignment": {"good": 1, "decent": 2, "poor": 3},
    "impact": {"small": 1, "medium": 2, "large": 3},
    "verification": {"good": 1, "decent": 2, "poor": 3},
    "rollback": {"low": 1, "medium": 2, "high": 3},
    "errors": {"good": 1, "na": 1, "decent": 2, "poor": 3},
}
LOG = Path.home() / ".claude" / "logs" / "merge-risk.jsonl"
GATES = Path.home() / ".claude" / "merge-risk-gates.json"
_START, _END = "<!-- merge-risk -->", "<!-- /merge-risk -->"
_LABELS = {"alignment": "alignment", "impact": "impact", "verification": "verification",
           "rollback": "rollback cost", "errors": "error detection"}
_FIX = re.compile(r"\b(fix|fixes|hotfix|regression)\b", re.IGNORECASE)


def gh_graphql(query: str) -> dict:
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"],
                         capture_output=True, text=True, timeout=60, check=True)
    return json.loads(out.stdout)["data"]


def parse_verdicts(text: str) -> dict[str, str]:
    pairs = dict(part.split("=", 1) for part in text.split(",") if "=" in part)
    if set(pairs) != set(WEIGHTS) or any(pairs[k] not in SCORES[k] for k in WEIGHTS):
        allowed = "; ".join(f"{k}={'|'.join(v)}" for k, v in SCORES.items())
        raise ValueError(f"verdicts need exactly these five: {allowed}")
    return pairs


def grade(verdicts: dict[str, str]) -> tuple[float, str]:
    score = sum(SCORES[k][v] * WEIGHTS[k] for k, v in verdicts.items()) / sum(WEIGHTS.values())
    return round(score, 2), "low" if score < 1.5 else "medium" if score < 2.25 else "high"


def gates_for(repo: str, pr: dict, rules: dict | None) -> list[str]:
    if not rules:
        return []
    fired = []
    paths = [f["path"] for f in pr["files"]["nodes"]]
    for pattern in rules.get("always_human", []):
        hits = [p for p in paths if re.search(pattern, p)]
        if len(hits) == 1:
            fired.append(f"path {hits[0]} matches {pattern}")
        elif hits:
            fired.append(f"{len(hits)} paths match {pattern}, e.g. {hits[0]}")
    lines = pr["additions"] + pr["deletions"]
    if "max_lines" in rules and lines > rules["max_lines"]:
        fired.append(f"{lines} lines changed, over {rules['max_lines']}")
    if "max_files" in rules and pr["changedFiles"] > rules["max_files"]:
        fired.append(f"{pr['changedFiles']} files changed, over {rules['max_files']}")
    return fired


def section(level: str, reason: str, verdicts: dict[str, str], fired: list[str], head: str) -> str:
    axes = ", ".join(f"{_LABELS[k]} {'n/a' if v == 'na' else v}" for k, v in verdicts.items())
    rules = "; ".join(fired) if fired else "none fired"
    return (f"{_START}\n### Merge risk: {level} (log only)\n\n{reason}\n\n"
            f"- Verdicts: {axes}.\n- Always-human rules: {rules}.\n"
            f"- Graded at `{head[:9]}`. A new commit makes this grade stale.\n{_END}")


def with_section(body: str, block: str) -> str:
    body = body or ""
    pattern = re.compile(re.escape(_START) + r".*?" + re.escape(_END), re.DOTALL)
    if pattern.search(body):
        return pattern.sub(lambda _: block, body, count=1)
    return f"{body.rstrip()}\n\n{block}\n" if body.strip() else f"{block}\n"


def record(repo: str, number: int, verdicts_text: str, reason: str) -> int:
    try:
        verdicts = parse_verdicts(verdicts_text)
        if not reason.strip():
            raise ValueError("--reason needs one line on why the grade is what it is")
    except ValueError as exc:
        print(f"merge-risk: {exc}", file=sys.stderr)
        return 1
    owner, name = repo.split("/", 1)
    pr = gh_graphql(
        f'{{repository(owner:"{owner}",name:"{name}"){{pullRequest(number:{number})'
        "{headRefOid body additions deletions changedFiles files(first:100){nodes{path}}}}}"
    )["repository"]["pullRequest"]
    all_rules = json.loads(GATES.read_text()) if GATES.exists() else {}
    rules = all_rules.get(repo)
    fired = gates_for(repo, pr, rules)
    score, level = grade(verdicts)
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "repo": repo, "pr": number,
           "head": pr["headRefOid"], "verdicts": verdicts, "score": score, "grade": level,
           "reason": reason.strip(), "gates": fired, "eligible": not fired, "lines": pr["additions"] + pr["deletions"],
           "files": pr["changedFiles"], "mode": MODE}
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as log:
        log.write(json.dumps(row) + "\n")
    block = section(level, reason.strip(), verdicts, fired, pr["headRefOid"])
    edit = subprocess.run(["gh", "api", "-X", "PATCH", f"repos/{repo}/pulls/{number}",
                           "-f", f"body={with_section(pr.get('body') or '', block)}"],
                          capture_output=True, text=True, timeout=60)
    if edit.returncode != 0:
        print(f"merge-risk: logged, but the PR description was not updated: {edit.stderr.strip()}",
              file=sys.stderr)
        return 1
    print(f"merge risk: {level} on {pr['headRefOid'][:9]} (log only; the user still merges)")
    if fired:
        print("always yours: " + "; ".join(fired))
    elif rules is None:
        print(f"{repo} has no always-human rules in {GATES}")
    return 0


def outcomes() -> int:
    rows = [json.loads(line) for line in LOG.read_text().splitlines()] if LOG.exists() else []
    latest = {(r["repo"], r["pr"]): r for r in rows}
    if not latest:
        print("no PRs logged yet")
        return 0
    keys = list(latest)
    parts = []
    for i, (repo, number) in enumerate(keys):
        owner, name = repo.split("/", 1)
        parts.append(
            f'p{i}: repository(owner:"{owner}",name:"{name}"){{pullRequest(number:{number})'
            "{state mergedAt reviews(last:50){nodes{state author{login}}}}}"
            f' s{i}: search(query:"repo:{repo} is:pr is:merged {number}",type:ISSUE,first:20)'
            "{nodes{... on PullRequest{number title mergedAt}}}"
        )
    data = gh_graphql("{" + " ".join(parts) + "}")
    now = datetime.now(timezone.utc)
    settled = waiting = 0
    misses, to_check = [], []
    for i, key in enumerate(keys):
        row = latest[key]
        pr = data[f"p{i}"]["pullRequest"]
        if row["grade"] != "low" or not row["eligible"] or pr["state"] != "MERGED":
            continue
        merged = datetime.fromisoformat(pr["mergedAt"].replace("Z", "+00:00"))
        if now - merged < SETTLE:
            waiting += 1
            continue
        settled += 1
        label = f"{key[0]}#{key[1]}"
        ref = re.compile(rf"#{key[1]}\b")
        for later in data[f"s{i}"]["nodes"]:
            when = datetime.fromisoformat(later["mergedAt"].replace("Z", "+00:00"))
            if later["number"] == key[1] or not ref.search(later["title"]) or when - merged > SETTLE:
                continue
            if later["title"].lower().startswith("revert"):
                misses.append(f"{label} reverted by #{later['number']}")
            elif _FIX.search(later["title"]):
                to_check.append(f"{label} named by fix #{later['number']}")
        misses += [f"{label} changes requested by {r['author']['login']}"
                   for r in pr["reviews"]["nodes"] if r["state"] == "CHANGES_REQUESTED"]
    met = settled >= BAR and not misses
    print(f"{settled} low PRs settled, {len(misses)} misses, {waiting} waiting under 14 days")
    print("bar met" if met else f"bar not met ({settled} of {BAR}" + (", with misses)" if misses else ")"))
    for line in misses:
        print(f"miss: {line}")
    for line in to_check:
        print(f"to check: {line}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    rec = sub.add_parser("record")
    rec.add_argument("repo")
    rec.add_argument("pr", type=int)
    rec.add_argument("--verdicts", required=True)
    rec.add_argument("--reason", required=True)
    sub.add_parser("outcomes")
    args = parser.parse_args()
    return record(args.repo, args.pr, args.verdicts, args.reason) if args.cmd == "record" else outcomes()


if __name__ == "__main__":
    sys.exit(main())
