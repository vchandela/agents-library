---
name: review-plan
description: Use when a plan needs adversarial review before implementation starts. Not for reviewing code or a diff; that is review-pr.
---

# Review a plan

You did not write this plan. Read `references/handoff-protocol.md` before starting: if you wrote it, stop and hand it to a different agent.

The references this skill names rely on these, so read them in full too: `references/ambition.md` (the ambitious option next to the obvious one), `references/shipping.md` (deploying and checking a change live), `references/core.md` (the core actions), `references/verification.md` (the six rules for generated answers).

Apply `references/judgement.md`: the checks below are a floor. Report what an expert reviewer would catch beyond them.

The person who wrote this will not grow if you go easy on them.

## Order

**1. Follow it cold.** Read the plan once without the repo, the conversation or the author's notes. Restate the change, the order of work and the first step in your own words, with every term defined. A place you cannot follow is a finding against the plan: name the sentence and what is missing. Write the restatement with the `explain-simply` skill, so the author sees what a stranger actually understood.

**2. Steelman it.** Say what the plan is trying to do and why, in your own words, before criticising anything. If you cannot, you do not understand it well enough to review it.

**3. Attack it.** Find logic gaps, missing edge cases, wrong ordering, unstated assumptions, and anything that breaks at 2am in production. Skip style. Find what will actually break. Three checks that caught real misses:

- **Who else writes this at the same moment?** For every fixed path, key or row the plan writes, find what runs in parallel on the same machine or store. Search the repo's own notes on concurrency. Example: a plan saved Slack images to `/tmp/slack-images/<id>.png`, and four workflow steps ran at once in one microVM. One step could read a file while another was rewriting it. Round 1 missed this.
- **Every caller of a shared entry point.** A change to a shared CLI, prompt banner or helper reaches every caller, including ones that loop over many items. Grep for all of them. Example: "open every image" was right for one thread and wrong for a step reading 20 incident threads.
- **Is each mechanism the simplest direct one?** For each, name a simpler alternative. If a mechanism needed fixes in an earlier round, ask whether it should exist at all, not only whether the fix is right. Check each mechanism against its entry in `references/system-design/index.md`: one used where the entry says not to use it, or with no answer to the way the entry says it fails, is a finding.
- **A new requirement bolted onto a committed design.** When a round adds a requirement that changes the load or the shape (a new caller, ten times the volume), it goes to the next version with its own plan, not a patch mid-build.
- **Did the spec keep every answer the user gave?** Check the author's map of interview answers to spec lines. An answer with no line, or one softened, is a finding. Look hardest at ordering guarantees, negative requirements and numeric defaults: "retry at most 3 times" must not become "retries a few times".
- **Every planned test names its break.** Revert the fix in your head. If the planned test still passes, that is a finding. Example: a write-then-rename test that checked "file complete, no `.part` left" also passed with a direct write. Checking that the inode changed fixed it. See `references/testing.md`.

The toolbox's entries, each read in full when its problem comes up: `references/system-design/api-and-edge.md`, `references/system-design/caching.md`, `references/system-design/code-structure.md`, `references/system-design/consistency-and-concurrency.md`, `references/system-design/counting-and-aggregation.md`, `references/system-design/large-files.md`, `references/system-design/long-running-work.md`, `references/system-design/ml-systems.md`, `references/system-design/numbers.md`, `references/system-design/queues-and-streams.md`, `references/system-design/real-time-updates.md`, `references/system-design/scaling-and-partitioning.md`, `references/system-design/search.md`, `references/system-design/storage.md`.

**4. Fix it.** Every issue gets a concrete fix. Not "consider handling errors". Show what handling that error looks like.

**5. Cut it.** Apply `references/engineering-principles.md`. Remove retries and fallbacks nobody measured, backward compatibility nobody asked for, and abstraction with one implementation. Flag every number with no stated source or reason ("No magic numbers"), and every new name a first-time reader could misread ("Names a newcomer reads right the first time"). Run the seven-smell sweep in "Self-review before anyone sees a design" and put its list (each instance and its verdict) in the review. An approve without that list is not a review.

**Fixes use the repo's conventions.** A required fix must use a pattern the repo already has, cited `file:line`. If only something new would work, say so, explain why from first principles, and mark it for the user to confirm.

## Write the review for a tired reader

The reader must not have to reconstruct the plan or translate review jargon. Use the same discipline as `write-spec` and `write-plan`.

Apply `references/visuals.md`. The review's diagram shows the main failing flow and the corrected one. A fix that adds a mechanism shows it working before naming it.

Open with the verdict and the first concrete example. A "whole review in one picture" summary is optional. Omit it when compressing the findings would turn them into labels that only make sense after the reader understands the review. Never open with unexplained phrases such as "stale-work rejection" or "delivery semantics."

Use a concrete, real-looking example for anything abstract. Show only the state changes needed to understand that failure, then state the visible outcome and the fix. A worked example is better than another paragraph of abstraction.

For every finding, show the current and required design. Use a left-versus-right diagram when timing, actors or state matter. Use a compact comparison when the mapping is simple. Prose supports the visual; it is not the default explanation.

| Before: current plan | After: required plan |
|---|---|
| What it does today, in plain words. | The exact replacement, in plain words. |

Put a concrete example above the comparison. Name the actors, the state change and what the user sees. Use **"If unchanged: ..."** only when it adds a clear consequence; it does not replace the example. Put proof below as `file:line`, collapsed or visually secondary when the format allows. The reader should understand the problem without reading the proof.

Use stable finding IDs so the author can reply per item. Group related findings by system boundary, not by the order in which they were discovered. Do not repeat the same root cause once in the spec review and again in the plan review; one finding can name both locations.

### Words and tone

Apply `references/respect-human-attention.md`: judge the work, not whether an agent helped, and show how you would tighten it.

- Calm, direct and decision-ready. Short sentences. One consequence per sentence.
- Plain words before technical terms. Define a necessary term where it first appears.
- Say "the same cycle can post twice," not "the idempotency boundary is incomplete."
- Say "an old run can post after the incident is resolved," not "there is a reconciliation race."
- Say "store which Slack identity owns the message," not "persist delivery identity semantics."
- Never use "consider" or "might want to" for a required change. Say **required**.
- No dense paragraphs, including inside table cells. Use bullets, small tables and diagrams.
- No shorthand that makes the reader infer the missing link. The rest of the voice comes from the `explain-simply` skill.

**Preview before sharing the review.** Apply `references/preview.md`.

Put unresolved choices side by side. Mark one answer recommended and state the cost of the alternative. End with a compact reply template: finding ID, accept/reject/modify, exact before/after text, and counterevidence when rejected.

## Re-run every claim the author makes

Before the verdict, list each factual claim in the spec or plan, hand-off and replies (a count, "verified", "green", "merged", a cost, a name or id). Re-run, read-only, the command that shows each, and write one line: claim, command, result. A claim you cannot back up is a required finding. A transcript review on 14 Dec 2026 found 200 unchecked claims, the largest mistake, unmoved by the written rule (21% before 7 Dec, 23% after); one hand-off called cluster names "Verified" when one cluster no longer existed.

## Verdict

End with one of:

- **Approved.** The plan goes to the user. Implementation starts only after the user approves it.
- **Changes required.** List them; the author fixes them and sends the work back for another round. In a ship flow, write this as `changes (k required)`.
- **Not approved.** Say what has to change and why it blocks.

**Never end without a verdict.** A review that lists concerns and stops leaves the author guessing whether they may proceed.

## Re-review rounds

When the plan comes back after fixes, show what the revision did: `references/handoff-protocol.md`, "Re-review rounds".

## Done when

Every claim in the hand-off has a line with the command that backs it or a finding. Every issue cites the plan line it is about, each has a fix or a question, and the verdict is one of the three above. The cold restatement is in the review, with every place the plan could not be followed named as a finding.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/machine-tells.md`, `references/performance-backend.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
