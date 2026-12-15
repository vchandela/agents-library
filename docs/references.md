# What was taken, and what was refused

Where each idea came from, so adopting the next harness is a decision rather than a habit.

## Taken

| From | Idea |
|---|---|
| [obra/superpowers](https://github.com/obra/superpowers) | A description says when to read, never what it does. Found by testing, not taste. |
| obra/superpowers | Rationalisation tables: write down the excuse, then the rebuttal. |
| obra/superpowers | Match the form to the failure. A rule broken under pressure needs a prohibition, not guidance. |
| obra/superpowers | No skill without a failing baseline first. |
| [Felix Rieseberg, How to be more ambitious](https://felixrieseberg.com/how-to-be-more-ambitious-a-tutorial-for-humans-with-models/) (13 Oct 2026) | The four levers (speed, altitude, depth, range), a stated target as a floor, an outside judge, a hard specific goal, cheap failure and self-efficacy. Now `references/ambition.md`, summarised in `references/judgement.md`. Not yet measured with and without the text. Locke and Latham's goal-setting research for "specific, hard goals beat do your best". |
| [mattpocock/skills](https://github.com/mattpocock/skills) | User invoked against model invoked, stated per skill. |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | Process, not prose. Steps, checkpoints, exit criteria. |
| addyosmani/agent-skills | Evidence requirements. "Seems right" is never sufficient. |
| [mgechev/skills-best-practices](https://github.com/mgechev/skills-best-practices) | Negative triggers in the description. |
| mgechev/skills-best-practices | The three step validation loop, which replaced a compliance harness. |
| [vercel-labs/skills](https://github.com/vercel-labs/skills) | Distribution. `npx skills add` already handles 80+ agents. |
| [anthropics/skills](https://github.com/anthropics/skills) | Minimal frontmatter. Two fields. |
| [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Scale effort to the question; sub-agents with clear, non-overlapping boundaries; a separate citation pass. |
| Anthropic engineering posts and model guides (Opus 5, Opus 5.5, skill authoring), OpenAI prompt guidance for gpt-5.5 and 5.6 | How to write prompts an agent runs: the reason in the sentence, firm words only for limits, no generic self-checks on Opus 5, absence of evidence is not a no, sub-agent briefs, find-all-then-filter reviews, tagged untrusted text, outcome grading. Now `references/agent-prompts.md`; rule by rule in `docs/ledgers/anthropic-prompting.md`. |
| [warpdotdev/common-skills, merge-risk](https://github.com/warpdotdev/common-skills/blob/main/.agents/skills/merge-risk/SKILL.md) (read 21 Nov 2026; it credits Matt Pocock's `pr` skill) | The five merge-risk axes and the weighted grade: alignment, impact, verification, rollback cost and error detection, with the low, medium and high thresholds. The skill keeps the grade, adds the library's evidence rules and the action, and stays separate from `review-pr`, which finds the bugs. |
| [TasteSkill v2 (`Leonxlnx/taste-skill`)](https://github.com/Leonxlnx/taste-skill) (read on GitHub 21 Nov 2026) | The page plan by business kind, real assets with licensed stand-ins and one footer credit line, equal edges, one section per screen and the finish list, taken into `references/marketing-page.md`; the vendor's art direction, its shader defaults for every page and its global Stop-hook gate were refused, and the browser probes stay `design-ui`'s own. |
| [OpenAI, Maintaining software with the GPT-6 family](https://developers.openai.com/blog/maintaining-software-with-the-gpt-6-family) (read 21 Nov 2026) | Maintenance as a queue of small, evidence-backed changes: red CI triage, flaky tests from the run history, dead code with a reference sweep and runtime evidence, stale flags and experiments checked against the live platform rather than labels, CI cost ranked by minutes saved, and the replay test for one instruction. The Statsig, Codex and model names were refused; the skill says "your feature-flag or experimentation platform". |
| [humanlayer/humanlayer](https://github.com/humanlayer/humanlayer) | Read the user's own material first, fully, before searching. |
| [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research) | One round of clarifying questions, a written brief, stop when searches repeat. |
| [stanford-oval/storm](https://github.com/stanford-oval/storm) | Research by perspective; ask "what did we find and not use?" before writing. |
| addyosmani/agent-skills | Label what could not be verified, in the text. |
| addyosmani/agent-skills | Source authority order for a fact: official docs for the version in use first, never training data. |
| addyosmani/agent-skills | Performance as keep or revert: one change, measured the same way, and neutral is a revert. Never present a number you did not measure. |
| addyosmani/agent-skills | The reviewer gets the artifact and the contract, never the author's claim. |
| addyosmani/agent-skills | Guard the bar itself: a loosened threshold or new suppression is loud. Ratchets. Exceptions with an owner and expiry. |
| addyosmani/agent-skills | A rollback plan before any deploy, first-hour checks, staged rollout thresholds. |
| addyosmani/agent-skills | Interview with a guess attached to every question. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Judge the screen before reading any detector output. Check the evidence before reviewing it. |
| pbakaus/impeccable | Bounded inspection rounds: one batch, one confirming round. |
| pbakaus/impeccable | The craft floor and detector thresholds as a generic UI checklist; personas; copy rules for errors and empty states. |
| [blader/humanizer](https://github.com/blader/humanizer) | One theory of machine tells, ranked by strength, with a last pass that compares facts as well as style. |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | Pick the diagram by what the reader must understand; a complexity budget; the remove test; grammar per diagram type. |
| [Graphify-Labs/graphify](https://github.com/Graphify-Labs/graphify) | Map hubs and recorded why before reading; tag every relationship read, inferred or unclear; search in the repo's own words. |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | The ordered ladder before writing code, the never-cut floor, cut corners marked in code with a trigger, numbered tagged simplification findings. |
| DietrichGebert/ponytail | Change a skill against two baselines, and prefer an operation to a principle (measured 0 of 3 against 6 of 6). |
| mattpocock/skills | A red-capable loop before any hypothesis; interviews in frontier rounds; a spec axis in review; vertical slices and expand-contract; fog versus out of scope; the deletion test; no-ops. |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | The pre-send deletion check; state restated every turn; name a cause only with evidence; isolated, pinned baselines; inspection is not execution. |
| obra/superpowers | Root cause before any fix, with the three-failures stop; the claim and evidence table; global constraints and produces and consumes in plans; never pre-judge the reviewer; a green baseline. |
| [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | The six-part bar for a finding; three verdicts, with no severity on needs validation; severity capped by shown impact; the ledger as the coverage claim; a fresh verifier that tries to refute. |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | One positioning doc every page skill reads first; review a page in impact order (clarity, headline, one action, proof, objections, friction); the "Now you can" test; the perception gap; the four forces of switching; activation as time to the first win, do not show, empty states that teach, started progress and peak-end; four copy tells (negation lists, pile-ons, self-answered reveals, stock pitch). |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | Positioning: the status quo is the real competitor; name the foil; win on one value vector, not "better". |
| [stephenoffer/human-voice](https://github.com/stephenoffer/human-voice) | Shape before words: bold-lead-in bullets, list-heavy pages and flat sentence length are the loudest tells. A stdlib linter (`detect_ai_prose.py`) scores them. Don't swap one tell for the anti-AI costume. |
| [docwriter-org/plain-writing-skill](https://github.com/docwriter-org/plain-writing-skill) | No vague "This" or "That" openers, no count openers, no fake agency, long explanatory sentences over punchy ones, lists kept to parallel items. |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | A description names the case the model would do alone ("even when the diff is pasted inline"): 7 to 21 fires of 27 in its plugin eval. |
| [obra/superpowers](https://github.com/obra/superpowers) | A spec or plan skill ends the turn, and rationalisation rows keep their reasons (8 of 10 against 5 of 10). |
| [SkillsBench](https://arxiv.org/abs/2602.12670) | Focused skills help, comprehensive ones barely do, and four or more loaded at once hurt. |
| [good-css.com](https://good-css.com) | Inputs at 16px, hover only on hover devices, outline focus rings, `color-scheme`, `scroll-padding`, `overflow: clip`, native disclosure, dialog and popover. |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable), ui-ux-pro-max, taste-skill, hallmark | A fresh reviewer for the finished screen, keyboard and overlay mechanics, axe and the accessibility tree, long unbroken text, and settled captures. |
| openai/codex, anthropics/claude-code, Anthropic memory docs | Instruction file budget: under 200 lines (Anthropic), under 32 KiB (Codex truncates silently); none of the surveyed lab repos tests the size, so add the test. |
| [Alley and Garner, Penn State](https://writing.engr.psu.edu/research.html), Mayer's multimedia studies | Measured: a sentence claim as the title with visual evidence as the body beats topic titles with bullets, and printed narration and decoration both lower learning. The floor of `make-slides`. |
| [anthropics/skills pptx](https://github.com/anthropics/skills), [zarazhangrui/frontend-slides](https://github.com/zarazhangrui/frontend-slides), coreyhaines31/marketingskills deck-frameworks, RefoundAI/lenny-skills, minorun365 slide-story, [dexhorthy/slopfiles](https://github.com/dexhorthy/slopfiles) | Reading or speaking deck as the first fork, split rather than shrink, the answer first for an exec, end on the ask, build a diagram over slides, the deck as a text spec, no accent lines or edge stripes, and a visual check of every slide. All 295 rules are sorted in [`ledgers/make-slides.md`](ledgers/make-slides.md). |
| [Hello Interview](https://www.hellointerview.com/learn) System Design, Low Level Design, ML System Design and AI Coding lessons | When to use which tool and how it fails, written in our own words as `references/system-design/`, with each entry linking the lessons it draws on. Also one status field instead of contradictory flags. |
| [pstack Part 1, Verification Is All You Need](https://x.com/poteto/article/2094457600259842065) (Lauren Tan, read 22 Nov 2026) | Verification as the agent's hands and eyes: the build, run, observe, fix, re-check loop; a project-local verification skill and a thin CLI over the project's browser fixture and test auth (`doctor`, `open` and `snapshot`, with click, type, press, settle, trace and screenshot as flags); a feature map generated from the app's own routes and pages, and the sweep's page list read from that map. Now `references/verifying-apps.md` and the `verify-app` skill, with the page-load assertion, the fixture-data check, the structural self-check, the finding-to-test rule, the integration guard (manifest plus config-key scan), before-and-after captures and the upkeep cost added from the trial run. The cloud-agent, simulator and formal-verification specifics and the PR-volume claim were refused; rule by rule in [`ledgers/pstack.md`](ledgers/pstack.md). |
| [pstack Part 2, research and planning](https://x.com/poteto/status/2097732320606507506) (Lauren Tan, read 22 Nov 2026) | Planning through code: two or three throwaway variants behind a switcher, driven and measured before a pick (`prototype`); an architect flow of grounded brief, independent candidates across model families, a cross-judge on another model, type-first call-site sketches, an implementation order, and scrapping the design when workarounds or casts appear (`architect`); restating the problem before solving it, now the indirect-prompt rule in `references/agent-prompts.md`; the why sources beyond the code in `understand-codebase`; teach-and-prove in `write-plan` and `review-plan`; the four documentation modes and README-first in `references/diataxis.md`; and "every task names its proof" plus temporary plans with a retirement trigger in `write-plan`. The pinned mode, vendor and cloud specifics, and the PR-volume claim were refused; rule by rule in [`ledgers/pstack.md`](ledgers/pstack.md). |
| [caldoai/skills prune-tests](https://github.com/caldoai/skills/tree/main/skills/prune-tests) (MIT, read 15 Dec 2026, every line) | Prune tests that guard no behaviour: tests that depend on the past, on nothing, on the implementation, or duplicate another. Rewrite where a test also covers relied-on behaviour; delete production code that existed only for pruned tests. Became improve-codebase lane 8, with a mutation proof per "can never fail" claim, one PR per area and the fix-mode boundary added. |
| [caldoai/skills untangle-codebase](https://github.com/caldoai/skills/tree/main/skills/untangle-codebase) (MIT, re-read 15 Dec 2026, every line) | Added to improve-codebase lane 7: start where leverage is highest, subagent summaries for a large area, the change-together test applied to every fix, never patch special cases one by one or hunt bugs separately, the three comment kinds (restating, outside facts, workarounds), and a fresh subagent sweep before done. Refused: one whole-codebase pass and "do not stop until nothing is left" (we ship one reviewed PR per fix the user picks), and `disable-model-invocation` (the lane should trigger on its own). |
| CI playbooks: [Pontus Abrahamsson](https://x.com/pontusab/status/2121990184816484483), [Matt Gapp](https://x.com/mattgapp/status/2122457922601198074), [OpenClaw / Vincent Koc](https://vincent.build/openclaw-ci-cost-reduction/) (read 15 Dec 2026) | improve-codebase lane 5: waiting/setup/running split, CI time as pushes × runs × minutes, catch-up runs, the common wins list, flakes as owned bugs, a cap on CI rounds, hook-enforced pre-push. Linked, not copied; the agent prompts are kept in the user's notes. |
| [vercel-labs/agent-browser modern-web-guidance](https://github.com/vercel-labs/agent-browser/tree/main/skill-data/modern-web-guidance) (Apache-2.0, read 15 Dec 2026, every line) | design-ui: look up Chrome's Modern Web Guidance before a component and cite the guide id; one browser check per rule (CLS entries by start time, emulated reduced motion and dark scheme with computed styles, modal inertness by accessibility snapshot); one report row per rule, unverified without a check. Refused: the agent-browser CLI itself, since Playwright on the installed Chrome covers the same checks. |\n
## Refused

| From | Refused | Why |
|---|---|---|
| pstack | A pinned mode and an always-applied model rule | A skill fires when relevant; persistence belongs in a hook, the same reason an earlier persistence mode was refused. |
| pstack | Vendor and cloud specifics: named cloud agents and chat bots, model slugs, browser-protocol and simulator details, formal-verification tooling | The library is host-neutral. What survives is written as "the project's browser fixture", "the project's route table" and "a different model family where the setup allows". |
| pstack | The 2,000 or 2,500 pull requests a month claim, and the cost-per-intelligence economics | One author's volume with no method, and the two published figures disagree. Volume is not a goal here; evidence per change is. |
| pstack | "I don't believe in planning" | The library keeps specs and plans. What was taken is the part underneath: plan through code when the shape is open (`prototype`, `architect`), then write the plan. |
| pstack | Rejecting git worktrees in favour of cloud agents | This library isolates work in worktrees; a cloud vendor is not a portable requirement. |
| obra/superpowers | Nine harness plugin directories | Ship the one in use. Add another when another is actually used. |
| ECC | 286 skills, 68 agents, 94 commands | A catalogue to maintain. A small working set, each skill earning its place. |
| ECC | Auto extracted "learned" skills from transcripts | Unreviewed content writing itself is the thing a curated repo exists to prevent. |
| ECC | Per session cost tracking, desktop notifications, MCP health checks | Agency scale problems. |
| marketingskills, pm-skills, Product-Manager-Skills, lenny-skills | 272 skills between them: SWOT, PESTLE, Porter, lean canvas, OKR brainstorms, persona templates, headline formula catalogues, cold email, ads | Frameworks that produce documents rather than change what ships. One skill that judges a page and rewrites it beats forty that fill templates. |
| lenny-skills | Guest quotes as the substance of each skill | Authority by name. Kept the idea, dropped the quote. |
| ECC | The plugin bootstrap resolver | A 900 character inline resolver for marketplace installs. Not needed for a repo you clone. |
| everyone | A build step that compiles skills from fragments | Five of five hand write. Ten lines of duplication does not justify a generator and a drift test. |
| everyone | An install script for distributing skills | `npx skills add` exists and does symlinks properly. `scripts/setup` exists only for what npx does not install: the user-level rules and the skill-gate hook. |
| me | A custom compliance measurement harness | Use the native `claude plugin eval` instead: isolated runs, a no-plugin baseline and graders, with no machinery to maintain. The trigger cases live in `evals/`. |
| Anthropic, agentskills.io | A description that says what the skill does, then when | A description that says what gets followed instead of the body (superpowers), and describing what the skill adds did not raise triggering (addyosmani, Sep 2026). Ours open with "Use when". |
| mattpocock/skills | "Refactoring is not part of the loop" | Conflicts with refactor only on green. |
| mattpocock/skills | One assertion per test | Conflicts with fat tests. |
| mattpocock/skills | No file paths in specs | `file:line` is how claims stay checkable. Taken only for briefs that wait days. |
| mattpocock/skills | "Prompt the positive" as a rule | Conflicts with the prohibition finding; only the pairing is taken. |
| DietrichGebert/ponytail | "Never stall on an answer you can default" | Conflicts with stop and ask after a plan is approved. Rulings are allowed only on unattended runs. |
| ponytail, i-have-adhd | Always-on persistence modes and intensity levels | A skill fires when relevant; persistence belongs in a hook. |
| obra/superpowers | "1% chance, you must" skill invocation, all caps iron laws | Anything that must always hold is a hook. Keep the content, refuse the shouting. |
| obra/superpowers | "Delete means delete" for code written before its test | Stash, confirm red, restore proves the same without throwing work away. |
| cloudflare/security-audit-skill | Artifact promotion, JSON validators, budget arithmetic | One-organisation scale. The ideas behind them are kept. |
| pbakaus/impeccable | Aesthetic bans (fonts, palettes, eyebrows) | Taste for marketing pages, not a generic floor. |
| addyosmani/agent-skills | Error-budget gates and fixed canary percentages | Assume an SLO and a flag service most repos do not have. |
| anthropics/skills pptx | "Every slide needs a visual element", the palette table and "don't default to blue" | Decoration lowered learning in Mayer's tests, so the floor is evidence, not a picture. Colour comes from the company template. |
| minorun365 slide-story | "Don't give the answer first" | Right for a teaching talk, wrong for an exec deck. Decided by deck type. |
| mattpocock/skills, humanizer | A retro skill and a prose detector script | Delete before adding: the checks they would run are already in testing and machine tells. |

## Own

Not found in any of the repos read.

- **Authority badges counted by organisation.** No research skill or deep-research tool read scores how widely an idea is adopted; GPT Researcher only de-duplicates URLs.
- **Separation of proposer and critic.** All five assume one agent plans, implements and reviews. The pipeline here hands off instead, with review rounds that continue while they find real defects, and a gate before implementation.
