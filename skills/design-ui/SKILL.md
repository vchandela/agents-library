---
name: design-ui
description: Use when a screen is being designed or built (a page, a component, a site, an artifact) and its layout, type, colour or states are still being decided. Not for a QA pass on a deployed app; that is qa-live-site. Not for whether the copy makes a stranger act; that is review-product-page.
---

# Design a UI

**The website or platform we design is judged against the most exceptional products there are: Apple, Anthropic, ChatGPT, Duolingo and the like. Every micro detail matters, and nobody gets to say it is good enough. Look at each screen as a stranger with no context on why it was built, and make it clear without explanation.**

`references/ui-quality.md` is the bar every screen is judged against. This skill is the order of work that reaches it. Words on the screen are written with the `explain-simply` skill. Speed has its own numbers and method in `references/performance-frontend.md`, and what a search engine reads (site name, entity, titles, favicon) is in `references/search-visibility.md`.
This skill also names `references/engineering-principles.md`, `references/testing.md`, `references/verification.md`, so every reference it needs is one level from this file.
When the screen is a marketing or company page, `references/marketing-page.md` carries the page plan by kind, the real-asset rules and the finish list; those rules do not apply to app screens.

The references this skill names rely on these, so read them in full too: `references/respect-human-attention.md` (what a reader's time is worth), `references/visuals.md` (charts, diagrams and the visuals checklist), `references/core.md` (the core actions), `references/engineering-principles.md` (how to design, build and review a change), `references/testing.md` (how to test, and what counts as evidence), `references/verification.md` (the six rules for generated answers).

## 1. The job before the look

Write three lines before any markup:

- **Who reads it**, all of them. An internal tool is read by everyone from an intern to a manager to their agents, not by one role.
- **The one task per screen**, and what the reader does next. Everything else is secondary and looks it.
- **The real content**: the longest real name, a real error, real data. Placeholder text hides every layout bug.

Check: the three lines exist and the user has seen them.

## 2. Start from what exists

- Use the repo's components, tokens and page patterns. Name the file each one comes from. Anything new to the repo needs a reason and the user's yes.
- No system yet: write the tokens first, before any component, in one file the app already loads, with a one-line comment per role. One spacing scale, one type ratio in whole pixels, 3 or 4 neutral text colours, one accent, 2 or 3 radii, light and dark. Take the ranges from the Taste table in `references/ui-quality.md`.
- A redesign lists the routes, nav labels, form field names, ids that scripts or analytics read, and legal copy before the first edit, and diffs them after. Any change to one needs the user's yes.
- A redesign names its theme source in the brief: the product's own tokens or a named reference, with a screenshot of each. The user confirms it before the first edit; a theme flip after the build costs a full round.
- Look at two or three products that do this same task well. Note what each does for the task, not for its brand.
- Sketch the first screen as a text wireframe, and ask whether the same request for a different product would produce it. Change the parts that would repeat.

Check: every colour, size and radius in the diff is a token.

## 3. The state grid before the happy path

States down the side, elements across the top, what each cell shows written in. At least: default, empty (which empty), loading, error, long content, missing content, no JavaScript, narrowest width. Design every cell. The state nobody drew is the one users find first.

Check: no blank cells. A cell that cannot happen says why.

## 4. Build

- Semantic HTML that works before any script runs. Script adds to it.
- Third-party UI (tours, popovers, menus) runs with the real library, checked on an element taller than the screen and on a phone.
- When one element breaks, find the rule that reaches it, and narrow that rule. A one-off override fights the system: a global `.copy { position:absolute }` pulled a Copy button out of its row, and the fix was scoping the rule, not adding a third.

Check: the page reads in order with CSS and script switched off.

### Text is laid out, not just written

Copy is half the job; where each line breaks is the other half. Top marketing pages set every headline and short line by hand. Rules:

- **A unit never splits across lines:** a person's name ("Dr. Vinay Chandela"), a place ("Reach 3 Roads Mall"), a time range ("10 AM to 8 PM"), a price or range ("₹3,500 to ₹4,500"), a registration number. Wrap each in `white-space:nowrap`.
- **No line ends on a dangling small word** ("a", "the", "Dr.", "to"). Use `text-wrap:balance` on headings and short centred text, and `text-wrap:pretty` on paragraphs.
- **A short sentence sits on one line where the width allows.** Ledes, CTAs and card lines stay under about 60 characters, so they fit one line on a laptop and break at a natural phrase on a phone. If a sentence can't fit, shorten it before you shrink the type.
- **One fact per line in lists, footers and tables:** hours, addresses and credentials each get their own line, never run-on prose that wraps mid-fact.
- **Headings say what is below in plain words** ("Treatments and prices"), not slogans, unless the user asks for voice.

Check: at 390px and 1280px, read every line break in the screenshots and fix any that splits a unit or strands a word (Vivek, 5 Dec 2026: "not sure why you're so bad at fonts, or which words to keep in which line… it's not just about writing the content, it's also presentation"; the Arclight prototype split "Dr. Vinay Chandela, a / prosthodontist" and "10 / AM to 8 PM").

## 5. Look, in a real browser, every round

- Screenshot at 390px, 768px and 1280px, light and dark, and 200% zoom. Every screenshot passes the Evidence rules in `references/ui-quality.md`.
- Judge the screenshots and write down what is wrong first. Then run the probes: the Taste table from computed styles, contrast, hit areas by `elementFromPoint`, axe-core on every state, console errors, a throttled Lighthouse run.
- Work every overlay and form by keyboard alone, as `references/ui-quality.md` Input says.
- Walk the one task as two or three of the readers from step 1.
- Rounds follow the Order section of `references/ui-quality.md`.
- Then hand the screenshots, the three lines from step 1 and the state grid to a subagent with no build history. It returns ship or fix with at most 8 findings, and you fix only from that list.

Check: every width and theme has a screenshot you looked at.

## Report

Before and after screenshots for each change, the probe numbers, and what stayed untested.

## Done when

Every cell of the state grid was seen in a browser. Every Taste probe is in range or has a stated reason. axe-core shows nothing serious, and the fresh reviewer said ship. Nothing at P0 or P1 from `references/ui-quality.md` remains. Screenshots exist for every width and theme.
