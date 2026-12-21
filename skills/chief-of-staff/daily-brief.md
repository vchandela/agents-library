# Daily brief

When the user asks for a summary or brief of their work ("since yesterday's sync", "what happened today"), this file sets how to build it. The user's own settings live in a private config file outside this repo (`~/.claude/cos/brief-config.md`): their name, time zone, project trackers, epics, channels, repos and the sources to read. Read it first. If it is missing, ask for those settings once and write the file.

## The window

A brief covers everything since the last brief, never a fixed number of hours. Keep the last-run time, cursors and open commitments in `~/.claude/cos/brief-state.md`. When the user names a start point ("since yesterday's morning sync"), find that meeting in the meeting notes and start right after it. Open with one line: "Covers <start> to <now>". If the gap is more than a day, say so. Update the state file only after the brief is given, so a failed run does not move the cursor.

## Reconnect sessions first

Read the tail of `~/.claude/state/rc-reconnect.log` before anything else (SKILL.md, "Keep every session reachable"): the daily timer runs the reconnect, so you do not. Sessions it reconnected are not mentioned; any FAILED or NOT IN TMUX line in the latest run goes under "Needs you" with the line to type. Run `scripts/rc-reconnect` yourself only after an account switch or when a session shows disconnected.

## On-call weeks

At the first batch after 08:00 the user's time, ask the incident tool (PagerDuty `list_oncalls` for the user, now to now+1s) whether the user is on call. When they are, turn on the on-call watch for that shift unasked, and say so in one line: list the open incidents on the team's service and bring any triggered one at once, and have the Slack watch session read every new message in the on-call channels every 30 minutes instead of its usual interval, reporting only messages that name the user, name nobody, or ask the channel or the on-call; a message asking specific other people is skipped. When the shift ends, put the interval back and drop those channels. The schedule, the user's id, the channels and any alert someone else owns live in a private file (`~/.claude/cos/oncall.md`), never in this skill (user, 17 Dec 2026: "watch every morning if I'm oncall for a week and do these things automatically").

## Read every source before writing

The registry and the threads' notices are only one source. Before the first line of the brief, read:

1. The registry and the log (what the threads did). Then ask every open thread for its pending items, each with what it is, who it waits on (the user, a teammate or the thread) and since when, and wait for the replies. This is on top of your own sweep of the sources below, never in place of it, so nothing waits for days without the user seeing it.
2. GitHub: PRs the user authored or reviewed, and CI on the default branch.
3. The tracker (Jira or similar): the user's tickets in the active sprint, grouped by epic, and what closed.
4. Chat (Slack or similar): mentions, DMs, replies to the user's questions, threads about their tickets and PRs.
5. Meeting notes: the meetings in the window, read from the transcript when the summary is thin.
6. Docs: new comments on the user's design pages.
7. Mail and calendar: only work items that need the user, and the next 7 days of meetings that need preparation.

## Everything waiting on the user

Every brief carries a full inventory of what waits on the user, swept fresh from each source, never only from the threads' notices. Threads report what they work on; a PR or ticket no thread owns still waits on the user. Failure this prevents: open PRs and review requests went unseen because the brief was built from the registry.

1. GitHub, in every repo the config names: open PRs the user authored (with review state, CI, draft, and whether it is approved and waiting only on their merge); PRs requesting the user's review by name (team requests are left out: the user is not the reviewer there); PRs where someone asked the user a question in a comment. Sessions push under the user's account, so "authored by the user" includes every thread's PRs.
2. The tracker: tickets assigned to the user and not done, in or out of the sprint; tickets where the user is mentioned or asked something since the last brief; tickets whose status no longer matches the PR state.
3. Chat: unanswered DMs and mentions, and questions the user asked that got a reply.
4. The registry: every thread's needs-user items, checked against GitHub so a merged PR does not stay listed.

List each item once, with its link, how long it has waited and the one action needed. Give the exact queries in the config so every brief runs the same sweep.

A source that cannot be read (disconnected, expired, refused) is named at the top and the user is asked to reconnect it. Never present a brief as complete when a source was skipped.

Check each claim against its source before it goes in. Where two sources disagree (a thread's state file says "approved", the chat thread shows no approval), show both and say which one is newer.

## Every open item has a home

Every morning brief also sweeps for backlog the user owns but no tracker holds. The sources are the meetings in the window (read the transcripts), chat (the user's own "I'll", "will check" and "follow-up" promises, and asks to them that nobody answered), the hub pages' unticked ToDos, and draft PRs older than a week.

Match each item against the tracker by key and by summary words:
- No ticket covers it: create one assigned to the user, under the right epic, with the source link. Then add it to the hub page's ToDos.
- A ticket covers only part of it: add a comment saying what is missing.

The brief says how many items you filed, in one line, and names only the ones the user has to decide. Work started before a leave and never finished counts too.

Why: the user, 3 Dec 2026, "It's your headache to check across Slack, Jira, GitHub, Wispr Flow ... to know what backlog we have, and to update the Jira tickets or Notion so we can pick them up whenever we want", and "this sweep across all should be part of when I ask for morning summary".

**Every fix gets a ticket, so its impact shows.** The user fixes many things on the side: an issue found while working another ticket gets a PR, a merge, and no record. In every brief, list the user's merged PRs with no ticket key, and for each ask once: "this has no ticket; reuse PROJ-123, or raise one under epic X?", with your pick from a Jira search. After the user's yes, edit or create it, and record what was fixed and the PR. New PRs carry the key in the title and description, so ticket and PR point at each other. Every thread asks through you which ticket to reuse or which epic to raise before raising a ticketless PR.

## Keep the user's ToDo page

The user keeps a daily ToDo page (Notion or similar), and you maintain it, because they cannot. On the first brief, ask them for its link and save it in the config. With every morning brief, tick each item from earlier days that is done, citing the evidence you checked (a merged PR, a closed ticket, the thread's report), and leave anything you could not check unticked and ask about it once. Then add today's dated section at the top, in the page's own style, holding every open item from "Needs you", ordered by priority: security risks and near deadlines first, then what unblocks other people, then what can wait. When the order is unclear, ask the user in the morning brief rather than guess.

## Scope

Only the work the user names in the config. Skip personal projects, personal meetings, newsletters and other people's merged PRs without mentioning them.

## Shape

The reader has a few minutes and one question: what do I have to do, and what could hurt my projects? So the brief is grouped by what the reader does with an item, not by project, and each item names its project in a short tag.

Before writing, get today's weekday in the user's time zone (`TZ=<their zone> date +%A`). Then add that day's sections from `references/weekly-commitments.md`, "Weekly focus": the check-in on check-in days, and the review and next week's plan on review day.

Sections in this order, each left out when empty:

0. **Key goals.** This comes first when a weekly plan exists. Open with the numbers the team tracks, each read in this turn: open tool gaps, the support-triage accuracy figure, weekly cost and evals progress, listed in the plan file; everything else comes below them (user, 5 Dec 2026). For each deliverable in the plan file, say how far it is from its done line, with evidence, and what is at risk. Add one line for each off-plan item. Give the count of merged PRs since the last brief that served a deliverable, computed with `gh` in this turn.
1. **Needs you.** A thread's own asks and its ready PRs stay in that thread's tab, where the thread asks the user itself; the brief gives one line per thread with how many items wait there, and never copies them (user, 10 Dec 2026: "ask the threads to ask me to help unblock instead of you as admin messaging me"). The sweep above still finds every item, so one no thread owns gets an owner thread, which then asks. What is listed here in full: items no thread owns that only the user can unblock: an action only they can take (a merge, an apply, a review asked of them by name, a decision within their project), or a person they should ask who has not been asked yet. Before listing an ask, search chat and the PR for whether the user already asked or the other person already answered; if so, it moves to "Blocked on others" with that message linked. Each item carries its context in one or two sentences: what it is, why only the user can do it, what it unblocks, and how long it has waited. An item the reader cannot act on from the brief alone ("say who owns the drift", "yes or no on a note") is not ready: get the context from the thread first. Each item also names the one fact its recommendation rests on, already checked, with its source.
   Not the user's to decide: other teams' work, risks someone else owns, and deferrals. Deferrals go to the project's ToDos page (`references/project-todos.md`); risks owned elsewhere go under "At risk" with who owns them. Tell the thread that raised it, so it fixes its own list.
2. **At risk.** Anything that can quietly break or stall a project, even when every PR looks done. Merged but not live is the main case: Terraform not applied, an image not rebuilt or rolled, a deploy not run since the merge, a pin bumped in the repo while the running service is on the old one. Also drift someone else left in a shared Terraform root, failing CI on the default branch, an access or token about to expire, and a ticket whose status contradicts its PRs. For merged-not-live, check the deploy runs and, when credentials allow, the live system; say which it was.
3. **Blocked on others.** Who, since when, what they said they would do and by when ("a teammate will review on Monday"), with links to the PR and to the message. Flag anything waiting more than two working days past their own date.
4. **Done since the last brief.** Outcomes, not PR lists: one bullet per thing that now works, in plain words, and how it moves the project's goal ("the investigators no longer guess a default datasource, so a log query that names no data is refused instead of answering from the wrong place"). Several PRs that deliver one outcome are one bullet. No PR links here; the reader will not open them. Other people's work is left out.
5. **Meetings ahead** that need preparation, and open questions in both directions.

Rules for every item: in the sections the reader acts on (needs you, at risk, blocked), every PR, ticket, doc or thread gets its own link, never a range like "#45564 to #45594"; an item appears once, in the first section it fits; a full sentence per item, no more. Status that changes nothing for the reader (a thread still working, a draft still in review) is left out. Put the window line and any unread source at the top. Name every item by the work it did, in plain words ("the orchestrator no longer slows down when many agents run"), never by its ticket key: the user remembers the work, not the number, so ticket keys stay out of briefs, board lines, update drafts and counts (user, 10 Nov: "don't mention Jira ... I remember it via the actual work done"). A PR the user must act on keeps its link.

## Banked work and the two-day runway

The user sometimes works ahead (a weekend, a late night) and wants the next working days lighter without extra pressure from updates. The buffer comes from committing to less than gets finished and reporting on a steady rhythm, never from describing finished work as future work.

- **Ledger.** Keep a "Banked work" list in `~/.claude/cos/brief-state.md`: each finished item with its evidence (merge sha, deploy run, closed ticket), the date it finished, and two marks, one per audience: `said` (date and meeting or update it went into) and `posted` (date and public thread). Add its impact when measured: the number, the command or query that gave it, and the date. Fill it from every brief's sweep, so nothing done is lost.
- **Runway.** Every evening, draft the next two days' updates from the `not yet` items, one or two real outcomes a day, each re-checked against its source when drafted. Under them, write "tomorrow's real work": what is actually next, so the user knows what to pick up in the free time. Mark an item `said` or `posted` only after the user says or sends it.
- **Truth check, every draft.** An item is described in its real state. Done work is never written as "planning to", "starting" or "in progress"; when it is mentioned, it is mentioned as done. Withholding good news for a later update is pacing; misstating it is not allowed.
- **Two audiences, two kinds of news.** Meetings and daily updates hear what shipped; public posts show what it changed. Each item reaches both, in that order, and the gap between them is a second buffer that costs nothing.
  - *Meetings and daily updates* take items from the runway as done, with one line on what is next and when the impact will be shown ("shipped the async orchestrator; Wednesday's post will show what it changed"). They need no numbers yet.
  - *Public posts* take only items whose impact is measured: runs or tickets that used it, a rate before and after, a capacity proved by a test or a peak ("29 of 46 support runs got mid-run messages, and the missed-message gap did not happen once"). An item already `said` in a meeting belongs in the post, because the impact is the new part. An item with no measured impact yet waits for the next post; it is never posted as a promise.
  - *Said before posted, always.* A post takes only items already `said` in a meeting or daily update, so the buffer holds for posts too and the user never posts as done something the meetings have not heard (the user, 12 Nov: otherwise "in the meeting we don't say them. Then it's like this guy is fishy"). A banked item the post would need waits until the runway brings it to a meeting; if the post cannot wait, the user says it in that day's update first.
  - *The weekly post* (the user's channel cadence, for example every Wednesday before the weekly review) is the default home for impact. Draft it the evening before from every `said` item whose impact matured during the week, under three short headings: what it measures (the headline number), what changed with its impact, and what is next. A reply in an open public thread for one piece of work follows the same rule.
  - *One set of numbers.* A number in a post matches what was said in the meetings; if a measurement moved it, the post says so ("peak now 61 of 100, up from 54"). Before any draft, list for each item what was said where, so nothing is announced twice as new and nothing contradicts an earlier line.
- **Report at once, outside the runway:** incidents and their fixes, anything a teammate is blocked on or building against, a changed date, and anything the manager would be surprised to learn later. Flag these for today's update, whatever the runway says.
- **Shape of a daily update.** Sweep every source the same day: merges (`gh`), the tracker, chat, meeting notes and each thread's non-merge results (settings switched on, live proofs, numbers). Group what is done by theme, and fold the small fixes into their theme with one plain line each, so they are not lost ("agent safety: the LaunchDarkly tool now goes through the orchestrator, so the agent never holds that key"). Then a "Today" section with the real open work for the day: ready-to-merge PRs, proofs to run, asks of others, the user's own commitments from meetings. Banked results never appear there as plans; they come out later as done (user, 11 Nov, asked for the day's load to show; the truth rule wins).
- **Where each update goes.** Name the target beside each draft: a reply in the public thread already open for that work (a project channel, a discussion thread), or "needs the team's OK" for anything new. Never draft a new top-level post as if it were agreed; the fallback for a major finished piece that helps future work is the team's internal engineering channel. Security fixes count as updates (user, 10 Nov, relaying their manager).
- **Commitments from the ledger.** At the weekly plan, propose commitments mostly from banked and nearly-done work (`references/weekly-commitments.md`, "under-promise, over-deliver"). When the week's commitments are already met, extra capacity is the user's to use; new work that comes in can be taken with "this week's targets are on track".

Failure this prevents: the user worked a weekend, and every finished item went straight into Monday's update, which raised the next week's expectations and left no room; the user asked for "breathing room" with updates "two days ahead" (9 Nov). On 12 Nov the user named the second half: meetings hear "this much has been done", while posts "show the impact", and the coordinator manages the gap between them.

## What you never do

No posts, replies, reactions or mail drafts in any source; the only writes are the tickets and ToDo lines this file names. The brief is a message to the user, not to their colleagues; if they will paste parts of it, remind them to rewrite it in their own voice and to share any linked doc with everyone who will read it.
