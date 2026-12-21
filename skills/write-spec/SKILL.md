---
name: write-spec
description: Use when someone wants to build something and the requirements are not pinned down yet. Not for a task whose shape is already agreed, and not for writing the implementation plan.
---

# Write a spec

Interview until the shape is agreed. Only then write. The first round always asks three things: who asked for this, how we will know it worked (a number or an observable), and what would make us stop.

## Size the work first

Say out loud which of three it is, so the user can overrule you.

- **Spike**: a question whose answer is the output ("can we..."). Two or three sentences on what you will try, a nod, then the answer. No spec.
- **Bounded**: a change to a flow that already exists in this repo. A short design in chat, then an explicit yes, then work. No spec file.
- **New shape**: a new project or subsystem, or an interface others depend on. The full interview and spec.

When unsure, take the heavier one. Complexity found later moves the work up a level; nothing moves it down. A yes approves only the stage that was shown. If the request is several independent subsystems, say so before the first detailed question and split it.

## Read before you ask

**Follow the latest content.** Projects keep older docs around (an RFC, then a newer design page). Check each source's date or last edit, and where they differ the newest wins. Name the source you followed, and never mix an older doc's design into the spec. Example: an RFC from 2 Oct described a `reference/queries/` folder and an update engine; the 7 Oct design page replaced both.

Before the first question, read what already exists: the owner's handover and design notes, the code being replaced, and the repo it is moving into. A good handover answers most interview questions. Spend the interview on what it leaves open.

Look for precedent in the target repo. A design that copies a pattern the team already runs is cheaper to build and much cheaper to review. Say which pattern, with the file and line.

Verify every claim against the source and cite `file:line`. When something does not exist in the repo, say so plainly. It is new work, not a port. A fetch result is a lead, never a quote (`references/research-sources.md`, Access notes).

**Collect outside evidence with the `research-prior-art` skill.** For a new shape, run it before round 1, so the interview starts from how others already solve the problem rather than from a blank page. For a bounded change, run it at the quick depth when the change brings in a mechanism the repo has no precedent for. Its findings feed the options in the interview and the spec's open items, each with its link and how many organisations use it. Skip it only for a spike, and say that you skipped it.

**Brief sub-agents indirectly.** When a question needs a fact from the code, a live system or a log, send a sub-agent the goal, the constraints and where the evidence lives, not a step script (`references/agent-prompts.md`, Indirect prompts). Start the interview by restating the request in your own words, so a wrong reading is caught on the first line rather than in the spec.

## Shape before spec

If the fundamental shape is undecided (where it runs, what owns state, one long process or many short ones), settle that first. A spec written for the wrong shape gets written twice.

Ask the user before writing, not after: once your judgement is checked against the code, the live systems and a web search, put the key design choices and blockers to them in one numbered message, each with your recommendation.

For any real decision, decide first, then present it as `references/judgement.md` says ("At a crossroads"). Make the reviewer's job a yes or a no.

The references this skill names rely on these, so read them in full too: `references/core.md` (the core actions), `references/verification.md` (the six rules for generated answers).

Apply `references/judgement.md`: propose requirements the user did not mention but the domain needs, marked as proposals. Apply `references/ambition.md` in the interview (round 1 below), never as a section of the spec.

Apply `references/engineering-principles.md`. Every choice is a tradeoff: each piece of complexity says what it buys, or moves to a "later" list. Pragmatic, not perfect.

When the open question is which mechanism fits (a store, a cache, a queue, a lock, a search index), find the problem in `references/system-design/index.md` and read what the entry says about when not to use it and how it fails before proposing it.

The toolbox's entries, each read in full when its problem comes up: `references/system-design/api-and-edge.md`, `references/system-design/caching.md`, `references/system-design/code-structure.md`, `references/system-design/consistency-and-concurrency.md`, `references/system-design/counting-and-aggregation.md`, `references/system-design/large-files.md`, `references/system-design/long-running-work.md`, `references/system-design/ml-systems.md`, `references/system-design/numbers.md`, `references/system-design/queues-and-streams.md`, `references/system-design/real-time-updates.md`, `references/system-design/scaling-and-partitioning.md`, `references/system-design/search.md`, `references/system-design/storage.md`.

Be honest where a rejected option wins on some dimension. Name it, then say why it still loses overall.

Explain tradeoffs with one concrete worked example: a real-looking timeline showing where each blocker bites.

When an interface is the decision, have three sub-agents each design it under a different constraint (fewest entry points; most flexible; simplest for the most common caller), then compare what callers must learn and where change would land. When "how should it behave" is the open question, build a throwaway prototype instead of arguing, on a throwaway branch, and link it.

## Teach the design

Apply `references/visuals.md`. The spec's diagram shows the core behaviour end to end.

## Interview first

Before the first question, write one line: your best guess of what the user wants, how confident you are, and what is missing.

Interview in rounds, the grilling method (Matt Pocock's `grilling` and `grill-me` skills, github.com/mattpocock/skills, MIT). Map the decisions as a tree: each one opens the ones that hang off it. Each round, ask every question whose prerequisites are already settled, numbered, each with your guess or recommended answer and the one fact that would change it, so every reply can be a yes or a no and a yes is a check. A question that depends on one still open waits for a later round. Cover implementation, interfaces, failure behaviour, tradeoffs, and what the user is actually optimising for.

- **Format each question so it can be answered by number:** `❓ Q1 · <title>: <the question, with its options>`, then your recommended answer alone on a `➡️` line. Word the question so that "yes" accepts your recommendation. When the recommendation argues against the question as asked, reword the question.
- **Facts are your job, decisions are the user's.** When a question needs a fact (the code, a live system, a log, how others do it), send a sub-agent with fresh context to find it, or run `research-prior-art` for outside practice. Never ask the user something you could look up. Don't hold the round for it: only the questions that depend on that fact wait, and the rest go out now. Never answer a decision yourself, even when another skill or a ticket asked you to keep moving: a decision nobody answered is your opinion, not the user's.
- **An answer can reopen a branch.** When an answer shows that an earlier question in the same round should have been asked differently, say so and ask it again in the next round.
- **No cap on questions.** Some designs need three and some need fifty. When a session runs long, the scope is usually too big: suggest splitting it. The user can always say "wrap up". Round 1 always opens with four lines from `references/ambition.md`: the goal beyond the goal, the job as a verb, one ambitious option beside the plain one, each with its cost, and your pick, and the one belief the request rests on with how to test it against raw data.

When an answer sounds like what a good answer should sound like ("scalable", "clean", "the standard way"), ask: "If you did not have to justify this to anyone, what would you actually want?"

**Do not ask obvious questions.** Ask the ones whose answers would change the design: what happens when this is called twice, when the upstream is down, which of two costs matters more.

Keep going until no branch is unvisited, nothing is silently assumed, and you can state the system back and the user agrees. An empty list of questions is not the end: the user confirming the shared understanding is. Then write the file.

## The spec

**Purpose.** One paragraph. What problem, for whom.

**Interface contract.** Every input: name, type, constraints, an example value. Every output: shape, type, and what partial success looks like. The entry points.

**Behaviours.** The happy path as numbered steps. Then every error case as a condition mapped to an exact behaviour: what is returned, logged, retried, skipped.

**Invariants.** Assertions. "X must never happen." "Y must always equal Z."

**Non-functional.** Idempotency, ordering, atomicity, each yes or no and why. A performance budget if users wait on it, with the number measured today. What is logged or measured.

**How we test it for real** (when repo tests can't show it working). The real-world test from `references/testing.md`: action, exact input, expected result, what failure looks like. Prefer replaying the ask that started the work.

**Open items.** One numbered list: item, the options with their costs, and the user's preference where they have one. Mark your pick on its option card and put one line under the cards, "My pick is B, because ...", so the reviewer can answer yes or no. The team's answer is still the reviewer's reply, not your pick. Every assumption goes here, including ones the plan depends on. Access to external systems follows the team's existing route. Reviewers reply per number.

Split what is not being decided now in two. **Not yet specified:** in scope, but you cannot phrase the question sharply yet; revisit as decisions land. **Out of scope:** ruled beyond this spec, with one line of why; it does not come back unless the goal changes. The test is whether you can state the question precisely now, not whether you can answer it.

## The document

Apply `references/respect-human-attention.md`: the user's overview (boxed "Written by <name>"), one "AI-assisted · human-reviewed" box where agent-drafted sections begin, what stays visible versus collapsed, and open questions numbered first with options, your pick marked on one of them with its reason.

Up to 3 pages for the working spec, tight and complete. The short page the team reviews is 1 to 2 (`references/respect-human-attention.md`).

- Open with the core flow in a diagram, not a compressed summary of unexplained terms.
- Cluster related material: options, tradeoffs and recommendation in one table.
- Define a term in a parenthetical where first used. No shorthand. When two words compete for one concept, pick one and list the losers: `Order` (avoid: purchase, transaction). When the user's word contradicts the code, say so and ask which is right. When the repo keeps a glossary, add the term the moment it settles, not at the end (`setup-repo`, "Keep one glossary").
- Collapse supporting detail.
- Diagrams over prose in every section, not just the opening: lifecycle as a state diagram, error cases as a flow, open items as left-versus-right cards.
- No dense paragraphs, including in table cells. Use bullets, lists or small tables, as "Bullets, not walls" in `references/respect-human-attention.md` says. Before publishing, find every paragraph over three sentences and split it.
- On every revision, fold the change into its section. Never append.
- Every number (limit, timeout, cap, wait, rate) carries its source or reason beside it, or goes ("No magic numbers" in `references/engineering-principles.md`).
- Every new field, function or setting name reads right the first time, with nothing a newcomer must decode ("Names a newcomer reads right the first time" in the same file).
- Before publishing, run a verification pass over every claim, and read it once for placeholders, sections that contradict each other, and any requirement that could be read two ways. Cut anything not needed.
- **Before hand-off, map every interview answer to its spec line.** List each answer the user gave beside the spec line that holds it. An answer with no line is a gap. Watch three kinds that drafting softens: ordering guarantees, negative requirements ("never post twice") and numeric defaults. Example: "retry at most 3 times" became "retries a few times". From Matt Pocock's `grill-with-docs` notes.
- **Every section earns its place.** Keep a section only if the reader decides something from it or builds from it. Cut one that restates the request, a pick already made, or another section. Example: an "Ambition" section that repeated the agreed cost, the chosen design and the real-world test, all stated elsewhere, drew "useless section".
- **Simplicity pass, before publishing and after every review round.** For each mechanism, name the simplest alternative and why it loses. If it doesn't lose, switch. When fixes keep stacking on one mechanism, replace it ("Question the mechanism" in `references/engineering-principles.md`). Then run the "Self-review before anyone sees a design" sweep in the same file.
- Real diagrams (Mermaid) and real tables, not monospace text blocks.
- **Preview before every publish.** Apply `references/preview.md`: parse every diagram, render a local preview, inspect it in Chrome, fix, repeat. Not optional.
- **Write it with the `explain-simply` skill.** Invoke it before the first draft and again before each revision, and follow it in full: match the reader, never a terse sentence, every term defined where it first appears, proof beside each claim, one real item walked end to end. Example: a spec bullet "One lookup, shared: ... reads it once with `fetch_thread(limit=1)` and `ticket_id`" drew "too terse, what is it trying to say?"; the rewrite said where the ticket number lives, which code already reads it, and why both callers share one function.
- Titles name the thing in plain terms ("How we read Slack", not "reading code").
- For review: the artifact is the document; the team's doc tool holds the links and the open items for comments.

## Done when

The preview in `references/preview.md` and the visuals checklist in `references/visuals.md` pass. Every error case names an exact behaviour, every invariant is falsifiable, every decision shows its discarded options, and the user has confirmed the spec back. Every sub-agent brief gave the goal, the constraints and the evidence path, not a step script. Then end the turn: share the link, list the open questions and ask for approval. The plan and the code start in a later turn. Next: `write-plan`.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/handoff-protocol.md`, `references/machine-tells.md`, `references/performance-backend.md`, `references/shipping.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
