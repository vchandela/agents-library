#!/usr/bin/env python3
"""Two hooks in one script, because both guard what a ship flow sends.

1. Review request (PreToolUse on SendMessage): refuse a ship review request that has no
   principles check.

   A review request is a message whose first line starts with "[ship" and says
   "review request". It passes only when it has a "Principles check" section that
   cites at least one file:line, the rule in references/tech-index.md ("A review
   request -> carries a Principles check"). A spec, plan or design request also needs an
   "Industry:" line with a link to an outside source (references/core.md rule 10) and the
   published artifact link of the doc (code-ship step 1). Every other message passes untouched.

   A final reply (Stop) that names a local spec or plan file (~/.claude/flows or a scratchpad)
   with no artifact link goes back once, so the agent publishes it and gives the link.

   Exit 2 blocks the send and shows the reason to the agent, as the Claude Code
   hooks docs describe for PreToolUse.

2. Hand-off gate (`hand_off_gate`, on SendMessage and on Stop): log, and after the
   log-only week refuse, a hand-off whose PR is not ready.

   A hand-off is what reaches the user: a final reply that links a PR (Stop), or a message
   to the coordinator, the session that passes work on to the user, that says the work is
   ready for them. A hand-off to the coordinator is a [cos] line that names a PR and asks the
   user to review or merge it. The format is `[cos] <topic> <stage>: <the ask>; heads
   <repo>#<n>@<sha>` (references/ship-flow.md). The older `round N: approve` line, and one whose
   "needs user" asks for a review, still count. A line that asks nothing of the user, such as a
   blocker or a GO request, passes untouched. A review request goes out
   before CI and threads are clear, by design, so it is never gated.

   A PR is not ready when CI is failing or still running, a person requested changes, or any
   review thread is unresolved, whoever opened it. A PR with no checks has nothing red or
   running, so CI does not block it. One `gh api graphql` call reads every linked PR.

   The coordinator writes its address and its name to ~/.claude/cos/coordinator, two lines.
   A send is checked only when its `to` matches one of them. When the address has no live
   socket in CC_SOCKS_DIR the file is stale: the send is logged "unchecked" and not gated.

   A repo listed in ~/.claude/review-bots.json ({"owner/repo": ["bot-login"]}) has a review bot
   that reviews once and reruns only when someone asks, so nobody waits for it. When the bot has
   not reviewed the PR's head, the hand-off must say so (any mention of the bot), so the user
   knows threads may still come; a hand-off that names the bot passes, one that does not is
   not ready.

   Every check appends a line per PR to ~/.claude/logs/handoff-gate.jsonl. MODE was "log" from
   16 Nov; on 14 Dec 2026 a transcript review counted 60 hand-offs called clean while bot
   threads were open, up from 4% to 10% of flagged moments after the written rule of 4 Dec, so
   MODE is "refuse": a not-ready or unchecked send to the coordinator exits 2, and a final reply
   that calls a not-ready PR ready, merged into the queue or approved exits 2 once, so the agent
   corrects it in the same turn. A final reply that only mentions a PR is logged, not refused.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_REQUEST = re.compile(r"^\[ship [^\]]*\].*review request", re.IGNORECASE)
_SECTION = re.compile(r"principles check", re.IGNORECASE)
# A file:line citation such as repos.py:13502 or postgres.py:1462, 1499.
_CITATION = re.compile(r"[\w./-]+\.\w+:\d+")
# A spec, plan or design request also names what the industry does, with a link to the outside
# source (core rule 10). On 15 Dec 2026 a design built from a codebase grep alone was approved by
# its reviewer; a research pass run afterwards showed two vendors' own servers did the opposite.
# Only the stage word right after the bracket counts, so a topic such as "billing-plan" at the PR
# stage is not taken for a plan request.
_DESIGN_REQUEST = re.compile(r"^\[ship [^\]]*\]\s*(spec|plan|design)\b", re.IGNORECASE)
_INDUSTRY = re.compile(r"^\s*[-*]?\s*industry\b[^\n]*https?://", re.IGNORECASE | re.MULTILINE)
# A spec, plan or design is handed over as a published artifact link, never as a local file
# (code-ship step 1 and step 5, write-spec, write-plan). On 22 Dec 2026 two of four author threads
# had handed a reviewer or the user a ~/.claude/flows or scratchpad .md path; the skills said
# publish, and nothing checked it.
_ARTIFACT = re.compile(r"claude\.ai/(?:code/)?artifact/[\w-]+")
# A local spec or plan file named in a final reply: under ~/.claude/flows, or a session scratchpad.
_LOCAL_DOC = re.compile(
    r"(?:~|/Users/[^/\s]+)/\.claude/flows/\S*(?:spec|plan|design)\S*\.(?:md|html)"
    r"|/(?:private/)?tmp/\S*/scratchpad/\S*(?:spec|plan|design)\S*\.(?:md|html)",
    re.IGNORECASE,
)


MODE = "refuse"  # read on 14 Dec 2026: of 4 coordinator sends logged since 30 Nov, the one "not ready" was right (CI PENDING)
GH_TIMEOUT_S = 5  # 19 calls of this query on 16 Nov took 0.83 to 2.46 s, so 5 s is twice the slowest
LOG_LINE_MAX = 4000  # one append under 4 KB is written whole, so sessions writing at once never mix lines

_PR_LINK = re.compile(r"github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)")
_PR_HEADS = re.compile(r"(?<![\w./-])([\w.-]+)/([\w.-]+)#(\d+)")
_COS_LINE = re.compile(r"^\[cos\][^:\n]*\bround \S+: *(\w+)(.*)$", re.IGNORECASE)
_NEEDS_REVIEW = re.compile(r"needs user: *(?!none\b)[^\n]*\breview", re.IGNORECASE)
_COS_START = re.compile(r"^\[cos\]", re.IGNORECASE)
# The ask in `[cos] <topic> <stage>: <the ask>; heads ...` asks the user to review or merge a PR.
# "review bot" names a bot, not an ask, and "needs user: none" asks nothing.
_ASKS_REVIEW_OR_MERGE = re.compile(r"\b(?:review(?!\s+bot\b)|merge)\b", re.IGNORECASE)
_NEEDS_NONE = re.compile(r"needs user: *none\b", re.IGNORECASE)
# A final reply that tells the user a PR is ready, asks them to merge or queue it, or says it is approved.
# "not ready" and "isn't ready" are status, not a claim.
# "merge" alone is not a claim: on 14 Dec 2026 a reply that linked two PRs and, separately, said
# "merge the 6 related pairs" (memory files) was sent back. Only a call to merge a PR counts.
_CLAIM = re.compile(r"(?<!not )(?<!n't )\b(ready|(?:ready|safe|ok|okay|good) to merge|merge it|merge now|merged into the queue|queue it|enqueue|approved)\b", re.IGNORECASE)
# The hand-off says the review bot has not reviewed the head yet ("bot last reviewed <sha>").
_BOT_NAMED = re.compile(r"\bbot\b", re.IGNORECASE)
_CHECK_STATES = {"SUCCESS": [], "FAILURE": ["CI FAILURE"], "ERROR": ["CI ERROR"],
                 "PENDING": ["CI PENDING"], "EXPECTED": ["CI EXPECTED"]}

QUERY = """pullRequest(number: %d) { reviewDecision headRefOid
  reviews(last: 100) { nodes { author { login } commit { oid } } }
  reviewThreads(first: 100) { pageInfo { hasNextPage } nodes { isResolved } }
  commits(last: 1) { nodes { commit { statusCheckRollup { state } } } } }"""


def review_request_check(event: dict) -> int:
    message = str((event.get("tool_input") or {}).get("message") or "")
    first_line = message.strip().splitlines()[0] if message.strip() else ""
    if not _REQUEST.search(first_line):
        return 0
    found = _SECTION.search(message)
    if found and _CITATION.search(message[found.end():]):
        if not _DESIGN_REQUEST.search(first_line):
            return 0
        if _INDUSTRY.search(message) and _ARTIFACT.search(message):
            return 0
        if _INDUSTRY.search(message):
            print(
                "Blocked: a spec, plan or design review request needs the published artifact link "
                "(https://claude.ai/code/artifact/...), not a local file path. Publish the doc with the "
                "Artifact tool (code-ship step 1) and put its link in the request, then send again.",
                file=sys.stderr,
            )
            return 2
        print(
            "Blocked: a spec, plan or design review request needs an 'Industry:' line saying what "
            "other companies or projects do for this problem, with at least one link to the source "
            "(core rule 10; run research-prior-art). Add it and send again.",
            file=sys.stderr,
        )
        return 2
    print(
        "Blocked: a ship review request needs a 'Principles check' section with one "
        "line per rule from references/tech-index.md that the change touches, each "
        "with its verdict and a file:line citation. Add it and send again.",
        file=sys.stderr,
    )
    return 2


def is_ready_line(message: str) -> bool:
    """True for a [cos] line that names a PR and asks the user to review or merge it."""
    first = message.strip().splitlines()[0] if message.strip() else ""
    if not _COS_START.match(first):
        return False
    match = _COS_LINE.match(first)
    if match and match.group(1).lower() == "approve" or _NEEDS_REVIEW.search(message):
        return True
    return bool(pull_requests(message)) and bool(_ASKS_REVIEW_OR_MERGE.search(_NEEDS_NONE.sub("", message)))


def pull_requests(text: str) -> list[tuple[str, str, int]]:
    found = [(o, r, int(n)) for pattern in (_PR_LINK, _PR_HEADS) for o, r, n in pattern.findall(text)]
    return list(dict.fromkeys(found))


def fetch(prs: list[tuple[str, str, int]]) -> dict:
    """One gh call for every PR. Raises on a gh failure or a timeout."""
    aliases = " ".join(f'p{i}: repository(owner: "{o}", name: "{r}") {{ {QUERY % n} }}' for i, (o, r, n) in enumerate(prs))
    done = subprocess.run(["gh", "api", "graphql", "-f", f"query=query {{ {aliases} }}"],
                          capture_output=True, text=True, timeout=GH_TIMEOUT_S, check=False)
    if done.returncode:
        raise RuntimeError(done.stderr.strip() or f"gh exited {done.returncode}")
    return json.loads(done.stdout)["data"]


def review_bots() -> dict[str, list[str]]:
    """{"owner/repo": [bot login, ...]} from ~/.claude/review-bots.json, or {} when there is none.

    A repo listed there has a review bot that must have reviewed the PR's head before the PR is
    ready. The file is the user's own: this library names no repo and no bot.
    """
    try:
        return json.loads((Path.home() / ".claude" / "review-bots.json").read_text())
    except (OSError, ValueError):
        return {}


def judge(answer: dict | None, bots: list[str] | None = None) -> tuple[str, list[str]]:
    """("ready" | "not ready" | "unchecked", the reasons) for one PR's answer."""
    pull = (answer or {}).get("pullRequest")
    if not pull:
        return "unchecked", ["gh found no such PR"]
    threads = pull["reviewThreads"]
    if threads["pageInfo"]["hasNextPage"]:
        return "unchecked", ["more than 100 review threads"]
    rollup = pull["commits"]["nodes"][0]["commit"]["statusCheckRollup"]
    reasons = list(_CHECK_STATES.get(rollup["state"], [f"CI {rollup['state']}"])) if rollup else []
    if pull["reviewDecision"] == "CHANGES_REQUESTED":
        reasons.append("changes requested")
    open_threads = sum(1 for n in threads["nodes"] if not n["isResolved"])
    if open_threads:
        reasons.append(f"{open_threads} unresolved review thread{'s' * (open_threads > 1)}")
    head = pull.get("headRefOid") or ""
    reviewed = {(n.get("author") or {}).get("login") for n in (pull.get("reviews") or {}).get("nodes", [])
                if ((n.get("commit") or {}).get("oid") or "") == head}
    for bot in bots or []:
        if bot not in reviewed:
            reasons.append(f"review bot {bot} has not reviewed head {head[:9]}")
    return ("not ready" if reasons else "ready"), reasons


def append_log(entry: dict) -> None:
    path = Path.home() / ".claude" / "logs" / "handoff-gate.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps({"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **entry})
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, (line[:LOG_LINE_MAX] + "\n").encode())
    finally:
        os.close(fd)


def coordinator() -> tuple[str, str]:
    """The address and the name on the two lines of ~/.claude/cos/coordinator, or empty strings."""
    try:
        address, name, *_ = (Path.home() / ".claude" / "cos" / "coordinator").read_text().splitlines() + ["", ""]
    except OSError:
        return "", ""
    return address.strip(), name.strip()


def hand_off_gate(event: dict) -> int:
    """Log whether each PR in a hand-off is ready. Returns 2 only in "refuse" mode, on a send to the coordinator."""
    entry = {"session_id": event.get("session_id")}
    if event.get("tool_name") == "SendMessage":
        to = str((event.get("tool_input") or {}).get("to") or "")
        text = str((event.get("tool_input") or {}).get("message") or "")
        address, name = coordinator()
        if to not in (address, name) or not to or not is_ready_line(text):
            return 0
        socket_file = Path(os.environ.get("CC_SOCKS_DIR", "/tmp/cc-socks")) / Path(address.removeprefix("uds:")).name
        if not socket_file.is_socket():
            append_log({**entry, "event": "SendMessage", "to": to, "pr": None, "verdict": "unchecked",
                        "reasons": [f"coordinator address {address} has no live socket, so the file is stale"]})
            return 0
        entry |= {"event": "SendMessage", "to": to}
    elif event.get("hook_event_name") == "Stop":
        text = str(event.get("last_assistant_message") or "")
        entry |= {"event": "Stop", "claims_ready": bool(_CLAIM.search(text))}
    else:
        return 0
    prs = pull_requests(text)
    if not prs:
        return 0
    try:
        answers = fetch(prs)
        bots = review_bots()
        results = [judge(answers.get(f"p{i}"), bots.get(f"{o}/{r}")) for i, (o, r, _) in enumerate(prs)]
        if _BOT_NAMED.search(text):
            results = [(v, r) for v, r in ((v, [x for x in reasons if not x.startswith("review bot ")])
                                           for v, reasons in results)]
            results = [("ready" if v == "not ready" and not r else v, r) for v, r in results]
    except (subprocess.TimeoutExpired, RuntimeError, OSError, ValueError, KeyError, IndexError, TypeError) as error:
        results = [("unchecked", [f"{type(error).__name__}: {error}"[:200]])] * len(prs)
    for (owner, repo, number), (verdict, reasons) in zip(prs, results):
        append_log({**entry, "pr": f"{owner}/{repo}#{number}", "verdict": verdict, "reasons": reasons[:10]})
    bad = [f"{o}/{r}#{n}: {', '.join(reasons)}" for (o, r, n), (verdict, reasons) in zip(prs, results) if verdict != "ready"]
    if bad and MODE == "refuse" and entry["event"] == "SendMessage":
        print("Blocked: this hand-off names a PR that is not ready (" + "; ".join(bad) +
              "). Fix it, answer every review thread, then send again.", file=sys.stderr)
        return 2
    # A final reply that calls a PR ready while it is not goes back to the agent once, so it
    # corrects the reply in the same turn. The user may have read it already; the correction
    # follows at once. A PR that could not be checked passes: a gh outage must not trap the turn,
    # and stop_hook_active means this is the turn the hook already sent back.
    not_ready = [f"{o}/{r}#{n}: {', '.join(reasons)}" for (o, r, n), (verdict, reasons) in zip(prs, results)
                 if verdict == "not ready"]
    if not_ready and MODE == "refuse" and entry.get("claims_ready") and not event.get("stop_hook_active"):
        print("This reply calls a PR ready, merged or approved, but it is not (" + "; ".join(not_ready) +
              "). Tell the user plainly it is not ready yet and why, then fix it.", file=sys.stderr)
        return 2
    return 0


def local_doc_check(event: dict) -> int:
    """A final reply that hands the user a spec or plan as a local file, with no artifact link, goes
    back once so the agent publishes it and sends the link (code-ship step 5)."""
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active"):
        return 0
    text = str(event.get("last_assistant_message") or "")
    found = _LOCAL_DOC.search(text)
    if not found or _ARTIFACT.search(text):
        return 0
    print(f"This reply hands over {found.group(0)} as a local file. The user reads specs and plans as "
          "published artifacts: publish it with the Artifact tool (code-ship step 1), then give the link "
          "in place of the path.", file=sys.stderr)
    return 2


def main() -> int:
    event = json.load(sys.stdin)
    if event.get("tool_name") == "SendMessage" and (blocked := review_request_check(event)):
        return blocked
    if blocked := local_doc_check(event):
        return blocked
    return hand_off_gate(event)


if __name__ == "__main__":
    sys.exit(main())
