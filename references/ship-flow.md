# Ship flow details

The parts of the `sdd` skill that every pair reads in full but that do not need to sit in the skill file. The skill's own file keeps the stages, the loop and the reviewer rules.

## The state file

`~/.claude/flows/<topic-slug>.json`, outside any scratchpad, so both sessions can read it. Write it at every change. After a compaction, read it before doing anything; trust it over memory.

```json
{"topic": "runbook PR 2", "author": "myrepo-e5", "reviewer": "myrepo-a9",
 "stage": "plan", "version": 3, "round": 2, "approach_changed": null,
 "artifacts": [{"kind": "spec", "url": "https://claude.ai/artifact/spec...", "source": "/path/spec.html"},
               {"kind": "plan", "url": "https://claude.ai/artifact/...", "source": "/path/plan.html"}],
 "contract": "spec v25 https://claude.ai/artifact/...", "repo": "owner/repo", "pr": null,
 "base_commit": "7ff2d92", "human": "waiting",
 "findings": [{"id": "R2", "severity": "required", "origin": "new", "class": "error-path",
               "round": 2, "outcome": null, "survived": null}],
 "store": "https://app.notion.com/p/...", "jira": ["PROJ-123"],
 "heads": {"owner/repo#123": "abc1234"}}
```

`round` is a gate, not a note: a fourth round needs `approach_changed` set to what changed, and the reviewer refuses a round 4 request without it. `findings` records every finding: id, severity, origin, class, round, outcome (null until a reply, then one of the four reply words) and `survived`, true when the fix was still there at the merge. `artifacts` lists each hand-off artifact by `kind` (spec, plan, diagram, recording) with its link and source path; an older flow's single `artifact` object reads as one entry.

`heads` holds every open PR's current head SHA, updated at every push, so anyone can check an approval against GitHub. An approval covers one commit: a push after it voids it.

## With a coordinator

When `~/.claude/cos/coordinator` exists, the user runs a chief-of-staff session and its address is in that file. Read it at the start of a flow and on every resume. Without the file, skip this section.

- **Only the author messages the coordinator, and only when something is actionable.** Send one line only for: a GO request (an experiment run or a production write), being free for the next task, a blocker or doubt the coordinator must route, or a decision the user must make. Format: `[cos] <topic> <stage>: <the ask>; heads <repo>#<n>@<sha>`. Never send a completion or progress notice (merged, deployed, closed, reviewer approved, check passed, started X): those go in the state file and the ToDos, where the coordinator reads them. The reviewer never messages the coordinator. Messages to the coordinator land in the user's view, so a notice costs their attention (user, 7 Dec 2026: "you do whatever you have to do, and then you ask me, okay, this happened, this was the result, this is the PR review. Only then you talk"). The state file must be current before you send, because the coordinator checks your line against it and against GitHub.
- **Questions for the user still come to the user in this session**, each one standing alone (`references/respect-human-attention.md`, "Every question to the user stands alone").
- **Ask the coordinator first when you're stuck on something simple**, such as how to hand the user a command (`references/shipping.md`, "A command the user runs"), which thread owns a piece, or how another thread did something. The coordinator sees every thread. Ask the user only what the coordinator can't answer (user, 13 Nov). Access and permissions come here too: the coordinator keeps `~/.claude/cos/access-map.md` (how to read production, what is already allowed), so read it first. If neither of you knows, or you are at all unsure that an action is allowed, safe or wanted, the user answers before you act. Never decide on a guess.
- **Ask the coordinator for more author and reviewer pairs** when parts of the work could move in parallel. Send: each new thread's name, what it owns, the repo and files it touches (no two threads on the same files), and a one-paragraph brief. The coordinator brings it to the user, launches the pairs once the user agrees, and tells you their names. Never start sessions yourself.
- **Report the trend, not the PRs.** Send the weekly trend: findings by class, how many survived, and rounds per merge from the state file's `findings`, beside the revert count from `git log --since=<week> --grep='^Revert'` on the default branch and the incident count from the repo's incident log when it keeps one. Never a per-PR list; the user reads the trend.

## Why a review request starts from the skeleton

A transcript review on 14 Dec 2026 found 52 refused requests, because threads wrote the request from a list that left out the Principles check.

## Why the models are split

Anthropic runs the split in the skill's Models table: an Opus lead with Sonnet helpers beat Opus alone by 90%.

## Gotchas

The failures this flow has hit, and the check that stops each.

- **The agent-author and the agent-reviewer agree with each other.** Two agents can read the same reasoning, find it convincing, and call it review. Check: the reviewer is a separate session and receives the artifact and the contract, never your verdict (`references/handoff-protocol.md`).
- **A held send is not a delivery.** A send refused or held leaves the loop stopped with nothing waking it. Check: carry the message into the next one and set something to wake you to send it (`references/shipping.md`).
- **An approval on a head that moved.** An approval covers one commit, and the PR can move under it. Check: record `heads` at every push, and hand over only the SHA the reviewer approved.
- **Nits an agent author pays for.** An agent author fixes every style finding because it is cheap for it, and the round costs the user's time. Check: style, formatting and cleanup are not findings; the formatter and the linter own them.
- **A fact written from memory.** A summary of an earlier round is not evidence that the fix is in. Check: read the pushed head and run the command that shows the fact in this turn (`references/core.md`, rule 2).

