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
| Developer traffic filter | exists, Exclude, **Active** (created by the owner on 6 Dec) | screenshot, 6 Dec | none |
| Event data retention | 14 months | screenshot, 6 Dec | none |
| User data retention | 14 months, reset on new user activity on | screenshot, 6 Dec | none |
| Google signals | **off** ("Turn on" is offered) | screenshot, 6 Dec | none |
| User-provided data collection | **off** ("Turn on" is offered) | screenshot, 6 Dec | none |
| Granular location and device data | on | screenshot, 6 Dec | none |
| Ads personalisation | turned off in all regions by the owner on 6 Dec (was allowed in 307 of 307) | owner's word, 6 Dec; not re-read | re-read at the next audit |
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
| Vercel Web Analytics | on since 6 Sep 2026 (the script was added later, so it counted nothing for two days); script is same-origin `/_vercel/insights/script.js`, in `base.html` once; Hobby plan | repo `app/templates/base.html`, `docs/implementation-plan.md` | read the Analytics tab and the plan's monthly event cap, then record both |
| Vercel Speed Insights | on since 14 Nov 2026 (the owner's decision); same-origin `/_vercel/speed-insights/script.js`; no cookie, privacy sentence approved by the owner | repo `app/templates/base.html` | read the Speed Insights tab and record whether samples arrive |
| Own field vitals beacon | built but switched off: `WEB_VITALS_ENABLED = False`, `POST /api/vitals` answers 404, so no field p75 exists from our own code | repo `app/config.py` | turning it on is a separate owner decision with a privacy-policy change; Speed Insights is the field source meanwhile |
| Supabase | project `kxvnwvjqffmqbfdpuzso`, Postgres 17, Free plan, Mumbai (`ap-south-1`); the nightly snapshot reads it as the read-only login `metrics_reader` through the session pooler (port 5432), its address held only as a GitHub Actions secret; the Supabase connector used by chiefs of staff is read-only | `docs/implementation-plan.md` section 1A and the secrets register | none |

### Meta app, tokens and verification (comments, messages, insights)

| Setting | Value today | Source | To do |
|---|---|---|---|
| Business portfolio | id 1422175113389353; the app is linked to it | Business settings, 7 Dec 2026 | none |
| App | "Wavepoint Replies", id 1785470682517321, unpublished, webhooks off | app dashboard, 6 Dec; not re-read | none |
| Instagram account | wavepointatsea, id 17841418958806819, added as Instagram Tester | app dashboard, 6 Dec | none |
| Instagram token | system user, never expires: `instagram_basic`, `instagram_manage_comments`, `instagram_manage_messages`, `instagram_manage_insights`; file `~/.config/wavepoint/instagram-token.txt` | `debug_token`, 7 Dec | add `instagram_manage_engagement` (comment heart) when reactions are built |
| Facebook Page token | system user "Wavepoint Page replies", never expires: `pages_show_list`, `pages_read_engagement`, `pages_read_user_content`, `pages_manage_engagement`, `read_insights`; file `~/.config/wavepoint/facebook-token.txt` | `debug_token`, 7 Dec | add the message permissions when the message code is ready |
| Business verification | verified 7 Dec 2026 | Meta's email, 7 Dec | none |
| App privacy policy URL | set to the public privacy page | read from Graph, 7 Dec | none |
| Messages from students | not available: needs app review | the reply plan, 7 Dec | apply after the code is ready |
| Reply tool's AI key | Anthropic API key, file `~/.config/wavepoint/anthropic-key.txt` | models list call, 7 Dec | privacy words go live before it reads anything |

## Arclight

Read on 6 December 2026 by the Arclight chief of staff: GA4 from screenshots the owner sent, PostHog live through the project's own connector (`posthog_arclight`, `project-get`), the rest from the project's records.

### Google Analytics 4: account "Arclight Dentistry" (418694393), property "Arclight Web" (567494802), measurement id G-9E4YEFYFR8

| Setting | Value today | Source | To do |
|---|---|---|---|
| Property basics | time zone India, currency INR; web stream for https://arclight-dentistry.vercel.app, created 5 Dec 2026 | owner's setup screenshots, 5 Dec | add the domain to the stream once one is bought |
| Internal traffic filter | exists (created by default), Exclude, state **Testing**, no IP rule defined | screenshot, 6 Dec | define the team's IP rule, then set Active |
| Developer traffic filter | exists, Exclude, **Active** | screenshot, 6 Dec | none |
| Event data retention | 14 months | screenshot, 6 Dec | none |
| User data retention | 14 months, reset on new user activity on | screenshot, 6 Dec | none |
| Google signals | **off** ("Turn on" is offered) | screenshot, 6 Dec | none |
| User-provided data collection | not available for the property's industry category (health) | screenshot, 6 Dec | none |
| Granular location and device data | on | screenshot, 6 Dec | none |
| Ads personalisation | allowed in **0 of 307** regions | screenshot, 6 Dec | none (the standard leaves it open; this project chose off) |
| Enhanced measurement | Google's defaults, form interactions turned off by the owner on 6 Dec | owner's word, 6 Dec; not re-read | re-read the stream's gear at the next audit |
| Data sharing, data processing terms | all four sharing boxes unticked; terms accepted 5 Dec 2026 | screenshot, 6 Dec | none |
| Consent and cookies | the tag is not live yet: it ships with the analytics change (repo PR #38), `gtag` loaded directly, with the privacy page naming GA4's two cookies; no banner | the repo's plan and PRs, 6 Dec | re-read once #38 is live |

### PostHog: project 792220 "Arclight Web", US cloud (`us.i.posthog.com`)

Read live with the project's connector after the owner's yes, 6 December 2026.

| Setting | Value today | To do |
|---|---|---|
| Region | US (the owner signed up there; the standard's EU default was not followed) | none: owner's choice, recorded |
| Discard client IP | on | none |
| Autocapture | off | none |
| Session recording | off (was on until 6 Dec) | none |
| Heatmaps | off | none |
| Web vitals, dead clicks | off, off | none |
| Console log and performance capture | on, on (defaults, same as Wavepoint) | none |
| Person profiles | not shown by the project record; the code sends anonymous server-side tap events only | read in the PostHog settings page |
| Events flowing | none yet: server-side taps arrive with repo PR #38 (no posthog-js, no cookies, IP not forwarded) | confirm the first test tap after #38 lands |

### Search Console, YouTube and Meta

| Tool | Value today | Source | To do |
|---|---|---|---|
| Search Console | not set up: the site is on arclight-dentistry.vercel.app with no domain yet | project records | set up a domain property after the domain is bought (waits on the owner's call with the clinic) |
| YouTube | none | project records | none |
| Meta | no ad account or business set up for Arclight; the clinic has an Instagram account (arclightdentistry), not linked to anything here, and the site does not link it yet | project records | none until the owner wants ads or links Instagram |
| Vercel Web Analytics and Speed Insights | owner enabling them on 6 Dec 2026 (Hobby plan); scripts ship in the site's next PR (6c) | owner, 6 Dec | confirm both tabs show data after the PR lands |
| Supabase | not used: v1 stores nothing (enquiries go to WhatsApp); empty project in Sydney, to be replaced by Mumbai when the site first stores data | project records | none until the site stores data |
| Google Business Profile | listing "Arclight" (Dentist in Gurgaon), 5.0 from 373 reviews; managed by Vivek's account ("You manage this Business Profile"); website button points to a dead domain; review link https://g.page/r/CfQhRO4EhsYLEBM; Place ID ChIJLxOCd94jDTkR9CFE7gSGxgs (one Places Text Search, 6 Dec, via Wavepoint's Cloud project and a Maps demo key); in the Places data the listing title is "Arclight Dentistry - Dentist in Gurgaon Sector 70", longer than the real name | owner's screenshots, 6 Dec | after the clinic's yes: rename to "Arclight Dentistry" (matches signage), set the website button to the new domain with the gbp campaign label; read the Place ID |

## Change log

| Date (IST) | Project | Tool | Setting | From | To | By |
|---|---|---|---|---|---|---|
| 6 Dec 2026 | both | all | first register written | none | read values above | chiefs of staff |
| 6 Dec 2026 | Wavepoint | Vercel, Supabase | rows added | none | read from the repo and its register | admin-wavepoint |
| 6 Dec 2026 | Wavepoint | Meta | app, Instagram and Page tokens | none | created, read above | owner and admin-wavepoint |
| 7 Dec 2026 | Wavepoint | Meta | business verification | not started | submitted | owner |
| 7 Dec 2026 | Wavepoint | Meta | business verification | submitted | verified | Meta |
| 7 Dec 2026 | Wavepoint | Meta | app privacy policy URL | empty | the privacy page | owner |
| 6 Dec 2026 | Wavepoint | GA4 | Developer traffic filter | absent | Exclude, Active | owner |
| 6 Dec 2026 | Wavepoint | GA4 | Ads personalisation | 307 of 307 regions | off | owner |
| 6 Dec 2026 | Arclight | GA4 | Enhanced measurement, form interactions | on | off | owner |
| 6 Dec 2026 | Arclight | PostHog | session recording, autocapture, heatmaps, web vitals, dead clicks; name | recording on, others unread; "Default project" | all off; "Arclight Web" | Arclight chief of staff, owner's yes |
| 6 Dec 2026 | Arclight | GA4 | Developer traffic filter | absent | Exclude, Active | owner |
| 6 Dec 2026 | Arclight | Google Business Profile | business name | "Arclight Dentistry - Dentist in Gurgaon Sector 70" | "Arclight Dentistry" (pending Google review) | owner, with the clinic's yes |
