# The register: each project's settings today

One block per project. Each row: the value, who read it and when (owner's time zone, IST), and the source. "To do" is the difference from `references/standard.md`. Nothing here is a secret.

## Contents

- Wavepoint
- Arclight
- Change log

## Wavepoint

Read on 6 December 2026 by the Wavepoint chief of staff, from screenshots the owner sent unless another source is named.

### Google Analytics 4: property "Wavepoint Web", id 558445674, stream "Wavepoint website" (id 16107879514)

| Setting | Value today | Source | To do |
|---|---|---|---|
| Property basics | time zone Asia/Calcutta, currency INR, standard tier, created 11 Oct 2026 | GA4 connector, 6 Dec | none |
| Internal traffic filter | exists, Exclude, state **Testing** | screenshot, 6 Dec | define the team's IP rule, then set Active |
| Developer traffic filter | **absent** (only the Internal Traffic filter is listed) | screenshot, 6 Dec | create it, Exclude, Active |
| Event data retention | 14 months | screenshot, 6 Dec | none |
| User data retention | 14 months, reset on new user activity on | screenshot, 6 Dec | none |
| Google signals | **off** ("Turn on" is offered) | screenshot, 6 Dec | none |
| User-provided data collection | **off** ("Turn on" is offered) | screenshot, 6 Dec | none |
| Granular location and device data | on | screenshot, 6 Dec | none |
| Ads personalisation | allowed in 307 of 307 regions | screenshot, 6 Dec | **open**: owner's decision (students may be under 18) |
| Enhanced measurement | page views on, scrolls on, outbound clicks on, site search on, form interactions **off**, video engagement on, file downloads on | screenshot, 6 Dec | none |
| Consent settings | the page was not captured | not read | ask the owner for a screenshot |
| Tag behaviour | `gtag` on public pages, signed-out visitors only; cookies `_ga` and `_ga_4ZJS5PZZFD`; no consent banner on the live home page | the site's code and its live home page, 6 Dec | none |
| Data sharing, data processing terms | sharing off; terms accepted 12 Oct 2026 | project docs, last read 16 Oct 2026, not re-read | re-read at the next audit |

### PostHog: project 302243, EU cloud (`eu.i.posthog.com`)

Read live with the PostHog connector (`project-get`) on 6 December 2026.

| Setting | Value today | To do |
|---|---|---|
| Discard client IP | on | none |
| Autocapture | off | none |
| Session recording | off | none |
| Heatmaps | off | none |
| Web vitals | off | none |
| Dead clicks | off | none |
| Console log and performance capture | on, on | none |
| Test-account filter | the cohort named in the project, "not in" | none |
| Person profiles | not shown by the project record; the code sends server-side events for signed-in accounts only | ask in the PostHog settings page |
| Events flowing | server-side only; the latest on 5 Dec 2026, 21:05 IST (sign-up) | none |

### Search Console, YouTube and Meta

| Tool | Value today | Source | To do |
|---|---|---|---|
| Search Console | property verified since 19 Oct 2026; the dashboard reads pages and queries by day | the project's docs and metrics reader | read the users page |
| YouTube | channel read only since 4 Dec 2026 (the owner's consent day) | the project's metrics reader | by-day reads for videos, subscribers and sources are being built |
| Meta ad account | id 1077939445067336, INR, ACTIVE, no payment method, no owning business, no dataset (pixel), no page has run ads | Meta ads connector, 6 Dec | link the account to a business the owner controls; payment method only with the owner's yes |
| Meta Instagram | account "wavepointatsea" is linked to the ad account, with its Facebook page | Meta ads connector, 6 Dec | none |

## Arclight

To be filled by the Arclight chief of staff, using the new-project steps in `SKILL.md`. What its chief of staff already told the Wavepoint one on 6 December 2026, not yet read by this skill's author: GA4 Developer traffic filter Exclude and Active; Internal traffic Exclude and still Testing; Google signals and ads personalisation not confirmed; PostHog on US cloud (project 792220) with discard IP on and the rest at defaults.

## Change log

| Date (IST) | Project | Tool | Setting | From | To | By |
|---|---|---|---|---|---|---|
| 6 Dec 2026 | both | all | first register written | none | read values above | chiefs of staff |
