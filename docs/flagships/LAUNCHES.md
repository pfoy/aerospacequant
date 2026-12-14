# Launch Data Center implementation brief

[Product desk](README.md) · [Evidence](RESEARCH.md) · [Offline demo](report.html)

**Next chat prompt**

> Work only in AerospaceQuant. Read docs/flagships/README.md, RESEARCH.md and LAUNCHES.md there and the linked runbooks. Start at the first open pass in the [release log](README.md). A0 through A5 shipped on December 14. Check the production scorecard for the next refresh, run the checks and update the release log. Preserve concurrent newsroom work. Keep changes local pending release instructions.

## A0 · Make existing counts trustworthy

Trace scripts/fetch_data.py through src/data/launches.json into both the homepage and manifest. Add a shared status classifier with an injected UTC clock and source timestamp. Keep existing data readable during migration. Group by stable source ID before slicing. Preserve the latest reliable observation and quarantine conflicting terminal outcomes. Missing orbit becomes unknown. Keep scheduled counts and past outcomes in distinct labeled samples. Remove unsupported claims of global coverage from sample metrics.

|Input fixture|Display|Count in outcome denominator?|
|---|---|---|
|Confirmed success, failure or partial failure, valid orbital record|Recent with explicit result|Yes, once|
|In flight or awaiting result|Pending|No|
|Go or TBD, future NET|Scheduled with original precision|No|
|Go with elapsed NET, no subsequent observation|Awaiting update|No|
|Hold, postponed or cancelled|Show reported state|No|
|Unknown date, imprecise month or conflicting fields|Preserve uncertainty, no exact countdown|No|

NET means no earlier than. Time passing cannot establish liftoff. Preserve the static snapshot's as-of label without JavaScript. Re-evaluate elapsed times in the browser without changing official outcomes. Mark a missed expected refresh as stale and suppress precise countdowns on stale inputs. Test the same fixture before and after the date, month rollover, duplicate records in both feeds, missing orbit and unrecognized status. Verify homepage and manifest agree on the same IDs and time. A0 is complete when these tests pass without network access and existing URLs remain usable.

## A1 · Build a separate annual ledger

Keep the small manifest fetch bounded. Use a separate cached historical job following the [sample methodology](RESEARCH.md). Confirm current schema and usage terms first. Coordinate quota with the evergreen process. Cache closed periods, recheck a bounded overlap, schedule occasional reconciliations and make no upstream calls from readers or normal builds.

Store source ID, provider ID and display name, launch geography, source date and precision, vehicle and family IDs, site ID, orbital classification, raw and normalized outcome, source URL, observed time and revision fingerprint. Keep first seen, last checked and last changed distinct. Save retrieval metadata, period bounds, count and schema version per batch. Do not infer missing fields from the sample.

Stage all pages before promotion. Reject missing pages, inconsistent totals, repeated cursors, invalid dates and duplicate identities. Investigate ordinal gaps against the original data. Preserve previous good data and surface freshness on failure. Reconcile cross-period date changes by ID. Test late corrections, throttling and interrupted downloads. Unknown outcomes stay visible outside resolved rates.

## A2 · Ship the annual comparison

Build /launches/2026/ with year routing that can roll forward. Use a static summary and accessible table with progressively enhanced controls. Lead with the change in attempts, date range and largest contributors. Follow with paired monthly bars, provider and launch geography breakdowns, civilian vehicle and site filters, outcome table, methodology and evidence. Link from /launches/ and relevant stories. Keep the annual route canonical across filter combinations.

Default to matched completed UTC months. Show any partial month separately with its cutoff. In January show an explicit partial window or the last completed year. Compare calendar boundaries across leap years. Use the same filter on both years. Include providers present in only one year. Show absolute change for a zero baseline, a blank rate for zero observations and a clear reset for empty intersections.

For the frozen sample require 281 vs 284, and 151 vs 132 excluding SpaceX. Provider contributions must sum to −3. A shared URL must reopen the same cohort. A downloadable table should include the period, filters, source and vintage, subject to reuse rights. Check keyboard operation, narrow screens, chart labels without color, back navigation and a no-script first load.

## A3 · Explain outcomes

Give each comparison a drilldown to counted rows and exclusions. Full success share equals full successes divided by successes plus partial failures plus failures. Show each component and unresolved count. Keep vehicle variants distinct unless an explicit mapping supports grouping. Show sample sizes beside percentages, avoid ranking tiny cohorts by percentage alone and state when classifications changed. Check a mixed fixture with one of each resolved outcome and one pending result. The displayed full success share should be 1/3.

## A4 · Start civilian schedule histories

Capture dated public observations from the first approved refresh onward. Store mission ID, observation time, raw NET, precision, status and source. Collapse identical observations without losing last check time. Show the previous and current dates and the interval in which the change was observed. Compute a signed shift only between comparable dates. A move from month to day is a precision change. Never invent prior dates or infer a scrub or cause. Test earlier dates, later dates, disappearance, reinstatement and timezone boundaries. Require two actual observations before claiming a change.

## A5 · Optional reconciliation and release review

Check the first fresh cycle and one failed cycle. Compare exported totals with page totals and a saved view. Keep thin profiles noindex until the existing depth review passes. Follow the runbook for isolated builds, factual checks and the repeated-text threshold. Record exceptions and attribution before publication.

From the repo root, offline prototype checks are safe to repeat.

```sh
node docs/flagships/test.mjs
node docs/flagships/report.mjs | cmp - docs/flagships/report.html
```

[Tests](test.mjs) cover the [generator](report.mjs), malformed fixtures, counts, monthly sums and provider/geography intersections. The HTML is standalone. Do not refresh the frozen captures for routine tests.

For production work run the repository checks in an isolated work area per the evergreen runbook.

```sh
npm run build
python3 scripts/check_facts.py
python3 pipeline/evergreen/dupe_check.py dist vehicles defense guides calculators
python3 pipeline/evergreen/check_deep.py
```

Inspect the generated annual route and existing launch pages separately. Record the checks run and any skipped checks. Keep release and newsroom operations separate.
