# Every page reads the same way

A reader should know where to look on any page we publish: a spec, a plan, a review page or an explainer. Use this order, and skip any part that would give the reader no new fact ("No fluff sections" in `references/respect-human-attention.md`):

1. The title, one line saying who it is for, then the decision box: before and after side by side, with the pick marked.
2. The overview, in the user's voice or marked as a draft for them to rewrite.
3. "What you need to know first": the prerequisites, then a small table of terms the page uses.
4. One real item walked end to end, as a table of moments or a small diagram: the flow, so the reader can picture it.
5. The root cause and the key decisions, each with its reason, and "What changes", as diffs of the shapes the reader knows.
6. Open questions, in the format below. A real ask of the reader lives here, never in a separate list that restates the page.
7. Detail, collapsed: tables, failure cases, evidence.
8. Rules that must hold, then "Where things live" and "Gotchas".

**Each open question has the same five parts.** A reader can then answer it from the box alone:

1. The question, as a question, in one line.
2. One or two sentences of context: what the choice is about.
3. A picture of what differs between the options: a small flowchart, a diff, or a comparison table with one row per dimension.
4. Two or three option cards, each with what it is and what it costs. Your pick is marked on its card.
5. One line per losing option, starting "Why <pick> over <option>:", saying why it loses. Name where the loser wins.

Never ask a question with only one real option, and never offer an option nobody would pick (`references/respect-human-attention.md`).

**The default look, with no prompt needed.** Build every artifact this way unless the reader asks otherwise. The reader should never have to ask for "more visuals, fewer words" (user, 15 Dec 2026, on a page he called "how it should be written": "so artifacts are generated in this easy to grasp manner without specific prompts").
1. **A decision box comes first:** before and after side by side, with your pick on it.
2. **One numbered section per idea.** Each section is one picture, a numbered key under it with one short line per marker, and at most two further sentences for the decision and its reason. Detail lives in the key, never in body text, and body text stays short; the checker below caps any block at three sentences.
3. **Every picture uses a real example from the work:** a real ticket's call drawn as before and after flows, or the real JSON for each kind of result.
4. **One colour per state, the same everywhere on the page:** for example green found, amber empty, red failed, grey not covered.
5. **Pick the picture by the question** (`references/visuals.md`): a dot matrix for "which items hit which case", a card grid for a set of peers such as servers, a track for a PR sequence with sizes and deploy gates, a small bar chart for a number that changes.
6. **Industry ideas are cards,** each with a badge counting the organisations that use it and their names in small text.

**Less text, never terse.** Cut a sentence when the picture already says it. Keep every sentence that stays a full, plain sentence under the length cap.

**Run the checker before every publish.** `python3 scripts/check_page_prose.py <page.html>` fails on:
- a sentence over 25 words;
- an em dash;
- a paragraph or list item over three sentences;
- an open question with no diagram, or with no "Why X over Y" line;
- an SVG `<text>` or Mermaid node label over 8 words (`references/visuals.md`, "Diagram quality").

Fix every line it prints, then preview the page (`references/preview.md`). The checker cannot see a diagram that renders badly, so look at each one. For options side by side, draw one plain row per option in a left-to-right flowchart, each row starting with its name. Mermaid subgraphs stack vertically and can reverse order: a three-option picture once read C, B, A. Failure this prevents: a spec's open items were walls of text; the reader asked for options and diagrams.
