#!/usr/bin/env python3
"""SessionStart hook: put the coordinator's access map in front of every session.

The access map (~/.claude/cos/access-map.md, kept by the coordinator) records how to reach each
system and every standing yes the user gave, with their words. Core rule 4 already says to read
it before asking the user, but a transcript review on 14 Dec 2026 counted 91 asks the session
could have answered itself, such as asking for a login that was already done or a yes that was
already standing, and the share did not move after the written rule of 1 Dec (8% before, 9%
after). A file a session has to remember to open is the failure; printing it at start, resume
and after a compaction puts it in context, because what a SessionStart hook prints is added to
the session's context.

It prints nothing when there is no map, and it always exits 0, because SessionStart cannot
refuse anything. A map over MAX_BYTES is cut there with a note, so a runaway file cannot fill
the context; the map is about 4 KB today.
"""

from __future__ import annotations

import sys
from pathlib import Path

MAX_BYTES = 16_000  # four times today's map; past this the map needs pruning, not more context


def main() -> int:
    path = Path.home() / ".claude" / "cos" / "access-map.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return 0
    cut = len(text.encode()) > MAX_BYTES
    text = text.encode()[:MAX_BYTES].decode(errors="ignore")
    print(f"Before asking the user for an access, a login or a yes, check this access map ({path}). "
          "A standing yes here means act and report in one line.\n")
    print(text.rstrip())
    if cut:
        print(f"\n[cut at {MAX_BYTES} bytes; read the rest in {path}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
