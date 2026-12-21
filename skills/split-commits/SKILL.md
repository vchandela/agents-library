---
name: split-commits
description: Use when finished work is ready to commit. Not for reviewing the change; that is review-pr.
---

# Split into logical commits

One commit does one thing. A reviewer should be able to read each one on its own and say what it changed and why.

## How to split

Before rewriting, save a backup branch. Split only commits that are not pushed yet; for pushed work, add new commits. Never a plain `--force` push. The only force push allowed is `--force-with-lease` for a rebuilt stack (`references/stacked-prs.md`).
This skill also names `references/engineering-principles.md`, `references/visuals.md`, so every reference it needs is one level from this file.

The references this skill names rely on these, so read them in full too: `references/respect-human-attention.md` (what a reader's time is worth), `references/stack-merge-check.sh` (run it before merging a stack), `references/core.md` (the core actions), `references/verification.md` (the six rules for generated answers), `references/engineering-principles.md` (how to design, build and review a change), `references/visuals.md` (charts, diagrams and the visuals checklist).

Group by intent, not by file. A rename, a behaviour change and a test usually belong in different commits even when they touch one file. A change and its test usually belong in the same one.

Stage files by name (`git add path/a.py path/b.py`), never `git add -A` or `git add .`: a blanket add picks up whatever else sits in the tree, such as a `tunnel.log`, a `tmp/` folder or a `.env`. Check `git diff --cached --stat` before each commit.

When a pre-commit hook fails, the commit did not happen. `git commit --amend` would then rewrite the previous commit and can lose its work. Fix the problem, stage again and make a new commit; never skip the hook with `--no-verify`. Source: Claude Code's built-in `/commit`.

Each commit should leave the repo working. A commit that breaks the build is a commit that cannot be reverted alone, which defeats the point of splitting.

## The message

First line says what changed, in plain words, under about seventy characters. Then a blank line, then why, if the why is not obvious.

Explain the reasoning, not the diff. The diff is already there. What it cannot show is what you decided and what you rejected.

End the message with `Verified: <command> (<result>)` or `Verified: none`. When the change removes a name a doc still uses and the doc stays as it is, add `Docs: <why>`.

Write the message with the `explain-simply` skill and keep only the final text.

## Done when

Each commit does one thing, each leaves the repo working, and each message would still make sense to someone reading it in a year.

Before handing it over, run the full suite once on the exact tree being pushed (the fast tier while building, `references/testing.md`); a green run earlier proves only that earlier tree. Confirm the base branch rather than assuming main. Never delete a branch, worktree or uncommitted file the user did not ask to delete.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/handoff-protocol.md`, `references/machine-tells.md`, `references/shipping.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
