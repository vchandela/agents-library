---
name: improve-codebase
description: "Use when the work is the repository's health rather than a feature: a red CI run that needs triage, flaky tests across the suite, dead or unused code, a flag or experiment platform full of stale entries, CI cost or a slow suite, a dependency or migration chore, a tangled area to restructure so a typical change lands in one place (hidden links, special cases, shallow modules), or tests to prune because they guard no behaviour (/prune-tests: tests of removed code, tests that can never fail, tests tied to the implementation, duplicates). Not for finding the cause of one failure; that is diagnose-bug. Not for reviewing a diff; that is review-pr. Not for a planned feature; that is implement-plan."
---

# Improve a codebase

The work is a queue of small, provable changes. Every lane ends on evidence a person can check, and the change is one small commit or one draft pull request that a human merges. A maintenance change with no evidence is a guess with a green button.

Apply `references/engineering-principles.md`, `references/testing.md`, `references/verification.md` and `references/untrusted-input.md`. The references this skill names rely on these, so read them in full too: `references/core.md`, `references/judgement.md`, `references/respect-human-attention.md`, `references/visuals.md`, `references/ambition.md`, `references/performance-backend.md`, `references/performance-frontend.md`.

## The rules that hold every lane

- **One candidate, one change.** One cleanup per pull request, small enough for a reviewer with the project's context. A mixed PR cannot be reviewed or reverted in parts.
- **The check stays.** Never skip, loosen, narrow, retry to green or delete a test, a lint rule or a required job to make a lane pass. An exception is a written row with an owner and an expiry date, never a silent edit.
- **Never change live configuration.** Read the live configuration; propose the code change. A deploy or a console edit waits for a person.
- **Keep the safeguard.** A killswitch, a permanent fallback, an operational override and a rollback path are not dead code. If an object is marked permanent, a person decides, not this skill.
- **Evidence or stop.** "It looks unused" is not evidence. Name the command, the source or the log that proves the claim, and open the file when the source is a dashboard, a ticket or a chat thread. If the evidence is missing, say what is missing and stop.
- **Start small, then expand.** One area, one candidate, one reviewed PR, then the next. A whole-repository sweep is a report to prioritize, not a reason to skip the review.
- **A person merges.** Draft the change with its evidence; the merge, the deploy and any live configuration change are a person's decision.

## 1. Triage a red CI run

The job is to get the signal back, not to make the red go away.

1. Read the first failing job and its log, from the top, before the summary. Name the failing step, the error and the first line that differs from a passing run.
2. Ask what changed: the commits since the last green run, the dependency lock, the environment, a shared fixture or cache.
3. Reproduce it once, with the same command and input. If it cannot be reproduced, name what is different (the runner, a secret, a shared service) before changing anything.
4. It is the change? Hand the job, the failing test and the log to `diagnose-bug`. It is the environment? Name the cause and fix the environment. It is the suite? Go to lane 2.
5. Never rerun to green, skip the job or loosen the check. A red run a rerun fixed is a flaky test, and it is lane 2's work.

**Done when** the first failing job is named with its log, the failure is reproduced or the environment named, and the check is unchanged.

## 2. Clear flaky tests

Ask the agent: "Look at the recent CI runs and find the tests that fail intermittently. For each, find the smallest clear cause and open one small pull request. Stop at clear fixes for simple causes; leave the rest named."

- Measure the rate before touching the test: failures over runs, with the seed, the time and the runner where it failed. A test that failed once is a data point, not a flake.
- Look for the usual causes first: shared state between tests, a missing mock, a real clock, a port, an order dependency, a fixed sleep. `references/testing.md` has the list; fix the cause, not the timeout.
- A clear fix ends in one small PR with the rate before and after, and the suite run that shows it.
- No clear cause: quarantine the test with a row that names the test, the owner, the expiry date and the tracking issue, and keep the rate measured. Never a silent skip and never a retry plugin as the fix.
- The rule from `references/testing.md` stands: fix or delete a flaky test; never retry it green.

**Done when** the rate is measured, and the test has either a fix with a before and after or a quarantine row with an owner and an expiry.

## 3. Remove dead and unused code

Name the area and the validation criterion before searching, and aim big: "could half of this area go without breaking anything?" finds more than "is anything unused?". The proof rules below still decide each deletion. "Payments module, nothing in the last release calls it" is a criterion; "find dead code" is not.

- Sweep every kind of reference: imports and calls, templates, routes, config strings, reflection and dynamic names, schemas, cross-service consumers. A reference reached only by a string is still a reference; grep the string too.
- Read the sources that record use: past pull requests, team chat, the project tracker, production telemetry and profiles. A path behind a feature flag is not dead; it is lane 4.
- Delete in small PRs by area. Each deletion says why it is safe, in one line, and the reviewer has the project's context.
- A broad audit prompt can work with a strong model and a per-change explanation, but it is a source of candidates, not the proof. The proof is the reference sweep and the runtime evidence.
- Apply the deletion test in `references/engineering-principles.md`: a pass-through with no caller is still a decision someone made; check why before removing it.

**Done when** the reference sweep and the runtime evidence are in the PR, and every removed symbol has its one-line reason.

## 4. Retire stale feature flags and experiments

This is the lane where labels lie. Your feature-flag or experimentation platform is the live source of truth, whether it is a vendor product or an in-house service. A stale label, an old ticket or a code comment is a claim to check.

- Read the live configuration of each object: its value, its rollout, its last evaluation and its owner. A flag labelled stale may still be evaluating in production.
- Audit every project and inventory, not only the objects labelled stale. Old projects hide the expensive ones.
- Find indirect uses before removing anything: enums, constants, wrappers, aliases, schemas, dynamically assembled names and cross-service consumers. SDK fallbacks and local overrides do not prove a production path.
- Preserve production behavior, operational safeguards and killswitches. A permanent object, a security control or a rollback switch goes to a person with the evidence.
- Rank candidates by observed cost: production telemetry, profiles and CPU. Removing a hot check is worth more than a cosmetic rename.
- One small PR per cleanup, linking the object's page in the platform (a console URL, an API URL or an export) in the summary. Never modify live configuration as part of the cleanup.

Ask the agent: "Find dead code and finished experiments behind stale flags and configs in <projects>. Verify the live configuration, check git history and overlapping pull requests, preserve production behavior, operational safeguards and killswitches, and ignore SDK fallbacks and local overrides. Reconcile every production-referenced constant, find indirect uses through enums, constants, wrappers, aliases, schemas, dynamic names and cross-service consumers, and produce one small draft pull request per cleanup with the object's platform page linked. Do not change live configuration."

A whole-repository audit is the same work at a larger scope: group the verified candidates into parallel workstreams by owner and file, with the production value, the evidence and the observed evaluation or CPU cost, and let a person prioritize. Do not stop at a conservative shortlist; do not remove from a labelled list alone.

**Done when** the live configuration was read, the indirect-use sweep is in the PR, the safeguard list was checked, and the platform page is linked.

## 5. Reduce CI and suite cost

Ask the agent: "What ideas do you have to relieve CI load in this repository? List the ideas in a table, ranked by estimated CI minutes saved per day based on this repository's own CI run history."

- Aim for an order of magnitude first ("10x less CI time"), then report what you reached and what blocked the rest; a 10% target finds only 10% fixes.
- Measure the before: the median and the 90th percentile CI time, the slowest jobs, the number of runs. The same command produces the after.
- A slow suite often has a missing mock, a real network call or a shared setup done per test. Fix the cause and keep every test; a deleted test is a quality change, not a speed change.
- The coverage floor stays. Do not widen timeouts, skip a job or cache a result that can go stale to make the number move.
- Apply `references/performance-backend.md` and `references/performance-frontend.md` when the cost is in the product, not the pipeline.
- Split the last 150 runs into waiting, setup and running at p50 and p95, and fix the biggest bucket first; it is rarely the tests. CI time is pushes × runs per push × minutes per run, so count catch-up runs too: they grow with the square of the merge rate, and with a merge queue the "require up to date" setting only adds them.
- Common wins, each checked on this repo before and after: cancel a branch's replaced run (never on main), select PR tests by what the diff can reach and prove it by breaking a file on purpose, use every core before adding shards, shard by recorded test time, cache keyed by job and tool version and saved from main, blobless clones, and a short admission delay on main so superseded pushes never start.
- A flake is a bug with an owner; 1,000 tests that each flake once in 1,000 runs make 63% of runs red. Give agents a cap on CI rounds per task, and enforce a pre-push check with a hook, because agents skipped a slow one on 69 of 104 pushes.
- Three playbooks to start from, each with a prompt to hand an agent: [Pontus Abrahamsson's under-2-minutes prompt](https://x.com/pontusab/status/2121990184816484483), [Matt Gapp on CI and PR velocity](https://x.com/mattgapp/status/2122457922601198074) and [OpenClaw's 86.5% runner-hour cut](https://vincent.build/openclaw-ci-cost-reduction/) (all November 2026). Take their tools only where a side-by-side run on this repo says so.

**Done when** the before and after are measured the same way, and no test or check was removed.

## 6. Dependencies and migrations

- One dependency or one migration per PR. Read the changelog for the exact version range, not the release notes of the latest version alone.
- Run the suite against the new version; name the rollback (the previous pin, the down migration, the backup). A dependency with a security fix goes to `review-security` as well.
- A migration states its lock, its expected duration, its backup and the deploy order. A migration that cannot be reversed needs a person's yes before it runs.

**Done when** the changelog quote, the suite result and the rollback are in the PR.

## 7. Untangle the structure

Agents write better code, read less and break less in a codebase where a typical change lands in one place. Ask one question of every piece: **should these change together?** The code gets it wrong in three ways (`references/engineering-principles.md`, "High cohesion, low coupling"):

- **Hidden links:** pieces that must change together while nothing shows it. Copies of a value or rule, a module reading a global another one sets, one feature split across folders by layer, a call order callers just have to know.
- **Needless links:** pieces tied together that change for different reasons. Callers that reach into internals, stable code importing volatile code, a general function with a parameter only one caller understands, a shallow module whose interface moves with its insides.
- **Surplus:** pieces with no reason of their own to change. Pass-through wrappers, settings and extension points for things that never vary, dead code (lane 3).

Also list every **special case**: an `if` for one value, a parameter for one caller, a swallowed exception, a retry or a sleep, a disabled test. Each is a requirement the design never accounted for, and how many remain is the best measure of how far the untangling has got.

1. **List, change nothing.** Run `references/codebase-tools/co-change.py` for the pairs of files in different folders that keep changing in the same commit; "5 10 10 a <-> b" means half of each file's changes needed the other. Run `references/codebase-tools/skeleton.py <area>` so the whole area fits in context without its bodies, and script the import graph. Start where a change would help most: the files the co-change list and the open tickets keep naming. For an area too big to hold, have subagents summarise its parts so you can reason across it at once. Write every problem with its `file:line`.
2. **Redesign from today's requirements.** Look for the one fix behind several problems; it often looks nothing like them, so never patch special cases one by one. Ask the same question of every fix, even one that looks cleaner: pieces that change together end up together, pieces that don't are not tied, and everything depends on what changes less. A fix removes the special cases it makes unnecessary and keeps the ones the system still needs; don't hunt bugs separately, though a fix may remove some. Write each fix above the problems it solves, as a decision log, so a compaction loses nothing:

       - Make every user action one command with a name, a handler and an undo, so the toolbar, menu, shortcuts and undo history all read one list.
         - `ui/Toolbar.tsx:40` and `ui/Menu.tsx:22` each check when the same actions are disabled.
         - `shortcuts/keymap.ts:18` keeps its own switch of actions, missing the newer ones.
         - `history/undo.ts:30` has a special case for every undoable action.

3. **Get the user's pick, then ship one fix per small PR.** The log is the diagnosis page. Each fix the user picks ships as its own small, reviewed PR, stacked when they depend on each other; never one sweeping refactor of the whole area, which nobody can review and which collides with everyone else's work.
4. **Comments and tests, only if the user asks.** Remove comments that restate the code, even when phrased as a why (`// sort first so the binary search works`). Keep the ones about something outside the code (`// the proxy drops websockets, so we poll`). A comment explaining a workaround (`// wait 100ms because the cache isn't ready yet`) goes when the fix removes the problem behind it. Last, because tests are the safety net: prune them with lane 8.

**Done when** the decision log lists every problem under its fix, each shipped fix leaves fewer special cases than before and no import of something more volatile, and behaviour is unchanged apart from bugs the fix removed, shown by the suite before and after. Before calling the area done, have a fresh subagent sweep it for hidden links, needless links, surplus and special cases; anything worth fixing goes back on the log. Adapted from caldoai's untangle-codebase skill, with the whole-codebase single pass replaced by one reviewed PR per fix.

## 8. Prune tests that guard no behaviour

Ask the agent: "/prune-tests <path>", or "sweep <path> for tests that guard no behaviour". Keep a test only if it changes when the intended behaviour changes and fails only when that behaviour regresses. Prune a test that depends on one of these:

- **The past.** It asserts removed code stays gone: a test that a removed feature is absent, or that a moved module is missing from its old path. Bringing the code back would be a decision, not a regression.
- **Nothing.** No change to the code can make it fail. It tests the framework (a `<button>` renders, a click event fires), mocks the unit under test and asserts what the mock returns, or asserts what the type checker already guarantees.
- **The implementation.** It changes whenever the code does, even when behaviour didn't. Its expected value is computed with the code's own logic (`expect(applyDiscount(100, 0.2)).toBe(100 - 100 * 0.2)`, where `toBe(80)` is the test), or it asserts private state, internal call order or which helper ran.
- **Another test.** A second test already guards the same behaviour; keep one.

How:
1. **Prove each "can never fail" claim with a mutation.** Break the code the test names (`references/testing.md`, "Mutation check before done"). The test stays green, so the claim holds. If it goes red, keep it.
2. **Rewrite where the test also covers behaviour someone relies on.** `expect(cart._items.length).toBe(1)` becomes `expect(cart.total()).toBe(book.price)`.
3. **Delete production code that existed only for the pruned tests,** such as a `_resetCacheForTests()` export.
4. **One PR per area.** Each deletion gets a one-line reason naming its kind (past, nothing, implementation or duplicate), and the suite runs green before and after. This lane is the one place a test may be deleted. "The check stays" still holds everywhere else: never delete a test to make a lane pass, and while fix mode is on (`scripts/fix-mode.py`), its hook refuses the edit.

**Done when** every test left would fail on a regression and only on one, no test asserts code that no longer exists, no two tests guard the same behaviour, and no production code exists only for tests. Adapted from caldoai's prune-tests skill (MIT, https://github.com/caldoai/skills), with the mutation proof, one PR per area and the fix-mode boundary added.

## What to hand off

- One failing test or one bug whose cause is unknown: `diagnose-bug`.
- A vulnerability in a dependency or a trust boundary: `review-security`.
- A feature the cleanup reveals: `implement-plan`, with the user's decision.
- Whether this practice is working: `evals`, with a case from the real maintenance run.

## The draft change

The PR body states what was found, the evidence command and its output, what changed, the risk, the rollback and what was not checked. One picture (a table of the candidates with their evidence and verdict) is enough; the code and the sweep are the rest. A reviewer with the project's context reads it cold.

## Rationalisations to refuse

| The excuse | What to do |
|---|---|
| "It looks unused" | Sweep the references and the runtime evidence. Look is not a check. |
| "The flag is labelled stale" | Read the live configuration and the last evaluation. The label is a claim. |
| "A rerun made it pass" | That is a flaky test; measure the rate and fix or quarantine it. |
| "The test is slow, so delete it" | Fix the cause; a deleted test hides a real defect. |
| "The upgrade is small" | Read the changelog for the range and run the suite. |
| "It is only one check" | The check is the product's safety; a weakened gate is a change nobody approved. |
| "The whole repo audit found it, so it is safe" | The audit found candidates; the reference sweep and the review are the proof. |

## Done when

- [ ] One lane, one small change, and the evidence command named with its output.
- [ ] No check, test, timeout or job was skipped, loosened or deleted; no live configuration was changed.
- [ ] The safeguard and killswitch list was checked.
- [ ] A human with the project's context can review the change from its body.
- [ ] What was not checked is written down.
