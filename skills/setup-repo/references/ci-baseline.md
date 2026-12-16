# CI baseline

A CI pipeline is part of the agent's feedback loop, not a back-office chore. Agents push, wait, fix and push again; a slow check is a slow loop. Measure the whole path from idea to production, because speeding up coding only moves the bottleneck to review, CI, deploy or debugging.

## The default Python stack

- **Install:** `uv` with a committed `uv.lock`, and `uv sync --frozen` in CI. Never install from a second requirements file.
- **Lint and format:** Ruff. It replaces Flake8, Black and isort.
- **Types:** pyright for a new project; mypy for an existing mypy codebase. `ty` is not 1.0 yet.
- **Tests:** pytest with coverage. The full suite is the merge gate.

Other languages use the same split with their own fast tools; the placement rules below do not change.

## The rule set: curated, not ALL

`select = ["ALL"]` is a strict mode, not the default. On a real repository it can produce tens of thousands of findings (32,412 on one 3,600-test Python repo in November 2026) and turn adoption into a rewrite. Start with a broad, curated set:

    F, E, W, I, UP, B, SIM, C4, RUF, PERF

- `E501` off when the repo has deliberate long lines and `ruff format` is not adopted.
- FastAPI `Depends(...)` and friends in `extend-immutable-calls`, not a blanket B008 ignore.
- Deliberate math typography (`×`, `−`, primes, Greek letters) in `allowed-confusables`; never allow the en dash if the repo bans it.
- `F811` is a pytest false positive in `tests/**`: fixtures arrive as function parameters. Exempt it there with a comment.
- Add rules as the repo pays them down. A rule the code fails today becomes a red build everyone learns to ignore.

`ruff format` rewrites files. Adopt it as one repo-wide change, never as a hook on changed files; if the repo has a deliberate style, `ruff check` is the useful half.

## Type checking

Start with `typeCheckingMode = "basic"` and the source directories, then expand to tests and strict. Fix the errors; do not add `# type: ignore` to get green. A framework false positive gets a config exemption with a comment, not a suppression in the code.

Fix the errors to zero. Do not leave a baseline or a ratchet: a permanent count that allows old errors is how a gate stops being a gate. If a temporary migration is unavoidable, it has an owner, an expiry date and a burn-down, and it is removed before the work is called done.

## Where each check runs

| Check | pre-commit | pre-push | CI or merge gate |
|---|---|---|---|
| Format and lint changed files | Yes, blocking | Yes, blocking backstop | Yes, whole repo |
| Type check | No | Yes, blocking | Yes, whole repo |
| Tests and coverage | No | No | Yes, one full run |
| Secret, copy and generated-file checks | Yes | Yes | Yes |

- Pre-commit is seconds after each edit: format and lint the staged Python files, and run the repo's copy and secret checks.
- Pre-push is a minute at task end: lint the changed files again, run pyright, and run the repo's doc and generated-file checks.
- The full suite is the merge gate: one clean run on the tree that lands, recorded. Do not put it in a hook.
- A rule that must never slip is a hook or a CI check, not a line in `AGENTS.md`.

## The CI job

- `uv sync --frozen`; then `ruff check`, `pyright`, `pytest`.
- Cache the dependency installer and the browser binaries. A 5-second job that waits 10 minutes for a machine is a 10-minute job.
- Measure what the cache itself costs: the restore and save steps against the job's own time. A whole cache downloaded at the start and uploaded at the end can take longer than the job; a toolchain that loads only what it needs (Bazel, a Turbo remote cache) avoids that. Keep the job's logic in a script the repo can run and test, not in workflow YAML (Hugo Santos, Namespace, on The Geek Narrator, Dec 2026).
- Time each step, then ask an agent to split the last N runs into waiting, setup and running. Fix the largest slice first; the tests are often not the problem.
- Pin actions by SHA. One required gate job, not a dozen status checks.
- Every PR or on demand: see the section below.

## Other runners and other stacks

- **The queue is part of the job.** A 5-second job that waits 10 minutes for a machine is a 10-minute job. Measure waiting, setup and running separately before buying a runner.
- **Paid runners** (Blacksmith, Depot, BuildJet, Vercel CI, self-hosted) cut the queue and cost money. The article's bill went from $230 to $4,300 a month; justify it by the agent time saved, not raw speed.
- **GitLab, CircleCI, Buildkite and self-hosted** use the same split and the same measurement; the product names change.
- **JS and TypeScript:** Oxlint replaces ESLint, a faster checker replaces `tsc`, and Vitest `isolate: false` shares a worker; add a per-file state reset. A monorepo uses Nx or Turborepo affected-only runs, and its skip logic gets a hidden-change test.
- **Large suites:** shard across machines only after the single-machine profile says CPU-bound. Bigger machines often beat more shards when module loading dominates, and coverage across shards has to be combined.
- **A local-only setup:** the suite lock is the queue. Measure `waited` and `seconds`; two slots on a 10-core Mac is the ceiling, and a fourth worker is an A/B, not a default.

## Every PR or on demand

- A full suite on every PR is the default when CI minutes are free.
- When the budget is capped, run a fast gate on every PR (lint, types, a small smoke subset) and the full suite on a label, nightly and at the merge gate. Record the minute budget and why the trade-off exists.
- **When there are no CI minutes at all, the fast gate is local:** the hooks run Ruff and the type checker on every change, a `merge-risk` review grades the PR and sizes the human review, and the full suite runs at the merge gate. Record the decision and revisit it if the local gate misses something.
- The local merge gate is still one clean full run on the final tree; the PR gate filters, it does not replace that run.

## Test selection

Only skip tests when the coverage gate and the selection logic can prove what ran. Test the skip rule itself: hide a change the selector should catch and confirm the run goes red, not green. A green check proves one property; ask what it did not check.

## Evidence

- Owen Gretzinger, "How I made our CI 20x faster": https://x.com/owengretzinger/status/2116291924219060319
- Ruff: https://docs.astral.sh/ruff/
- Pyright: https://microsoft.github.io/pyright/
- The 2026 tool comparison: https://www.danilchenko.dev/posts/ruff-vs-flake8-vs-black/
