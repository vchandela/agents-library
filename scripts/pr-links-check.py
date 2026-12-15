#!/usr/bin/env python3
"""Stop hook: send back, once, a reply that names a pull request as a bare "#1234".

The user asked for every PR to carry its link, and asked again after replies kept naming them
bare (15 Dec 2026: "give me PR links always", then "I told you to give PR links"). A memory alone
did not hold, so this hook checks the reply: a "#" followed by 2 to 6 digits that is not inside a
Markdown link, a URL or code is flagged. On a hit it exits 2 once, which sends the reply back to
the agent to add the links in the same turn; stop_hook_active means this is that rewrite, and it
passes.
"""

from __future__ import annotations

import json
import re
import sys

_LINKED = re.compile(r"\[[^\]\n]*\]\([^)\s]*\)|https?://\S+|```.*?```|`[^`\n]*`", re.DOTALL)
_BARE = re.compile(r"(?<![\w/&])#(\d{2,6})\b")


def bare_numbers(reply: str) -> list[str]:
    seen: list[str] = []
    for number in _BARE.findall(_LINKED.sub(" ", reply)):
        if f"#{number}" not in seen:
            seen.append(f"#{number}")
    return seen


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active"):
        return 0
    found = bare_numbers(str(event.get("last_assistant_message") or ""))
    if not found:
        return 0
    print("This reply names " + ", ".join(found) + " without a link. Give each PR its full link "
          "(https://github.com/<owner>/<repo>/pull/<n>, or a Markdown link on the number), then send it again.",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
