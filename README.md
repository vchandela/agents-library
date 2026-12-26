# agents-library

Library of skills, prompts and other best practices.

Engineering skills for coding agents. Portable across Claude Code, Claude Desktop, Codex and anything else that reads `SKILL.md`.

## Install

From a clone, one script puts the skills, rules and hook in place:

    git clone https://github.com/vchandela/agents-library.git
    python3 agents-library/scripts/setup
    python3 agents-library/scripts/setup --check   # after a pull: every link and hook is in place, or what differs

`scripts/setup` links each skill into `~/.claude/skills`, links `references/core.md` and `references/tech-index.md` into `~/.claude/rules`, and adds the skill-gate hook to `~/.claude/settings.json`. Claude Code re-injects the rules from disk after every compaction, so the core actions stay in view. The script is safe to run again, and it never overwrites a different file or folder of yours: it names it and leaves it alone. An identical copy of a rule is replaced by the link, so the copy cannot go stale. Skills alone, without the rules or the hook:

    npx skills add vchandela/agents-library

### The skill gate

`scripts/skill-gate.py` is a `PreToolUse` hook on `Edit`, `Write`, `MultiEdit` and `NotebookEdit`. It blocks an edit until the session has launched the skills the project says that path needs. The project names them in `.claude/skill-gates.json`, a JSON object from a path glob to one skill or a list:

    {
      "docs/**": ["write-tech-doc"],
      "**/*.py": ["review-pr", "review-security"]
    }

`*` and `?` stay inside one path segment and `**` crosses segments, so `**/*.py` matches at any depth. A skill counts as loaded when the transcript records a Skill call for it, either the call itself or the "Launching skill: <name>" line it returns; a file that only quotes the line does not count. No map, or a path no glob matches, lets the edit through; a map that will not parse blocks with the reason, because a gate that cannot read its map is off while looking on. `references/core.md` rule 1 asks the same thing without a hook: launch a skill before a task it covers, name the launches in the first reply, and launch again after a compaction.

To see what actually loaded, count the launches in the transcripts:

    python3 scripts/skill-audit.py   # one row per session, then the total

To make review requests carry a principles check, add a `PreToolUse` hook on `SendMessage` that runs `python3 <clone>/scripts/review-request-check.py`. It blocks a `[ship ...] review request` without a Principles check citing a file:line, or a spec or plan request without an Industry line, and it gates hand-offs whose PRs are not ready.

To make every brief to a helper or a reviewer carry the user's settled decisions, add a `PreToolUse` hook on `Agent|SendMessage` that runs `python3 <clone>/scripts/settled-decisions-check.py`. It blocks a brief or a `[ship ...] review request` without a "Settled decisions:" line (`references/agent-prompts.md`).

Cowork on the desktop skips symlinked rules, so there use a copy and refresh it whenever `core.md` changes. If the rule does not come back after a compaction, a `SessionStart` hook with the `compact` matcher that prints the file does the same job.

## What is in here

**The pipeline.** Six skills, one workflow, run in order, and `sdd` to drive them. Two skills feed it when the shape is still open: `prototype` when a build can settle the question, `architect` when the change spans call sites.

| Skill | Does |
|---|---|
| `write-spec` | Interviews you, then writes the spec |
| `prototype` | Two or three throwaway variants, driven in the real app, then a pick with reasons |
| `architect` | Designs a change across call sites: grounded brief, independent candidates, a cross-judge, an implementation order |
| `write-plan` | Turns a spec into an implementation plan |
| `review-plan` | Tears the plan apart. Different agent. |
| `implement-plan` | Executes an approved plan, stops when unsure |
| `split-commits` | One change becomes logical commits |
| `review-pr` | Reviews a diff, design first, line level last |
| `sdd` | Runs spec, plan and PRs end to end: a second session reviews each stage until it approves, then you approve |
| `chief-of-staff` | Coordinates your other agent sessions: one registry, claims checked in GitHub and Jira, pairs converge before you are asked |

**Understanding.**

| Skill | Does |
|---|---|
| `understand-codebase` | What a repo decided, and what it gave up |
| `research-prior-art` | How others already solved it |
| `socratic-tutor` | Teaches a topic to mastery by asking, not telling (Jane Street's skill, MIT) |
| `extract-insights` | Mines a talk or article for what is worth keeping |
| `save-to-notes` | Files it into a Zettelkasten vault, after you approve |

**Verifying.**

| Skill | Does |
|---|---|
| `design-ui` | Designs a screen: the job, the tokens, a state grid, then a look in a real browser |
| `verify-app` | The agent checks its own app change in the real browser: the project's generated feature map, its browser CLI, the page-load and structural checks, and an integration guard |
| `qa-live-site` | QA a deployed app: states first, then functional, adversarial, security, performance and accessibility families |
| `diagnose-bug` | A loop that goes red first, then the cause, then the fix |
| `evals` | Is an agent, prompt, judge or skill good, and did a change help? Real data first, an honest answer key, a checked judge, two arms |
| `review-security` | Proves a trust boundary failure from source, or says what it could not see |
| `review-product-page` | Will a stranger get it, believe it and act? Positioning first, then the page in impact order |
| `merge-risk` | Grades a PR before merge: alignment, impact, verification, rollback cost, error detection |

**Maintaining.**

| Skill | Does |
|---|---|
| `improve-codebase` | The repo's health: red CI, flaky tests, dead code, stale flags and experiments, CI cost, dependencies, and untangling an area so a typical change lands in one place |

**Writing.**

| Skill | Does |
|---|---|
| `write-tech-doc` | A proposal for colleagues who read critically |
| `review-doc` | Final review of a doc: a copy edit that cuts about 10%, a flow check, then fresh cold readers round after round until one comes back clean |
| `write-blog` | A shipped system becomes a published post |
| `explain-simply` | First principles, no hand waving; also explainer pages |
| `make-slides` | A deck whose titles alone tell the story, each slide a claim and its evidence, checked on every thumbnail |
| `honest-feedback` | What you actually think |

**Video.**

| Skill | Does |
|---|---|
| `video-content-pipeline` | What to make next: five agents find videos that beat their own account's usual views and count what viewers ask, then ideas are checked, ranked, scripted, and scored again after posting |
| `video-editing` | Raw footage or a script becomes a finished video: story, cuts, framing, B-roll, generated shots, graphics, sound, colour, captions, export, and checks on the render |

**Meta.**

| Skill | Does |
|---|---|
| `setup-repo` | Applies these conventions to another repo |
| `marketing` | The steps, standard settings and lessons for analytics, search, social and ad tools, for any project |

## The idea this repo is built on

**The agent that produced the work does not review the work.**

An agent reviewing its own plan re-reads its own reasoning and finds it convincing, because it is the reasoning it just chose. So the pipeline is six skills rather than one, and three of them hand off to a different session and ideally a different model family. `references/handoff-protocol.md` has the detail.

Every public skills repo I read assumes one agent plans, builds and reviews. That assumption is the bug.

## Principles

1. A description says **when to read**. It may name what the skill covers in a phrase, as Anthropic's guide asks, but never its steps: a description containing steps gets followed instead of the skill.
2. Skills are probabilistic. They fire most of the time, not every time. Anything that must always hold is a hook or a test.
3. **A rule with no check is a rule you break yourself.**
4. Red, green, then **break the code and watch it fail again**. The third step finds tests that assert nothing.
5. Facts block. Judgements warn. A gate with false positives gets switched off.
6. Fact forcing beats self evaluation. "Did you check?" always returns yes.
7. Separate the proposer from the critic.
8. A bug report names one instance. Fix the class.
9. One fact has one home.
10. Process, not prose. Steps, checkpoints, exit criteria.
11. Evidence over claims. Every skill says what proves it worked.
12. Every complexity earns its place.

## Layout

    skills/       one folder each, SKILL.md inside
    references/   shared text the skills point at; edit it only here
    scripts/      sync-references.sh copies into each skill only the references it needs
    docs/         what was taken from where, and what was refused
    ledgers/      which transcripts have been analysed, per laptop (ids and dates only)

Each skill that uses `references/` carries its own copies of just the files its text names, the files those point to, and the subfolder of any in one, so a single skill folder still works when it is copied, zipped, uploaded or installed as a plugin. Edit the top-level `references/`, then run `scripts/sync-references.sh`. CI fails if a copy is missing, extra or stale.

## Writing a skill

Two frontmatter fields, `name` and `description`. The description is the whole trigger: write it as "Use when ...", and add what it is **not** for, or it fires on neighbouring work. The linter holds the spec's limits: a name of at most 64 characters without "anthropic" or "claude", and nothing shaped like an XML tag in the description.

A skill's body is a prompt, so the wording rules in `references/agent-prompts.md` apply to it: the reason in the same sentence, firm words only for real limits, and no generic "double-check your work" lines, which make Opus 5 over-verify.

Keep the body short, and count what it loads: every rule in the skill and in the references it applies competes for attention, and models follow each rule less as the count grows. Under 500 lines is the ceiling; move a rule a script can check into the script. Put long material in `references/` and point at it.

Before shipping one:

1. **Trigger test, measured.** Write three prompts that must fire the skill, in the words users type, and three near misses that a neighbouring skill owns. Each is a case in `evals/` with a `tool_used: Skill` grader (`max: 0` and `arm: both` for a near miss). Run `claude plugin eval . --case '<skill>-*' --ablation none --model <pinned>` and record x of n fires with the Claude Code version. Asking a model to sort prompts by description is not a trigger test.
2. **Baseline.** Run a real task without the skill and write down how it goes wrong. If nothing goes wrong, the skill has no reason to exist.
3. **Loopholes.** Run it again with the skill and note every excuse for skipping a step. Those become the rationalisation table.
4. **Match the form to the failure.**

   | The baseline went wrong by | Write | Not |
   |---|---|---|
   | Knowing the rule and breaking it under pressure | A prohibition, a rationalisation table, red flags | "Prefer" or "consider" |
   | Complying, with output of the wrong shape | The shape itself: its parts, in order | A list of don'ts |
   | Leaving out one required part | A required slot in the template it fills | A reminder near the template |
   | Behaviour that should depend on a condition | A conditional on something observable | A rule plus exceptions |

   A nuance clause ("don't X unless it matters") reopens the negotiation. Pair every prohibition with the behaviour you want instead.
5. **Micro-test the wording.** Send a tempting task five or more times with the skill and five times with no guidance. If the control does not fail, there is nothing to fix. Read every output yourself. Five different shapes across five runs means the wording does not bind yet.
6. **Change against two baselines.** Run the same task three ways: no skill, the current skill, the changed skill. Include one task the change should help and one existing task it could break. Wording that does not move the result does not ship, however reasonable it reads.
7. **Isolate the baseline.** Run every arm with your own hooks, plugins and memory switched off (`claude --setting-sources ""`), outside any git repo (Claude Code shows the model recent commits), with the model pinned and the CLI version recorded. Open one transcript per arm to see what was injected. Two public skill repos found their baseline secretly running the skill under test through an always-on hook. `claude plugin eval` does this isolation for you.
8. **Prove the check before trusting it.** Every scoring check gets one known good and one known bad answer, and must pass the first and fail the second. Check that every task can be passed at all.
9. **Prefer an operation to a principle.** "Trace the flow end to end" scored 0 of 3 in one public eval. "Grep every caller of the function you touch and fix the shared function once" scored 6 of 6.

While writing:

- **Every step ends on a check.** "Every modified model accounted for" makes the agent do the work. "Produce a change list" does not.
- **Hunt no-ops.** A sentence the model already obeys by default costs context and changes nothing. Test it by running without it, then delete it.
- **Do not restate the environment.** A line that copies `package.json` scripts or the directory layout goes stale. Write what a lookup cannot find: the reason, the gotcha, the unwritten convention.
- **A skill that has hit a real failure carries a Gotchas section.** Each line is a failure hit in a real run: what went wrong, the check that prevents it, and where the check lives. A skill with no failures yet says so in one line rather than inventing gotchas.
- **Inline what every path through the skill needs; put what only some paths need in `references/`.**
- **Name the case the model would do alone.** Models skip a skill for a task they can do unaided, so the description names it: "even when the diff is pasted inline" took one public review skill from 7 to 21 fires out of 27.
- **End the turn where the skill's output ends.** A spec or plan skill says to stop and ask for approval. Without it, Opus 5.5 sometimes went on to build the project.
- **A rationalisation row keeps its reason.** Rows cut down to labels held 5 of 10 runs under pressure, against 8 of 10 with the reasons.
- **The rule that must survive a long session goes in the first screen.** After compaction only the start of a skill comes back.
- **Say whether a bundled script is run or read.** "Run `scripts/check.py`" and "see `scripts/check.py` for the algorithm" lead to different behaviour. A script handles its own errors and prints the valid options when it refuses, so the model does not guess.
- **Watch how an agent moves through the skill.** A file it reads on every run belongs in SKILL.md. A file it never opens is dead weight or badly pointed to.
- **Test on every model that runs the skill, and again after each model release.** Note whether a skill adds a capability or encodes a preference. Rerun a capability skill's baseline without it after each release, and retire it once the bare model passes. Do the same for rules: at each release, take the rules with the oldest CHANGELOG sources, remove each one, and rerun its case on every model the user runs (today Sonnet 5.5 and Opus 5.5). Leave it out only if it helps none of them. A rule stays while it helps any one. Tell the user when a new model is released, since they decide when to switch.
- **Change a skill by small additions and deletions, never by asking a model to rewrite the whole file.** In one measured case, a full rewrite shrank a playbook from 18,282 to 122 tokens and accuracy fell below having no playbook at all (arXiv 2510.04618).

### When the user corrects you mid-session

When the user says "add this to the skill", first search the library for the rule. Most corrections are already written somewhere, and then the fix is where and how it is written, not more words. Write it as an action with a check. Add one eval case from the real moment, with its session id and line, and run it red without the change and green with it. If the control does not fail, there is nothing to fix. Put the session id and line in the CHANGELOG entry, so a later review can test whether the rule still earns its place.

### The core actions

`references/core.md` holds the few actions that must hold in every session, and it is the only place their words live: the reference that holds each principle points to it with "The step is `references/core.md` rule N". A rule enters core.md only when a transcript review counts it failing across many sessions, it is an action with a check, and its case fails without it. A rule that fails once or twice goes in the skill or reference it belongs to. Keep core.md small, because every coding agent caps its always-on tier (Windsurf at 6,000 characters, Codex at 32 KiB, Claude Code advises under 200 lines) and longer files are followed less. When a new rule wants in and the file is getting long, move the weakest one back to its reference. The user approves every change to it.

## Licence

Apache 2.0.
