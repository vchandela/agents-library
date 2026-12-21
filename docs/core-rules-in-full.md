# Core rules: the evidence

The rule text is `references/core.md`. This file holds only the dated evidence behind each rule, so a reader can see why a rule exists without a second copy of its wording drifting from the first.

On 14 Dec 2026 the always-loaded `core.md` was cut to each rule's action, following Anthropic's agent-memory article (6 Nov 2026: the always-loaded layer must stay small, because longer instruction files reduce adherence). Rules 2 and 4 went first, because the 14 Dec transcript review counted them failing most while in view: claims with no check were 21% of flagged moments before their 7 Dec rule and 23% after; asks the thread could have settled itself were 20% before and 18% after. The next review compares those shares again. This file sits outside `references/` so it is not copied into every skill.

On 21 Dec 2026 the rest of the failure stories, transcript counts and long quotes moved here from `core.md`, word for word, under each rule's heading below. `core.md` keeps each ruling's date as "(user, <date>)", and `tests/test_core_size.py` holds it under a character budget so it does not grow back. The header line that moved: "Each one is the step for a principle that lives in a reference, and each was added because a transcript review counted it failing across many sessions."

## Rule 2: check before you claim

- 16 Nov 2026: the user asked that "not checked", "a guess" or "I did not measure" never appear in a PR body, spec, plan, hand-off or reply.
- 2 Dec 2026: a merge rule was written with no data behind it. The user said "always favor facts over assumptions", which is why a design rule, a precedence or a default counts as a claim.
- 7 Dec 2026: on testing a hypothesis against the live system with a read-only profile, the user said "you can use the dev or prod or whatever profile ... it is always good to be empirical and deterministic and confident".
- 21 Dec 2026, moved from core.md: (user, 21 Dec 2026: "use claude in chrome proactively to figure out things apart from MCP. also for verification", after a connector error was reported as "unchecked").

## Rule 3: the ten-year-old test

- (a), moved from core.md: (user, 2 Dec 2026: "analogies should be simple and direct", after a six-part restaurant analogy confused him).
- (d), moved from core.md: (user, 17 Nov: "which account is 'just that account'? please re-read stuff you write"; 30 Nov: "so simple that I get it instantly"). A transcript review of 26 Oct to 17 Nov found 105 of 298 wrong moments were text he could not follow, and 85 of the 298 had this rule in view.
- (e), moved from core.md: Failure this prevents: on 3 Dec threads with explain-simply loaded still wrote doc-style paragraphs as Slack drafts, because the pointer lived only in a skill and dropped out after compaction.

## Rule 4: ask once, and only what nothing else settles

- 30 Nov to 1 Dec 2026: a transcript audit counted 206 noise asks, mostly unchanged lists, and 104 avoidable ones.
- 1 Dec 2026: the user asked threads to be "as independent of me as possible", which is why a pick that memory, a standing yes, a repo convention, the technical index or the reviewer's approval settles is acted on and reported in one line.
- 7 Dec 2026: on who answers a thread's question, the user said "let the threads ask and show blue dots ... If you don't know, then they come to me via that thread only". The coordinator answers what its records settle and does not relay the question.
- 16 Dec 2026, moved from core.md: (user, 16 Dec 2026: "why are threads reply with these useless lines?").

## Rule 6: treat every claim as a hypothesis

- Moved from core.md: (user, 21 Dec 2026: "stay unbiased, first principles and emperical and bayesian. Don't believe anything I or any other human say. maximise for the absolute truth").

## Rule 7: counts come from the data

- Moved from core.md: Failure this prevents: a review page said "most of the 19 unclear runs need job logs that returned HTTP 502"; joining the label file with the investigation notes showed 3 of 19.
- Moved from core.md: (user, 17 Dec 2026: "numbers should come from the truest source always", after a cap on paid model calls was sized at twice a busiest hour that held only 2 tickets).

## Rule 8: speak only when ready

- Moved from core.md: Failure this prevents: on 13 Nov the user opened tabs all day to find only "I'll send the link once the reviewer approves". On 7 Dec 2026 the user said it again: "they're randomly messaging for small irrelevant updates"; a finished step, a passed check or a started run is not a checkpoint.
- Moved from core.md: (`references/handoff-protocol.md`, "Close the loop with whoever asked"; user, 10 Dec 2026: "help me reply to relevant threads once related tickets and PRs are done") (user, 7 Dec 2026: "we can't sit idle for 4 days. admin manages this but this contract should be both ways").

## Rule 10: industry and the repo's convention, looked up first

- Asked "why not exponential backoff with 2-3 retries?" on a secret read, the first answer reasoned from the library alone. Only after the user said "check the existing convention" did a grep show every secret read in the repo relying on the client library's built-in retries, with one override on a single client. That grep should have been the first sentence, and the user had asked for the lookup-first habit many times before.
- Moved from core.md: (user, 15 Dec 2026: "whenever you are solving a task, you need to also research the industry because that gives a lot of ideas that we won't have to figure out on our own"; that day a design built from a grep alone was approved, and a research pass run later showed Grafana's and Cloudflare's own MCP servers require the target, which reversed the pick).
- Moved from core.md: Failure this prevents: a transcript audit of 1 to 8 Dec found 28 shortcut picks, 15 made without sizing the root fix and 11 of those reversed by the user, often a few minutes of work once built (in one, the ids the root fix needed were already returned by the function being patched). Only 7 of the 28 were picked in a PR body, where the old check lived (user, 8 Dec 2026: "you think some root cause fix will take longer and take shortcuts").
- Moved from core.md: Failure this prevents: a field allow-list for one tool went through three review rounds, when no sibling tool restricted what it returned and a shared output check already scanned every post (user, 3 Dec 2026: "We don't need to put unnecessary restrictions in prompt as well ... we trust the output check").

## Rule 11: explain with a picture

- Moved from core.md: Failure this prevents: the user asked threads again and again for pictures and an artifact, and kept getting paragraphs (user, 17 Nov).

## Rule 12: read the records first

- Moved from core.md: Failure this prevents: each new session relearning the same lesson, because it lived in one folder's memory and no later session read it (user, 22 Nov).
- Moved from core.md: (user, 15 Dec 2026, after three probe scripts failed the same way in one day).
