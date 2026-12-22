# Writing for each surface

Most rules are the same everywhere: plain words, one idea per sentence, the reason in the same sentence, a real example, no em dashes. What changes is the shape. Before you write, name the surface, then use its section below, so the first draft is the one the user sends (user, 1 Dec 2026: "it should be one shot").

Three rules hold on every surface:

- **A colon starts a list, on new lines.** When a sentence ends with a colon, put what follows on new lines as bullets or numbers. Never run the items on inline after the colon. Example: "one thing so we're on the same page:" then three bullets, each on its own line.
- **Each bullet is a full, short sentence.** Never a label, never a fragment.
- **A quote or code block inside a list is indented under its bullet.** Otherwise Markdown ends the list there and starts a new one; Opus 5.6 drops this indent more often than 5.5 did (Anthropic's prompting guide for Opus 5.6).
- **A summary of what someone said quotes them or paraphrases them closely.** Never credit them with an inference they did not state. Example: if a teammate wrote "the pool ran dry twice", do not write "they think the pool is too small" (Jane Street's `socratic-tutor`).

## Chat with the user

The user reads this in a terminal, in between other work.

- The decision or the answer comes first. Then what changed, then the ask.
- Short paragraphs with a blank line between them. Bullets or numbers for anything that is a list.
- A picture (a table, an ASCII flow) when something has a shape (`references/visuals.md`).
- One "Waiting on you" list at the end, each item with your pick (`references/core.md` rule 4). Never a "Check it yourself" or "What I did not check" section: run the checks first (`references/explaining.md`).
- Ticket keys are fine in chat, beside plain words for what the ticket does.
- **A decision the user must take is explained one at a time, in five short parts:**
  1. **Background:** everyday words and one everyday analogy of two parts at most (`references/core.md` rule 3), in two or three lines.
  2. **Today vs proposed:** one picture on one real case, with today's rows and your proposal's rows side by side, so the problem and the fix share one picture.
  3. **Risk and cost:** "what if I'm wrong?" in one or two lines, then the size in lines and which rule or callers it changes.
  4. **Pick:** your choice with one reason.
  5. **Question:** one yes/no question.
  Merge and dedupe instead of cutting: every fact, check and picture stays, said once. With several decisions, send the first, end with "say next", and wait. When the user says they did not understand, never resend the list: go back to the first one in this shape. Example (one proxy design, 2 Dec 2026): three questions in one message with "refresh ticket", "5xx" and "shared cause" got "I still didn't understand"; one question in this shape, with a library-card analogy for the login and a 03:00 case where OpenAI answers an error and the job pages, got "1. yes". The user asked for this shape in every personal chat ("always use this kind of explanations for personal chats with me"), then on 2 Dec asked to club the seven parts into four or five, "concise while not removing info or visualizations".

## Slack drafts the user will send

The user's own Slack messages are the model. They read like a teammate talking, not like a document.

- **Casual and short.** Lowercase sentence starts are fine and common. No headings, no bold, no tables.
- **Answer the question in the first line.** "yes, the agent will be able to read any public site, no list for reading."
- **Pick the shape from the message's size.** A short reply, a heads-up or a single ask (one fact and one thing to do) is two to four plain sentences with no labels and no bullets: "hey, your CI-2460 run did the work but never opened a PR. The changes are on agent/sess_a790f661-...-impl, so you can open the PR from there. We're fixing the bug in ARTM-2199." (user, 21 Dec 2026: "make it simple and straightforward... decide when to give me this heading format"). Use sections only when the message carries several facts or several asks the reader must find again.
- **Sections are a short lowercase label ending in a colon,** on its own line, with bullets under it: "why I dropped the web step earlier:", "what I propose:".
- **A worked example is a bullet with sub-bullets,** one step per line: "here's a real example:" then the ticket, the page, what leaks.
- **Proposals and asks are a numbered list.** Facts are bullets.
- **One fact per bullet, with its number and its source.** "1,240 orders have no delivery date, across 310 customers."
- **Close with one plain line and a question or a clear ask.** "does this work for you?", "A follow-up ticket for both would be great."
- **Warm, never stiff.** Own a change of mind plainly ("some context on the back and forth :sweat_smile:"). Credit the reader where it fits ("You know the token side much better than I do."). One emoji at most.
- **Links inline, in brackets after the claim.** No link dumps at the end.
- Hand it over in a plain code block, one line per paragraph or bullet, and end with "Rewrite this in your own words before sending."

To copy the shape from a real one, read two or three of the user's own recent replies first.

## GitHub review comments

- One inline comment per finding, on its line, in one review (`skills/review-pr/SKILL.md`, "Posting on GitHub").
- Each comment says what breaks, with the input, and what to do. Only actionable items. No "looks good" notes, no list of what you checked.
- The review body holds only what has no line, in two or three sentences.

## PR descriptions

- Follow the eight sections in `references/engineering-principles.md`, "Pull requests": what it does, why, key decisions as a `Decision | Why | Verdict` table with ✅ or ❓ per row, gotchas and still open with the same verdicts, then evidence, merge danger and details, each collapsed.
- Pictures over paragraphs. No paragraph above the details block runs past three sentences.
- Full sentences with normal capitals. This is an official record, so no Slack casualness.

## Jira comments

A Jira comment is the running log a stranger picks the work up from.

- Open with the date and the state: "On hold, 1 Dec 2026:", "Closing 18 Nov.".
- Say what happened, with its proof (a PR, a run, a query), then the next step and who owns it.
- Full sentences, normal capitals. Links to the PR, the Slack thread or the artifact.

## Notion pages the user owns

- Match the page: lowercase starts for cells and bullets, no semicolons, no "label: value" cells.
- Each cell is a full sentence. Short lines, his voice.
- The user writes these pages. Draft for him unless he names the exact edit.
