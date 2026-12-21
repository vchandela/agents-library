# Core rules: the evidence

The rule text is `references/core.md`. This file holds only the dated evidence behind each rule, so a reader can see why a rule exists without a second copy of its wording drifting from the first.

On 14 Dec 2026 the always-loaded `core.md` was cut to each rule's action, following Anthropic's agent-memory article (6 Nov 2026: the always-loaded layer must stay small, because longer instruction files reduce adherence). Rules 2 and 4 went first, because the 14 Dec transcript review counted them failing most while in view: claims with no check were 21% of flagged moments before their 7 Dec rule and 23% after; asks the thread could have settled itself were 20% before and 18% after. The next review compares those shares again. This file sits outside `references/` so it is not copied into every skill.

## Rule 2: check before you claim

- 16 Nov 2026: the user asked that "not checked", "a guess" or "I did not measure" never appear in a PR body, spec, plan, hand-off or reply.
- 2 Dec 2026: a merge rule was written with no data behind it. The user said "always favor facts over assumptions", which is why a design rule, a precedence or a default counts as a claim.
- 7 Dec 2026: on testing a hypothesis against the live system with a read-only profile, the user said "you can use the dev or prod or whatever profile ... it is always good to be empirical and deterministic and confident".

## Rule 4: ask once, and only what nothing else settles

- 30 Nov to 1 Dec 2026: a transcript audit counted 206 noise asks, mostly unchanged lists, and 104 avoidable ones.
- 1 Dec 2026: the user asked threads to be "as independent of me as possible", which is why a pick that memory, a standing yes, a repo convention, the technical index or the reviewer's approval settles is acted on and reported in one line.
- 7 Dec 2026: on who answers a thread's question, the user said "let the threads ask and show blue dots ... If you don't know, then they come to me via that thread only". The coordinator answers what its records settle and does not relay the question.

## Rule 10: industry and the repo's convention, looked up first

- Asked "why not exponential backoff with 2-3 retries?" on a secret read, the first answer reasoned from the library alone. Only after the user said "check the existing convention" did a grep show every secret read in the repo relying on the client library's built-in retries, with one override on a single client. That grep should have been the first sentence, and the user had asked for the lookup-first habit many times before.
