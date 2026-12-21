---
name: write-plan
description: Use when a spec exists and an implementation plan is needed before code is written. Not for writing the spec, and not for implementing the plan.
---

# Write an implementation plan

The agent implementing this has no background. Everything it needs goes in the plan.

Apply `references/engineering-principles.md`: DRY, YAGNI, KISS, SOLID, cut premature optimisation.

The references this skill names rely on these, so read them in full too: `references/core.md` (the core actions), `references/verification.md` (the six rules for generated answers).

For each mechanism the plan builds (a cache, a queue, a lock, a shard key), check its entry in `references/system-design/index.md` and give the way it fails a step or a test.

The toolbox's entries, each read in full when its problem comes up: `references/system-design/api-and-edge.md`, `references/system-design/caching.md`, `references/system-design/code-structure.md`, `references/system-design/consistency-and-concurrency.md`, `references/system-design/counting-and-aggregation.md`, `references/system-design/large-files.md`, `references/system-design/long-running-work.md`, `references/system-design/ml-systems.md`, `references/system-design/numbers.md`, `references/system-design/queues-and-streams.md`, `references/system-design/real-time-updates.md`, `references/system-design/scaling-and-partitioning.md`, `references/system-design/search.md`, `references/system-design/storage.md`.

## Collect evidence before the steps

A plan step is only as good as the evidence under it. Before writing steps:

- **Run the `research-prior-art` skill** at the quick or comparison depth for each mechanism the plan builds that has no precedent in the repo (a retry policy, a migration pattern, a test harness), and for each failure mode the spec names but does not say how to handle. Cite what it found in the step that uses it, with the link.
- **Look facts up with sub-agents rather than asking.** Whether a function exists, what a live system returns, how long a run takes: send a sub-agent with fresh context, and keep writing the steps that do not depend on it.
- A question only the user can decide goes to the spec's open items, asked as the `write-spec` interview asks it (numbered, recommended answer on its own line, worded so "yes" accepts it).

## Rules

- Every step is explicit and actionable.
- Explain the reasoning behind every non-obvious decision.
- When a step enforces something from the spec, say so: "This satisfies the invariant: X."
- Do not add steps that were not discussed. Do not drop ones that were.
- **Every assumption goes in the spec's open items**, not here. A step that changes under another pick says how.
- Verify every `file:line` and claim before publishing. Cut steps for work the platform already does.
- Before publishing, run the "Self-review before anyone sees a design" sweep in `references/engineering-principles.md`.
- No shorthand.
- **Global constraints first.** A short section near the top lists every project wide requirement from the spec with its exact value (versions, limits, names, formats). Every number there and in the steps says where it comes from ("No magic numbers" in `references/engineering-principles.md`). Every step and every reviewer inherits it.
- **Each step is a vertical slice** that can be checked on its own, sized to fit one fresh session, with acceptance criteria, what is out of scope for it, and the steps that block it. A step with no open blockers can start now.
- **Each step names what it produces and consumes**: exact function names, signatures and paths a later step relies on. A later step calling `clear_layers()` when an earlier one defined `clear_full_layers()` is a bug in the plan.
- **Every command says what passing looks like.** `Run: pytest tests/test_x.py::test_y` then `Expected: FAIL, name 'y' is not defined`. The implementer compares, rather than judges.
- **Every step names its proof.** Passing is not the same as proven: the step names the command, observation or measurement that shows it worked, and the artifact a reviewer can re-run. A step whose claim is runtime behaviour names the run, the input and what should be seen. A green unit test proves the unit, not the app.
- **A plan written only to unblock is marked Temporary.** Put `Temporary` in its title, the date or triggering event that retires it, and the step that deletes it or replaces it with the durable plan. A temporary plan that loses its trigger quietly becomes the design.
- A step that will wait days before anyone picks it up names the interface and the behaviour it changes, not a line number, because lines move. A step done now keeps `file:line`.
- Every step uses an existing repo pattern and cites it. Anything new to the repo stays out of the plan until the user confirms it; list it under "needs sign-off".

## Teach the implementation

Apply `references/visuals.md`. The plan's diagram shows the order of components or phases. Pseudocode, when the implementer still needs an exact check or ordering, is marked as pseudocode and names the files that will hold the real code.

**Test it on a stranger.** The plan has to let someone who has not seen the conversation follow the change. Write it with the `explain-simply` skill: every term defined at first use, one real call flow walked end to end. Then prove it: hand the plan alone to a reader and ask them to restate the change, the order and the first step. Every place they cannot restate is a missing link in the plan, not a reader failure. Fix the plan before the reviewer sees it.

## Testing

Apply `references/testing.md`. Tests are steps in the plan, interleaved with implementation, not a cleanup phase at the end. If the spec has a real-world test, the last step runs it, run against the deployed system, and it gates announcing the change as live. If the change reaches users, the last steps are the rollback plan and the first-hour checks from `references/shipping.md`.

**Name the inputs nobody tested.** List up to five inputs or failure modes the spec implies but no planned test exercises (empty, duplicate, concurrent, partial failure, a user doing the reasonable unexpected thing), most likely first. Add a test for each to the step that owns the code. The spec's silence about an input is not permission for it to break.

## Grounding

Carry the spec's decisions forward as settled. Do not reopen a choice the spec made and the user confirmed; reference it.

Every step names the files it touches, with `file:line` for anything that already exists. Where the spec copies a repo precedent, the step points at the precedent's code so the implementer copies it rather than reinventing it.

## The document

Apply `references/respect-human-attention.md`: an "AI-assisted · human-reviewed" box at the top, steps collapsed to one line and a test, reference tables (spec coverage) collapsed. Anything that asks a reader to decide goes in the spec.

Same discipline as the spec. The reviewer session reviews it first, then the user approves it, before any code is written.

- Open with the order of work in a diagram, not a dense phase summary.
- Cluster by component, not by the order things came up in conversation.
- A small diagram per phase. Each step shows one line and its test; the rest is collapsed.
- Real diagrams and tables, not monospace text blocks.
- No dense paragraphs: bullets, as "Bullets, not walls" in `references/respect-human-attention.md` says.
- **Preview before every publish.** Apply `references/preview.md`.
- **Write it with the `explain-simply` skill.** Invoke it before the first draft and again before each revision, and follow it in full: match the reader, never a terse sentence, every term defined where it first appears, proof beside each claim, one real item walked end to end. Example: a spec bullet "One lookup, shared: ... reads it once with `fetch_thread(limit=1)` and `ticket_id`" drew "too terse, what is it trying to say?"; the rewrite said where the ticket number lives, which code already reads it, and why both callers share one function.
- On every revision, fold the change into the step it affects. Never append.

## Folding in plan review

Be pragmatic about review feedback. Treat each finding as a claim to check, not an order.

- Open every `file:line` the reviewer cites before accepting. Reviewers misquote: one said a prompt reads "20 incident threads" when it only said "follow the most relevant threads one hop", so the plan said what the file says.
- When a finding contradicts the repo's docs, the code wins. An instruction file said each step owns its VM; the server code showed a wave shares one, so the finding held. Report the stale doc line to the user as a separate one-line fix; don't fix it in this plan.
- Fold each accepted fix into the step it changes, then reply with one row per finding: accepted, modified or rejected, and what changed.

## Done when

The preview in `references/preview.md` and the visuals checklist in `references/visuals.md` pass. Every spec invariant maps to a step, every assumption is flagged, and the testing approach matches what the repo can actually do. Every step names its proof, and every Temporary plan names the date or trigger that retires it and the step that removes it. No step decides nothing (TBD, TODO, "handle edge cases"). Names and types match across steps. The plan is not longer than the code it describes: a plan full of finished function bodies has written the code instead of deciding it. Each decision the plan takes is marked long-term or pragmatic. A pragmatic one names its long-term option and what it would cost, and goes to the user with the plan, so no pragmatic choice first appears in a PR (`references/handoff-protocol.md`, "Gates"). Then end the turn with the link and the questions for the user. No code is written in this turn. Next: `review-plan`, on a different agent. See `references/handoff-protocol.md`.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/machine-tells.md`, `references/performance-backend.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
