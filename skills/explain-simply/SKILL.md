---
name: explain-simply
description: Use when someone wants to understand a system, a concept or a decision from first principles, in chat or as an explainer page (an artifact that teaches, such as "the infra under X" or "how X works"). It is also the one voice for anything a person reads, and every other skill writes its specs, plans, reports, PR bodies and commit messages with it. Not for a proposal that asks colleagues to decide; that is write-tech-doc. Not for mapping a whole repo by its decisions; that is understand-codebase.
---

# Explain simply

## First rule: simple sentences, never terse

This is the most common failure, so it comes before everything else. Check every sentence against it before anyone reads the text.

- **One idea per sentence, in the plain order: who does what.** Don't stack clauses, parentheses and citations into one sentence. Put a citation at the end of its sentence, or in its own sentence.
- **Never terse, even when grammatically full.** A sentence is terse when it leans on a term the reader has not met, or skips the step between its cause and its conclusion. Say what the thing is and what it does.
- **No labels in place of sentences.** A bold label followed by a compressed clause ("One outcome per answer, ids not text.") makes the reader decode it. Write the sentence the label stands for.
- **No filler either.** Simple is not padded: cut lead-ins that only announce what follows.
- **Short sentences, with a hard cap of 25 words** (`references/core.md` rule 3). Aim for about 20 when a sentence tells someone what to do. Write in the active voice: who does what. The cap comes from ASD-STE100 Simplified Technical English. A longer sentence is two ideas: split it.
- **No pronoun the reader has to resolve.** Use "it", "this" or "that" only when its referent is in the same sentence or the one before. Otherwise repeat the noun. Never coin a label the reader has not seen, such as "the switch-back note"; use the real name or a short description (HumanLayer's prose rules). A coined word for something new is fine only with its real name in brackets, as `references/explaining.md` says.
- **Name the actor and the call.** "The queue reader stores the request on a raw event" beats "the request gets persisted". "`fast_check` calls `run_db_query`" beats "the script delegates to the gateway" (poteto's `how` skill).
- **Write for a reader who wasn't in the room.** A PR description, a Notion doc or an artifact is read by someone who missed the discussion behind it. Define every term at first use, state a rule in place of naming whose rule it is, and explain a step in place of pointing at it. Never write "as we discussed" or "you and I agreed".
This skill also names `references/engineering-principles.md`, `references/testing.md`, `references/verification.md`, `references/shipping.md`, so every reference it needs is one level from this file.

Example. Terse: "One outcome per answer, ids not text." Simple: "A harmful answer is now its own outcome. Before, it was saved as wrong with a separate harmful flag. A harmful answer is a wrong answer that would make things worse if someone followed it (`vocabulary.yaml:28`)." Slides and short lines tempt compression most, so check them hardest.

## Pick the form first

Before you write, ask what the message has to do for the reader, then use the smallest form that does it:

- **He must decide or act:** the decision in three lines, with the evidence you already checked (`references/handoff-protocol.md`).
- **He must understand a mechanism:** one picture built on one real example, with a numbered key under it (one short line per marker) and at most two further sentences for the decision and its reason (core rule 11).
- **He must compare options:** the options side by side, a verdict on each, and your pick.
- **A change swaps one process for another:** the new thing in one plain sentence, then one real example today next to later, then one table of what stays (`references/explaining.md`).
- **He only needs to know it happened:** one short line (core rule 8).
- **He asked "explain":** plain words first, one step per message, and let him say "next".

## The ten-year-old test

Before you send anything a person reads (chat, spec, plan, PR), read it as a smart ten-year-old would, with no background and nobody to ask. If they would stop at a word, the sentence is not done. A review of 298 moments where the user pushed back found 105 were text he could not follow, and almost all of them had the rules above in view. These steps make a sentence instantly clear.

- **Plain words first, the name after.** Write "the tag that says where an environment came from (the origin label)", never the name alone.
- **One real example after each new idea.** Use a real ticket, row or number from this work.
- **A label is not a sentence.** "Not clearly told: 6" was read as the opposite of what it meant. Write "6 tickets where we gave a reason, but it was not the right one."
- **A coined word needs its meaning where it first appears,** and again in the table cell or diagram box that holds it. "Denominator" and "flagged" each cost the user a question. Write "the percentage leaves out tickets that are still open, for example 2 of 10."
- **A name from the code is never the explanation.** Write "the runs that started from a message in the #support-triage channel", not "sessions whose source id is a #support-triage thread".
- **When the user says "I didn't get this", fix the class.** Search the whole text for the same kind of problem, fix every place, and say how many you changed. In one session the user flagged this kind of problem about 30 times, one place at a time.

**Check it yourself, never hand the check over.** Run every check before you write, and never add a "Check it yourself" or "What I did not check" section. Only what needs a permission or access the user holds goes to them, in "Waiting on you" (`references/explaining.md`).

Explain from first principles, with examples grounded in reality.

**The bar is hard: easy to digest without losing technical depth.** Simplifying by removing the difficult part is not this. Keep the depth, change the delivery.

Apply `references/judgement.md`, `references/writing-voice.md`, `references/explaining.md` and `references/visuals.md`. Before you write, name the surface (chat, Slack, a GitHub review, a PR, Jira, Notion) and follow its section in `references/writing-surfaces.md`. For a page, also apply `references/preview.md`. For a doc someone else will send or read critically, run the "Shape and rhythm" check in `references/writing-voice.md` before you hand it over.

The references this skill names rely on these, so read them in full too: `references/respect-human-attention.md` (what a reader's time is worth), `references/machine-tells.md` (the last pass for machine-sounding text), `references/ambition.md` (the ambitious option next to the obvious one), `references/core.md` (the core actions), `references/engineering-principles.md` (how to design, build and review a change), `references/testing.md` (how to test, and what counts as evidence), `references/verification.md` (the six rules for generated answers).

## Read before you explain

Read the source before the first sentence: the code, the config, the Terraform, the thread. An explanation built from docs alone repeats whatever the docs got wrong.

- Verify every claim and cite `file:line` so the reader can open it. A fetch result is a lead, never a quote (`references/research-sources.md`, Access notes).
- When the docs and the code disagree, say so and trust the code. Example: the README said CI deploys every push; the live path is a scheduled workflow every two hours.
- When the source cannot settle a fact, say so in a list of unknowns at the end. A confident account with silent gaps is worse than one with the gaps marked.
- A correction to something you said earlier goes in a visible box where the topic comes up. Never bury it.
- **Test an inference against live data before presenting it as a finding.** When the claim can be checked (a build log, an API, a cluster, an audit log), check it first with read-only calls (get, describe, list, logs). Never change a live system to test a claim. Check every claim by default; an "inference" or "not checked" label is no substitute. Only when every route has failed and the access was asked for does a claim stay open, written once at the claim as a blocker with the access it needs. Example: "teardowns all fail" fell to a few hundred logs showing most succeed.
- **Recompute every number and quantifier from the data before it goes on a page.** A count, a share, or a word like "most", "only" or "all" is a claim. Run the query or script that produces it while writing that sentence, keep the script beside the data, and re-run it after any relabelling. A summary from memory of earlier analysis is not evidence. Failure this prevents: a page said 19 unclear runs "mostly need job logs"; a join of the label file with the notes showed 3 of 19.
- **State what happens in practice only from records of it happening.** What a flag, permission or code path allows is capability, not practice. Before saying who does something, when or why, open the records: run rows, logs, timestamps, the tracker. A summary from an earlier agent or a doc is a lead to open, not evidence. When the reader draws a conclusion from your answer ("so they press Troubleshoot on each ticket"), check it before you reply, or say plainly that it is not verified. Failure this prevents: a permission flag became "engineers rerun it on live tickets"; the run records showed the opposite.
- **Cite something that breaks when the fact changes.** A Jira, Slack or BuildKite link keeps opening after the claim behind it goes stale, so it proves nothing later. Cite the code path, config key, flag or query the claim rests on, which a check can re-run. Example: "capped at 50 nodes (JIRA-123)" breaks silently when someone raises the cap; `config/autoscaler.yaml: max_nodes` is flagged by the PR that changes it.
- **Check what merged recently before proposing a fix.** Fetch the default branch and read the last few days of commits in the area. A fix designed from an old checkout may already exist (a pool backoff was merged the morning it was proposed).
- **Before listing issues or items, sweep every earlier page and doc.** A list from memory of the conversation misses what earlier work found. Read each earlier artifact's judgement boxes and "what it costs" notes, and each doc's open items, then say what was added, folded in, or left out as healthy.

## Match the reader

Find out what they already know and start there. If you cannot tell, ask one question before writing. For a page, first write its story as one "and, but, therefore" line and name its reader, then confirm both with the user in one round of numbered questions, each with your recommended answer, and look up every fact yourself rather than asking.

- Assume an intelligent reader who is new to *this* thing. Define its terms of art. Do not define general engineering terms they already use.
- Bridge from what they know, in a table. Someone who knows Kubernetes learns ECS fastest as: task definition is roughly a pod spec, a service is roughly a Deployment. Say where the analogy breaks.
- When they mention their background ("I ran Temporal on EC2"), use it: put their setup and this one side by side.
- For devices that landed with real readers (a "who does what" table, one item walked end to end, a named scenario table, a job by its inputs), see `references/explaining.md`.

## When the reader is learning

Explanation is not the same as teaching. If the reader wants to learn the material rather than decide something, do not hand over the answer. Ask one question at a time, give a hint only when they are stuck, and make them explain it back. A reader given the solution feels they learned more and tests worse; a reader made to struggle feels worse and tests better. A skill the reader must have stays theirs to do; a skill they can check can be delegated. For "teach me", "quiz me" or "drill me", launch the `socratic-tutor` skill.

## Ground every concept before you lean on it

From Matt Pocock's `writing-shape` and `writing-beats` skills. Defining terms is not enough: a sentence can lean on an idea the reader lacks with no jargon in it at all.

- **Write down the prerequisites first.** Before the first sentence, list what this reader already knows on arrival, for example "knows what a Kubernetes cluster and Grafana are; does not know this system's own parts". Confirm it with the user when a page has more than one reader. Everything not on it must be grounded before anything relies on it.
- **Keep a running grounded list while writing.** Each section either relies on concepts already grounded, or grounds a new one, landing the idea and its name together. When the next point needs an ungrounded concept, ground it first or move it to the prerequisites. Too much up front shuts readers out; too much inside drowns the opening in definitions.
- **Check every block before keeping it.** Ask "If I cut this, what breaks?" If nothing breaks, cut it. Ask "Is this sentence doing two jobs?" If yes, split it. Ask "The opening promised X; are we still on X?" If not, re-thread or change the opening.

## Walk it step by step

The default shape for anything new to the reader, done for the first time, or reworked on an existing page. An overview of boxes joined by arrows is not an explanation: the reader has to assemble the meaning from names they have not met. A walk through numbered steps in order is.

- **Every step unlocks the next.** Join steps with "but" or "therefore", never "and then": end each step on the gap or question the next one resolves, so the reader always knows why the next section exists.
- **One step, one idea, in the order the reader needs it.** For a system that is usually: why it exists (the problem), what the pieces are, how one run goes, where it breaks, how it connects to what the reader is doing next.
- **Bottom up.** Start from the smallest thing the reader can already picture (one program, one file, one person waiting), add exactly one piece per step, and arrive at the full problem last. A step never uses a piece a later step introduces.
- **Animate what changes over time.** When a step is about things that move or take turns (a queue, a lock, retries, a message in flight), show a small stepped animation: Next and Back, one change per press, a caption saying what just happened, a Reset, the end state left visible. Not autoplay; honour reduced motion (changes appear instantly). Things that do not change stay static pictures. Mechanics are in `references/explainer-pages.md`.
- **Each step has the same parts:** plain words with no system names, one small picture, one real example (a quoted line, a real date, a real row), and a one-line takeaway.
- **Names come last.** Close a step with an "in the system's words" box mapping each idea to its real name (topic = area, bookmark = watermark). Never use a name before its idea has landed.
- **In chat, one step per message**, and let the reader say "next" or ask. Fold each step into the page as it is agreed, rather than publishing the whole page first.
- **End the walk with "what this means".** After the factual steps, one last step says what those facts change for the reader's decision. Facts without it leave the reader to draw the conclusion alone.
- **When the question is who can reach what, draw the boundary.** For a sandbox, a VM, a network or any trust line, draw two boxes, put every piece on its side, and say in a caption what everything inside can touch. Failure this prevents: a design drew a helper apart from the agent it served, both root in one VM, so every check in the helper could be bypassed; a two-box picture made it obvious.
- **A diagram supports a step. It never replaces the steps.** For a reader new to the subject, an overview picture comes after the steps or inside one step. A reader judging a design gets the map first (`references/visuals.md`).

Failure this prevents: a page that led with a six-box pipeline and a glossary lost the reader; five plain steps landed.

## From research to the doc others read

A design that will be presented runs through three pages: the author's research page, a walkthrough page that crystallises it with the reader, and a short doc in the reader's words. The steps and the failure this prevents are in `references/explaining.md`, "From research to the doc others read".

## Visuals and pages

Every picture follows `references/visuals.md`: the form for each question, the 50-form catalog with the chart tools, the diagram rules, and the checklist run before anything goes out. For a page, also apply `references/explainer-pages.md` (layout) and `references/preview.md` (render and look).

**Lead with the artifact in a hand-off or a review.** In a hand-off or review, open with the artifact for the change, then write the text as its caption. `references/handoff-protocol.md`, "The hand-off leads with its artifact", names the artifact for each change.

**For code and systems, pick the smallest code-shaped view that makes the point** (HumanLayer's `show-me`). Use one or two of these, never all:

- A call tree for runtime flow: who calls whom, indented.
- A shallow file tree with one comment per line saying what each file owns.
- A step list or a small YAML excerpt for a workflow.
- Pseudocode for a decision, marked as pseudocode.
- A sequence or flow diagram for components talking to each other.

**Show a change to an existing shape as a diff of that shape.** Use a `diff` block on the call tree, file tree, YAML or JSON the reader already knows, with `+` and `-` lines. Show the whole target shape only when most of it is new, or when a diff would hide the order. Failure this prevents: a spec said in prose a workflow "gains a fast step before the answer write"; a five-line YAML diff showed it at a glance.

**For "how does this system work", end with two small sections** (poteto's `how` skill):
- "Where things live": the five or so files a newcomer opens first, each with what it owns.
- "Gotchas": what is surprising or easy to get wrong, each with its proof.

When something is complex, say why it is complex. Don't only describe the complexity.

**When the reader says it didn't land, re-pitch it.** Don't repeat it louder. Give one line of context, use the short-sentence cap above, and use only words the page has already grounded (Matt Pocock's `wait-what`).

## Every page reads the same way
Every page follows one shape, so a reader finds things in the same place each time. Read `page-shape.md`, next to this file, before writing or reworking any page.

## Rationalisations to refuse

Ten excuses that each cost a real page, with what to do instead, are in `references/explaining.md`, "Rationalisations to refuse". The ones that recur: "they said it was too verbose, so I cut it" (explain it more simply, never drop it), "the diagram speaks for itself" (every box and arrow is numbered and explained in the key under the diagram), "an example would make it longer" (the example is the explanation).

## Done when

Somebody who did not already know this understands it on one read. The page follows "Every page reads the same way", `scripts/check_page_prose.py` exits 0, the prerequisites are written down, every concept is grounded before a sentence leans on it, no sentence passes the length cap, no pronoun needs resolving, every term is defined before use, every claim has its example or `file:line`, every decision is shown side by side with a verdict, every box and arrow is numbered and explained in the key under the diagram, every question the reader asked is answered where it arises, and the unknowns are listed. The visuals checklist in `references/visuals.md` passes, and for a page, so does the preview.
