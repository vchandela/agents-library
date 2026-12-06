# The standard: what each setting should be

Written 6 December 2026 from the first two projects. A setting marked **open** needs the owner's decision; until then both values are allowed and the register records which each project has.

## Contents

- How each tool is read
- Google Analytics 4
- Google Search Console
- PostHog
- YouTube
- Meta Business Suite and ads

## How each tool is read

| Tool | Read with a connector | Needs a screenshot from the owner |
|---|---|---|
| GA4 | property name, time zone, currency, key events, custom dimensions, reports | data filters, retention, Google signals, ads personalisation, enhanced measurement, consent settings |
| Search Console | reports and sitemaps through the project's own metrics reader | ownership, users, settings pages |
| PostHog | the whole project record (`project-get`): IP discard, autocapture, recording, heatmaps, web vitals, dead clicks | person profiles setting |
| YouTube | channel and video reports through the project's metrics reader | channel and Studio settings |
| Meta | ad accounts, linked Instagram accounts, pages, datasets (read-only tools) | Business Suite settings, privacy and consent pages |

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
| Ads personalisation | Data collection, advanced settings | **open**: on in all regions is the default | Inert with signals off and no ads link, but a product whose students may be under 18 needs the owner's decision |
| Enhanced measurement | Data streams, the web stream, gear | Page views, scrolls, outbound clicks, site search, video engagement, file downloads on; form interactions off | Form events are noisy; every other event costs nothing |
| Consent and cookies | the project's privacy page and code | Matches what the register says the tag does | A cookie the privacy page does not name is a legal defect |

## Google Search Console

| Setting | Standard | Why |
|---|---|---|
| Property type | Domain property, verified by DNS | Covers every subdomain and protocol |
| Sitemap | Submitted and read without errors | Indexing coverage |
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
| Region | EU for a project with EU or Indian student data unless the owner chooses otherwise | **open**; record the project's choice |

## YouTube

| Setting | Standard | Why |
|---|---|---|
| Reads | Only after the channel owner's consent, with the consent date written in the register | The dashboard counts from that day |
| Reporting | By day, so any window can be added up | A panel that cannot follow the time window is a defect |

## Meta Business Suite and ads

| Setting | Standard | Why |
|---|---|---|
| Ad account | One per project, currency and time zone of the project | Spend and results read in one unit |
| Business ownership | The account sits under a business that the owner controls (an account with no owning business is a gap to close) | Access survives a login change |
| Payment method | Added only when the owner approves the first spend | No spend without a yes |
| Linked Instagram account and Facebook page | Linked to the ad account; the page has accepted the lead ads terms if lead ads are used | Ads and boosts need both |
| Dataset (pixel) | Created only with the privacy page's consent behaviour decided first | A pixel is another processor |
| Campaigns | Created and edited only with the owner's yes | Spend is money |
