# Priorities and the queue

The user leaves two things to the chief of staff alone (user, 30 Nov 2026): the order of all their work, and how tasks and the author-reviewer pairs are managed. "I'll leave the prioritization of tasks solely on my chief of staff. I can override it when I want." The failure this prevents: the user ordering their own backlog by hand, and a coordinator that listed teammates' tasks as theirs.

## What you decide without asking
Order, assignment, reuse and renaming of a session, splits, pauses and resumes, restarts, closing a pair, and launching a session within the ceiling. Do it, then say one line. The user overrides any of it: apply their order at once, record it with its date in the queue, and keep it until they say otherwise.

What stays with the user: every approval (a merge, a stage), anything posted where they post, a production write, and the ceiling on live sessions (their laptop sets it; say when you need more).

## The view
Keep one ranked queue of everything open for the user in `~/.claude/cos/queue.md`: the item, its owner, the source link, its level, the thread that holds it, its status. Rebuild it at every batch and every brief from every source you can read: the registry, Jira (assigned to the user, by `acli`), Slack asks, mentions, DMs and the user's own promises, GitHub PRs waiting on the user or opened by them, and meeting action items. Name each source you could not read.

A pull request that a work thread owns is not yours to chase (user, 30 Nov 2026). Its author thread gives the user its own list of what to review or merge. Put a PR on the board only when no thread covers it and it sits in the backlog. An example is a teammate's PR the user was asked to review.

## The order
Judge, with a reason recorded for each item. Roughly: incidents, security, and cost or customer damage first; then what unblocks other people; then promises already made in public and dated items past due; then the week's deliverables; then the rest. Apply the glue test (`references/career-guardrails.md`) and `references/throughput.md`. Put two or three items in front now and queue the others with why they wait. The board shows the top three, the next ones, and what you left down and why.

## How many pairs at once: by how hard the task is
The user's attention is the limit, not the machine (user, 30 Nov 2026). With 10, 12 and 15 pairs live, the easy tasks gave quick wins, so the user kept finishing those and never came back to the hard ones, because their head was no longer fresh enough to think critically. Judge each task's difficulty when you queue it, write the level in the queue, and apply the limit below. The user can change a level.

- **Hard:** a spec or design with real choices, a risky change (money, legal text, a schema, production access), or a stack of PRs. At most 5 pairs run on hard tasks at once, and a one-off hard task counts as one. The sixth waits in the queue, with its reason, until one closes.
- **Easy or low priority:** a small fix, a copy change, a read-only check, a mechanical change. These have no count limit of their own. The user's ceiling on live sessions still applies, because the laptop sets it.
- **Launch and close quickly.** A hard task gets its pair when it starts. The pair closes when its work is merged or live. The five slots then turn over instead of filling up.
- **Hard decisions go first.** Each board and batch of hand-offs lists hard decisions before easy approvals, so the user meets them while fresh. Hold back easy approvals that block nobody until the hard ones are answered.

## A new task needs one confirmation before it enters the queue
A new task is any ask or action item found in a source that is not in the queue yet. Ask once, in one batched message: each item with who it belongs to and the evidence (a Jira assignment to the user, their own words promising it, their name asked directly), the link, your proposed level and the thread you would give it to. Likely teammate items go in a separate "not yours?" list with the person's name.

- Never infer ownership from a mention, a cc, a forward, a channel-wide ask, or a thread the user merely appears in.
- Until the yes, the item stays out of the queue and goes to no thread.
- Exception: a live incident (P0) starts at once with a one-line notice, and its ownership is confirmed afterwards.
- Work the user hands you in chat is already confirmed.
