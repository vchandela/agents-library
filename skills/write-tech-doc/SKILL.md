---
name: write-tech-doc
description: Use when a technical proposal or design doc is needed for colleagues who will read it critically. Not for a public blog post; that is write-blog.
---

# Write a technical doc

## Interview first, and do not skip it

Ask questions until you are clear on what exists today, what is being built, and why. In rounds: every question whose prerequisites are settled, numbered, each with your guess, so a reply can be a yes or a no, run the way the `write-spec` interview runs (the grilling method). Every doubt goes to the author before anything is written.

Facts are yours to find, never the author's to supply: read the code, query the live system read only, and run the `research-prior-art` skill for how other teams solve the same problem, so the doc's options and tradeoffs stand on evidence rather than on what sounds right.

**Do not touch the document until you have alignment.** A doc written from a half understood brief has to be rewritten, and the rewrite is more work than the questions.

## Choose the mode first

Read `references/diataxis.md`. Tutorial, how-to, reference and explanation do different jobs, and a document that mixes them serves none. A tutorial teaches by doing; a how-to gets one task done; a reference is looked up; an explanation argues why. A technical proposal is an explanation that asks for a decision: it argues why, not how to install or what every parameter is. Link to the reference for mechanics instead of restating it.

When the interface is new, write the README and the tutorial for the intended usage before the implementation, then work backwards to the design. If the usage cannot be written plainly, the interface is not ready.

## Shape

Assume a reader with no patience and real expertise.

- **Problem first.** State precisely what is wrong before proposing anything.
- **Then first principles.** What is fundamentally true here, what are we actually dealing with.
- **Then the solution**, concise: when it has a handful of parts, one picture of four to seven big boxes, each box a section that goes deeper layer by layer, with one real example running through every section (`references/visuals.md`, "Steps first, or the map first"). A single decision or a comparison needs another shape.
- Suggest phases where the work splits into phases.
- Sections worth having: overview, design decisions, diagrams, tradeoffs, and what is knowingly left undone.
This skill also names `references/diataxis.md`, `references/engineering-principles.md`, `references/testing.md`, `references/verification.md`, so every reference it needs is one level from this file.

The references this skill names rely on these, so read them in full too: `references/ambition.md` (the ambitious option next to the obvious one), `references/core.md` (the core actions), `references/engineering-principles.md` (how to design, build and review a change), `references/testing.md` (how to test, and what counts as evidence), `references/verification.md` (the six rules for generated answers).

Apply `references/judgement.md`, and write with the `explain-simply` skill.

## Diagrams

One per option, where options are being compared. A diagram per option does more for a reader than three paragraphs of contrast.

Apply `references/respect-human-attention.md`, including its rules for systems: a design asks people only what a machine cannot decide.

## Be honest about tradeoffs

Name the real limits, including the ones easy to gloss over. A doc that only lists upsides reads as a pitch, and a reader who has shipped things will discount all of it.

## Done when

A colleague who has read nothing else understands the problem before the solution, can find each decision and its reason, and knows what you chose not to do. The mode is named, the checklist in `references/diataxis.md` passes, and a new interface has its README or tutorial first. The visuals checklist in `references/visuals.md` passes.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/handoff-protocol.md`, `references/machine-tells.md`, `references/shipping.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
