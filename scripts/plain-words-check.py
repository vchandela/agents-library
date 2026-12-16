#!/usr/bin/env python3
"""Stop hook: send back, once, a "Waiting on you" list that leans on a short name it never explains.

What the user must decide is the part they read hardest, and it is where they pushed back most:
"what's OUs?", "what's AE or DA?". A transcript review on 14 Dec 2026 found 117 moments of text
the user could not follow in four threads, and the written rules did not move the share (11%
before 2 Dec, 10% after). This hook reads the reply from "Waiting on you" on and flags two
things the explain-simply rules forbid:

- an acronym (2 to 5 capitals, optional plural s) that is not in KNOWN or ~/.claude/known-terms.txt
  and is not explained in the reply itself ("organisational units (OUs)" or "OUs (organisational
  units)");
- a ticket key such as ABC-123 on a line with fewer than MIN_WORDS other words, so it stands in
  for a description.

On a hit it exits 2 once, which sends the list back to the agent to rewrite in the same turn;
stop_hook_active means this is that rewrite, and it passes.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KNOWN = {"PR", "PRs", "CI", "API", "APIs", "AWS", "GCP", "IST", "UTC", "UI", "URL", "URLs", "SQL", "DB",
         "IAM", "ID", "IDs", "OK", "JSON", "YAML", "HTTP", "HTTPS", "CLI", "SSO", "MCP", "PAT", "IT", "VM",
         "VMs", "CPU", "GPU", "RAM", "MB", "GB", "KB", "TB", "PDF", "CSV", "AI", "LLM", "SLA", "TODO", "FYI",
         "AM", "PM", "USD", "EKS", "S3", "SSH", "DNS", "TLS", "README", "IDE", "OS", "US", "EU", "QA",
         "GO", "DM", "SSM", "ECS", "SQS", "EC2", "RBAC", "ARN", "KMS", "VPC", "ALB", "RDS", "PNG", "HTML", "CSS"}
# A label coined in the work (an option letter A5, a round R3, a step K7) is never known: core rule 3(a)
# says it gets its plain words, and those labels were most of the hits on real replies (14 Dec 2026).
MIN_WORDS = 4  # "ARTM-1954 is raised" has 2 other words and says nothing; a line with 4 can describe the work
_ACRONYM = re.compile(r"\b([A-Z][A-Z0-9]{1,4})(s?)\b")
_TICKET = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")
# The ask itself is a label: "Waiting on you:" or "**Waiting on you:**". A sentence that only names
# the list ("the 'Waiting on you' list") is not an ask; the hook sent back its own changelog note once.
_WAITING = re.compile(r"waiting on you\W{0,4}:", re.IGNORECASE)
# An empty list ("Waiting on you:\n1. Nothing right now.") is noise: core rule 4 says no list when
# nothing waits (user, 16 Dec 2026: "why are threads reply with these useless lines?").
_EMPTY = re.compile(r"^[\s*#:_\-\d.)]*(nothing|none|n/a)\b", re.IGNORECASE)
_CODE = re.compile(r"```.*?```|`[^`\n]*`|https?://\S+", re.DOTALL)


def known_terms() -> set[str]:
    try:
        return KNOWN | {w.strip() for w in (Path.home() / ".claude" / "known-terms.txt").read_text().split() if w.strip()}
    except OSError:
        return KNOWN


def explained(term: str, text: str) -> bool:
    """True when the reply puts the term next to brackets: "words (TERM)" or "TERM (words)"."""
    return bool(re.search(rf"\({re.escape(term)}s?\)|\b{re.escape(term)}s?\s*\([^)]{{4,}}\)", text))


def problems(reply: str) -> list[str]:
    found = _WAITING.search(reply)
    if not found:
        return []
    if _EMPTY.match(reply[found.end():]):
        return ["the list is empty"]
    section = _CODE.sub(" ", reply[found.start():])
    known = known_terms()
    out: list[str] = []
    for term, plural in _ACRONYM.findall(_TICKET.sub(" ", section)):
        if term.isdigit() or term in known or term + plural in known or explained(term, reply):
            continue
        name = term + plural
        if f'"{name}" is not explained' not in out:
            out.append(f'"{name}" is not explained')
    for line in section.splitlines():
        for key in _TICKET.findall(line):
            others = [w for w in re.findall(r"[A-Za-z]{2,}", _TICKET.sub(" ", line))]
            if len(others) < MIN_WORDS:
                out.append(f'"{key}" stands alone on its line')
    return out


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active"):
        return 0
    found = problems(str(event.get("last_assistant_message") or ""))
    if not found:
        return 0
    if found == ["the list is empty"]:
        print("Nothing waits on the user, so delete the whole 'Waiting on you' list and its \"all picks\" line "
              "(core rule 4), then end the turn.", file=sys.stderr)
        return 2
    print("Your 'Waiting on you' list leans on words the user may not know: " + "; ".join(found[:8]) +
          ". Rewrite those items in plain words (say what the thing is and does), then end the turn.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
