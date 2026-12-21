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
- Look at two or three products that do this same task well. Note what each does for the task, not for its brand. Measure a reference rather than eyeball it: its fonts, type scale, palette, spacing, radii and motion as four to twelve role-named values, plus a Feels / Rules / Avoid header; Ibelick's `extract-taste` skill (https://github.com/ibelick/skills, MIT) does this with a script. It is inspiration for an original design, never a copy of a proprietary interface or its fonts.
- Sketch the first screen as a text wireframe, and ask whether the same request for a different product would produce it. Change the parts that would repeat.

Check: every colour, size and radius in the diff is a token.

## 3. The state grid before the happy path

States down the side, elements across the top, what each cell shows written in. At least: default, empty (which empty), loading, error, long content, missing content, no JavaScript, narrowest width. Design every cell. The state nobody drew is the one users find first.

Check: no blank cells. A cell that cannot happen says why.

## 4. Build

- Semantic HTML that works before any script runs. Script adds to it.
- Look up the current platform way before writing a component: `npx modern-web-guidance@latest search "<task>"`, then `retrieve <id>` (Chrome's guides, with browser-support data). Read the whole guide, write the code yourself, and cite the guide id in the PR. `legacy-scan ./src` lists old patterns a guide would replace, but a scan with no findings proves nothing, since it covers only part of the guidance.
- Third-party UI (tours, popovers, menus) runs with the real library, checked on an element taller than the screen and on a phone.
- When one element breaks, find the rule that reaches it, and narrow that rule. A one-off override fights the system: a global `.copy { position:absolute }` pulled a Copy button out of its row, and the fix was scoping the rule, not adding a third.

Check: the page reads in order with CSS and script switched off.

### Text is laid out, not just written

Copy is half the job; where each line breaks is the other half. Top marketing pages set every headline and short line by hand. Rules:

- **A unit never splits across lines:** a person's name ("Dr. A. Name"), a place ("Market Street"), a time range ("10 AM to 8 PM"), a price or range ("€35 to €45"), a date, a number with its unit, a product or organisation name, a hyphenated name or code, a registration number. Wrap them in one shared helper at render time (a no-break span), never by hand, and add ONE test over every rendered page that each unit sits in that span. A footnote marker stays with the word before it. This was the largest real class in an audit of 82 live pages (221 of the findings).
- **No line ends on a dangling small word** ("a", "the", "Dr.", "to"). Use `text-wrap:balance` on headings and short blocks (buttons, cards, ledes), and `text-wrap:pretty` on paragraphs, list items, table cells and captions; table cells left at auto were the audit's biggest gap. Count this only in headings and blocks up to about 160 characters: in long paragraphs it is mostly noise.
- **A short sentence sits on one line where the width allows.** Ledes, CTAs and card lines stay under about 60 characters, so they fit one line on a laptop and break at a natural phrase on a phone. If a sentence can't fit, shorten it before you shrink the type.
- **One fact per line in lists, footers and tables:** hours, addresses and credentials each get their own line, never run-on prose that wraps mid-fact.
- **Headings say what is below in plain words** ("Services and prices"), not slogans, unless the user asks for voice.

Check: at 390px and 1280px, read every line break in the screenshots and fix any that splits a unit or strands a word (user, 5 Dec 2026: "not sure why you're so bad at fonts, or which words to keep in which line… it's not just about writing the content, it's also presentation"; one prototype split "Dr. A. Name, a / cardiologist" and "10 / AM to 8 PM"). Check both widths: phone defects are mostly units and headings, laptop defects mostly table cells. A detector over-reports (a price beside its note, badges, hyphenated ordinary words, URLs), so look at the screenshot before keeping a finding.

### Landing pages that win leads

The user's standard for a page that turns visitors into calls or messages (5 Dec 2026). The first build of one was "under-par" and took a dozen rounds of corrections; each line below is one of them.

- **Study real sites before the first line.** Open 5 to 10 best-in-class sites in a browser at 390px and 1280px, and scroll each one end to end. Include the user's own references and a few sites from the same trade. Write down what each does on its first screen, the order of its sections, where its call to action sits and how it breaks lines. Then take the principles, never a copy (user: "no need to copy" a reference "as it is").
- **The first screen answers who, what and where, with one main action and one trust signal.** For example: headline "Repair shop in Market Street", one line of what they do, Book on WhatsApp, and the real Google rating in a pill with gold stars. Nothing on it repeats further down (the fee and hours left the hero because the price list and the open-now badge already carry them).
- **Wow comes from craft and one living moment, not slogans.** A quiet animated backdrop and one real interaction drawn live landed ("I love this. sweet": a WhatsApp message typing itself, with a hint reply). Explain the service with drawings of your own that animate with scroll (each service as an SVG cross-section, about 20 KB for four) rather than heavy 3D (one reference site's took 9.8 MB).
- **Plain and positive copy.** Section headings name the section. No negative lines ("Closed now" becomes "Opens tomorrow at 10 AM"; "Start now, later, or not at all" was cut). Cut every word that repeats a fact already on screen ("Years of experience, <name>" became "Years of experience"; a "10+ years" chip was removed).
- **Treat people equally.** Never single out one team member where it slights another.
- **Show the content, don't hide it.** All prices visible at once, grouped under subheads, not behind tabs. A label and its value are separate blocks, never cramped inline ("from €12" became "Starting at" above "€12").
- **Contact stays one tap away without showing the number.** Call and WhatsApp float stacked at the bottom-right and pop in after the hero; WhatsApp is labelled on phones. Buttons say who is called ("Call us"), and no phone number appears as text.
- **Leave marked slots for real photos** (a swipeable row labelled as placeholders) instead of stock or generated images posing as the business.
- **No dead space.** A decorative canvas or backdrop is positioned behind content and never takes up layout height (a sky canvas once left a screen-tall gap above "Book a visit").
- **Who checks.** The author checks every section at 390, 768 and 1280px, light and dark, driving the installed Chrome with Playwright for the dark and reduced-motion checks (`references/ui-quality.md`, "Prove it in the browser"). A separate reviewer runs qa-live-site on the same widths before the user sees it. The bar is "I shouldn't be able to find mistakes."

## 5. Look, in a real browser, every round

- Screenshot at 390px, 768px and 1280px, light and dark, and 200% zoom. Every screenshot passes the Evidence rules in `references/ui-quality.md`.
- Judge the screenshots and write down what is wrong first. Then run the probes: the Taste table from computed styles, contrast, hit areas by `elementFromPoint`, axe-core on every state, console errors, a throttled Lighthouse run.
- Work every overlay and form by keyboard alone, as `references/ui-quality.md` Input says.
- Prove each rule you applied with a browser check, from `references/ui-quality.md` "Prove it in the browser", run before the change for a baseline and after it. A rule with no check stays unverified.
- Walk the one task as two or three of the readers from step 1.
- Rounds follow the Order section of `references/ui-quality.md`.
- Then hand the screenshots, the three lines from step 1 and the state grid to a subagent with no build history. It returns ship or fix with at most 8 findings, and you fix only from that list.

Check: every width and theme has a screenshot you looked at.

## Report

Before and after screenshots for each change, the probe numbers, and what stayed untested. Then one row per rule applied: guide or rule, check, result, evidence (the command output quoted, recordings and screenshots by path). Example: `performance` | images reserve space | CLS before and after | Pass | 0.23 → 0, no shift entries. Never mark a rule as passing because the code follows the guide.

## Done when

Every cell of the state grid was seen in a browser. Every Taste probe is in range or has a stated reason. axe-core shows nothing serious, and the fresh reviewer said ship. Nothing at P0 or P1 from `references/ui-quality.md` remains. Screenshots exist for every width and theme.

The references above also point to these, so read them in full too: `references/explaining.md`, `references/handoff-protocol.md`, `references/machine-tells.md`, `references/preview.md`, `references/shipping.md`, `references/writing-surfaces.md`, `references/writing-voice.md`.
