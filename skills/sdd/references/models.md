# Models

The coordinator picks the model and effort for each session and helper by its task, and changes them as the work changes (user, 21 Dec 2026). Defaults:

| Work | Model and effort |
|---|---|
| A search, a lookup, reading a file or a page | Haiku |
| Building from an approved plan, a small fix | Sonnet 5.6 high (`--model sonnet`) |
| A spec and its research, a review, hard debugging | Opus 5.6 medium (`--model opus`) |
| A second opinion | a subagent with model `fable` (Fable 5.2) |

A session can't switch itself: the user runs `/model` and `/effort` in its tab, or the coordinator restarts it. Launch by the short name (`opus`, `sonnet`, `fable`), never a full id like `claude-opus-5-5`, so a restart picks up the current model; on 22 Dec 2026 Claude Code 2.1.355 moved `opus` to claude-opus-5-6, `sonnet` to claude-sonnet-5-6 and `fable` to claude-fable-5-2 (checked with `claude -p --model <name> --output-format json`). Anthropic says an effort level does not mean the same thinking on 5.5 and 5.6, so change a role's effort only after a test on our own tasks.

**A second opinion.** Any thread may launch a fresh subagent with model `fable` (Fable 5.2): before committing to an approach, when the same error comes back, or before calling work done. Its brief is blind: the question, the options stated neutrally, the `Settled decisions:` line and links to the evidence, never the thread's own pick, because a model leans toward the answer it is shown (Sharma et al., 2023). It answers with a verdict, its confidence, its evidence and the best case against itself (core rule 6). No shared advisor session (user, 21 Dec 2026).
