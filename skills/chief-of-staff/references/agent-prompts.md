# Agent prompts

How to write text that a model runs as instructions: a workflow step's prompt, a system prompt, a sub-agent brief, a tool description, and a skill's own body. Most of it comes from Anthropic's engineering posts and model guides, plus OpenAI's guide for the steps that run on its models. Where a rule came from our own failures, the example says so.

## Contents

- Write the rule with its reason
- Firm words only for real limits
- What each model needs
- Evidence and missing evidence
- Words that name a property
- Outcome, success and when to stop
- Indirect prompts
- Scope and what the agent may do alone
- Sub-agent briefs
- Review and finder prompts
- Tools and their output
- Output shape
- After a model upgrade
- Checklist for one prompt
- Sources

## Write the rule with its reason

- **Give the reason in the same sentence.** A model that knows why a rule exists applies it to cases the rule did not name. "Never use ellipses, because a text-to-speech engine reads this aloud" beats "never use ellipses".
- **Pitch it at the right height.** Too low is brittle if-else logic that breaks on the first case nobody listed. Too high is "be thorough". Aim for a heuristic plus one real example: "once you have a cause, count what the cause touched, not only what the alert watches", followed by the case where a reply said 3 clusters and the true number was 43.
- **Say what to do, not only what to avoid.** "Write it as one paragraph" works better than "no bullet points". A prohibition gets the behaviour you want next to it.
- **State each rule once, and use one word per idea.** Repeating a rule makes the model over-apply it. Two names for one thing ("report" and "findings" for the same file) make it guess whether they differ.
- **Give one default and an escape hatch, not a menu.** "Use X. If X is unavailable, say so and use Y" is followed. A list of five equal options is not.
- **Match freedom to fragility.** An exact script for an ordered or destructive operation (a migration, a merge). Loose guidance where many paths reach the goal (an investigation).
- **Leave out facts that date.** "Before August use the old endpoint" is wrong by September. Put legacy material in a short "old patterns" section, or delete it.
- **Show, briefly.** Three to five varied, real examples teach more than a long list of edge cases.

## Firm words only for real limits

Current models follow the system prompt closely, and aggressive wording makes them overdo it: "CRITICAL: you MUST use this tool" turns into using the tool everywhere. Keep MUST, NEVER, ALWAYS and capitals for true invariants: never post, never push, never print a secret, read-only, and a fixed output contract that a parser reads. Emphasise at most one line in a prompt. When every paragraph is bold or in capitals, nothing stands out.

## What each model needs

**Claude Opus 5, 5.5 and 5.6.**
- Delete generic self-checks: "double-check your work", "verify before finishing", "use a sub-agent to verify". Opus 5 verifies on its own, and these lines cause over-verification: more tokens and latency, with no gain in quality. A named, runnable check stays ("run `pytest tests/x.py`"), and so does a separate reviewer step by design (see Review and finder prompts).
- Do not ask it to write out its reasoning, or to "think step by step" in the reply. Thinking is always on from Opus 5.5. A prompt that pushes it to reproduce its reasoning in the response can be declined with the `reasoning_extraction` refusal, which the server does not retry on a fallback model. Opus 5.6 refuses more of these, including a prompt that asks for a `<thinking>` section in the reply (Anthropic's Opus 5.6 migration guide, 21 Dec 2026). Asking for a short explanation of the answer, a cause chain or cited evidence in a report is fine.
- Pin the scope on narrow tasks. Opus 5 widens or transforms a task. Anthropic's sentence: "Deliver what was asked, at the scope intended."
- Say when not to delegate. It spawns sub-agents readily, including to check its own work.
- For long documents, say how long and what a short version must keep. Opus 5 writes longer.
- On an unattended run, a turn that ends with text and no tool call is a progress report, not "done". The harness should check the task list and send one continuation that names what is open, capped at two or three.

**OpenAI gpt-5.5 and 5.6 (codex steps).**
- Write outcome first: the outcome, what success looks like, which side effects are allowed, the evidence rules and the output shape. Drop step lists unless the path itself matters.
- Name validation as concrete commands. The opposite of Opus: here a stated check helps.
- It is already terse, so "be concise" can cut what the reader needs. Say what the short version must keep.
- Contradictions hurt it more than older models. It takes words literally and echoes the conflict back.

**The codebase teaches first.** An agent copies the patterns it reads, so when you correct an agent's change, find the code it imitated (a suppressed lint, an old helper, a bad example) and fix that before writing a new instruction. For an anti-pattern, write the lint rule, run it across the whole repo, let agents fix every existing violation, then enforce it in CI; old code left under suppressions keeps teaching the pattern (Grok Build, "Reinvent the SDLC around superintelligence", 14 Dec 2026).

## Evidence and missing evidence

- **Ask for it empirically, in those words.** "Be empirical" and "prove it empirically" in a brief turn a plausible answer into a run, a query or a test whose output is quoted (poteto, X, 30 Nov 2026). Put them where the agent decides something it could check, such as a root cause, a speedup or a claim that a fix works.
- **Absence of evidence is not a "no".** Say how the agent should behave when evidence is missing: report it as unknown, name the smallest missing piece, or ask. An empty query result is a finding about the query until the query is shown to measure the claim.
- **No claims about anything the agent has not opened.** Not code, not a dashboard, not a ticket. Anthropic's line: "Never speculate about code you have not opened."
- **Look across sources the task did not name.** Opus 5.5 starts acting quickly. A triage that read only the alert misses the engineer's message in the thread.
- **Every number counts what its sentence says.** Requests, queries and log lines are different counts. One triage reported one slow request when there were two, because one request ran two queries.

## Words that name a property

A precise word asks for a whole property in one phrase; you can only ask for what you can name (poteto, X, 3 Dec 2026). Use the word in the brief:
- **graceful degradation:** when a helper fails, the main path still works, slower (engineering principles; Artemis's warm pool is "an optimisation, never a dependency").
- **liveness, deadlock freedom, linearizability:** something good eventually happens; nothing waits forever; concurrent operations read as if they ran one at a time (system design, concurrency; state each as a property test).
- **vacuously true:** a check that passes because nothing was checked, such as a grader whose file is missing.
- **optimistic UI, perceived latency, progressive disclosure, information scent:** show the result before the server confirms it; make waiting feel short; detail on demand; links that say where they lead (the UI quality reference).

## Outcome, success and when to stop

Every prompt states what done looks like and when to stop. That includes a search budget for lookups: one search is enough for a fact, a few for a comparison, and many only for a landscape. Without a stop rule an agent either quits after the first plausible answer or keeps searching after the answer is in hand.

A completion criterion must be checkable and exhaustive. "Every changed model accounted for" can be checked and demands the full sweep; "understanding reached" is neither. A vague one invites premature completion: the agent ends the step early because later steps pull it on. Sharpen the criterion first. Hide the later steps only across a real context boundary, such as a sub-agent dispatch; steps listed further down the same prompt are still in view (Matt Pocock's `writing-for-agents`).

Show the agent its real limits as it works: the elapsed time against the time limit, and a token or cost budget sized from past runs, never a guessed small one. Opus 5.5 paces itself and runs more work in parallel when it can see the clock; a budget of 6,000 tokens for 12 tickets resolved 41% of them, against 100% at 40,000 (Lance Martin, "Unhobbling agent harnesses", claude.dev, 8 Dec 2026). In an unattended run, give the agent a way to report a problem it cannot fix (a missing file, a broken credential, a tool that fails silently), so the run says it instead of guessing around it.

## Indirect prompts

For work whose route is not known, give the agent the goal, the constraints and the evidence path, not a step script. A step script records the author's guesses about how the work goes, so the agent follows the guessed route past better evidence. The indirect prompt says what outcome is wanted, what must stay true, where the code, logs or files that settle it live, and what the agent may decide alone; the agent finds the way.

Ask for a restatement first: "In your own words, what is the problem and what would count as solved?" A wrong restatement is visible before any code is written, which is the cheapest place to catch it. The restatement is not a plan and does not replace the evidence rules above.

Indirect is not vague. A goal with no constraint and no evidence path is a wish. Use the step script where the path itself is the requirement: an ordered or destructive operation, a migration, a merge. Use the indirect prompt where choosing the route is part of the work: a diagnosis, a design, a candidate solution. `write-spec` uses it when it briefs a fact-finding sub-agent, `diagnose-bug` uses it for every probe, and `architect` uses it for every candidate brief.

## Scope and what the agent may do alone

Put one block near the top that says:
- what the agent may do alone (read, query, run tests locally)
- what needs a person's yes (external writes, posting, destructive or scope-widening actions)
- the intended scope
- when an ambiguity should become a question rather than a guess

One block beats rules scattered across the file, because the model reads one clear boundary instead of reconciling five partial ones.

## Sub-agent briefs

Each brief carries an objective, an output format, the tools and sources to use, the boundaries (what other sub-agents cover, what not to touch) and a size for what comes back. That is about a thousand to two thousand tokens, or an artifact written to a file with only the path returned. A brief without boundaries produces overlapping work. A brief without a return size floods the coordinator's context.

A worker running in parallel can't ask the user anything. So when its work must be checked, the brief carries the check itself: the command, the request or the replay that proves the change, settled with the user before the fan-out. Make each worker's last line machine-readable, such as `PR: <url>` or `PR: none — <reason>`, so the coordinator can collect results without reading prose. Source: Claude Code's built-in `/batch`.

**Settled decisions travel with every brief.** A brief to a fresh helper or a reviewer carries a "Settled decisions:" line, with every decision the user has already made for this work copied from the state file, or "Settled decisions: none". The helper designs within them. When a new need clashes with one, it looks for a design that keeps both, and asks the user only when none does. A helper that does not know a decision was made will re-pick it. On 21 Dec 2026 a thread overturned the user's settled choice twice in one afternoon, because its briefs to a research agent and to its reviewer did not name it. The hook `scripts/settled-decisions-check.py` refuses an Agent brief or a ship review request without the line; lookup agents (search, docs, a web page) and forks pass.

## Review and finder prompts

- **Ask for every finding, then filter in a separate pass.** Opus 5 reads "report only high-severity issues" literally and reports less. Have it list everything with a severity, then a second pass (or the reader) filters.
- **A separate reviewer is a design choice, not a self-check.** A fresh session that sees only the artifact and its contract finds what the author cannot. Give it a hard threshold per criterion and an example of a failing score. Out of the box, an evaluator finds problems and then approves anyway.
- **Check the action, not only the claims.** A verifier that re-checks every number but never asks whether the recommended fix breaks the cause lets a wrong fix through. One triage named a change request as the fix, and asked later, the same bot said it would not clear the alert.

## Tools and their output

- Describe a tool as you would to a new hire: the niche terms, unambiguous parameter names (`user_id`, not `user`), one example, and a "use this when, not that" line against its nearest neighbour.
- Keep the tool set small and non-overlapping. If an engineer cannot say which tool fits, the model cannot either.
- Refer to MCP tools by their full name, `Server:tool`.
- Tool and script output is short and high-signal: readable ids, a short and a detailed mode, a hint when output was cut, and errors that say how to fix the call. A script prints a few lines, logs the rest to a file, and puts ERROR and the reason on one line.
- Put the status and any truncation flag first in a structured result, before the data, because a client may cut the tail. Claude Code saves a result over about 25k tokens to a file (code.claude.com/docs/en/mcp), and other MCP clients cut long output too, so a flag at the end can be the part that is lost. Python dicts keep insertion order, so it costs nothing. Example: `{"status": "found", "truncated": {"returned": 50, "limit": 50, "next_call": "..."}, "events": [...]}` (user, 15 Dec 2026: "maybe it can be part of our skill somewhere, so we don't repeat this").
- Per-tool guidance lives in the tool's description. Policy that cuts across tools lives in the system prompt.

## Output shape

- When a machine reads the output, use structured outputs or a tool with an enum rather than describing a schema in prose.
- When a person reads it, pin the length and say what a short answer must keep.
- With a long input (20,000 tokens or more), put the data first and the question last.

## After a model upgrade

Every line in a prompt and every step in a harness encodes an assumption about what the model cannot do alone, and an upgrade can make it dead weight. After each model change, run the prompt with and without each major block on every model that runs it, and delete what no longer moves the result. Context resets were needed on earlier models, and Anthropic found they "had become dead weight" on Opus 4.5. Ship prompt changes gradually, because runs already in flight read the old text.

To test one instruction, take the session prompt it misdirected and run it twice from the same repository snapshot and model, once with the instruction and once with only it removed or fixed; compare task quality, tool calls, tokens, runtime and cost, and keep it only if it helped. An instruction earns its place by moving a real run, not by reading well.

To audit a whole body of agent-facing text (a CLAUDE.md, skills, rules, prompt files), sort every claim into one of three groups: it restates code (delete it), a lint, type, test or hook could enforce it (build that, then delete the prose), or it is a judgment call no check can catch (keep it, short). List first and change nothing; then move the enforceable rules into checks, and run the with-and-without test above only on the text the sort keeps and doubts. A failure that keeps coming back becomes a check, never more prose. The full method, with a blinded three-arm test, is poteto's prompt (https://x.com/poteto/status/2128595523787431957, 4 Dec 2026). A repo's workflow prompts get the same sort: a fact code can compute moves into the script at the step that holds it.

## Checklist for one prompt

Copy it and tick it for each prompt you write or review. A yes is good.

1. Each non-obvious rule gives its reason in the same sentence, and each rule appears once.
2. MUST, NEVER, ALWAYS and capitals appear only for real limits, with at most one emphasised line.
3. On an Opus 5 or 5.5 step: no generic "double-check", "verify your answer", "think carefully" or "write out your reasoning". On a gpt-5.x step: validation is named as concrete commands.
4. It states the outcome, what success looks like and when to stop, including a search budget.
5. It says what to do when evidence is missing, and forbids claims about anything not opened.
6. One block names what the agent may do alone, what needs a yes, the scope, and when to ask.
7. Untrusted text (tickets, Slack, logs, fetched pages) is marked as data, following the untrusted input rules.
8. A brief to a sub-agent carries objective, output format, tools, boundaries and a return size, and the prompt says when not to delegate.
9. A review or finder prompt asks for every finding with a severity and filters afterwards.
10. Output length and shape are pinned, with structured output where a machine reads it.
11. It has been run with and without its major blocks on each model that runs it since the last model upgrade.
12. An indirect prompt gives the goal, the constraints, the evidence path and the decision boundary, and asks for a restatement in the agent's own words.

## Sources

Read in full on 24 Oct 2026; the maintenance blog below was read on 21 Nov 2026. The rule-by-rule ledger, with what was taken, covered or refused, is `docs/ledgers/anthropic-prompting.md` in this repo, and the maintenance source is in `docs/ledgers/openai-maintenance.md`.

- Anthropic: [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents), [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents), [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), [Demystifying evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [Harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), [Harness design for long-running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps), [Managed agents](https://www.anthropic.com/engineering/managed-agents)
- Anthropic docs: [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), [Prompting Opus 5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5), [Prompting Opus 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5), [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- OpenAI: [Prompt guidance for gpt-5.5 and 5.6](https://developers.openai.com/api/docs/guides/prompt-guidance)
- OpenAI: [Maintaining software with the GPT-6 family](https://developers.openai.com/blog/maintaining-software-with-the-gpt-6-family) (read 21 Nov 2026; the rules taken from it are in `docs/ledgers/openai-maintenance.md`)
