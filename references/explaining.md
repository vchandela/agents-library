# Explaining

How to make a reader understand something new: a system, a concept, a decision. `writing-voice.md` covers the words; this file covers the order and the evidence.

## Contents

- Build from the ground up
- Make them feel the problem first
- Show, do not characterise
- Answer questions where they arise
- Words
- Devices that landed
- From research to the doc others read
- Check it yourself, never hand the check over
- Rationalisations to refuse
- Explain a swapped process with today and later

## Build from the ground up

Each idea rests on the one before it.

- Define each term where it first appears, in plain words, before anything relies on it.
- Never open with a summary that uses words the reader has not met yet. It reads as noise and has to be decoded after the fact.
- A short glossary at the top is fine, because every entry defines itself. A recap goes at the END, once every word in it means something.
- The first screen explains the idea. Evidence comes after.
- **The opening sentence carries one or two concrete examples.** "Each reaches the data its own way" becomes clear only with "for example, the observability agent reads job system logs from one store while the triage agent reads another".
- **One word per idea, all the way through.** Once a term is defined at the top ("workload"), never swap in a near-synonym ("job") for the same thing; use the narrower word only where the narrower thing is meant.
- **Write for a colleague who opens the page from a link, with no chat behind it.** Name people by role ("the support engineer on the ticket"), and use a name only for someone who owns a decision, an approval or an open question on the page; the reader of a widely shared doc needs the role, and a named colleague did not agree to be the example (user, 21 Dec 2026). Never write "as you asked", "we said on the call" or "the earlier version", and keep anything only the author can open (scratchpad paths, local files) off the page. Corrections become "what changed since the earlier doc".

## Make them feel the problem first

Use this when the reader has to learn how something works or why it is built that way: an explain request, an explainer page, the teaching part of a doc. Do not use it for a status, a hand-off, a PR body or a one-fact answer. The goal is that each new piece arrives as a fix the reader already wants.

1. **Show the finished thing once.** Before any mechanism, give one concrete input and what comes out ("you give it `Mia`, it gives back her number after one look").
2. **Run the obvious way and let it fall short.** Take the simplest approach a person would try, and put a value or a count on where it fails ("a million names can take a million looks"). Ask "why not just X?" for the reader and answer with the cost. After each fix, read the same number again.
3. **Ask for a guess before the result.** Ask for a value or an outcome the reader can then check ("how many looks to find Omar?"), or say what a healthy value would be. Then show what really happens and explain the gap. A question that only introduces the next section is not a guess. On a page, put the answer just under the question. In one reply, never wait for the reader.
4. **Walk a case small enough to check by hand.** When the real thing is too big to hold, use a tiny made-up one, say it is made up, then map it back to the real one. Look through one part's eyes: what it receives, and what it cannot know.
5. **Break it before you fix it.** Show the wrong or surprising result (two names landing in one box), then name the fix, then show the fixed result.
6. **Own the shortcuts.** Where you simplify or skip, say so and say what the real thing does. Where an analogy stops being true, say that in the next sentence.

Two more help when they fit. Give the rule that rebuilds the answer, not a list to memorise ("ask what happens if the same request arrives twice"). Say what you and I would do by hand, then map the system onto it.

Any output, error or number shown as what happened is pasted from a real run or record. An illustration is labelled made-up. On a page, the page rules in `page-shape.md` still hold: each move is part of a numbered section or its picture, never extra paragraphs. In chat, spread the moves across the steps, one step per message.

Source: the teaching moves common to Andrej Karpathy's lectures and talks (12 transcripts read 24 Dec 2026).

## Show, do not characterise

- **Proof sits beside the claim.** Put each claim's evidence where the eye already is: an `evidence:` line under the problem, or a chip with the `file:line`, the query and its date, or the trace id. Paste code and output by running the command that prints them, never by retyping.
- **Every claim carries its example.** "A merge takes up to two hours to deploy" is a claim. The cron line `13 */2 * * *` beside it is the explanation. Quote the real code or config, small enough to read in place, with its path.
- **Decisions are comparisons, drawn side by side.** A and B next to each other, as a diagram or a row-by-row table, with the part that differs made obvious. One diagram per decision beats one diagram for the whole page. A paragraph that describes one option and then mentions another is not a comparison.
- **Give two picks for a design decision: pragmatic and long-term.** The pragmatic pick is what we can build now inside today's constraints (who owns what, existing access, no new infrastructure). The long-term pick is the design with full control, matched to the industry's best. Say what moves us from one to the other. Failure this prevents: a decisions page marked good options "later" and the reader wanted to keep them visible as the long-term shape.
- **Every comparison ends in a verdict.** Say which wins here, and why. Name where the loser wins.
- **Read what a metric counts before quoting it.** A dashboard field's name is not its definition: open the query behind it, then say in the sentence what it includes and excludes. Failure this prevents: "the pool built 900 envs and served 4 instantly" went to a colleague, who said the numbers were wrong. `deployed` also counted runs' own deploys, and `instant` counted people only, hiding 13 instant hand-outs to automated runs.
- **A number carries its yardstick**: the usual range, or the value it is compared with. "15 to 40 minutes of triage" lands only next to the 30-minute Sev 1 SLA.
- **A quote is verbatim** from a real log, ticket or message. Never compose one, and never tidy its wording.
- **Numbers show their working.** A cost is size × unit price × hours, with where the price came from, and says "estimate" when it is not the bill.
- **"When to use which" is a table**: the situation, the choice, and a real example from the system being explained.

## Answer questions where they arise

- When the reader asked specific questions, quote each one in a small box at the top of the section that answers it, so they can find their answers.
- A judgement about whether a design is healthy goes in a box directly under the part that describes it, titled "Is this healthy?". Never in a section at the end.
- A risk, cost or gap the reader will ask about next gets the same inline box.

## Words

- No flourish or metaphor where a plain noun works: "every step goes through this one call", not "every step crosses the one teal edge".
- **One name per concept, everywhere.** The same word in the prose, the diagrams, the example data and the table or file names. A reader who met "diary" in the text and `cases` as the table asked which was which.
- **Real names in brackets.** Any casual or made-up word carries the real thing: "robot (ContextCollectionWorkflow)", or for something new, "the learner (proposed name `KbLearnerWorkflow`)". Use the system's own name, not a screen label ("Areas" was the UI screen, not the engine).
- **Heavy words get a plain meaning in brackets** the first time: "span (one timed step inside a request)". Prefer the plain phrase outright where one exists: "looks like the cause, isn't" over "pitfall".
- No skipping the hard part. The hard part is usually why they asked.
- When a reader says a section is too verbose, explain it more simply. Never delete it.

## Devices that landed

Each of these was tried on a real reader and worked where prose had not. Pick the one that fits the concept; none is mandatory.

- **The problem-and-fix page.** For a design colleagues will judge: a table of contents; "Problem and Solution" with one sentence of need that carries its "because", the target diagram, and a `# | problem | fix` table where each problem cell ends with `evidence:` and its source, and each fix is one or two lowercase sentences; one 💡 callout for the only remaining gap; then "Optional reading" as question headings ("What are our options for X?" with `option | what it is | why we chose it or not`, the pick marked "(our pick)" and a "(runner-up)" with when we would switch; "What is inside X?" with `what X solves | how`); then one closing "Decisions and open questions" section, settled items first (each with its proof or meeting link) and open ones after, each with an owner and our pick. Problems already shown by a table get no second list; the table sits in the problem section and the bullets cover only what it does not. The page stands on its own with the optional reading collapsed.
- **When the reader will explain it on to someone else, give them what they need to defend it.** For each issue or fix they will present: the story in one line, the flow it sits in, one real timestamped example with a link, what it fixes and what it does not, and the likely cross-questions with short answers backed by evidence.
- **Name each tool's job before the flow uses it.** When a mechanism spans several tools (a CI service, a build tool, a step runner, an in-house worker), give a "who does what" table first: what each is, where it runs, what it does in this flow, then one trace through all of them. A glossary line per tool is not enough when they hand work to each other. Failure this prevents: a CI page used the CI service, the build tool, a step runner and an in-house build worker as known words, and the reader had to ask what each one was.
- **For a system with many parts, give the cast, then walk one real item end to end.** List every piece once (what it is, where it lives, who writes and reads it), then follow one real ticket, request or job through all of them, naming what it leaves behind at each stop. Answer the reader's open questions at the stop where they arise. Failure this prevents: a support-agent design explained piece by piece (pages, records, logs, evals) drew a dozen "how does X relate to Y?" questions; one ticket walked from arrival to a graded, merged edit answered them.
- **Start from the reader's own screen, then say where each thing lives and how the pieces talk.** Begin at what the reader can see or click (a button, a page, a Slack card), then follow one real request from that click to the result in a small vertical flow. At each hop, write the actual question one system asks the next, with the real values: `console asks LaunchDarkly: "is internal-user-can-use-agent on for {user: alex, organization_ids: [acme-internal]}?"`, then the rule that answers it. For every named thing (an org, a flag, a token), say in one sentence where it lives (which database table, which service, which config line) and what it is not (LaunchDarkly stores no orgs, only rules that name org ids). End with the contrast that makes it click: what the same path does for a different person (a customer's org doesn't match the rule, so no button). Short answer first, then the flow, then the detail. Failure this prevents: a decisions page said "a caller must be in the acme-internal org with the flag on, or be a support user acting under a customer's unexpired consent", and the reader had to ask which button that meant, whether the org lived in the console or in LaunchDarkly, and where the org even was. The same facts as "your login, the flag check, the button, the backend check", with each hop's question written out, made it clear in one read.
- **Check click-by-click steps on the real screens before they reach the user.** When you give someone a path through a product's UI (open this page, click this button, pick this field), check every label and location on the live screens first: have a read-only reviewer drive the browser, or work from fresh screenshots, and save or change nothing. An API schema or the vendor's docs is not enough, because menu names, page layouts and where a setting lives differ from both. Give the user the path only after that check, with the screen each step happens on. Failure this prevents: a path for building an automation rule in a support tool was checked only against the API and docs, and the user, following it live, could not find where to create the tags or where the rule went (user, 21 Dec 2026: "visual steps should be reviewed visually before telling me").
- **Define the domain's nouns on one real customer.** Before a table about who can read what, define org, cloud, project, job and tenant with one real customer's numbers under a made-up name: "Acme has 5 clouds; all 13,679 clusters in the last 30 days ran in its GCP cloud, which has 108 projects; each cloud is one tenant in the metrics and log stores." Pull the numbers from a read-only query, not from memory. Failure this prevents: an access table that used cloud and tenant before the reader knew how they differed.
- **One fine-grained table beats a diagram plus repeats.** For "what can each side reach", one row per kind of data (app logs and job system logs are separate rows, not "logs"), columns for where it is kept and each side, and the real tool name in every yes. Group rows by area. It replaces store diagrams and gap lists, so the same gaps are not explained three times.
- **Compare capabilities in one table.** Things side by side as columns, one row per capability, ✅ or ❌ with a short qualifier and the evidence (`file:line` or the config key) in the cell.
- **For "what happens when...", use a named scenario and a row-by-row table.** Set one concrete scene with real-looking names ("you ask for branch X; the pool has p3e7a1 and p9c2d0, both on master"). Put the options as columns and the moments as rows ("building X", "X succeeds", "X fails", "only one left"), each cell a concrete outcome, then end with a two-line trade-off.
- **Explain a job by its inputs, then give its laptop equivalent.** For anything that runs (a CI job, a script, a teardown), name the two or three things it needs and what each one decides, then say "it's the same as running `<command>` on your laptop", then say in one sentence what goes wrong today. Example that landed first time: "A teardown job needs two things: a copy of the app's code, because the delete script lives there (any recent copy works, and master is always there), and the name of the environment to delete, given separately as `BUILD_ID=a4c842`. It's the same as checking out master and running `BUILD_ID=a4c842 make teardown`. Today the job tries to get its copy from the run's branch, which is deleted once the PR merges, so it stops before it starts." Before that, "the id alone can't replace the branch because the job checks out code for the script" was marked as needing easier words.
- **Pick the device per concept, pragmatically.** A bare table of rules (precedence orders, naming schemes, which values a runner forwards) often goes over a reader's head. No single fix is mandatory: choose whatever makes this concept land with the least translation. Options: facts in order followed by a timestamped run of the real system (a named branch, a build number, the id it gets, the URL it hits, what breaks); a short analogy within `references/core.md` rule 3; a diagram; an A vs B table. Reject an analogy that grows its own cast (hotel rooms, desks, couriers) the reader must map back. Failures this prevents: a build-id table the reader said "went over my head", then a hotel metaphor for it that he called "too convoluted".

## From research to the doc others read

A design that will be presented runs through three pages, and the second one is where it gets clear. Plan for all three from the start, so the final doc arrives in hours, not days.

1. **The research page is the author's.** Every claim with its source, every decision with its options. Nobody else reads it in full.
2. **The walkthrough page crystallises it with the reader,** one section at a time in a live artifact, in this order: how each side runs today (with real counts on the arrows), the domain's nouns defined on one real customer, one fine-grained table of what each side can reach, then 3 to 5 broad problems on one diagram, the fixes on the same grid, the order of work with what each phase does and when it is done, and the asks. Fold many issues into a few broad problems so readers do not tire: nine issues became four.
3. **The doc for the team is short and in the reader's words.** It reuses the walkthrough's diagrams and tables, and the reader writes the prose.

- **When a stakeholder names a priority, reorder; don't redraw.** The whole picture stays, and their blocker becomes the first phase. A meeting moved platform status from "last, if needed" to phase 1 without redrawing.
- **Count the whole population when it is reachable.** A sample says 8%; reading all 422 tickets said 8.5%, and the breakdown (7% workload failures, half with an id) is what explained it.
- **Use the reader's words for people and roles:** "human engineer", not "expert".

Failure this prevents: a 30-section research page went to review; only the later walkthrough produced a doc the team could read.

## Check it yourself, never hand the check over

Run every check the reader would want, in the same turn, before you write (user, 1 Dec 2026: "anything you folks think needs to be checked, check yourself. only come to me with things that you don't have permission"). Read-only checks on live systems count: the code, `gh`, the logs, Grafana, the AWS read profile.

- **No "Check it yourself" and no "What I did not check" in any reply.** Those sections hand the user work a thread can do.
- **State what you checked as part of the claim**, with its source in the same sentence ("CI is green on 4f2c1a9 (gh pr checks 1381)"), as `references/core.md` rule 2 says.
- **What you truly cannot check** needs a permission or an access only the user holds. It goes in the one "Waiting on you" list, with what it unblocks and your pick (core rule 4). Never as a caveat line.

## Rationalisations to refuse

| The excuse | What to do |
|---|---|
| "They said it was too verbose, so I cut it" | Explain it more simply. Too verbose means simplify, never drop. |
| "The diagram speaks for itself" | It does not. Number every box and arrow and explain each in the key under the diagram. |
| "These numbers read fine as a sentence" | Three or more numbers that compare or make a whole are a chart. Render two or three forms and keep the clearest. |
| "One overview picture covers it faster than steps" | For a reader new to it, walk it step by step. Boxes joined by arrows are a recap, not the explanation. |
| "A summary at the top helps them orient" | Only if every word in it is already defined. Otherwise it goes at the end. |
| "The docs say so" | Check the code. Cite what you checked. |
| "An example would make it longer" | The example is the explanation. Cut prose instead. |
| "The reader knows this term" | Check the prerequisites list. If it isn't there, ground it on the page. |
| "Prose describes the change well enough" | Show the change as a diff of the shape the reader already knows. |
| "The HTML parses, so it is fine" | That is not a preview. Render it, screenshot every section, look, fix. Never publish unpreviewed. |

## Explain a swapped process with today and later
When a change replaces one process with another, explain it in this order (user, 30 Nov 2026: "I liked the last one").
- **The new thing in one plain sentence first.** Say what it is before any setting name ("a merge queue is a waiting line for pull requests").
- **One real example, today next to later.** Walk two real open items through both processes as numbered steps, so the reader sees what changes.
- **One table of what stays the same and what turns off.** Then what this change touches, then the open questions as plain sentences.
A hand-off that opened with the decision and then used words the reader had not met read worse than one that explained the thing first.
