# Phase 2 implementation briefs

[Roadmap and sprint log](README.md) · [Research](RESEARCH.md) · [Source procedures](../OPERATIONS.md)

## A. Refresh and history

**Sprints 01–06.** The product desk owns collection, validation, publication and recovery for its data. The [newsroom](../../../pipeline/AUTORUN.md) owns its scans and articles. Never run a newsroom slot to refresh a product.

Run `python3 -B scripts/product_health.py` from the project root. It reads ten source checks and previews newer local LL2 files in memory. Exit 0 means the inventory is readable, including items marked due. A nonzero exit indicates missing, future, failed or malformed evidence. The report uses local source files. Check production separately. The optional `--at` argument sets the comparison clock and does not restore old data.

**02 work order**

1. Read [schedules.py](../../../scripts/schedules.py), [schedule.mjs](../../../src/lib/schedule.mjs) and [weekly comparisons](../../../src/lib/week.mjs). Record the baseline count, source hash and last check before writing a candidate in an isolated tree.
2. Stage original captures by UTC file time. For the audit fixture use 1214-2337, 1215-1032, 1215-1807 and 1215-1937. Newer files may follow. Keep each capture hash and original timestamp. A fresh clone should use a reduced test fixture if local files are absent. Do not copy entire newsroom feeds into public data.
3. Require twelve distinct IDs, recognized source URLs, dates with zones and an intact report. Reject partial inputs before any writes. Resolve conflicting reports at the same timestamp explicitly. A later write time on a copied file cannot establish an observation.
4. Match mission IDs. Preserve first and last checks and each check within a repeated report. Store a gap when an existing mission falls out of the slice. Do not bridge the gap to calculate a slip. Render the last confirmed date and the observation interval. Retain the original precision in both views.
5. The four-file replay must take 36 timestamps to 56 and four missions to five. Group 15-19 has a gap and a return. Flight 16 enters as TBC. Replay the same files again and compare bytes. Corrupt the final file and verify the previous publication remains intact.
6. Reopen a saved mission from before the gap. Show the intervening gap even when its current reported date equals the saved date. Test this separately from a changed NET and a changed status. Check /launches/, /changes/ and the home manifest. Log the result.

**03–06 work order.** Use a small local run record with source, query hash, capture time, last attempted time, outcome, last verified release, period bounds, record count and error. Keep it outside public assets. Reserve requests under a lock before sending them. Read the actual [rotation](../../../pipeline/desks/rotation.json), allow for evergreen jobs and count all recent uses. Prefer a cached input whenever possible. Stop on blocked responses. Leave a failed feed on its own prior vintage.

|Input|Proposed initial cadence|Promotion rule|
|---|---|---|
|Civilian captures|Check for existing observations daily|Run the 02 checks. No extra API call for the same observation.|
|Manifest and civilian GP groups|Daily when due|Check both manifest slices and each group separately. Preserve prior station and operator timestamps on failure.|
|Orbital years|After UTC month close, full reconciliation quarterly|Validate the complete cursor chain, date windows, unique IDs and ordinals. Keep January tied to the previous completed year.|
|SEC ledger and disclosures|Check filings on business days|Refresh changed CIKs, tie the 12 annual rows to the quarter ledger and review guidance definitions against original releases.|
|USAspending|Monthly after reporting lag, plus an initial later-day replay|Follow the [archive and promotion procedure](../OPERATIONS.md#federal-release-evidence). Compare signed actions, service and recipient totals before any extension.|

Start in report-only mode. Exercise a collision with a newsroom deployment and a failed network input. Rebuild only from a reviewed candidate. Use the existing publishing process when activating the schedule. Record the scheduler, last successful execution, next due time and how to disable it. The offline report itself creates no jobs.

## B. Interactive comparisons

**Sprints 07–10.** Use [annual.mjs](../../../src/lib/annual.mjs) and [contracts.ts](../../../src/lib/contracts.ts) as calculation sources. Extract fiscal calculations from the [quarter page](../../../src/pages/defense/financials.astro) before reusing them. One selection should produce the chart, table, text summary, export and saved snapshot. Use query parameters for the selection and a stable canonical path.

Start with January–November 2025 and 2026. Reopen `/launches/2026/?by=vehicle&exclude=1`. Verify counts of 132 and 151, then remove the exclusion and check 284 and 281. Check an empty intersection, a zero denominator, a missing quarter and negative net amounts. Display units beside axes and exact values in the table. Include data labels or patterns independent of color. No source requests from the reader’s browser.

## C. Company profiles and earnings

**Sprints 11–15.** Use [issuers.json](../../../src/data/issuers.json) for identity and preserve [existing profile URLs](../../../src/pages/defense/%5Bticker%5D.astro). Join by CIK and fiscal end. Keep the legal entity stable through ticker changes. An alias such as SATS must resolve to the intended issuer only for the applicable period. Test PL versus PLTR.

Use Rocket Lab to test an existing profile and Planet to test the new route pattern. Retain annual and quarterly differences, exact USD exports and the link to the original filing. Calendar entries need an announcement source, its date and a separate reporting period. Store both earlier and amended filing accessions. Only compare forecast midpoints with identical fiscal year, scope and measure. Compare each backlog definition within its own series. Review the [outlook helper](../../../src/lib/outlooks.mjs) and [issuer links](../../../src/lib/storyIssuers.mjs) together. Incomplete profiles stay out of the index.

## D. Launch and civilian orbit history

**Sprints 16–19.** Stage earlier years with [annual.py](../../../scripts/annual.py). Preserve existing releases and their first-seen timestamps. Keep earlier years discoverable after rollover. Use the approved request allowance and defer unfinished batches. Match the same UTC months, family IDs and inclusion rules. Explain any reclassification in the evidence table.

For civilian schedules use the original dated samples. For [orbit history](../../../scripts/orbit_history.py) retain station IDs, epoch, retrieval time, source group, distinct count, epoch ages and set digest. Show observed dates over possible dates. Distinguish an identical count with different membership from an unchanged set. The station table and chart should agree on each day’s last observation. Do not infer causes, operational availability or regulatory completion from catalog membership.

## E. Local watchlists and alerts

**Sprints 20–23.** Extend [saved.mjs](../../../src/lib/saved.mjs) and [Follow.astro](../../../src/components/Follow.astro). Keep the existing saved views readable during migration. Validate allowed routes and anchors, normalize filter order and reject external URLs. Write the new version, read it back and compare the number and identity of saved views before replacing an older version. Test quota failure, disabled storage, another tab, bad JSON and removal.

For each verified revision use the view, source release and change type to deduplicate notices. Show the exact old and new values with the source link. Never imply that an older correction is a new launch or sale. Acknowledge and update baseline are separate actions. Start with an in-page digest. Any later outbound channel needs explicit opt-in, unsubscribe, data retention rules and delivery approval. Keep the exported watchlist on the reader’s device.

## F. Search and editorial discovery

**Sprints 24–27.** Audit [search](../../../src/pages/search-index.json.ts), [sitemap](../../../src/pages/sitemap-index.xml.ts) and [article links](../../../src/pages/news/%5Bslug%5D.astro) against current data. Retain the newsroom’s ownership of copy. Use the [generated queue](../../../pipeline/evergreen/queue.md), [rewrite brief](../../../pipeline/evergreen/DEEP_BRIEF.md) and [evergreen checks](../../../pipeline/evergreen/EVERGREEN.md). Refresh the queue before selecting a batch. Do not overwrite another desk’s work or count rewritten pages twice.

Start with an evidence-rich civilian vehicle and a listed issuer. Add a worked example, primary sources, internal links and plain-language limitations. Check that the canonical page, rendered calculations and sitemap agree. Preserve existing noindex gates. Keep guides and calculator examples within civilian space business, orbital science and historical financial analysis.

## G. Measurement and commercial decisions

**Sprints 28–30.** Define the event, actor, time window and exclusion rules before collecting anything. Use synthetic data for instrumentation tests. Review the [privacy page](../../../src/pages/privacy.astro) and available permissions before enabling collection. No watchlist contents, raw URLs, free text, company selections or personal identifiers should enter the proposed aggregate event stream.

|Question|Numerator|Denominator|
|---|---|---|
|Do readers finish comparisons?|Eligible visits with a valid rendered comparison after a selection|Visits starting a selection|
|Can readers inspect the result?|Completed visits with a source click or successful export, reported separately|Visits completing a comparison|
|Is saving useful?|Visits with a confirmed local write|Completed visits with storage available|
|Do readers return?|Eligible savers reopening a saved view on UTC day seven|Eligible initial savers with seven full days of observation|

Without an approved way to link visits, mark return rates unavailable. Test an on-device counter before considering cross-visit measurement. Treat an export click as intent unless completion is observable. Show coverage and sample sizes. Separate staff and synthetic activity. Collect a baseline before setting numerical targets.

For the decision brief, estimate monthly cost from observed refresh, editorial review, support and delivery time. Compare an analyst digest with a free saved view. Record direct demand evidence, rights for every included dataset, competing free alternatives and the incremental value. Recommend stopping if there is no evidence of repeat demand. No payment integration or automatic enrollment is part of this milestone.

## Release checks

Run in a clean worktree built from the intended checkpoint, with the locked dependencies. Keep frozen launch samples intact. Run the following from that worktree.

```sh
python3 -B scripts/product_health.py
node_modules/.bin/tsc --noEmit
npm run build
sh tests/check.sh dist
python3 scripts/check_facts.py
python3 pipeline/evergreen/dupe_check.py dist vehicles defense guides calculators
python3 pipeline/evergreen/check_deep.py
git diff --check
```

For collection work run the inventory in the source workspace as well. A clean checkout has no local capture backlog. Record missing inputs, short pages and skipped checks. For interface work test a narrow viewport, keyboard, Back, reset, no script and denied storage. The December 14 browser waiver applied to that release. After a public deployment run `python3 -B scripts/check_product_release.py dist` against its exact artifact and extend the route list for new pages. Compare the public sitemap and latest stories. Restore the prior verified deployment if production loses content.
