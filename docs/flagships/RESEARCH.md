# AerospaceQuant evidence and opportunities

Audit on December 14, 2026. Recheck moving counts before implementation. [Roadmap](README.md) · [First build](LAUNCHES.md)

## The most useful first question

“Is the industry launching more often, or is one provider moving the headline?” Open the [comparison](report.html) and exclude SpaceX in both years. The sign flips. This gives the newsroom a reproducible follow-up to a milestone story and a reader a reason to check again next month.

|Jan 1 through Nov 30 UTC|2025|2026|Difference|
|---|---:|---:|---:|
|Orbital attempts|284|281|−3|
|Successes|277|273|−4|
|Failures|7|8|+1|
|Success share|97.5%|97.2%|−0.3 pp|
|SpaceX attempts|152|130|−22|
|Other providers|132|151|+19|
|Rocket Lab, included in other providers|15|20|+5|

Other providers grew 14.4% in aggregate. The decomposition accounts for the change in volume. It cannot explain the cause or establish demand, payload mass, profitability or future reliability.

## Reproducible sample

[Launch Library 2 API](https://ll.thespacedevs.com/docs) previous launches, version 2.3.0. [Capture script](capture.py) made three requests per year, ordered by NET, excluding suborbital rows, with Jan 1 inclusive and Dec 1 exclusive. [Prior](prior.json) and [current](history.json) contain exact queries and reduced records. Keep them frozen. Each day comes from the source NET field. Geography comes from the launch location, independent of provider headquarters. Provider names are as supplied. No December data in either window.

565 unique source IDs, 30 provider names, 13 launch geographies. API totals and consecutive annual attempt ordinals reconcile within each period. Every outcome in this sample was success or failure. This checks internal consistency only. A source revision could change history. The sample lacks vehicle, site, precise timing and revision fields needed for production. See [provider access terms and rate limits](https://thespacedevs.com/llapi) before planning refreshes or redistribution. Budget across all consumers of the same quota.

## Existing assets and gaps

Local inventory at review: 54 news entries, six guides, eight calculator routes, 14 vehicle and 12 issuer profiles. All 26 profiles were held out of indexing pending deeper work. The separate evergreen queue already covers those upgrades. Public spot checks returned 200 for /, /launches/, /satellites/, /defense/, /vehicles/ and /news-sitemap.xml. The annual /launches/2026/ route returned 404.

- **Launches.** The Dec 13 12:26:02 UTC snapshot shows 20 upcoming and 15 recent entries. The upstream counts of 473 scheduled and 7,688 historical entries do not describe the 35 local rows. In scripts/fetch_data.py the v2.2 request limits are 30 upcoming and 15 previous. Provider and orbit counts combine slices. Missing orbit can default to LEO. Neither ranking can support an annual claim.
- **Timing.** src/pages/index.astro compares NET to fetch time. src/pages/launches/index.astro filters on status. Two upcoming Go rows had elapsed NETs by Dec 14 noon UTC. The snapshot cannot tell us whether they flew. An in-flight item can also enter completed coverage. A0 addresses these issues together.
- **Companies.** The Dec 13 snapshot covers 12 annual financial records with roughly $444.2B combined revenue across different fiscal periods. Avoid presenting that as a same-year industry total. The evergreen log flags L3Harris FY2025 revenue. [SEC submissions and company facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) support issuer matching and standardized measures. Read original disclosures for backlog definitions and guidance.
- **Public spending.** Validate the reporting window against [USAspending source documentation](https://www.usaspending.gov/data/data-sources-download.pdf#page=11) and actual release coverage. Treat the roughly 90-day delay in the local plan as a working assumption. Preserve vintage dates. The blocked announcements feed stays out.
- **Stations.** The Dec 12 file contains 17 objects. The page can substitute the first or second row if a name match fails. A missing station should yield an unavailable state. Label each static sample with its epoch and refresh time.
- **Discovery.** The latest-50 news feed included Dec 11 material on Dec 14. Queue an independent newsroom fix using [Google's news sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/news-sitemap). Use the two-day publication window on regeneration, test a quiet weekend and retain older canonical URLs in the ordinary sitemap. This observation does not diagnose search performance.

## Market tests

[RocketLaunch.Live's delay statistics](https://rocket03.rocketlaunch.live/scrub-statistics) illustrate interest in schedule changes. Test whether readers save the history of a single civilian mission. [BryceTech's briefings](https://brycetech.com/briefing) illustrate the value of recurring market comparisons. Test whether users reopen a filtered view after a monthly update. These precedents support trying the formats. They do not establish acquisition costs or revenue.

Use the [existing competitive brief](../../pipeline/CATEGORY_KING.md) to review SpaceNews and Payload for editorial context, Next Spaceflight for schedules, Quilty for business research and HigherGov and GovConWire for procurement discovery. The opportunity is to let readers move from a claim to the exact comparison and its dated evidence in a few taps.
