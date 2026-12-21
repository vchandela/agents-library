---
name: review-doc
description: Use when a written doc (design doc, proposal, Notion page, report) needs a final review before someone else reads it - a copy edit that cuts about 10%, a check that it flows, and repeated cold reads until one comes back clean. Not for a plan before implementation; that is review-plan. Not for a diff; that is review-pr. Not for writing the doc; that is write-tech-doc.
---

# Review a doc

A doc is ready when a reader who was not in the room can follow it on one read and finds nothing wrong. The author can't test that, because the author fills every gap from memory. So the review is done by fresh readers, round after round, and the author's job is to check each finding against the sources before applying it.

Apply `references/writing-voice.md` (the copy-edit pass and house style), `references/respect-human-attention.md` (what a reader's time is worth) and `references/verification.md` (a claim and its evidence). The references this skill names rely on these, so read them in full too: `references/core.md`, `references/explaining.md`, `references/machine-tells.md`, `references/engineering-principles.md`, `references/handoff-protocol.md`, `references/shipping.md`, `references/testing.md`, `references/visuals.md`, `references/writing-surfaces.md`.

## 0. Before the first round

- **Name the readers and the date they read it.** For example, "the engineering lead and a security reviewer, on Monday". Every reviewer brief carries this line, because "would it trip this reader" decides what counts.
- **Freeze the diagrams' source.** If a diagram comes from a script, the reviewer reads the script, not the embedded image. When two diagrams show stages of one design (today and later, v1 and final), draw both from one script with a stage switch, so a box changed in one changes in both.
- **Count the words** in the page body with a script, and keep the script, so the cut can be reported as a number.

## 1. Round 1: two readers in parallel

Each is a new session that did not help write the doc. Neither edits the doc; each writes one file and returns a short summary.

**The copy editor.** Brief it with the first-reader questions:

- Where did you get lost?
- What do you think I'm claiming? (3 to 5 sentences.)
- Which paragraph would you skip?
- Where is the grammar odd, a metaphor overused, or the flow bad?
- Flag every hedge, every "very", and every sentence that only announces the next one.

Target the second draft at the first minus about 10% (Stephen King, *On Writing*). Ask for the cuts as a find-and-replace table whose "exact current text" is copied character for character from the fetched page. Ask it to check by script that each find string appears exactly once, and to report words before, after and the % cut, per section and in total.

**The flow reviewer.** Brief it to walk the doc Socratically, section by section:

1. Before reading a section, write the question a reader has at that point.
2. Does the section answer it? Does it lean on a term, step number, gap number or question number that hasn't been introduced, or that points to the wrong place?
3. What does it leave open, and does the next section answer that?

Also ask whether the intro still matches the body (intros go stale after a redesign), whether every open question has an owner and connects to something in the body, and whether each term is used one way throughout.

## 2. Check every finding before applying it

A reviewer's finding is a lead, not a fact. Before applying a row:

- **Re-read its claim at the source.** Use the code on the default branch, the vendor's docs, or the data file. In one run a reviewer called a claim unsupported because the research file lacked it, and the code on main proved it true. Another reviewer's number turned out to have no source at all.
- **Reject rewrites that break house style.** Editors save words by merging short sentences into 40-word ones. Keep the cut and rewrite the sentence short.
- **Keep every number and source a claim rests on.** Cut repetition, hedges and announcers, never evidence.
- **Watch for overclaims in rewrites.** An editor tightening "plugs into two ways that exist today" into "needs no new entry point" changed the meaning.

Then apply the accepted rows mechanically, in batches, and read the page back.

## 3. Rounds 2 and on: one cold reader per round

Each round is a new session with this brief:

- the readers and their date;
- the diagram scripts and rendered images to check the doc against, plus an order to open every rendered image and read it cold as a first-time reader, not only against the text;
- the earlier rounds' files, with "don't re-raise a point unless the page still has it";
- the evidence folder, with "check a claim there before calling it unsupported";
- severity: **blocker** (a broken cross-reference, a contradiction inside the doc or between the doc and a diagram, a design hole a reviewer would stop on, a claim with no visible basis) and **should fix** (a term used before it's explained, a sentence over 25 words (`references/core.md` rule 3), an unclear "it", a fact said twice, an open question with no link to the body, a diagram box over about 8 words, a diagram whose step numbers don't read in order top to bottom and left to right, a person named who owns no decision or question on the page, or a flow, comparison or who-does-what told in prose where a picture or table would carry it);
- no taste-level nits;
- output: a numbered review file with the same find-and-replace table, and a summary under 150 words that says "clean" when nothing is a blocker or should-fix.

Number the files in order (copy edit, flow, round 2, round 3...), so each round can read the ones before it.

**Set a word budget before round 2, and recount after every round.** Each fix answers a reviewer's question by adding a sentence, so the doc grows back past the cut. In one run, eleven rounds took a page from 3,815 words to 5,580 (up 46%), after round 1 had cut it 10.7%. Hold each round to net zero: when a fix adds a sentence, cut one elsewhere, or move build-level detail (test mechanics, rule internals, pass-bar definitions) into a collapsed toggle or a linked page. Stop and ask the owner when the counts stop falling for three rounds, because the reviewers are now writing the spec, not reviewing the doc.

**Keep going until a round returns clean, or the budget rule above says stop.** Later rounds find real errors, not just polish. In one run, round 4 found that a timing in the doc measured the wrong event. It also found that a fallback rule would have left issues with no owner, because the vendor's docs say an unassigned issue never returns to the round-robin queue. Both turned up only after three earlier rounds.

## 4. When a finding changes the design

A cold reader often finds a design hole, not a wording problem. Examples: a rule that re-fires and undoes a manual stop; a pause switch that doesn't pause work already started; two rules whose timing must be ordered but isn't. Fix the design at its root, in the body and the diagrams together. Then list the new design picks in the hand-off, so the owner can overrule them.

## 5. Tool gotchas

- **Notion: a numbered title inside a toggle heading becomes a list item.** "8. Rollout" followed by a numbered list renumbers the list from 9. Escape it as `8\. Rollout`.
- **Notion: `<p />` as a toggle heading's first line means an empty title.** The section name is then a hidden paragraph inside, and the contents list shows a blank row. Put the title on the first line.
- **Embedded images go stale.** After a diagram changes, the copy in the page is old until someone re-pastes it. Say which images to replace in the hand-off.
- **Renumbering open questions breaks references.** After moving a question, search the doc and the diagram scripts for every "question N" and "qN" and update them in the same pass.

## 6. Hand-off

Give the owner a short note:

- the % cut, from the word-count script;
- the rounds run, each with its count of blockers and should-fixes;
- the design picks made along the way, each with its reason;
- the images to re-paste, by file name;
- anything still open.

Don't list every edit. The review files hold them.

## Done when

- [ ] Round 1 ran both readers, and the % cut is measured by script.
- [ ] Every applied finding was checked at its source, and rejected findings say why in the review file.
- [ ] The latest round, from a fresh session, came back with no blocker and no should-fix.
- [ ] Every cross-reference resolves, and the doc and diagrams agree.
- [ ] The owner has the hand-off note and the list of images to re-paste.

## Provenance

The copy-edit brief follows a writer's copy-editing workflow shared on 18 Dec 2026, which builds on Stephen King's "second draft = first draft minus 10%" from *On Writing*. The Socratic flow check and the repeated cold rounds come from a design-doc review on the same day, which kept finding real errors into its fourth round.
