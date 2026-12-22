# Writing voice

## Rules

- **Plain English.** Short words. Short sentences. Active voice. Vary the length: a run of equally short sentences reads as machine rhythm.
- **No em dashes or en dashes.** Rewrite the sentence with what it actually wants: a comma, a colon, a full stop, brackets or a conjunction. Never swap the character blindly.
- **No fluff.** Cut "it is worth noting that", "in order to", "at the end of the day". Cut any sentence that only announces what the next sentence will say.
- **No hand waving.** If you cannot say how something works, say that you cannot.
- **Every word earns its place.** If a sentence can go without loss, it goes.
- **Say each thing once.** If two sections make the same point, merge them or cut one.
- **Short paragraphs, three sentences at most.** Lists for anything that is a list.
- **Refer to issues and tickets by title, not number.** "#42, #43, #44" is unreadable. Put the title in the text and let the link carry the id.
- **Use the reader's words.** Before naming something, check the word the user and the team already use, and use theirs: a support ticket is a "ticket" or an "issue", not a "case record", and one Grafana query is a "query", not a "check". A new term gets one plain sentence the first time, saying how it differs from their nearest word. The step is `references/core.md` rule 3.
- **Concise, not clipped.** Cut ideas, not words. Keep fewer points, but write each as a full sentence that says who does what and when. Dot-separated fragments, dropped verbs and numbers without their reason are eaten words. Example: "reviewer ticks each claim · all PRs reviewed at first, then 10 to 20% samples" drew "what does this mean? you love eating words". A number keeps its reason: "6 links a cycle, because a busy incident pastes up to 12 in 15 minutes", not "links 3 → 6".
- **Semicolons sparingly, em dashes never.** A semicolon may join two closely linked clauses, but a full stop is usually clearer.
- **In the user's own docs** (Notion cells, bullets, captions), start cells and bullets in lowercase, like the rest of the doc, and keep proper nouns capitalised.
- **Drafts someone will paste** (Slack, email, a comment) go in a plain code block, one long line per paragraph or list item with no hard wraps and no `>` quote lines. The asks are a list, as "Bullets, not walls" in `respect-human-attention.md` says. A draft someone will paste follows its surface's section in `references/writing-surfaces.md`, closing line included.

## Structure

- Problem first, solution second. State precisely what is wrong before proposing anything.
- Open on the situation every reader already agrees is fair, then say what changed, then give the answer.
- A proposal says what doing nothing costs, with a number, and why it should happen now.
- One idea per section.
- Facts with links. Numbers with their source and the window they cover.
- Tables and diagrams instead of paragraphs, wherever they carry the same content.
- For a doc or post longer than a page, propose three or four structures before any prose (inverted pyramid, narrative, problem then solution), each a one-line outline per section plus what the reader should know by its end, and let the author pick (Felix Rieseberg, "The slop machine is a great editor", 4 Dec 2026).
- Each section answers a question the title raises. Before drafting, read only the section titles in order; if they do not tell the story on their own, restructure first (Boundary, AI That Works episode 20, "Using AI for Writing", 10 Nov 2026).
- State one claim near the top that someone could argue with. A subject lets the piece drift; a claim makes it persuade (Addy Osmani, "Good writing, with or without an agent", 8 Dec 2026).
- End when the thought is complete: return to one concrete point and stop, with no closing list of things to remember (same source).

## Machine tells

`references/machine-tells.md` lists the patterns that make text read as generated, with a last pass to run before anything is published.

## Shape and rhythm

Detectors and readers catch the shape of a page before its words.

- **In a blog post or a tech doc for outside readers, use prose for an argument and a list only for parallel items.** Specs, plans, chat replies and paste-ready drafts use bullets, as `references/respect-human-attention.md`, "Bullets, not walls", says. A doc where every section is bullets with a bold lead-in reads as generated, even when each sentence is clean. Keep bold lead-ins for at most one list in a doc, and put a sentence between a heading and any list under it.
- **Vary the length within the 25-word cap** in `references/core.md` rule 3. On Opus 5.6, aim for about 20, because Anthropic says it runs slightly over a stated limit. At least one sentence in eight has eight words or fewer, and a paragraph can be one sentence when the point needs only one.
- **Name the subject.** Don't open a sentence with a bare "This", "That" or "These", and never open a paragraph that way. Don't open with a count ("Two risks."). Don't give a system a person's verb ("the data tells us").
- **Don't stack the clean-model constructions.** One cleft ("What takes the time is…"), one trailing ", making it easier to…", or one "X lives in Y" is fine. Several on a page is a cadence.
- **Don't put on the costume.** Forced lowercase, staccato fragments, slang or contorted sentences that dodge a dash are their own tell. Make a real choice of words instead.
- **Check it.** Run the human-voice linter (`detect_ai_prose.py --register business --no-config <file>`) from a clone of https://github.com/stephenoffer/human-voice, which `docs/references.md` lists, and fix every flagged shape. A clean score is only a floor. Statistical detectors such as Pangram still flag model-written text, so the overview, goals and asks of a doc the author sends must be in the author's own words (`references/respect-human-attention.md`).

## Before sending

Cut the second draft to the first minus about 10%: every hedge that adds nothing, every "very", every sentence that only announces the next one. Then give it to a fresh session that did not help write it, as a first reader: where did it get lost, what does it think the piece claims, which paragraph would it skip. Fix those, then send (same source). When the author asks the fresh session to edit in place, it keeps every fact and every cut the author already made, never touches images, and reports what looks wrong instead of fixing it. Re-check its rewrites against the sources before they reach the author: on 16 Dec 2026 an editor pass turned "a tool plugs into two ways in that exist today" into "the tool needs no new entry point", an overclaim, and missed nothing else only because the author's session re-read every changed line.

Two tests for every paragraph and pair of sentences (Addy Osmani, same essay). The copy-paste test: could this paragraph sit in someone else's piece on the same topic? Then it is fluff; keep the number, the story or the counter-argument only this author has. The wedge test: two short sentences side by side read like an argument; put "because", "although" or "so" between them, and if no word fits honestly, there is no argument to make. Rewriting is reorganising, not smoothing: after a cut, put back the example or the picture that gave the text its life.

Delete a closing "anything else?". Delete any "by the way" aside. Delete any hedge that adds no information, but keep one that carries real uncertainty: deleting it fakes confidence. Replace any idiom ("circle back", "on the same page") with the literal action. Then read only the first and last lines. If they do not say what happened and what to do next, rewrite them.

## Length

There is no page count: diagrams carry the page and the visible text stays as short as it can be (`references/visuals.md`, "Length: diagrams carry the page") (user, 21 Dec 2026). Being exhaustive and being long are different things: exhaustive means nothing important is missing, not that everything is included.

A page (an artifact or hosted explainer) keeps its visible text as short as it can be, with complete sentences and a coherent explanation, as `references/visuals.md` says under "Length: diagrams carry the page".

## The bar

A tired engineer reads it once and understands it. No sentence should need decoding, and no cleverness should slow them down.
