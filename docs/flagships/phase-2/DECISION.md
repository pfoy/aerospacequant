# Scheduled analyst brief · December 21, 2026

**Stop paid development.** Keep the free comparison, watchlists, digest, citations, files and exports. The desk found no documented request from a returning reader for scheduled delivery, no willingness-to-pay evidence and no observable retention cohort. The [coverage report](BASELINE.md) explains why that is an evidence gap. It says nothing about the number of readers who might want the service.

## The convenience being evaluated

One shared weekly issue covering the 21 listed issuers in our fiscal comparison. A hypothetical Monday 12:00 UTC edition would use the preceding Monday through Sunday UTC as its release window, with a final filing check before publication. The analyst would distinguish newly filed figures, amendments, prior-period corrections and gaps. Each item would give the fiscal dates, calculation and filing link. Hold an issue on failed refresh or unresolved changes. Never label an unverified interval as quiet.

|Option|What the reader gets|Remaining work|
|---|---|---|
|[Free saved view](https://aerospacequant.com/changes/)|Personal filters and local baseline, opt-in change preview, weekly digest, portable file, evidence and CSV|Open the site and check the sources|
|[EDGAR RSS](https://www.sec.gov/files/about/secrss.shtml)|Some filing searches can be followed directly in a feed reader|Select searches, identify amendments and reconcile periods|
|[SEC Company Facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)|Structured history available without an API key|Map issuer identities, contexts, units and cumulative figures|
|Proposed common issue|Scheduled arrival and an analyst’s explanation of consequential differences|Check original filings for context and decide relevance|

The incremental value is time saved screening filings and resolving exceptions. A common edition could work without transferring any saved view to a server. It would also include issuers some recipients do not follow. Reader requests for reliable evidence or a better comparison do not establish demand for delivery.

## Evidence and rights boundary

The December 16 ledger contains 162 quarterly rows across 21 CIKs. Its revenue, income, operating cash and balance sources refer to 163 distinct filing accessions, including an amendment. This measures review scope. It does not imply 163 new filings each week. The December 21 build marked the oldest quarterly check dated. Suppress any claim of current coverage until the next reviewed refresh.

|Input|Permitted scope for this desk exercise|Before any paid issue|
|---|---|---|
|SEC issuer directory and CIK mapping|Internal identity checks through the existing [staging process](../../../scripts/stage_sec.py)|Validate ticker changes against dated filings. Review [SEC access conditions](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) and any mapping restrictions. No bulk republication assumed.|
|Company Facts and linked 10-K, 10-Q and amendment filings|Recompute numeric comparisons with accession, unit and date attribution|Commercial reuse clearance remains open. Link to original reports. Exclude issuer prose, exhibits, logos, charts and reproduced tables. Public access alone does not document syndication rights.|
|AerospaceQuant calculations and analyst text|Original signed differences, date reconciliation and commentary|Record review, attribution, corrections and ownership for each issue. No third-party news copy.|

Exclude schedules, launch feeds, orbital data, procurement records, outlook releases and third-party imagery. None is needed for this concept. No reader records, watchlists or preference files are inputs. Do not enroll existing visitors. A later delivery trial would require separate explicit consent, minimal delivery data, unsubscribe and deletion handling, retention limits, a delivery provider review and an approved privacy update. No mailing list, outreach, billing or delivery system was created.

## Monthly cost in USD

The December 16 SEC capture receipt recorded one directory response and 21 issuer responses over 17.644401 seconds between first and last capture. The two local copies have the same timestamps and count once. This excludes initial request latency, review and retries. The five scheduled staging runs on December 16–20 took 94.17, 0.48, 0.38, 14.31 and 0.57 seconds respectively, all ending in review. Those jobs cover other data and are excluded from the incremental estimate. No paid issue ran. There are no observed staff time sheets, support cases or delivery invoices for this product.

The [cost model](../../../scripts/brief_cost.mjs) assumes 52 issues per year, $60 per staff hour and a $15 monthly service allowance. Per issue assume 10 minutes for refresh checks and 10 for delivery preparation, plus the editorial time below. Allow 30 minutes per month for support. At an illustrative $1 per compute hour, replaying the measured capture span weekly contributes about $0.02 per month. That is a lower-bound proxy for capture work only. The estimate excludes setup, compliance review, data licenses, taxes, payment fees and acquisition.

|Editorial minutes per issue|Staff hours per month|Rounded monthly total|
|---|---|---|
|20|3.39|$218|
|45|5.19|$327|
|90|8.44|$522|

The middle case uses (10 + 45 + 10) × 52 / 12 + 30 = 311.67 minutes per month. Labor dominates the result. Support could rise with circulation. The [tests](../../../tests/brief_cost.mjs) reproduce the sensitivity without assuming revenue.

## When to reconsider

Reopen only with direct evidence of repeat requests for the same delivery task and a credible willingness to pay. First measure the time an analyst actually spends preparing a private sample, including correction handling, then review rights and privacy. Until those conditions change, maintain the free workflow. No numerical growth target is justified.
