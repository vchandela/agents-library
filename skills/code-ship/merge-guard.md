# The merge guard

Loading this skill registers a hook: a direct `gh pr merge` is always refused, and `gh api .../merge` is refused where the repo has a `scripts/land`, because there the flow lands through that script. A repo without one runs the API call in `references/stacked-prs.md` directly. `scripts/land`, `gh pr view`, help flags and every read pass. The hook exits 0 when its own script cannot be found, so a copied skill never blocks Bash. It is a guardrail, not a security boundary. A refusal means run `scripts/land <PR>` where it exists, or the API call in `references/stacked-prs.md` where it does not; never rephrase the merge to get past the guard. The hook lasts for the rest of the session.

The command resolves the script through the plugin root when the library is loaded as a plugin, through the project's `.claude/skills` when the skill is copied into a repo, and through `~/.claude/skills` when `scripts/setup` installed it. A copy anywhere else leaves the guard off. The hook is a Claude Code extension; another harness ignores it and the guard is off there.

