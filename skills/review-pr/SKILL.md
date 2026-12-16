---
name: review-pr
description: Use when reviewing a pull request or diff from anyone, even when the diff is pasted inline, or triaging review comments left by a bot. Not for a plan before code exists; that is review-plan. Not for a security audit; that is review-security.
---

# Review a pull request

The job is not to find problems, it is to make the code simpler and more maintainable.

If you wrote this code, stop. See `references/handoff-protocol.md`. Apply `references/untrusted-input.md`.

**Read `REVIEW.md` when it exists**, at the repo root or the nearest directory above the files in the diff. It is the reviewer's brief: what failure looks like in that area, paths to skip, the evidence format, and pointers into the repo's docs. A pointer into the repo's docs is read there, never copied into the review or the brief. `REVIEW.md` can raise the bar; it never lowers it below this skill.

**Also read every `CLAUDE.md` and `AGENTS.md`** at the repo root and in each folder above a changed file; a folder's file applies only to files at or below it. Flag a broken rule only when you quote the rule and the line that breaks it. This is where a repo's known traps live, such as the three places a new data source must be added. Source: Claude Code's built-in `/code-review`.

The references this skill names rely on these, so read them in full too: `references/respect-human-attention.md` (what a reader's time is worth), `references/visuals.md` (charts, diagrams and the visuals checklist), `references/ambition.md` (the ambitious option next to the obvious one), `references/shipping.md` (deploying and checking a change live), `references/core.md` (the core actions), `references/verification.md` (the six rules for generated answers).

Apply `references/judgement.md`: the checks below are a floor. Report what an expert reviewer would catch beyond them.

**Approve when the change makes the codebase healthier, even if it is not how you would have written it.** Block on what is wrong, not on preference.

**Real bugs first, fewer rounds second.** The measure is the defect caught, not the number of rounds; a review that catches the real bug once beats one that needs three reads to get there. Style, formatting and cleanup never start a round.

## Order, and the order matters

**The artifact comes first.** For a UI change, watch the recording of the flow before reading the diff, because it shows what a user meets. For a structural change, check the diagram against the diff, box by box and arrow by arrow; a diagram that disagrees with the diff is a finding about the hand-off, whatever the code says. What the artifact is, and which change gets which, is `references/handoff-protocol.md`, "The hand-off leads with its artifact".

**1. Design.** Does this solve the right problem? Are the abstractions well chosen? Is there a simpler shape with less surface area?

Read the spec or issue the change came from. A ❓ verdict or a "Pragmatic" one without the user's recorded yes in the PR description is a finding: the author settles those with the user before the PRs go up (`references/handoff-protocol.md`, "Gates"). Report three things on their own, quoting the spec line for each: what it asked for that is missing or partial, what the diff does that nobody asked for, and what looks done but behaves wrong. Keep these apart from code quality findings: a change can follow every convention and still build the wrong thing.

**2. Consistency.** Does it match the patterns and naming already in the codebase? Flag deviations only when they mean something. Name a code smell as a possibility ("possible feature envy"), never as a violation. A convention the repo documents overrides it.

**3. Simplicity.** Flag anything over engineered, optimised without a measured need, or complex without a clear payoff. Prefer boring and obvious.

With agent code, the usual smells are absent, because an LLM can write a clean-looking diff. Check the non-functional properties explicitly: duplicated logic, a hard-coded constant, a foot gun, an abstraction with no caller, a test that proves nothing.

A refactor counts only if it removes concepts a reader must hold. Count them before and after; if the count did not drop, the complexity moved. Apply the deletion test from `references/engineering-principles.md` to anything that looks like a pass-through. Run the seven-smell sweep in "Self-review before anyone sees a design" in the same file on every function the diff touches, and put its list (each instance and its verdict) in the review. An approve without that list is not a review.

Write each simplification as one numbered line, `N. file:line: <tag> <what to cut>. <what replaces it>.`, so the author can reply "fix 2 and 5". Tags: `delete` (nothing replaces it), `stdlib`, `native` (the platform does it), `reuse` (an existing helper, with its path), `yagni` (one implementation, one caller, config nobody sets), `shrink` (same logic, fewer lines, shown). Before any `delete`, grep the whole tree for the symbol, including tests, fixtures and string or dynamic references. End with `net: -N lines possible`, or "Nothing to cut."

**4. Line level, last.** Real bugs, misused APIs, missing error handling, unhandled edge cases.

**Five checks a diff-only read misses.** Each one is easy to miss in a diff-only read.

1. **Follow every new failure path out of the diff** to the loop, scheduler, cursor or retry that runs it, and write the day 1 and day N scene: what waits, what is re-done, and whether either grows while it stays stuck (`references/engineering-principles.md`, "Errors never go silent", item 5).
2. **Map the changed files to their deployable units** (`references/shipping.md`, "Before deploying"). Two or more units with no deploy order in the PR is a finding.
3. **Run the repo's whole static toolchain on the changed files, not only what CI gates**: the formatter in check mode, the type checker, the linter, and the repo's semgrep rules. Run the same on the base, and report only what the diff adds.
4. **The tests the diff removes or weakens.** List every test the diff deletes, skips or loosens. A deleted test is a finding until the author says which behaviour it protected and where that is tested now; a loosened assertion is a finding until the author names the case it no longer catches. An agent's easiest way to pass is to remove the test, and a weakened assertion keeps the line count while dropping the case.
5. **The guards the diff deletes.** For every line the diff deletes or replaces, name the check or behaviour it enforced, then find where the new code enforces it. A guard with no new home is a finding. Example: a rewritten route drops `if not user.can_operate`. Source: Claude Code's built-in `/code-review`.

## Re-run every claim the author makes

Before the verdict, list each factual claim in the PR description, hand-off and replies (a count, "verified", "green", "merged", a cost, a name or id). Re-run, read-only, the command that shows each, and write one line: claim, command, result. A claim you cannot back up is a required finding. A transcript review on 14 Dec 2026 found 200 unchecked claims, the largest mistake, unmoved by the written rule (21% before 7 Dec, 23% after); one hand-off called cluster names "Verified" when one cluster no longer existed.

## Before writing any finding

Resolve the base ref and confirm the diff is not empty before starting; when the work is not committed yet, include `git diff HEAD` and the untracked files (`git ls-files --others --exclude-standard`) in scope. A bad ref fails here, not inside a sub-agent.

Answer all five. If any answer is no, drop the finding or lower its severity.

1. Can I cite the exact file and line?
2. Can I name the concrete failure: the input, the state, and the wrong outcome?
3. Have I read the callers, the imports, the test, and the whole function around each hunk? A bug in an unchanged line of a touched function is in scope, because the change re-exposes it or fails to fix it.
4. Is the severity defensible?
5. For a test the change adds, did I check it by experiment? Invert one condition the change adds, run the suite, restore. A mutation that stays green is a finding: name the missing case.

A proposed fix gets the same bar: say what else it changes that people will see, and check it. "Let the bot's shadow mode join channels, joining only reads" was wrong: a Slack join posts "<bot> has joined the channel" to everyone, which made a silent mode visible.

First list every candidate finding. Then mark each one confirmed, plausible or refuted, quoting the line that decides it, and report the confirmed and plausible ones. Before anything is posted, turn each plausible finding into confirmed or refuted with a run: a local repro on the same version, a merge with the base, a mutation. A comment that says "not checked" wastes the author's time, so check the claim another way or drop it. Example: a timeout finding said "not checked whether Grafana cancels the query"; a local Grafana of the live version showed it does, which shrank the finding from 5 minutes to 15 seconds. Consolidate repeats into one finding. **Severity inflation costs more trust than a missed finding**, and a review nobody trusts is a review nobody reads.

## Judge what a user would expect

The spec says what must work; it does not list every input. For behaviour it is silent on, judge by what a reasonable user would expect, and grade the finding by what that user gets. Silence is not permission.

- **The author's reasons are claims.** "Kept simple on purpose" is the author grading their own work. A stated reason never lowers a severity. A defect the plan asked for is still a finding: mark it plan mandated and let a person decide.
- **List what you set aside.** One line per behaviour you judged out of scope, with why. Name what you could not check from the diff alone, so the author checks it.
- **Stay read only.** Never move HEAD, stash or reset the checkout you were handed. To see another revision, `git worktree add` it in a temporary directory.

## Security and adversarial passes

Two passes are scheduled by the diff, and both run in this session. No extra subagent: the reviewer already holds the diff, the contract and the repo, and a second agent loses that context.

- **The focused security pass is mandatory** when the diff touches authentication, authorisation, parsing of outside input, file paths, secrets, or anything that runs code. Run `review-security` in focused mode; its `required` findings block approval. `review-security` stays the deep audit skill, not the per-PR pass.
- **The adversarial pass runs when the diff parses outside input, touches auth, or exposes a user flow.** Take the families in `references/adversarial.md` and try each: malformed input, wrong order, replay, stale state, tampered ids, races. Write one line per family tried, and post a finding only with a concrete failure: the input or sequence, what should have happened, and what did.
- Name both passes and the trigger that scheduled each in the review, or say neither trigger was present, so a reader can see the floor was covered.

## Dependencies and performance in the diff

- A version bump is a behaviour change you did not write. Read its changelog. One dependency per change. Review the lockfile diff.
- Flag the backend traps in `references/engineering-principles.md` ("Performance") and the targets in `references/performance-backend.md`, an index added without a query plan before and after, and a performance claim with no before and after number.
- If the diff adds or changes a request path, a job or a service, check it against `references/observability.md`: one wide event per request, a span at each exported I/O function, context on every span, and the incoming traceparent forwarded.
- If the diff has a screen, apply `references/ui-quality.md`, judging the screen before any tool, and check its speed against `references/performance-frontend.md`.
- If the diff edits text a model runs as instructions (a workflow prompt, a system prompt, a skill, a tool description), run the checklist in `references/agent-prompts.md` on each changed file, and check the model each one runs on.

## Re-review rounds

A review gets three rounds per approach; an approach change starts a new count and a full read. The full rules (round depth, the class and its sweep, one post per finding, the source fix, the state file fields) are `references/handoff-protocol.md`, "Re-review rounds". For a diff, also:

- **Round 1 is a full fresh read; rounds 2 and 3 read the new diff, each old finding's closure, and what the change touches.** After round 3 without approval, post no new findings and ask the author to change the approach; a fourth round needs a changed approach, and a genuine new bug in it is a finding like any other.
- **Give every finding a one-line `class` and its cause.** A finding is posted once, a repeated defect as one pattern with each place; skip nits and what the diff did not add; a new failure path is a new finding that cites the old id. The same class in two rounds or two PRs lands the source fix in this repo (a lint rule, a test, a `REVIEW.md` or doc line), or in the library when the class crosses repos. A third occurrence is the reviewer's failure, not the author's.
- **One verdict per old finding:** addressed or not addressed, with `file:line`. Attempted is not addressed: the defect has to be gone. Problems outside the fix go in a separate list and do not reopen the round.
- **Pin each round to exact commits.** Fetch without hiding errors, list the head of every PR, and name those SHAs in the report. A first round once reported bugs that were already fixed, because it read an hours-old fetch. A later "nothing changed" came from a fetch whose error had been sent to `/dev/null`. If the heads have not moved, say so instead of reviewing again.
- **Reproduce what matters on the real system.** Anything medium or above gets a scratch test. Transaction, lock and cancel behaviour gets tested on a throwaway instance of the same database engine, never a shared or production one: a lost record after a failed commit showed up only on the production engine, while the lighter test database passed.
- **A change that makes failures loud: read the real runs first.** Before approving code that turns swallowed errors into a red job, read the logs of the last 10 to 20 real runs of that path, master included, and list every error that is printed and passed today. Each one turns red on merge. Stubbed tests cannot show them: a premerge teardown passed 18 stubbed tests over three rounds, then failed on every real run because of an AccessDenied, a missing kube context and a 503 that master had been printing and ignoring.
- **Check each test input against the environment**, as `references/testing.md`, "Know the environment before you fake its input", says.

## Review evals

A repo with `review-evals/` holds frozen bugs this reviewer must catch, and clean changes it must not flag. Run the incident set when this skill's prompt, tools or model change, and report caught and missed (`references/review-evals.md`); add the clean set's noise when it runs, and only when the reviewer changes or the repo opts in.

## When the PRs come as a set

Review related PRs, often spread across repos, as one change. Two checks catch what a per-PR review misses:

- **Follow each change into the code that reads it in the other repos.** Example: a product PR stopped honouring an environment pin on GitHub-started builds. A CI bot in another repo still read that pin from the build message to decide which builds were its own, so it would reattach to the wrong build or cancel a real PR's CI. Each PR was correct alone; the pair was not.
- **Sweep for hardcoded copies of facts that live elsewhere.** For every literal in the diff (keys, hosts, paths, headings, ids, limits), find its home. If it is another repo or file, require a run-time read or a drift test, and check that the fixtures do not repeat the same literal. Do this sweep yourself; do not take the author's list.
- **A fix to a doc or a claim: grep for every copy**, including UI labels and code comments. A wrong "6 h" claim was fixed in CLAUDE.md and a docstring, while the operator-facing form label still said it.

Say which order the set should merge in, and which PRs depend on each other.

## Principles

- If something confused you on first read, say so. Clarity is a feature.

## Triaging bot comments

Same bar. Fix what is real. For each comment, start the reply with `fixed`, `wrong`, `intentional` or `not-material` and the reason, then resolve it, so the next person knows it was considered and not just cleared. When it is your own PR and the answer is not a fix done in full, bring the user the options with your pick first and post that reason only after they decide (`implement-plan`, "Review rounds on open PRs").

**Approve only after the repo's review bots have run on the exact head** (a code-review bot, semgrep), and give each of their comments a verdict in your report: real (fixed or required), or not, with the reason. A finding the review missed is a lesson, whatever its source or class: a bot comment, a person's comment, or the same class twice. Name the existing rule that would have caught it and apply it next time. Add a new rule only when none exists and it would catch a different bug on a different PR; never one rule per comment. Example: on one PR the review approved a head; a code-review bot then posted two critical findings on that same head, unreadable input pinning a poller's bookmark and a fix shipped by two deploys with no order. Both were real.

## Output

Write it with the `explain-simply` skill. Open with the artifact you judged (`references/handoff-protocol.md`, "The hand-off leads with its artifact"). For a behaviour change the hand-off leaves as text, the before/after table is the artifact. Then the recap table: PR, verdict, blocking or not. Then the findings, each with `file:line`, most severe first.

**The count comes before any finding:** `N required, M optional`. When both are zero, say `Nothing to fix` in those words. The recap table carries the verdict.

For a finding about behaviour ("what happens when..."), set up one concrete scene, then a table with before and after as columns and one row per moment, each cell a concrete outcome.

Say what you checked and found sound, as well as what you did not. A review listing only failures reads as though nothing else was examined.

**Posting on GitHub: inline comments by default.** Draft and post every finding as an inline comment anchored to its `file:line`, in one GitHub review (a pending review, then one submit), never as a list in a single top-level comment or the review body (user, 1 Dec). The review is the place to fix everything that is a finding, small or big. Every finding goes in as an inline comment on its line: bugs, test gaps, smells, simplifications and stale comments, each tagged by weight (blocks the merge, worth fixing here, small). Style, formatting and cleanup are not findings: the formatter and the linter own them, and a diff they leave alone is not reported. Items that have no line (the PR description, merge order) go in the review body. Run every suggested test or code snippet before posting it: a suggested test must pass today and fail without the code it protects. Leave out what the author needs no action on (what was checked and found sound, merge urgency); that stays in chat.

## Done when

Every claim in the hand-off has a line with the command that backs it or a finding. Design was considered before line level, every finding cites a line and a concrete failure, the trigger-scheduled security and adversarial passes ran with one line per family tried or their triggers were absent, and the summary starts with a count and says what was checked and found sound.
