# The standard: what each setting should be

Written 6 December 2026 from the first two projects. A setting marked **open** needs the owner's decision; until then both values are allowed and the register records which each project has.

## Contents

- How each tool is read
- Connecting the tools for a project
- Google Analytics 4
- Google Search Console
- PostHog
- YouTube
- Meta Business Suite and ads
- Meta developer app
- Google Business Profile
- SEO and AI search
- Website launch
- Moving a site to its own domain
- Vercel Web Analytics and Speed Insights
- Supabase (as a source of numbers)
- Other tools (stubs)
- Replies to people (every surface)
- What we have learned about each tool

## How each tool is read

| Tool | Read with a connector | Needs a screenshot from the owner |
|---|---|---|
| GA4 | property name, time zone, currency, key events, custom dimensions, reports | data filters, retention, Google signals, ads personalisation, enhanced measurement, consent settings |
| Search Console | reports and sitemaps through the project's own metrics reader | ownership, users, settings pages |
| PostHog | the whole project record (`project-get`): IP discard, autocapture, recording, heatmaps, web vitals, dead clicks | person profiles setting |
| YouTube | channel and video reports through the project's metrics reader | channel and Studio settings |
| Meta | ad accounts, linked Instagram accounts, pages, datasets (read-only tools) | Business Suite settings, privacy and consent pages |

## Connecting the tools for a project

Each project gets its own connection to each tool, signed in to that business's own account, so a session can read and change settings itself instead of asking the owner for screenshots (9 Dec 2026). A shared connector signed in to another business's account is never used for this project.

| Tool | How to connect | Sign-in |
|---|---|---|
| Vercel | `claude mcp add --transport http -s local vercel_<site> https://mcp.vercel.com` | OAuth |
| PostHog | the same, with `https://mcp-eu.posthog.com/mcp` for an EU project or `https://mcp.posthog.com/mcp` for US | OAuth |
| Supabase | the same, with `https://mcp.supabase.com/mcp?project_ref=<ref>&read_only=true` | OAuth |
| Meta ads | the same, with `https://mcp.facebook.com/ads` | OAuth |
| GA4 | a stdio server: `uvx --from analytics-mcp google-analytics-mcp`, with `GOOGLE_APPLICATION_CREDENTIALS` pointing at a key file (mode 600) for a service account made in the project's own Google Cloud project and added as Viewer on the property | key file |
| Search Console | a community stdio server (Google has none): `uvx --from mcp-search-console==0.6.0 mcp-search-console`, with `GSC_CREDENTIALS_PATH` pointing at the key file, `GSC_SKIP_OAUTH=true` and `GSC_DATA_STATE=final`. Read the source again before moving the pinned version | the GA4 service account's key file; add its email under the property's Settings, Users and permissions |

- Name every server `<tool>_<site>`, so it never collides with a shared connector of the same tool.
- Run the command from the site's repo folder: local scope loads the server only in sessions started there.
- The owner signs in: in a session started in that folder, they run `/mcp`, pick the server and approve the sign-in in the browser. A session cannot do that step. A server added while a session runs loads only after that session restarts.
- Tokens stay with Claude Code or in the key file: never in chat, a repo or the register.
- The GA4 server reads only. Settings changes in GA4 stay with the owner, in its admin page.
- The Search Console server asks Google for read-only access unless `GSC_ALLOW_WRITE` or `GSC_ALLOW_DESTRUCTIVE` is set; leave both unset. A `gcloud` login does not work for it, because that login lacks the Search Console permission.
- Google's list of managed MCP servers (https://docs.cloud.google.com/mcp/supported-products, read 26 Dec 2026) has none for Search Console or YouTube, so switching on their API in Google Cloud gives no server. YouTube Analytics would need a community server, a Desktop OAuth client and one sign-in by the owner; **not tested**.

## Google Analytics 4

Where: analytics.google.com, Admin (the gear icon), property settings. Signed in as the account that owns the property.

| Setting | Page | Standard | Why |
|---|---|---|---|
| Internal traffic filter | Data collection and modification, Data filters | Exists, operation Exclude, state **Active**, with the team's own IP rule defined in the stream's tag settings | A filter left in Testing excludes nothing |
| Developer traffic filter | same page | Exists, operation Exclude, state **Active** | Debug traffic from the builders is not audience |
| Event data retention | Data retention | 14 months, the longest the free tier allows | Longer history for comparisons |
| User data retention | Data retention | 14 months; reset on new activity as default | Same |
| Google signals | Data collection | Off, unless the owner turns on ads features | It links sessions to signed-in Google accounts; privacy first |
| User-provided data collection | Data collection | Off | Nothing is sent to it |
| Granular location and device data | Data collection | On (default) | Needed for device and country reports |
| Ads personalisation | Data collection, advanced settings | Off in all regions (the owner's choice, 6 Dec 2026) | Inert with signals off and no ads link; some visitors may be under 18 |
| Enhanced measurement | Data streams, the web stream, gear | Page views, scrolls, outbound clicks, site search, video engagement, file downloads on; form interactions off. Outbound clicks off too when a link carries text a visitor typed | Form events are noisy; an outbound click sends the full link address |
| Consent and cookies | the project's privacy page and code | Matches what the register says the tag does | A cookie the privacy page does not name is a legal defect |
| Key events | Events: the star beside the event on the Recent events tab when it already fires; Create event, "Create with code" for one that has not fired in 28 days | Every action that means a lead is a key event, named exactly as the site sends it (for example each WhatsApp, call and directions tap, and a form submit); no default value; counted once per event. Leave Google's suggested `purchase`, `qualify_lead` and `close_convert_lead` unmarked unless the site sends them | With no key events GA4 reports 0 conversions, and no channel can be compared on bookings |

## Google Search Console

| Setting | Standard | Why |
|---|---|---|
| Property type | Domain property, verified by DNS | Covers every subdomain and protocol |
| Sitemap | Submitted as the full address (`https://<domain>/sitemap.xml`) and read without errors | Indexing coverage; a Domain property refuses a bare file name |
| Users | The owner is owner; the project's admin account is a restricted user only if needed | Least access |

## PostHog

Where: the project's settings in PostHog, region as chosen for the project (EU or US; record which).

| Setting | Standard | Why |
|---|---|---|
| Discard client IP data | On | No visitor IP stored |
| Autocapture | Off for a server-side-event project | The events are named and sent by the code |
| Session recording | Off | Not used; each one would need its own privacy text |
| Heatmaps | Off | Same |
| Web vitals, dead clicks | Off unless the project loads the browser snippet | Nothing to measure otherwise |
| Person profiles | Only for signed-in accounts | Anonymous visitors are counted by Google Analytics |
| Region | EU for a project with EU or Indian users' data unless the owner chooses otherwise | **open**; record the project's choice |

## YouTube

| Setting | Standard | Why |
|---|---|---|
| Reads | Only after the channel owner's consent, with the consent date written in the register | The dashboard counts from that day |
| Reporting | By day, so any window can be added up | A panel that cannot follow the time window is a defect |
| Replying by API | Budget the quota first: 10,000 units a day by default, 50 for posting a comment (https://developers.google.com/youtube/v3/determine_quota_cost, read 7 Dec 2026) | Reads spend from the same quota |

## Meta Business Suite and ads

| Setting | Standard | Why |
|---|---|---|
| Ad account | One per project, currency and time zone of the project | Spend and results read in one unit |
| Business ownership | The account sits under a business that the owner controls (an account with no owning business is a gap to close) | Access survives a login change |
| Payment method | Added only when the owner approves the first spend | No spend without a yes |
| Linked Instagram account and Facebook page | Linked to the ad account; the page has accepted the lead ads terms if lead ads are used | Ads and boosts need both |
| Dataset (pixel) | Created only with the privacy page's consent behaviour decided first | A pixel is another processor |
| Campaigns | Created and edited only with the owner's yes | Spend is money |

## Meta developer app (comments, messages and insights by API)

| Setting | Standard | Why |
|---|---|---|
| App | One per project, linked to the business portfolio that owns the Page and the Instagram account | One place to revoke access |
| Permissions | Only what is used; no ads and no publishing permissions | A leaked token can do no more than the job |
| Tokens | System user tokens, one per surface, role Employee; the owner saves each to a mode 600 file outside every repo | They do not expire, and never pass through a chat |
| Terms | The owner clicks "Create app", which accepts the Platform Terms | Accepting terms is the owner's step |
| Privacy policy URL and data deletion URL | Both set in the app's basic settings to the public privacy page | Platform Terms 4.a asks for the privacy URL in the app dashboard (https://developers.facebook.com/terms/); it does not ask for a link in the Instagram bio or on the Page |
| Business verification | Started as soon as messages are wanted | Messages from people with no role on the app need Advanced Access, which needs it |
| AI that reads comments or messages | An API key under the provider's commercial terms, not a consumer plan; the privacy page names the provider first | Platform Terms 5.a.i asks a service provider to agree in writing (https://developers.facebook.com/terms/); our reading, no lawyer has confirmed it |

Steps that worked (6 and 7 December 2026; menu names can change):

1. Instagram: app, Use cases, "Manage messaging & content on Instagram", Customize, API setup with Unified Login, create the configuration, Edit permissions: untick the ads and publishing ones; keep `instagram_basic`, `instagram_manage_comments`, `instagram_manage_messages`, `instagram_manage_insights`.
2. Add the Instagram account as an Instagram Tester (type the handle, then pick the suggestion), accept at instagram.com/accounts/manage_access, Tester Invites, then Generate token.
3. Facebook Page: in the Page use case press Add on `pages_read_engagement`, `pages_read_user_content`, `pages_manage_engagement`, `read_insights`.
4. Business settings, Users, System users, Add (Employee). Add assets: the Page (partial access: community activity, messages and calls, insights) and the app. Without the app the token screen says "No permissions available". Generate token.
5. Business verification: business settings, Security Center, scroll to the bottom, Business Verification, use case "App requires access to permissions on Meta for Developers", Start verification. The email option needs a mailbox on the website's domain.
6. Read what a token holds with Graph `debug_token`, printing the scopes and never the token.

## Google Business Profile

Where: search the business's name on Google while signed in as a manager ("Your business on Google"), or business.google.com. For a local business it is often the biggest source of calls and directions, so it is kept as carefully as the site.

How we change it: through Claude in Chrome, in the owner's signed-in browser, with the owner's yes for each change.

The Business Profile API does not work for a new listing. Google grants it only to a profile verified for 60 days or more. It also needs an application, reviewed in up to 14 days (https://developers.google.com/my-business/content/prereqs, read 9 Dec 2026).

The photo and logo upload box sits in a frame the browser tools cannot reach. Prepare the file, and the owner clicks "Select image". Google reviews every edit: a service area took minutes, and a phone number edit said up to 7 days.

| Setting | Standard | Why |
|---|---|---|
| Managers | The business owner is primary owner; our admin's account is a manager, never the owner | The business keeps control; we keep access |
| Business name | Exactly the real-world name on the signage, nothing added | Google's guidelines; a keyword-stuffed name risks suspension |
| Primary category | The most specific true category (for example "Bakery", not "Shop") | Decides which searches show it |
| Website button | The site's own domain, with a campaign label (`?utm_source=google&utm_medium=organic&utm_campaign=gbp`) | A dead or third-party address loses the click; the label shows these visits in GA4 |
| Phone, address, hours | Identical to the site (same number, same address text, Tuesday-style closures and special hours set) | Name, address and phone that disagree cost local ranking and trust |
| Address lines | No landmark as a second address line; put "near <landmark>" in the description | A landmark line can move the pin, and an address edit can send the listing back to verification (19 December 2026) |
| Accessibility attributes | Yes only for wheelchair or hearing-aid support, never for "has seating" or "has toilets" | Owners often read them as plain amenities |
| Directions target | The site's "Get directions" uses the listing's Place ID (`destination_place_id`) | Lands on the listing, not the building or a namesake |
| Review link | The listing's short link (`g.page/r/<id>`) recorded; the site's rating links to the profile, and `/review` is used only where we ask for a review | One home for the link |
| Products and services | Each points at the site or WhatsApp, never a dead short link | Every tap should reach the business |
| Changes | Only with the owner's yes, recorded in the register's change log | It is the business's public face |
| Service area | The real delivery area, as at most 20 entries; use districts (type "<name> District" in the search) so one entry covers a district's towns and villages; never a whole country | Google caps the list at 20 and wants the whole area within about 2 hours' drive of the business (https://support.google.com/business/answer/9157481, read 9 Dec 2026); a country-wide area tells searchers nothing |
| Logo | The symbol alone, square, about 1080 px, fitting inside a circle | Google shows it round and small beside the name |
| Cover photo | 16:9, 1024 x 576 or larger, text inside the middle 80% | Google crops the edges differently on each surface |
| Photos | Real photos of the place, the team and the work, added as they come; no stock | A listing with photos gets more direction requests and calls; Google prompts for them until there are some |
| Opening date | The year or month the business opened | Shows customers the business is established; empty fields count against "profile strength" |
| Posts | One post a week, scheduled a month ahead, each with a real photo and a Call button; one named owner posts, and nobody else | Keeps the listing active and answers price questions before the call; activity is the weakest of the eight ranking levers below, so it never displaces reviews or citations |
| Reviews | Send recent customers the review link; print its QR code on a card | The main trust signal, and a local ranking factor |
| GA4 link | Made in GA4: Admin, Product links, Google Business Profile links. Needs Editor on the property and Manager on the listing | Listing calls and clicks show in GA4. Until linked, the listing shows a "Create a GA account" card |

### Knowing which customers came from the listing, site or ads

For a business that gets customers by phone, app events miss most of them (an industry pass, 24 December 2026: CallRail puts calls at 60 to 75% of new patients in local health businesses).

| Setting | Standard | Why |
|---|---|---|
| Call tracking number | It forwards to the business and logs caller numbers. Tracking number as the listing's primary phone, the real number as an "additional phone"; the same number on the site and directories. This is a phone edit, which Google can refuse without notice, so plan the fallback first: the tracking number as an additional phone | The real number stays on the listing, so name, address and phone still agree for ranking |
| Call recording | Only with the owner's yes, after the law on consent is checked and callers are told | A recording is personal data |
| Source on chats | Each source gets its own pre-filled WhatsApp first message | The chat itself says where it came from |
| Closing the loop | Once a month, match caller numbers against the business's own bills, on numbers only, under written data-protection terms | Asking "how did you hear of us" is not reliable |
| How many numbers | **open**: one per channel tells them apart by itself; one shared number costs less, and the site's call-tap events then split listing from site | The owner's cost choice |

**Baseline on day one.** Before any work, save to a dated file: the listing's monthly Performance (it reaches back about 6 months), the review count and ages, and a private-search rank (`pws=0`). Search Console starts on the day of verification and rank has no history, so a later before-and-after has nothing to stand on (24 December 2026).

### What moves the local pack, in order

Source: Whitespark's Local Search Ranking Factors survey, 2026 edition (expert votes, not Google's disclosure): https://whitespark.ca/local-search-ranking-factors/ . Google's own three words are relevance, distance and prominence: https://support.google.com/business/answer/7091 .

| Lever | What to do | Can we change it? |
|---|---|---|
| Primary category | The single category that matches the money search ("Dentist" or "Dental clinic"): look at what the top three use for that search, and pick the true one that matches | Yes, the strongest lever |
| Distance to the searcher | Nothing to do: it is the address | No |
| Keywords in the business name | Ranks high in the survey, but Google's rules ban it and it risks suspension; keep the real name and win on the other levers | No, by choice |
| Open at the time of the search | Correct hours, special hours for holidays; longer hours win evening searches | Only the business decides its hours |
| Reviews | Star rating, how many have text, and how recent; ask every finished patient or customer, reply to every review within a few days | Yes: a routine, not a campaign |
| Website | The listing links to the site's own domain; the site says the same name, address and phone and is about this place and these services | Yes |
| Citations | The same name, address and phone on the big directories in the country (in India: Justdial, Practo, Sulekha, Lybrate) | Yes: fix the wrong ones first |
| Activity | Photos and posts added over time; services filled in | Yes |

## SEO and AI search

Start with the check, then fix what it fails. It reads the live site only and needs no key:

`python3 scripts/seo-check.py https://<domain>/ --expect "<words a visitor sees on that page>"`

(the script is in this skill's folder). It checks five things: the words are in the page without JavaScript, nothing says `noindex`, search bots are allowed, the sitemap answers, and a missing page answers 404. A firewall can still block a real bot that `robots.txt` allows, so also read the host's firewall rules. The rows below were researched on 17 to 22 December 2026; each says how strong its evidence is.

| Setting | Standard | Why | Evidence |
|---|---|---|---|
| Baseline first | Before any change, record Search Console numbers and export them; on GA4 read the default "AI Assistant" channel | Search Console keeps 16 months, and a change cannot be judged without a before | Tool facts, official |
| Basics before AI tricks | Do normal SEO. Treat splitting pages into "chunks" and special AI schema as untested | Google says normal SEO is what AI search needs; Microsoft advises snippable sections and schema | Official, and they disagree |
| Search and training bots | Decide them one by one in `robots.txt`; never one rule that blocks every AI bot. OAI-SearchBot and Claude-SearchBot serve search; GPTBot and ClaudeBot collect training data | A blanket block can hide the site from AI answers | OpenAI and Anthropic crawler pages |
| `llms.txt` | Skip it | Google ignores it, and a study of about 300,000 domains found no effect on citations (SE Ranking, 2026) | Measured, correlation |
| Contact details as text | Phone, address and prices are text, never only inside an image | A page a bot cannot read cannot be cited | Reasoned |
| Page shape | The first two lines answer the page's question (price range, speed, what is included); the company story goes last | AI assistants quote passages | Vendor assertion, not measured |
| One page per real buyer question | Write pages for questions customers ask. Never a page for every variation of a search made to chase AI answers | Google calls mass pages made for rankings "scaled content abuse" | Google spam policy |
| Comparison lists | Do not publish a "best X" list that ranks yourself first | In one B2B software study such lists were cited and then lost the recommendation to someone else 69% of the time | One analyst's study |
| Mentions elsewhere | Earn real mentions on the pages AI already cites (directories, news, forums, reviews); never buy or plant them | Mentions track AI Overview visibility more closely than backlinks (0.664 against 0.218, Ahrefs, 75,000 brands) | Correlation; Google says fake mentions do not help |
| One identity everywhere | The same name, address, phone and one-sentence description on the site and every listing | So the mentions read as one business | Reasoned; matches local ranking practice |
| Bing and other maps | Claim Bing Places and Apple Business Connect as well as the Google profile | A 2024 study found ChatGPT mostly uses Bing's index; OpenAI does not name its listing providers | One study |
| Review wording | Ask every customer the same way, and invite them to say what was done and where; no script, no reward | Specific words give an answer something to quote | Vendor assertion |

**Measuring AI answers (monthly).** Write up to 50 real buyer questions. Run each logged out, 3 to 5 times, on each assistant separately, log every cited page, and compare with the first run; answers change between runs. A project with few customers starts smaller and records how many it ran. Also read Bing Webmaster Tools "AI Performance" and Search Console's Generative AI report. (A seller's method; its tool claims were checked on 18 December 2026.)

## Website launch

What every public site of a project ships with, gathered from the first four sites (9 Dec 2026). Before building a new site, check the earlier sites' repos for each row and copy the working version; build fresh only what none has. A site that is missing a row puts it on its to-do list.

| Setting | Standard | Why |
|---|---|---|
| Title and meta description | One description per page, kept in the words file and used for both the search snippet and the share preview | Without it the search engine writes its own line |
| Share preview | `og:title`, `og:description`, `og:url`, a 1200×630 `og:image` and `twitter:card` on every page | Links shared on WhatsApp or social show a card instead of a bare address |
| Icon | A square PNG favicon and apple-touch-icon at a crawlable path, once there is a logo | Search results show it beside the name |
| Structured data | The most specific `LocalBusiness` type, with address, geo, phone, `openingHoursSpecification` and `sameAs`, each only from a real value | Feeds local results; a placeholder value is left out, never shown |
| Hours and "open now" | Hours in one facts file, shown in the business's time zone, phrased positively ("Opens tomorrow at 9 AM", never "Closed now") | Same hours as the Google profile |
| Directions | By the listing's Place ID or exact coordinates, tested in a real browser | Rural addresses geocode to the wrong place |
| Speed and visits | Web Analytics and Speed Insights scripts, plus one test that every built page has exactly one of each | A dashboard switch counts nothing without the tag |
| Security headers | A strict content security policy with no `unsafe-inline`, HSTS, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, `frame-ancestors 'none'` | Cheap protection; the referrer rule limits what leaks to linked sites |
| Caching | Long caching for hashed assets, short with revalidation for pages | Repeat visits on slow data |
| Tap counting | Contact taps counted with the project's own named events; analytics tools named on a privacy page | See the GA4 outbound-clicks lesson below |
| Privacy page | Names every tool that counts or stores, and every cookie | Required before any counting tag ships |
| Social links | Shown only when the account exists; never a dead placeholder | A dead link loses trust |
| Line breaks | Names, units, prices and times never split across lines, by one shared helper and one test | See the design skill's typesetting rules |
| robots.txt and sitemap | Sitemap listed; training crawlers blocked, search crawlers allowed, as the owner chooses | Indexing and the owner's say over training |
| Search Console | Verified by DNS once the site has its own domain; the sitemap submitted | Shows what Google indexed |
| Pre-launch checklist | No-JS and reduced-motion both render, checked at 390 px, every number and link points at the business | Catches a personal number or a dead link before launch |
| Hosting plan | A plan whose terms allow business use | Vercel's free Hobby plan is for "personal or non-commercial use" only (https://vercel.com/legal/terms, section 4, read 9 Dec 2026) |

## Moving a site to its own domain

In order, the first time a project's site gets its own address (9 Dec 2026).

1. Raise the hosting plan with the owner first: a business site on a free personal plan breaks the host's terms (see Hosting plan above).
2. Buy the domain at the host's registrar when it sells that ending, so the host wires DNS itself. Vercel did not sell `.in` on 9 Dec 2026; check with its availability and price API before proposing a name.
3. Attach both forms. Vercel's default serves `www` and sends the bare domain there with a 308; keep that unless the owner wants the reverse. Check `http` goes to `https`.
4. In one reviewed change, move every place the site names its own address: canonical, `og:url`, sitemap, robots.txt, structured data, the post-deploy check's config. Every site lives on its own `.com` address only: once the new domain serves, stop serving the host's default address (such as `<project>.vercel.app`), with no forwarding from it (the owner's standing rule, 13 Dec 2026). Keep the name attached to the project and block it with a firewall rule that denies that host on every path (403); a `vercel.json` host rewrite cannot do it, because Vercel serves real files before rewrites (vercel.com/docs/project-configuration/vercel-json, read 13 Dec 2026), because a removed `.vercel.app` name returns to a shared pool and another team can claim it (Vercel community threads 36016 and 37938, read 13 Dec 2026); a stranger's site on old links is worse than a dead link. The post-deploy check asserts the 403, since the rule lives in the host's settings, not the repo. Private review previews keep their per-deployment host addresses.
5. Check the review previews still sit behind the host's login after a custom domain is attached.
6. Outside the code, in this order: the GA4 web stream URL; PostHog's authorized URLs; the Google Business Profile website, with `?utm_source=google&utm_medium=organic&utm_campaign=gbp`; a Search Console domain property, verified by a DNS TXT record added through the host's DNS; the sitemap submitted there; every social profile's website link.
7. Run the post-deploy check against the new address and record each outside change in the register with its date.

## Vercel Web Analytics and Speed Insights

Where: vercel.com, the project, the Analytics and Speed Insights tabs. Both count without cookies, so they need no consent text beyond one privacy line.

| Setting | Standard | Why |
|---|---|---|
| Web Analytics | On, with the script served from the site's own origin (`/_vercel/insights/script.js`) | A second, cookieless count of visits that does not depend on Google; it also sees visitors who block GA |
| Speed Insights | On (`/_vercel/speed-insights/script.js`) | Real visitors' page speed (Core Web Vitals) on their phones, which the lab tests cannot show |
| Plan limits | Record the plan and its monthly event cap in the register | The free tier stops counting past its cap |
| Privacy page | One line: Vercel counts visits and page speed without cookies | The page names every tool that counts |
| Content security policy | No new host: both scripts are same-origin | A policy change is a security change |

## Supabase (as a source of numbers)

Supabase is a project's database, not a marketing tool, but when the site stores sign-ups, bookings or enquiries it holds the numbers that matter most (real conversions, not taps).

| Setting | Standard | Why |
|---|---|---|
| Region | Recorded in the register (Mumbai, `ap-south-1`, for Indian users unless the owner chooses otherwise) | Data residency and latency |
| Read access for metrics | A read-only role or connector (`?read_only=true`), never the service key | A dashboard must not be able to write |
| What is counted | Named conversion rows (for example a booking) counted by day, so any window adds up | Matches GA4 and PostHog windows |
| Personal data | Counts only; no names, phones or messages leave the database for reporting | DPDP and the customers' trust |

## Other tools (stubs, so the next project knows they exist)

Each stub names what to read and the register block to fill. None has a verified standard yet; the first project to read one writes the standard row from what it found.

| Tool | What to record | Known so far |
|---|---|---|
| Resend (email) | sending domain, verified records, webhook, suppression and unsubscribe behaviour | Used for the lifecycle emails; settings not yet read into the register |
| Campaign labels (UTM) | see the rule below | Standard since 13 Dec 2026 |
| Instagram and Facebook insights | account type, which page is linked | Instagram linked to the ad account in one project; insights not read |

**Campaign labels (UTM), the rule (13 Dec 2026).** Every link we place on a profile we control carries `utm_source` = the platform (`google`, `instagram`, `youtube`, `facebook`), `utm_medium` = `organic` for the Google listing and `social` for social profiles, and `utm_campaign` = the place on that platform (`gbp`, `bio`, `channel`, `page`). Example: `https://example.com/?utm_source=instagram&utm_medium=social&utm_campaign=bio`. Without it, visits from in-app browsers (Instagram, Facebook) land in GA4 as Direct; in one project 94% of visits were Direct before the labels. Directory listings keep the plain address, the same on every directory, because consistency matters more there and the referrer already names the site.

**Social insights, when to connect them (13 Dec 2026).** Measure social first through the labelled bio links in GA4, which counts the bookings each platform sends. Connect Meta Business Suite or YouTube Studio for reach and likes only when the team itself posts or advertises there; social signals rank near the bottom of local search factors (Whitespark 2026), so those numbers do not move the local pack.

## Replies to people (every surface)

| Setting | Standard | Why |
|---|---|---|
| Surfaces | List every place a person can write to the project: social comments, mentions and tags, ad comments, direct messages, the site's own board, video comments, each mailbox, map reviews, WhatsApp | A surface nobody listed goes unanswered |
| Approval | Software drafts, a person approves or asks for changes, until the owner says otherwise | A public reply is the business talking |
| Limits | A per-person limit on each surface, approved by the owner and kept in the project's config; none on a complaints mailbox | A cap must never make a legal complaint go unanswered |
| Voice and facts | One file in the project's repo holds the voice and the facts rule, read by every surface | Two copies drift |
| Privacy | The privacy page says who reads each surface's words before any software reads them | The writer was told something else otherwise |
| Map reviews (health and other regulated work) | A few fixed templates (kind words, stars only, mixed, unhappy), with the reviewer's first name swapped in. Never confirm someone is a client or patient, never name a treatment, a date or a staff member, and never use a claim word the profession's rules ban. Mixed and unhappy reviews get the business's phone or WhatsApp, not an argument | A public reply that confirms a patient breaks confidentiality, and one with a banned claim word breaks the advertising rules |
| Asking for reviews | One printed card with a QR code for the listing's own review link (`https://search.google.com/local/writereview?placeid=<place id>`), shown to every customer the same way. No gifts, no discounts, and no asking only the happy ones. Decode the QR code back from the final image before it is printed | Google removes reviews gathered by selective asking or rewards (fake-engagement policy); a mistyped code prints a dead card |

## Weekly review (every project, every week)

Each project's admin keeps a checklist file next to its register and runs it on a fixed weekday (owner's rule, 13 Dec 2026: the review covers admin work, not only numbers). The admin work comes first: reply to new reviews with the approved templates, fix the business's own replies that break the rules, keep at least four posts scheduled ahead, clear pending listing edits and notices, chase directory and social-link fixes, check indexing against the sitemap, and check the site is up. The numbers come after, each week against the week before: listing calls, directions and website clicks, GA4 key events by source, search clicks and position, and a neutral rank check. Two more parts of each run (14 Dec 2026): reload the reviews page and confirm each reply saved before counting it done, and add the business's own tally of how new customers found it, because GA4 cannot see calls and walk-ins. The rank check includes the smallest place the business is in (village or sector) as well as the nearest town. The checklist also covers, each week: who has access to the listing (People and access), the real status of any stuck listing edit, competitors' review counts in a private search, and what the owner's side still owes. Record each run as a dated line in the checklist file. A session's own timer dies when the session restarts, so a restarted admin reads that list and runs any missed week first.

When the project makes videos, each run includes the full search in the `video-content-pipeline` skill: five agents, each on its own area, then checked, scored and sorted ideas (owner's rule, 26 Dec 2026). A session timer also expires after 30 days, and the timer list shows no expiry date, so write down the day it was made and make a new one once it is 14 days old.

## What we have learned about each tool

- **Vercel Speed Insights (9 Dec 2026).** On a plain HTML site every visit lands under route "Unknown" until the script tag carries `data-route` with the page's path. The script skips headless and automated browsers, so a small sample is real visitors, not tests. On the free plan the dashboard shows only the overall score; the per-metric breakdown needs a paid add-on, so measure causes in a throttled lab run instead.
- **Vercel request logs (9 Dec 2026).** On the free plan the API returns about the last 3 hours; a 24-hour window answers `plan_upgrade_required`. A post-deploy check reads a window that fits the plan, set in its config.
- **Layout shift from web fonts (9 Dec 2026).** When a web font replaces a fallback of a different width, short rows (two buttons side by side) can re-wrap and push the page down, scoring "poor" at some phone widths only. Measure at several widths around 360 to 480 px, and fix with a size-adjusted fallback `@font-face`.
- **Serverless Python endpoints (9 Dec 2026).** A handler that defines only POST answers GET with 501. Answer unsupported methods with 405 and test it in the post-deploy check.
- **Google Business Profile service area (9 Dec 2026).** The list holds at most 20 places. The search offers districts ("Hisar District"), and a district covers its towns, so 19 entries covered a 125 km delivery area of 24 towns. Measure each place's distance from the listing's pin with public geocoding, not from memory, and say whether the limit is by road or straight line; the two differ.
- **Google Business Profile review link (9 Dec 2026).** "Ask for reviews" gives a `g.page/r/<id>/review` link and a QR code. Check the link belongs to the right listing before sending it out: it redirects to Google's write-review page with the listing's place ID.
- **A shared business name (9 Dec 2026).** Another company with the same name can fill the first search results, even with a verified listing. Photos, reviews and the website link set the listing apart, and links we share should be the listing's own, not "search for our name".
- **Logo files from a design tool (9 Dec 2026).** A logo PDF can be one picture per page, holding no drawing a site can use. Ask the designer for SVG. Otherwise rebuild the mark from its font and shapes, and prove the match with a pixel overlay.
- **Vercel access tokens (9 Dec 2026).** A token made with a team as its scope deploys, but Vercel answers "User not found" for its owner, and the CLI refuses it for `vercel logs` and `whoami`. A script that reads request logs needs a token scoped to the account. Check a new token with `GET https://api.vercel.com/v2/user`: it must name the account.
- **Vercel runtime logs by API (9 Dec 2026).** `/v1/projects/<id>/deployments/<id>/runtime-logs` is a live tail, not history: it shows only what happens while it is connected. It holds function lines only, not static pages, and the status code is -1 (it appears only inside the message text). To count server errors since a deploy, use `vercel logs requests`, which keeps history and has `httpStatus`.
- **GA4 "no data received" banner (9 Dec 2026).** It can stay up to 48 hours after the tag goes live. Prove the tag fires by watching a real browser send `g/collect` hits and by checking the Realtime report, rather than waiting for the banner.
- **Local ranking (10 Dec 2026).** A rival with the same rating and review count can still outrank a listing through its primary category, its distance from the searcher, or keywords in its name. So before changing anything, compare the top results for the money search: category, hours, review count, and whether the website link works.
- **Directories (10 Dec 2026).** Old directory pages (Justdial and similar) can carry a different address spelling, such as "Sector 70a" against "Sector 70", or a dead website. Search the business name, list every directory that shows, and fix them to match the listing.
- **Google Business Profile services (10 Dec 2026).** A listing can hold dozens of keyword-stuffed services ("Best X near me in <city>"), added by whoever ran it before. The editor lets you delete them only one at a time, and its panel is a frame that page-reading tools and scripts can't open. Read each row by screenshot and zoom before deleting it. Keep the real service names, rewrite descriptions that make promises, and check the business's own service list before you delete anything that sounds like a claim.
- **Google Business Profile categories (10 Dec 2026).** Before you remove a category, look for the owner's earlier word on it: an owner's "don't remove" outlives a later tidy-up. Adding one back showed as pending, and in this case it appeared in about 10 minutes.
- **Google Business Profile chat link (2 Jan 2027).** A WhatsApp chat link (`wa.me/<number>`) added while the listing had no approved phone number was marked "Not approved" under the deceptive-content policy. A week later Google removed it ("Your messaging options were updated by Google"). Get the phone number approved first, then add the chat link with the same number. A pending edit that says "taking longer than expected" can stay that way for weeks.
- **Google Business Profile phone (10 Dec 2026).** A phone number can sit "pending" for up to seven days from an edit made elsewhere, so there may be nothing to accept. Check that the number belongs to the business before calling it a stray.
- **Google Business Profile posts (10 Dec 2026).** Read every existing post before writing a new one. Others with access may keep posting text that breaks the trade's advertising rules, and one post had a pasted email page, the owner's address included. Deleting old posts fixes nothing while that poster keeps going, so agree who posts first.
- **Google Business Profile photo upload (10 Dec 2026).** The upload box sits in a frame that browser tools can't reach. Put the files in one folder, numbered in upload order, and give the owner one short sitting. Crop the cover to 16:9 with the sign inside the middle 80%, and choose the logo as the mark alone on a square.
- **Google Business Profile posts, full clean-up (10 Dec 2026).** Read each post's full text, not the three-line preview: of 147 posts, 115 broke the trade's claim rules, most only in hashtags at the end (#bestdentistnearme in 38). Plan for that scale and tell the owner the count before deleting, because deleted posts cannot be restored. Posts can now be scheduled weeks ahead from the owner panel.
- **Google Business Profile photo grid (10 Dec 2026).** Number photos from the owner's "Photos and videos" grid on google.com; "View all photos" opens google.co.in, where the browser session could not act. Deleting one shifts every later number, so re-read the grid before each batch, and keep the copy with more views when two match.
- **Search Console sitemap in a Domain property (10 Dec 2026).** Typing `sitemap.xml` gives "Invalid sitemap address"; the full `https://<domain>/sitemap.xml` works.
- **A brand-new domain in search (10 Dec 2026).** Google indexed the home page within a day of the domain going live, but a search for the domain itself still showed the business's Instagram and directory pages first. Google's AI summary took the address from those pages, old shop number and all. Fix the social bios and directories first, and list the profiles in the site's `sameAs`.
- **Public deletions done by another session (10 Dec 2026).** A working session may refuse a yes passed on by a coordinator for public, irreversible actions. Ask the owner to type the yes in the session that will act, or let the session that holds the yes do it; never both at once.
Add a line here the day you learn something, with the date and no project name. A lesson that is only in a chat is lost.

- **GA4 (6 Dec 2026).** The connector reads the property basics, key events and reports only. Filters, retention, Google signals, ads personalisation, enhanced measurement and consent settings need a screenshot from the owner. The admin page opens under whichever Google account Chrome picks first; the owner's own screenshots carried `authuser=2`, so a tool-opened tab landed in a different account.
- **GA4 filters (6 Dec 2026).** A filter in Testing excludes nothing; a new property's Internal traffic filter starts in Testing. Developer traffic is the one that works without an IP address.
- **PostHog (6 Dec 2026).** `project-get` shows IP discard, autocapture, recording, heatmaps, web vitals and dead clicks, but not the person-profiles setting. A project that sends only server-side tap events has no page views in PostHog. Whether a project's region can be changed later is not verified; check PostHog's documentation before promising either way.
- **Search Console (6 Dec 2026).** Google leaves out rare searches, so the listed searches never add up to the total. The dashboard's query pool was picked by clicks, so searches with many views and no clicks never entered; rank by views (impressions).
- **YouTube (6 Dec 2026).** Analytics history begins when the owner's consent is given, so a time window longer than that holds the same days as a shorter one; the panel must say so. Per-video daily reads were assumed refused in the code and are being verified against Google's own reference.
- **Meta (6 Dec 2026).** An ad account can exist with no owning business, no pixel and no payment method; check the three before any ad work. Page access and Instagram linking show in the ads connector read-only.
- **Dashboards (6 Dec 2026).** Every panel follows the time window or says why it cannot. A page that mixes fixed and windowed panels without saying so reads as a bug to a first-time reader.
- **Vercel and Supabase (6 Dec 2026).** A script switched on in the Vercel dashboard counts nothing until the site ships its script tag; one project lost two days that way, so a test must assert the tag is present. A metrics job running on GitHub Actions cannot use Supabase's direct host on the free plan (IPv6 only); it reads through the session pooler on port 5432 with a read-only login. A field-vitals beacon of our own is optional when Speed Insights is on, and adds a privacy-policy change.
- **Meta app and verification (6 and 7 Dec 2026).** A custom login configuration offered only `business_management` and `pages_show_list`, with no comment permissions, so use the steps in the Meta developer app section. The app-managed system user made by the Instagram route did not show in the System users list, so the Page token got its own system user. A domain with no mail server cannot take the verification email code. After submitting, Meta's screen said about 2 business days.
- **Meta (7 Dec 2026).** Business verification came back within a day although the screen said about 2 business days; the email goes to the business's admin mailbox. The app's privacy URL can be read back with Graph `GET /app?fields=privacy_policy_url`, printing no token.
- **AI drafting cost (7 Dec 2026).** A Claude Max plan includes a monthly API credit, claimed by linking a Console organisation. It pays for direct API calls and the Agent SDK, not interactive Claude Code, so a drafting job calls the API itself (https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans). Check what a plan includes before quoting a cost.
- **Mailboxes (7 Dec 2026).** A Gmail connector holds one account. Other project mailboxes were read and answered through the signed-in browser; read the Sent view or the thread before calling a message unanswered, and check spam.
- **Instagram comment likes (8 Dec 2026).** A system user's key could not be given `instagram_manage_engagement`. The Graph API Explorer, signed in as the app admin, offered it as a user key; extend that key in the token debugger and keep it apart from the other keys.
- **Razorpay Payment Page (8 Dec 2026).** Publishing needs a support phone number, shown publicly. A long description is cut behind "Show More", so a no-refund line goes near the top and is checked on the published page.
- **Google Meet for a paid session (8 Dec 2026).** A personal account's meeting set to Trusted makes every guest with only the link ask to join. Turn on Host management, then switch off others' screen, microphone and video, and turn off third-party apps collecting audio and video.
- **GA4 outbound clicks (8 Dec 2026).** This event sends the full link address. When a WhatsApp link carries text a visitor typed, turn it off and count taps with the project's own event.
- **PostHog settings pages (8 Dec 2026).** Autocapture, web vitals and dead clicks share the Autocapture page (`/settings/project-autocapture`). IP discard is on `/settings/project-privacy`.
- **Google Business Profile map pin (8 Dec 2026).** Google can place a rural address in the wrong village. Before confirming, compare the pin with a neighbouring business and drag it if needed. Test the site's directions link too, because the same address text can go to the same wrong place.
- **Directions by name go to a namesake on phones (11 Dec 2026).** A directions link that carries only the name and address opened the right listing in a desktop browser, but the phone's Maps app routed to a similarly named shop nearby. Adding `destination_place_id` fixed it. Test the link in the phone's Maps app, because a desktop browser can hide this.
- **Vercel's first deployment (9 Dec 2026).** A project's first deployment always goes to Production, even when asked for a preview. A test or probe deploy then sits on the public address until the real one replaces it, so make the first deploy the real, checked site. A plain `vercel deploy` makes a preview after that; a production deploy needs `--prod`.
- **Vercel Hobby plan (9 Dec 2026).** Its terms allow only personal or non-commercial use; Pro is $20 a month (https://vercel.com/pricing, read 9 Dec 2026). Settle the plan with the owner before a business site launches.
- **Meta app access level (9 Dec 2026).** In the use-case dashboard, App Review is missing from the menu until the app is a Tech Provider. Read the level under Use cases, Customize, then the "Permissions and features" tab. "Ready for testing" means Standard access, not approved. Roles are under App roles, Roles. The "Edit permissions" box on the API setup tab only changes what the configuration requests, so close it without saving.
- **Meta conversations (9 Dec 2026).** Reading chats with people who hold no role on the app needs Advanced Access; Standard features work only for role holders (Meta's Conversations API and access-levels pages). A key can still list conversation ids and times. So a working list does not prove the message text is readable: read the primary page before promising a DM tool.
- **Instagram inbox (9 Dec 2026).** A professional account sorts chats into Primary, General and Requests, and only Primary notifies. The message-requests setting has no route to General, so a request can sit unseen for days; one sat 6. Check the Requests tab daily until a tool reads DMs.
- **Instagram action button (9 Dec 2026).** A business profile can show one partner-supplied button, such as Book now. Remove it on the phone: Edit profile, Public business information, Action buttons, Active on profile, Remove action button. Web settings have no such option, and one account showed none on the phone either.
- **Checking how a feature works (9 Dec 2026).** Never state a feature's behaviour from a search summary; one cited a help article about a different feature. Open the primary help page in the browser, because help pages that render by script return empty text to a plain fetch.
- **GA4 key events (13 Dec 2026).** A Viewer cannot create events; ask the owner for Editor. For an event that already fires, the star beside it on the Recent events tab marks it. An event that has not fired yet is not on that tab, so create it under Admin, Data display, Events, Create event, "Create with code", type the exact event name, switch on "Mark as key event", pick "Don't set a default key event value", Create. Events the site already sends then show stream activity at once. The first visit to Admin for a new user opens an email-preferences box; "Uncheck all and save" is the private choice.
- **Google Business Profile shop-front photo (13 Dec 2026).** Profile strength kept asking for a shop-front photo although exterior photos were already uploaded. It counted only a photo uploaded through its own prompt (Profile strength, Complete info, Add a shop front photo). Browser tools cannot reach that upload frame, so the owner does it.
- **Directories (13 Dec 2026).** Owners get offers from many small directories. Free listings are fine, but ten listings with exactly the same name, address, phone and website beat thirty with small differences. Hand the owner one copy-paste block of those four lines, and no paid plan without the owner's yes. Fix the directories that rank on the business's own search page first.
- **GA4 key events, removing (13 Dec 2026).** A key event has no Delete. Use its three-dot menu, Unmark as key event, then read the result back through the connector's `list_key_events`. "Create without code" builds a new event from an old one; it is not the way to mark an existing event.
- **GA4 data filters (13 Dec 2026).** A filter can show Active while "Define internal traffic" reads "No rules yet", and then it hides nothing. Read the rule list, not only the filter state. The rules now open in a Tag Manager side panel from the stream's Configure tag settings, under Settings. Test a filter with one visit to a distinctive page, then read the realtime report: the page must not appear.
- **Search clicks stay low (13 Dec 2026).** Read Search Console's Page indexing counts first. One site had 7 of 71 pages indexed, while its old-address redirects were already fine.
- **Owner clicks (13 Dec 2026).** When a connector is read-only, Search Console and GA4 edits are the owner's clicks. Give one screen at a time, and ask for a screenshot after each save.
- **Google Business Profile products (13 Dec 2026).** Each product has an optional "Product landing page URL". Point it at the matching page on the site, with `utm_campaign=gbp_product`, so a tap on a product lands on the right page and shows in GA4. An edited product moves to the top of the list and shows Pending until Google approves the change.
- **Google Business Profile "Products and services" line (13 Dec 2026).** The listing card showed "Products and services: <short link>" although no product, service or booking field held that link. Google builds the line itself, and the owner's edit screens cannot change it. Check every product, the services and the bookings before you promise a fix.
- **Search Console indexing requests (13 Dec 2026).** "Request indexing" has a daily quota that can run out: on one property it said "Quota exceeded, try tomorrow" after 1 new page, while another property took 10 requests in one sitting the same day. The quota is shared by everyone working on the property, so earlier requests that day count. Request the most important page first, resubmit the sitemap (no such quota) for the rest, and retry the others the next day.
- **Review replies (13 Dec 2026).** An owner's earlier replies can break the rules the templates follow, for example naming a dentist or using a banned claim word. Read the replied tab as well as the unreplied one, and bring any reply that needs fixing to the owner before editing it.
- **Search Console indexing quota reset (14 Dec 2026).** On one property, "Request indexing" was refused with "Quota exceeded" at 10:17 India time, on the first request of that India day. At 13:47 India time, after midnight US Pacific (13:30 India time in winter), the same three addresses were accepted. Treat the button's daily quota as resetting at midnight Pacific, and in time zones ahead of it, schedule the retry for after that hour.
- **Google Business Profile review replies (14 Dec 2026).** In Business Profile Manager's Reviews page, the first reply posted and showed at once. The next replies, posted from the same view without a reload, showed nothing, and a reload proved some saved and some had not. Post one reply per page load: reload, open Reply, type, Post, reload, and read the owner reply under the review before moving on. The Reviews page mixes every listing the account manages; check the business name above each review.
- **Google Business Profile Performance (14 Dec 2026).** Open it from a Google search for "my business", then View profile and Performance. The panel is a frame that page-text tools can't read (a script can, see 24 December), so read each tab (Overview, Calls, Directions, Website clicks) by screenshot and zoom. Under about 50 searches, Google shows "<50" and no search terms. Its date picker starts at whole months, so a new listing's numbers all date from its first day.
- **Google Business Profile categories (14 Dec 2026).** The category list differs by country. In India, a plain "Furniture store" was not offered; "Home Furniture Shop" was the closest true one. Type a short stem ("Furniture") and scroll every suggestion before you choose, and check the saved value, because a click can land on the row below. Services offer Google's own chips for the category plus custom lines of up to 120 characters; services said up to a day to review, a category about 10 minutes.
- **GA4 and the listing's campaign label (14 Dec 2026).** With `utm_source=google&utm_medium=organic&utm_campaign=gbp`, listing visits show as google / organic by source. Read the Session campaign dimension, which shows them as "gbp".
- **GA4 cities (14 Dec 2026).** Before calling a big city share your own testing, check the public IP city of the machine that ran the checks (for example `ipinfo.io`). In one property most users came from a town near the business while the checks ran from another state, so they were real visitors. Haarlem, Paris and Council Bluffs users are usually crawlers in data centres.
- **Village-level search and AI answers (14 Dec 2026).** For "furniture shop <village> <town>", Google's AI answer named two village shops and cited Justdial for both. The business's own site ranked third on the web results, while its listing missed the map. A free directory listing with the same name, address and phone is the route into those answers. The map for "<product> near <town>" favours shops in the town centre, so a business outside town needs more reviews and photos than its rivals.
- **Google Business Profile edits that look stuck (14 Dec 2026).** The edit panel showed a name change and a second phone number as "Your edit is taking longer than expected", four days after they were made. Contact support > "Edit your business information" listed both as Rejected ("Google rejects edits if it can't confirm their accuracy"). Read that tool rather than waiting. The appeal form asks for a business registration, licence or tax certificate plus a utility bill showing the same name and address, so ask the business for both before you start.
- **Google Business Profile tips are generic (14 Dec 2026).** The "Add interior photo" tip showed on a listing that already had reception and treatment-room photos. Open the photos panel before you pass a tip to the owner as a gap.
- **Google Business Profile social profiles (14 Dec 2026).** The Social profiles field (Edit profile > Contact) takes the profile's own address, for example a YouTube channel address, not a tagged link to the site. Google may also add a profile there itself ("updated by Google").
- **GA4 bot traffic (14 Dec 2026).** In one new property's first week, about 60 of 91 users came from data-centre cities (Ashburn, Boardman, Council Bluffs) and Warsaw, while 14 were in the home country. Report weekly visitors for the business's own country only, and say so in the note.
- **GA4 key events count from the day they are marked (14 Dec 2026).** The home card showed 0 key events for the week, although the tap events had fired 22 times in 28 days before they were marked. Read the Events report for the raw counts until a full week has passed since marking.
- **Agency ranking reports (14 Dec 2026).** One agency's monthly reports tracked six searches, four containing "best", and asked the owner to "clear your browsing history" before checking. Check rankings in a private window or with `pws=0` on the searches customers actually use, and compare calls by month in the listing's Performance tab, not the agency's keyword table.
- **Who can edit the listing (14 Dec 2026).** Read People and access before changing anything, and ask the owner about every manager you can't place. Two parties editing one listing make every result unreadable.
- **Google Business Profile drops a social profile it can't confirm (19 Dec 2026).** A YouTube channel added to Social profiles showed "pending" for days, then the field showed "Your social media profile was updated by Google" with the channel gone. Re-adding the same address is likely to be removed again. First put the website link on the channel's own About page, so the two point at each other, then add it once more and read the field a week later.
- **Old review replies need a backlog read, not only new ones (19 Dec 2026).** A keyword scan of a listing's latest 100 owner replies found about 4 in 10 naming the patient's treatment or using claim words (painless, best, trusted). Scan the whole Replied list once, keep the count, and rewrite about 10 a week to a short template, reading each back after a page reload, so the public listing doesn't change all at once.
- **Listing post photos (19 Dec 2026).** The post form's "Select images" opens the operating system's file picker, which an agent can't drive. Fetch the photo from the business's own site in the page and set it on the form's file input by script; the post then shows the photo as usual.
- **Google Business Profile address line (19 Dec 2026).** A landmark added as address line 2 showed "Address can't be found, adjust the pin" and re-centred the map. Cancel without saving, then check that the address and pin are unchanged.
- **Google Business Profile attributes (19 Dec 2026).** "Gender-neutral toilets" was the only toilet item, so separate toilets are No. In India, Payments offered cards and card brands only, with no UPI or cash. Some answers went live at once; description, payments and amenities showed pending for up to 10 minutes. The Chat field takes a plain `https://wa.me/<number>` link.
- **Google Business Profile phone rejected (19 Dec 2026).** While a phone edit sat "Rejected", the public listing showed no number at all. The support tool's edit list showed the real status. India's phone appeal asked for no document: earlier request (yes or no), whether you are the official representative, agreement to the guidelines, name and email. The owner submits it; record the case ID.
- **IndiaMART seller panel (19 Dec 2026).** Each product category has required specs, and Save is refused with "Missing Specification!" until they are filled. Every spec has an "Other" free-text option; for made-to-order goods write "As per customer choice". A product with one photo and no price stays "Low Score"; if the business shows no public price, accept that and add photos. The business-type label is locked "As per GST record". Social links are an OAuth sign-in the owner does. The Employees dropdown saves on change; reload to confirm. Stay on the free tier; a paid plan, add-on or bank details need the owner's yes.
- **Search Console URL inspection (19 Dec 2026).** A built `inspect?resource_id=...&id=<url>` link returned a 404. Open the property's overview and type the address into "Inspect any URL".
- **Google Business Profile profile strength, photos only (19 Dec 2026).** With every text field filled, the checklist asked only for a shop-front photo and business photos, which the owner uploads.
- **Identical reviews (19 Dec 2026).** Two customers posted the same text because ready-made wording had been handed out. Stop handing out wording: identical reviews risk Google's fake-engagement filter. Reply to one, ask the other reviewer to remove or rewrite theirs, and do not report it while that is pending.
- **Reading the Performance panel by script (24 Dec 2026).** Correction to the 14 December line: page-text tools can't read it, but JavaScript can, because the frame is same-origin. Strip links and the characters `? & =` from what you return, or the browser tool blocks the output. Each tab reads as month and count. It is monthly only, and the current month is partial, so compare full months.
- **Counting new reviews per week (24 Dec 2026).** Open the panel with "Read reviews"; changing the address after `#` did not switch it. Dates are relative ("7 weeks ago"), so bucket them by the date that follows each review's star element, which skips the owner-reply dates. The total can fall (377 to 376 in five days) because Google removes reviews, so never hard-code it on a site.
- **Search Console by server and by web page can disagree (26 Dec 2026).** For one property and the same 28 days, the server showed more than twice the views of the Performance page. The cause is not confirmed. One known difference: Google's API leaves out unsettled days unless asked, but the community server asks for them by default, so set `GSC_DATA_STATE=final`. Beside every number, write its source and the last settled date, and never compare a server number with a page number.
- **Google Business Profile phone edits can be refused without notice (26 Dec 2026).** On one listing, an edit that swapped the primary and additional numbers sat pending for about two weeks, then showed under "NOT APPROVED" with the banner "Content that violates our policies". The old order stayed live, and no email or notification said so. While a phone edit is pending, read the CURRENT and NOT APPROVED blocks in Edit profile > Contact every week.
- **Instagram web comments (28 Dec 2026).** Enter posts the comment at once. Shift+Enter adds a line break, so a list of links goes one per line that way. Never swap line breaks for separators such as "|": the comment posted as one unreadable run. Read the posted comment back on the page before you report it.
- **Instagram desktop sharing (28 Dec 2026).** The share button on a reel opens only a direct-message box. "Add to story" exists only in the phone app, so a story that links to a reel is the owner's tap on the phone.
- **Instagram web upload (28 Dec 2026).** Sharing a reel sat on a spinner for over a minute while its tab was in the background. Open the profile in a fresh tab to see whether the reel posted, rather than waiting on the spinner.
- **YouTube Studio upload form (28 Dec 2026).** Typing "#" in the title opens a hashtag dropdown that swallowed the next typed text into the title. Type the title without hashtags and put them at the end of the description. The title and description are editable boxes that form-filling tools can't set: click, then type. The "altered or synthetic content" question must be answered before Next.
- **Links in a post or comment (28 Dec 2026).** Fetch every link with `curl -L -o /dev/null -w '%{http_code}'` before posting. One remembered page address returned 404; the site's own navigation held the right one.
