# Phase 2 evidence and priorities

December 15, 2026 · [Roadmap](README.md) · [Build instructions](BRIEFS.md)

## Why start with refreshes

At 19:20 UTC the [manifest](https://aerospacequant.com/launches/) was about 26 hours old. Meanwhile four newer newsroom files were sitting in the local capture directory. The [annual comparison](https://aerospacequant.com/launches/2026/) was correctly closed through November. A single “updated today” badge would obscure both facts. Show the observation time, period covered and last attempted refresh separately.

The most useful regression case is [Starlink Group 15-19](https://aerospacequant.com/launches/#mission-935c53f8-218c-425f-9644-6d083e9aa2fc). The December 14 capture at 19:06 UTC reported a December 22, 20:16 UTC date. The mission dropped out of the first twelve records at 22:37 UTC. It returned at 09:32 UTC on December 15 with the same date and minute precision. Those checks establish an observation gap. They cannot establish a delay, a cancellation or what happened between checks. The public page still reflected the previous snapshot during the audit.

## Reproducible baseline

The audit used local commit `73f7713`. A clean Astro build produced 139 pages. Comparing the December 14 artifact first flagged a change on the weekly page. Comparing the December 15 build against production matched all seven pages and three standalone CSVs. Always compare against the matching newsroom revision. The site can publish a new story without refreshing the data behind it.

|Evidence in this checkout|Decision|
|---|---|
|79 newsroom stories and a newly [rotating desk schedule](../../../pipeline/desks/rotation.json)|Discover available captures by their timestamps. Never assume a fixed four-slot day.|
|565 attempts in two matched windows. Year-over-year change is −3 overall and +19 without SpaceX.|Make these the first chart reconciliation examples. Preserve the [frozen evidence](../RESEARCH.md).|
|Nine checks each for four missions in the release. Four later captures also include a fifth mission.|Replaying these files once should yield 56 observation timestamps across five missions, including the missing observation.|
|[Quarterly financials](https://aerospacequant.com/defense/financials/) cover 21 issuers and 158 periods. Eight outlook disclosures cover four issuers.|Use issuer-specific coverage and dated definitions. Keep estimates separate from reported fiscal periods.|
|[Annual filings](https://aerospacequant.com/defense/#common) show equal and opposite $1 million differences between annual and summed quarterly revenue for GE and TransDigm.|Test per issuer. The combined total hides both differences.|
|[Federal aggregates](https://aerospacequant.com/defense/contracts/) cover 675,390 transactions from two months. The independent order comparison is from the same reporting day.|Replay a later full vintage before extending the history. Preserve signed corrections, prior dates and attribution by UEI.|
|Two checks per civilian operator group in [orbit history](https://aerospacequant.com/satellites/). No matching Starmind sample.|Accumulate dates before describing long trends. Keep the four regulatory records separate.|
|[Evergreen queue](../../../pipeline/evergreen/queue.md) lists 14 vehicle and 12 company pages awaiting editorial depth.|Reuse that queue and its checks. Pilot one new profile and one existing profile before broader rollout.|
|[Saved comparisons](https://aerospacequant.com/changes/) use browser storage. No product event collector was found in the layout.|No measured conversion or retention baseline. Instrumentation and paid demand remain hypotheses.|

## External checks

|Source reviewed on December 15|Implication for the desk|
|---|---|
|[Launch Library 2](https://thespacedevs.com/llapi) describes 15 unauthenticated calls per hour and a calendar feed.|Budget across all users of the allowance. Reuse existing observations. Free API access alone leaves onward redistribution terms unresolved.|
|[RocketLaunch.Live](https://www.rocketlaunch.live/) allows readers to filter by provider and facility, save a feed and subscribe through a calendar.|A saved filter is already familiar. Test whether a dated explanation of a changed schedule makes the next visit more valuable.|
|[SEC EDGAR API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) describes intraday updates, nightly bulk archives and differing fiscal calendars.|Start with filing changes for the covered CIKs. Use an archive for larger backfills. Avoid comparisons based only on calendar labels.|
|[USAspending download guide, page 11](https://www.usaspending.gov/data/about-the-data-download.pdf#page=11) describes a 90-day publication delay for DoD procurement data.|Use reported action months and download dates. A period past the lag may still change.|
|[CelesTrak usage policy](https://celestrak.org/usage-policy.php) describes two-hour GP updates and requests one download per update.|A daily sample suits this history. Cache per group and skip requests already covered by another job.|

## What would change the order

If stories generate repeated issuer visits but few chart interactions, move profile pilots ahead of additional chart formats. If readers cannot reproduce a number, correct the source path before expanding coverage. If the daily checks stay green but watchlists are rarely reopened, test the saved-view explanation before adding delivery channels. These decisions need observed use. No audience estimate, willingness to pay or retention target has been assumed.
