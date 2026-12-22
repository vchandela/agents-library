# Handoff protocol

Who proposes, and who judges.

## Contents

- The rule
- What separation means
- The hand-off leads with its artifact
- One hand-off for the whole plan, as a run sheet
- Close the loop with whoever asked
- The message to the user leads with the decision
- Gates
- What the reviewer receives
- Sorting the findings
- Ending a session
- Several agents, one branch
- Re-review rounds

## The rule

**The agent that produced the work does not review the work.**

An agent reviewing its own plan re-reads its own reasoning and finds it convincing, because it is the reasoning it just chose. The bias is structural, not a matter of effort or prompting.

Never call work independently verified when the agent that produced it is the one that checked it.

## What separation means

| Step | Runs where |
|---|---|
| Write the spec | any model |
| Write the plan | any model |
| **Review the plan** | **fresh session, different model family, or a stronger model in the same family** |
| Implement | any model, after the review approves |
| **Review the code** | **fresh session, and not the one that wrote the code** |

A fresh session is the minimum. A different model family is better, because two models from one family share failure modes.

## The hand-off leads with its artifact

A PR or a hand-off opens with its artifact. The artifact is the smallest thing that lets the reader judge the change, and the reader sees it before any summary.

| The change | The artifact it opens with |
|---|---|
| **Structural:** what calls what, what moves, how the pieces fit | A diagram of the shape of the change: ASCII or mermaid, or a diff of the shape the reader already knows, with `+` and `-` lines |
| **UI:** what a user sees and does | A screen recording of the changed flow, made as `references/visuals.md`, "Recordings", says |
| **Product:** a behaviour a spec names | The spec link |

A one-line fix, or a change whose code diff is the clearest view, opens with that diff; no diagram is needed.

After the artifact comes the caption, in this order: what the change does and why, the risk, how to revert, and what to watch and when. Text is the caption, never a substitute for the artifact.

**Text is not banned.** Decisions, risks, exact commands, numbers and legal or finance claims stay in text, because a diagram cannot be diffed or audited. A change with no visual or structural shape stays text.

The state file records each artifact's link and source path, so the author, the reviewer and the user open the same thing.

## One hand-off for the whole plan, as a run sheet

Bring the user every PR of a spec or plan in one hand-off, never one PR per merge cycle. Every PR in it is reviewer-approved and green.

Close the hand-off with a run sheet, in order:
- what to merge;
- what to run between merges, such as an apply, a backfill or a dispatch;
- what to merge after.

Example: "merge #11, #12 and #13; then say yes and I run the backfill; then merge #14".

Stop at a stage only when a later PR truly can't be written or tested until an earlier one is live, for example a schema it reads or a role it assumes. Even then, give the whole sheet up front and mark the stop. Batch tasks across the plan the same way: one round of review and one hand-off for as much as can ship together.

Why: the user asked for it (3 Dec 2026: "batch more and more tasks together") after threads split work into too many hand-offs.

## Close the loop with whoever asked

When the work started from a Slack thread the user pasted (someone's report, ask or bug), the thread owns closing that loop. Keep the link in your state file from the start. Once the fix is merged and live, check that it's live, then give the user two things in the same message:
1. **Where to reply:** the thread link, and who asked.
2. **A draft reply**, written with the explain-simply skill in the user's Slack voice (`references/writing-surfaces.md`, "Slack drafts the user will send"). It says what was wrong, what changed, and what the person will see now, with one real example. It goes in a plain code block and ends "Rewrite this in your own words before sending."

When several pasted threads close together, give one draft per thread. When the work ships in stages, write the draft once the stage that fixes the person's problem is live, not before.

Why: the user, 3 Dec 2026, so "we don't miss out on giving back feedback" to the people who reported things.

## The message to the user leads with the decision

When work reaches the user, the reply in their tab opens with what they must do and what it unblocks. It takes three lines or fewer: the link, the one decision or action (merge, approve, answer question N, run this command), and what waits behind it. Everything else sits below one "Detail" line, and the user can skip it: what was checked, the review rounds, the CI runs. A turn with nothing to decide is one short line (`references/core.md`, rule 8), never a report. When the change swaps one process for another, the plain meaning of the new thing and one real example, today next to later, come before the detail.

Why: on 30 Nov 2026, 15 messages in five work threads carried a decision or a hand-off, with a median of 205 words and a longest of 452. Also, 5 of 22 turns woken by another session were progress reports with nothing to decide (user: "make sure I only read what truly needs me"). `scripts/quiet-turn-log.py` counts the second kind.

## Gates

- **Implementation does not start until the plan review approves it and the user then approves the plan.** Not "mostly fine". Approved.
- Rounds continue while each round finds a real defect, three per approach; after that the approach changes or the flow stops ("Three rounds, then the approach"). When author and reviewer disagree about a requirement, a human decides.
- **A finding is required only when it shows a failure against the contract or correctness,** with a repro or `file:line`. Anything else is optional: it goes to the user in the hand-off and never starts another round. A reviewer asked to find gaps will report some even when the work is sound, and chasing every one leads to over-engineering. Optional findings are posted the way `review-pr` says, tagged as small, and they never start another round (Anthropic's AI-native SDLC playbook; Ramp's reviewer flags only release-blocking bugs).
- **A PR reaches the user with no open comment threads, from anyone.** A person, a review bot, a linter or scanner bot, or another agent: every comment on the PR is the author's to answer before the hand-off, not the user's to find. For each one, fix it in full and reply `fixed in <sha>`. When the answer is anything else, bring the user the options and your pick first (`implement-plan`, "Review rounds on open PRs"), then reply and resolve. Check it on the exact head you hand over, with a command, and name it in the hand-off, for example `gh api graphql -f query='{repository(owner:"o",name:"r"){pullRequest(number:N){reviewThreads(first:100){nodes{isResolved}}}}}'` returning no `false`, plus no unanswered top-level review or issue comment. A comment that arrives after the hand-off reopens the loop: handle it, then hand off again. Findings you declined still go in the hand-off with their reason, so the user can overrule them. Failure this prevents: the user opened PR links marked ready, found pending comments, and sent the thread back for another round of fixes, tests and review; the user said "it's better if the threads only own this stuff" (9 Nov).
- **Settle every pragmatic decision and every ❓ before the PRs go up.** The user's part at the hand-off is to read the description and merge the stack, nothing else (user, 1 Dec 2026). So before you open or hand off a PR, sort each decision and gotcha that would read "Pragmatic" or "❓":
  1. **Make it long-term yourself** when you can, within the plan's scope, with your reviewer. This sizing happens at the moment of choosing, not only at the hand-off: a plan row, a reply to a review comment, an ask to the user and a fix for your own failing test each pick a fix, and 21 of 28 shortcuts sampled from 1 to 8 Dec were picked at one of those, before any PR body (core rule 10). First check the premise that makes the long-term option look expensive: read the code or the data that owns the value, never assume it. Then write the long-term option's size next to the row, in lines, tests and review rounds, and say whether it needs a new resource. When it fits in the same PR under the PR size rule and needs no new resource, do it there. When it needs its own PR, raise it in the same stack. Failure this prevents: a PR (2 Dec) marked "backfilled rows carry today's value" as Pragmatic, because "the records do not carry it". An earlier step already saved the value for each run, which one read of its config showed. The long-term fix was about 40 lines and 2 tests, done in the same PR.
  A gotcha is handled or settled with the user, never labelled "nothing to worry about".
  2. **What is left goes to the user as one batched ask, before the PRs are raised.** That includes every long-term option too big to fit in the PR or its stack: the user decides whether it is worth it, never the author alone (user, 2 Dec 2026). Ideally that happens at the plan stage. Each item says the pragmatic choice, the long-term option and what it would take, the ❓'s question, and your pick. The user either helps make it long-term, decides it, or accepts the pragmatic choice.
  3. **The hand-off then carries only ✅.** Every verdict is long-term, or pragmatic with the user's recorded yes and its date ("✅ Pragmatic, <user> accepted 1 Dec: …"). A ❓ that appears only in the PR description is a hand-off that is not ready.
- **Full transparency: every decision and every gotcha you found is in the PR, including the ones that look bad.** "Only ✅" means each problem was settled, never that a problem was left out to make the table look clean. A row the user accepted stays visible as "✅ Pragmatic, <user> accepted <date>"; a known risk, a limit or a case the change does not cover is a gotcha row with its verdict. Dropping a decision, softening a risk or hiding it under Details to look long-term is a false report. Intellectual honesty comes first: the user would rather read an uncomfortable row than find the problem in production (user, 2 Dec 2026: "They shouldn't game it by keeping only long term decisions or unharmful gotchas silently ignoring the other problems").
- **A review bot is never waited on, but its review on the head is always read.** Don't start a wait for it or re-request it. But run the thread count and the reviews listing in the same command as the hand-off, on the head you hand over: `gh pr view N --json headRefOid,reviews` plus the reviewThreads count above. When the repo's bot writes the commit it reviewed into its review, check that it names that head. Every bot thread present is fixed or declined, replied to and resolved before the hand-off, like a person's. If the bot has not reviewed that head yet, say so in the hand-off, and when it posts, handle its threads and recount before the user merges. A count taken before the last push, or minutes before the hand-off, does not count. Failure this prevents: a PR went to the user as "0 open threads", counted a few minutes earlier; the bot then posted 3 inline threads on that head, one a real regression (a pattern for one command also matched a longer command with the same start), and the reviewer's approval and green CI had both missed it (user, 4 Dec 2026: "not sure why don't you check this before giving me PRs to review"). This replaces the 13 Nov rule that an open bot thread did not hold a hand-off.
- **A PR reaches the user with a description that matches its exact head.** Before the hand-off, reread the title and the whole description against the final diff, and fix anything stale: a decision reversed in review, a step, file, number, commit or base that changed, a rollout order, a "TODO" or "WIP" that no longer holds, a claim about a test or a live check. It carries **How to revert** and **What to watch, and when**, or points at the rollback plan in `references/shipping.md`. Say in the hand-off that you did. Failure this prevents: the user read descriptions that still said what earlier rounds did and had to ask the thread to correct them (user, 13 Nov: "make sure that the description is up to date and there is no stale information"). Example: one PR's rollout still told the reader to edit an SSM map that the gateway never reads.
- **Approve only on evidence about the exact head:** green CI on it, and for code that reads or writes real data, one real run or a real sample, never stubs alone.
- A human reads the plan before implementation begins. The agents check each other; they do not replace the person who knows what is wanted.
- `scripts/pr-links-check.py` sends back, once, a reply that names a PR as a bare number without its link.

## What the reviewer receives

- **A written brief, never your session history:** what was asked, the spec or plan path, the commit range, and the project wide constraints.
- **The artifact and the contract it must meet. Never the author's conclusion.** Handing over "this is thread-safe" gets back agreement with "this is thread-safe".
- Record the starting commit before the work begins and review `start..HEAD`. `HEAD~1` silently drops every commit but the last.
- The reviewer lists what it sees in its own words before reading any summary the author wrote. A deterministic tool's output (linter, detector, scanner) reaches it after its own judgement is written, not before.
- **Never pre-judge.** A brief that says "do not flag", "at most minor" or "the plan chose this" is sparing you a review round.
- **The author's account of a fix is not evidence.** The reviewer checks the fix in the artifact itself.
- Neither the implementer nor the reviewer spawns its own reviewer. Name the model explicitly when you dispatch; an omitted model inherits the session's, which may be the wrong tier.

## Sorting the findings

Sort each finding, first match wins: the contract was unclear (fix the contract), real and must change, real but accepted as a trade-off (write it down), or noise from missing context (ask what context would have prevented it). Zero actionable findings across two rounds that each raised real issues means the author is validating, not reviewing. Stop and ask the human.

After three rounds without approval, the reviewer stops posting findings and asks for the approach to change; a fresh session on a stronger model, with the findings and what was tried, is one way to change it.

## Ending a session

Decide at the end of a phase, never in the middle of one. Take the first that fits:

| Question | If yes |
|---|---|
| Does the next phase need this session's reasoning word for word, and is there room left? | Continue |
| Is everything here disposable? | Clear |
| Is the work moving to another harness, repo or person, or splitting off a side task? | Write a handoff file |
| Can the next task run with nobody watching? | Send it to a sub-agent |
| Otherwise | Compact, saying what the next phase needs |

A handoff file goes in the OS temp directory, not the repo. It points at the spec, plan, commits and issues by path rather than restating them, names the skills the next session should load, and holds no secrets.

A handoff file opens with the date and time it was written. Every claim in it was true then and may have moved since. The next session re-checks branches and PRs before acting on a claim, for example that a PR is "still open" (Matt Pocock's `handoff`).

## Several agents, one branch

- **Claiming the branch before a push-bound run**, and the other rules for sharing one main branch: `references/shipping.md`, "Several sessions, one main branch".
- **One ledger of instructions, in a file every agent reads**, so nothing the human said lives only in one agent's context.

## Re-review rounds

When the same work is reviewed again after fixes, the reader needs to see what the fixes did, not a fresh list that looks like churn. Applied by ship, review-pr and review-plan.

### Three rounds, then the approach

A stage gets three rounds per approach; an approach change starts a new count and a full read.

- **Round 1 is a full fresh read.** List everything you can find.
- **Rounds 2 and 3 read three things:** the new diff, each old finding's closure, and what the change touches: callers, imports, tests and failure paths.
- **After round 3 without approval, post no new findings.** Ask the author to reconsider the approach, and name the evidence that the approach, not the line, keeps failing. Stop. A fourth round happens only after the approach changes, and its verdict says what changed; a genuine new bug in the new approach is a finding like any other. A different design, a fresh session or a stronger model is an approach change; another reading of the same approach is not.
- **The state file's `round` is a gate, not a note.** The author does not send round 4 until the state file records `approach_changed` with what changed, and the reviewer refuses a round 4 request without it.

### Every finding

- **Tag every finding by origin:** **new** (added since the last round), **caused by a fix** (a fix from the last round introduced it), or **old** (already there last round).
- **Give every finding a one-line `class` and its cause.** The class is the kind of failure in two or three words (`error-path`, `input-validation`, `stale-copy`); the cause is why it happened. The author fixes every instance of the class, not only the quoted line, and replies `fixed in <sha>; swept N other places, found M`. The reviewer checks the sweep, not the count.
- **A finding is posted once.** A new failure path is a new finding that cites the old id. A re-post is a reviewer defect.
- **The same class in two rounds or two PRs lands the source fix in the same flow:** a lint rule, a test, a `REVIEW.md` or doc line in the repo, or the library when the class crosses repos. A third occurrence is the reviewer's failure, not the author's.
- **Hold severities steady.** An old finding moves up a level only when the reviewer shows a new, concrete failure path. A fresh reviewer rating it higher is not enough.
- **Make the trend honest.** If the count of serious findings rises, say in one line whether that came from new work, from fixes, or from old work seen differently.
- **Brief helpers the same way.** Give reviewer sub-agents last round's severities and tell them to keep those levels unless they can show a new failure path.

### Replying to a finding

- Start every reply with one of four words and the reason: `fixed` (with the sweep), `wrong` (the line or contract that shows it), `intentional` (the contract or a written trade-off says so), or `not-material` (no user-visible failure, with the impact).
- Record every finding in the state file: id, severity, origin, class, round, outcome, and `survived`. `outcome` is null until a reply, then the reply word; `survived` is true when the fix was still there at the merge. The coordinator reports the weekly trend from these fields, never a per-PR count.
- **Style, formatting and cleanup never block and are not posted as findings.** The formatter and the linter own them; a finding is a failure of behaviour or the contract.

