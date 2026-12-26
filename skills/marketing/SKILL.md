---
name: marketing
description: Use when a site's SEO or AI-search visibility is being checked or improved, when a project's analytics, search, social or ad tools are being set up, changed, audited or compared (GA4, Search Console, PostHog, YouTube, Meta Business Suite and ads, and any tool added later), and for the steps, standard settings and lessons a new project starts from. Not for reading the numbers; that is the project's own dashboard. Not for site copy; that is review-product-page.
---

# Marketing settings

This skill holds the steps, the standard settings and the lessons for every marketing and analytics tool. It names no business. Each project's own values live in one private register outside this repo, and the chief of staff of each project keeps its part current. A new project then starts from the standard instead of from memory, and two projects never drift apart by accident (user, 6 Dec 2026: "create a marketing skill ... where you and the other admin keep all settings ... no back and forth").

Read both files before you touch a setting:

- `references/standard.md`: the target value of each setting, why it has that value, and where to click.
- The register, `~/.claude/cos/marketing-register.md` (private, on the user's machine; create it if it is missing): the value each project has today, who read it, when, and from what (a screenshot, an API call, the code). The difference between the two files is the to-do list.

**For SEO or AI search**, run `scripts/seo-check.py` on the live site first, then follow `references/standard.md`, "SEO and AI search".

## Who does what

- **The chief of staff of each project** reads its settings read-only, writes them into the register the same day, and lists the difference from the standard. Never leave a cell empty: write the value, or "not readable by tools: ask the owner for a screenshot of page X".
- **The owner (the user) makes every change in a tool's admin page.** An admin never changes a setting in an account the owner has not named; it hands over the exact page, the setting and the target value in one list, as the register's "to do" column. After the owner says it is done, re-read, and move the value into the register.
- **Every setting change in a tool is a record too**: a row with the date, who changed it, the old and the new value.
- **A decision the standard does not settle goes to the owner once**, with a recommendation (for example, whether ads personalisation should stay allowed when visitors may be under 18). Until they decide, the standard says "open".

## A new project, in order

0. Connect each tool to the business's own account, as `references/standard.md`, "Connecting the tools for a project", says, so the steps below read and change settings directly instead of through the owner's screenshots.
1. Copy every section of `references/standard.md` into a new block of the register for the project, with each value empty.
2. Read the live value of each setting. Use the tool's connector where one exists (the connector table in `references/standard.md`), otherwise ask the owner for a screenshot of the named page. A screenshot is evidence; a memory of an earlier state is not.
3. Write the values, the date in the owner's time zone, and the source.
4. List every difference from the standard as "page, setting, from, to, why".
5. Hand the owner that list. When the owner confirms, re-read and update the register.
6. Check the privacy page names each processor the project now uses, and the cookie and consent behaviour matches the register (the project's own legal rules come first; this skill never settles them).

## Adding a tool

Add one section to `references/standard.md` (settings, target, why, where to click, how to read it) and one block per project in the register. Do both the same day. A tool used by only one project still gets a section, so the next project knows it exists.

## Keep learning

When a session learns something about a tool (a setting that cannot be read, a default that surprised, a limit), the chief of staff adds one dated line under "What we have learned about each tool" in `references/standard.md` the same day, and turns it into a standard row once the owner has decided it. A tool with no section yet gets a stub in the same file.

## Rules that held every time

- Read before you write, and read after.
- A value is only in the register if you saw it. An old note is marked with its date and "not re-read".
- Tokens, keys and secrets never go into the register; name where they live.
- Public project identifiers (a property id, a project id) are fine in the register, never in this skill.
- One home: a project's values live in the register, and its docs point there rather than copy them.
- **This skill stays generic.** No business, person, account id, address or listing goes in it, because its repo is public. Write a lesson so any project can use it, with the date and no project name (user, 8 Dec 2026: "make sure the skill is generic and not specific to any business. we just store the steps, learnings etc").
