# AerospaceQuant Phase 2

December 21, 2026 · [Research](RESEARCH.md) · [Implementation briefs](BRIEFS.md) · [Phase 1 record](../README.md) · [Operations](../OPERATIONS.md)

**Start here.** Checkpoint D is live. 19 of 30 sprints implemented. Next is **20**, adding named local watchlists. The 360 px visual and physical keyboard checks remain open. Read the [watchlist brief](BRIEFS.md#e-local-watchlists-and-alerts) and the [operating rules](#how-to-ship). Keep the existing newsroom rotation independent. Work only in AerospaceQuant.

The most useful return visit starts with a question. “I saved this comparison last week. Has the answer changed, and can I cite the reason?” Phase 2 gives the reader a dated answer, a chart they can reproduce and a way to follow the same question. The first release improves the evidence used by every later feature.

## Release sequence

Each row ends in a tested Git checkpoint. Cut a production release for reader-facing changes after the checks below. A sprint is a bounded deliverable, not a calendar day. The sequence assumes one product desk and makes no traffic or revenue forecast.

|Checkpoint|Sprints|Reader outcome|Depends on|Release proof|
|---|---|---|---|---|
|A|01–06|Know when the underlying figures were checked|Phase 1|Two independent refresh cycles, one failed input, replay and rollback|
|B|07–10|Share a chart that reconciles to its export|A|Same answer with keyboard, URL, table and CSV|
|C|11–15|Follow an issuer through earnings and revisions|A, B|Two filings, a fiscal offset, one missing period and one amendment|
|D|16–19|Explain a change in launch pace or civilian catalog coverage|A, B|Matched periods, original evidence and gaps preserved|
|E|20–23|Follow several comparisons without an account|C, D|One new record, one correction, one unchanged return and one gap|
|F|24–27|Go from a story to a reproducible answer and back|C, D|Every new link and indexed page passes editorial checks|
|G|28–30|Measure repeat value and decide what to fund|E, F|Audited counts, privacy review and a documented investment decision|

If a feed is late, continue independent work with fixtures. Mark the real observation pending. Allow C and D to trade places when a useful disclosure or a real schedule move arrives. Keep the release log chronological.

## Sprint backlog

The number in each row is permanent. A completed item has a dated log entry with evidence. Every other row is planned.

### A · Data refresh and historical depth

|ID|Deliverable|Acceptance test|
|---|---|---|
|01|Offline source inventory and schedule preview|Report all ten checks, stale or missing inputs, and unapplied captures without writing data. Test month boundaries and gaps.|
|02|Replay new civilian observations into a staged history|Replay the four December captures twice. Preserve the missing interval and return, add a fifth mission once and show no invented postponement.|
|03|Coordinate launch requests across desks|Show a dry run for one hour of newsroom, evergreen and annual calls. A simultaneous second job cannot spend an already reserved request. A 429 stops collection.|
|04|Stage manifest, station and three operator updates|Validate identity, UTC dates and coverage. A failed group retains its last check. Never refetch a group inside its update interval.|
|05|Reconcile SEC and federal history|Recheck the 21-issuer ledger and both spending months. Show a real later vintage or explicitly pending evidence. Compare all four contract types and reconcile every cent.|
|06|Run a scheduled refresh with a manual fallback|Prove two separate cycles, collision handling, failed-source retention, rollback and delivery of a visible freshness label. Record the actual schedule and owner.|

### B · Charts and comparisons

|ID|Deliverable|Acceptance test|
|---|---|---|
|07|Accessible comparison chart and table component|Show exact values without hovering. At 360 px only the labeled table may scroll horizontally. Missing, negative and zero values remain distinct.|
|08|Monthly launch comparison with contribution breakdown|The frozen January–November sample gives −3 overall and +19 excluding SpaceX. Provider contributions and monthly totals tie to both.|
|09|Side-by-side issuer charts|Select two issuers, metric and fiscal window. Show quarter ends, offset warnings, gaps and filing links on every point.|
|10|Spending share chart and portable comparison URLs|Select a recipient by UEI or a subagency. Reopen after Back and Reset. Signed amounts and percentage-point changes reproduce from the same export.|

### C · Issuer profiles and earnings

|ID|Deliverable|Acceptance test|
|---|---|---|
|11|Stable profile directory for all 21 issuers|Match on CIK. Old ticker aliases resolve once, existing 12 URLs survive and no duplicate canonical is created.|
|12|Planet and Rocket Lab profile pilots|Show eight quarters when available, explicit missing periods, original filings, annual bridge and relevant news. Check currency and fiscal offsets.|
|13|Earnings calendar and reported results|Separate confirmed dates, estimates and absent dates. Never infer a future release from an old filing. Corrected dates retain their previous value.|
|14|Guidance and backlog history expansion|Review the four existing histories and two further candidates. Publish only supported ranges and definitions. A scope change breaks the series.|
|15|Roll out reusable evidence to remaining issuers|All 21 have navigable quarterly evidence. Check missing data, amendments and aliases. Editorial depth controls indexability separately.|

### D · Launch and civilian constellation analytics

|ID|Deliverable|Acceptance test|
|---|---|---|
|16|Add one earlier matched orbital year|Reconcile all pages, unique IDs and annual ordinals. Keep the 565-attempt fixture unchanged. Surface unavailable months visibly.|
|17|Mission history and schedule search|Filter by provider and precision. Show signed shifts only for comparable timestamps. A gap or a precision change cannot count as a slip.|
|18|Station and operator history charts|Support 7, 30 and 90 days. Show actual sampled days, stale epochs and missing days. Never interpolate a gap or equate membership with service.|
|19|Dated FCC records and group definitions|Cover all four regulatory records. Keep unmatched systems unobserved, link the original decision and reject ratios across generations.|

### E · Watchlists and alerts

|ID|Deliverable|Acceptance test|
|---|---|---|
|20|Named local watchlists|Add, rename, reorder and remove a saved cohort. Migrate existing entries losslessly. Disabled storage still permits bookmarks.|
|21|Changes grouped by watchlist|Separate new coverage, updated records, changes in scope and gaps. Keep the previous baseline until the reader updates it.|
|22|Opt-in alerts within the site|Preview one alert for a verified change. Silence repeats, stale sources, muted items and missing observations. No background messages.|
|23|Weekly digest and portable watchlist file|Export, validate and reimport to a fresh profile. Reject unsafe paths, malformed data and duplicate entries. Link each digest item to evidence.|

### F · Discovery and editorial depth

|ID|Deliverable|Acceptance test|
|---|---|---|
|24|Audit story links and search coverage|Inventory current headlines, aliases and routes. Verify all covered earnings stories lead to the right issuer. Prevent repeated links on related cards.|
|25|First 12 editorial rewrites from the live queue|Check every factual claim and calculation against its sources. Only passing pages lose noindex. Log any deferrals by slug.|
|26|Next 12 and final two from the original 26|Use separate batches. Account for all 26 original pages, including work another desk has completed. Check duplicates and sitemap consistency.|
|27|Publish two worked guides and review eight calculators|Reproduce the launch sign reversal and a fiscal-year reconciliation. Record the source, domain, example and edge test for each calculator reviewed.|

### G · Product measurement and commercial foundations

|ID|Deliverable|Acceptance test|
|---|---|---|
|28|Define and test the measurement plan|Replay a synthetic visit twice. Deduplicate events, exclude internal tests, and show precisely which metrics cannot yet be measured.|
|29|Establish an initial retention baseline|Report observed denominators and missing coverage. Only completed seven-day windows count. Record a data gap if collection is unavailable.|
|30|Evaluate one paid convenience feature|Compare a scheduled analyst brief with the free workflow. Record demand evidence, costs, rights, privacy and a go, revise or stop decision. Preserve free evidence and exports.|

## How to ship

1. Check the current branch, active work, [newsroom rotation](../../../pipeline/AUTORUN.md), [evergreen process](../../../pipeline/evergreen/EVERGREEN.md) and release log. Keep product changes separate from newsroom commits. Build from the latest compatible local worktree, preserving fresh stories and public assets.
2. Run sprint-specific fixtures and the [release checks](BRIEFS.md#release-checks). Never silently promote failed inputs. Document real observations separately from synthetic tests.
3. After **each sprint** append the date, ID, delivered files, test results, live status, known gaps and next ID here. Update the starting instruction. At each checkpoint push the scoped product branch, record its SHA and list any deferred evidence. Keep unrelated local newsroom history off the remote.
4. For a production release follow [operations](../OPERATIONS.md), verify the exact deployed artifact and log public URLs. Reconcile all intervening newsroom changes first. A local pass alone cannot count as public verification.

## Release log

- 2026-12-15 · 01 · Local. Added [source inventory](../../../scripts/product_health.py) and [offline tests](../../../tests/product_health.py). Six daily checks were due at 19:20 UTC. The annual comparison was current. Four captures previewed one first report, one gap and one return. Age, failure, month rollover and source-preservation checks passed. The clean build from 73f7713 produced 139 pages. Offline checks, 317 product fragments and compiled interactions passed. All seven public product pages and three exports matched that build. No source refresh, schedule change or deployment. Next 02.

- 2026-12-15 · 02 · Local. [Schedule replay](../../../scripts/schedules.py) verified the original 36 checks across four missions. The four audit captures produced 56 checks across five missions. The 19:37 UTC capture brought the count to 61. Starlink Group 15-19 left the sample and returned with the same NET. Flight 16 changed from TBC to Go at the same reported date. [Saved views](../../../src/lib/saved.mjs) and weekly reports expose both cases. The release includes the [capture hashes](../../../pipeline/schedule-captures/) without the raw feeds. Replays matched byte for byte. Corruption, timestamp conflicts, copied files, actual saved revisits in compiled DOM tests and simulated date shifts passed. Isolated build from 73f7713 with product edits passed TypeScript, 139 pages, 318 fragment checks, facts and repetition checks. 17 short pages remain. No deployment or interactive browser QA. Next 03.

- 2026-12-15 · 03 · Local. The [shared budget](../../../scripts/ll2_budget.py) covers desk_scan.py, fetch_data.py, annual.py and the historical capture script. The 20:09 UTC [dry run](../OPERATIONS.md#shared-launch-library-budget) counted two recent calls, two for the 21:37 Amsterdam slot, two evergreen and up to eight annual calls. One of 15 remained. [Offline tests](../../../tests/launch_budget.py) admitted one of two processes competing for the final pair. Simulated 401, 403 and 429 responses paused other jobs and preserved the manifest. Expiry, malformed state, recovery and the full offline suite passed against the Sprint 02 build, including 318 links and compiled interactions. Manual traffic and independent checkouts can escape local accounting. No live collection, rotation change or deployment. Next 04.

- 2026-12-15 · 04 · Local. [Daily staging](../../../scripts/stage_daily.py) collected five feeds at 21:50 UTC. The private candidate in .runs/daily-1c5vmjob contains 45 distinct launches, 17 station-feed objects and 11,149 Starlink, 683 OneWeb and 427 Kuiper catalog IDs. Offline replay reproduced all three files byte for byte. [Recovery tests](../../../tests/daily.py) covered one failed operator, original timestamps, shared evergreen reuse, invalid identities, incomplete coverage, cache corruption and provider cooldown. The [runbook](../OPERATIONS.md#daily-staging) explains the 10% review threshold. The isolated candidate build from 2119891 passed TypeScript, 143 pages, 318 fragments, saved comparisons, facts and repetition checks. The December 14 regression now uses its original time window. 17 short pages remain and there are no deep files to check. No promotion, scheduler or deployment. Next 05.

- 2026-12-16 · 05 · Local. The [SEC collector](../../../scripts/stage_sec.py) verified 21 ticker, name and CIK mappings and reproduced 158 quarterly periods without any filing or value changes. All 12 annual revenue and operating cash cells matched their annual sources. The annual revenue less summed quarters remains −$1 million for GE FY2025 and TDG FY2026. Other revenue differences and all operating cash differences were zero. Private SEC evidence in .runs/sec-fk1gxpsj replayed byte for byte. Guidance was outside this filing check.
- 05 · Six new USAspending windows produced 675,403 transactions versus 675,390 on December 14. [Reconciliation](../../../scripts/prime_months.py) and the [contracts page](../../../src/pages/defense/contracts.astro) now separate changes by award type. One key moved from June to July. No same-month award type or recipient ID changes occurred. Of 229 updated records, 223 changed only their modification timestamp. All signed adjustments, recipient, subagency, purchase order and type comparisons reconciled in cents. The [reviewed candidate](../OPERATIONS.md#federal-release-evidence) in .runs/sprint05.IdWxvc replayed byte for byte under digest `f17e3336d41e94864fe4c8a680797a2061b7163ce115e21de8c144dfe3d6c830`. Keep its pipeline/prime-downloads digest directory with prime-months.json at promotion.

|Change from December 14 to 16|June 2026|July 2026|
|---|---:|---:|
|A · Blanket purchase agreement calls|$0.00|$0.00|
|B · Purchase orders|−$1,850,258.09|+$1,839,826.00|
|C · Delivery orders|+$12,804.43|+$378,955.52|
|D · Definitive contracts|$0.00|$0.00|
|Net change|−$1,837,453.66|+$2,218,781.52|
|Revised obligations|$44,453,944,501.86|$46,078,214,138.74|

- 05 · The isolated build from abef140 with the Sprint 04 and 05 candidates passed TypeScript, 159 pages, 321 fragments, all 40 displayed revision amounts, CSV sums, compiled interactions, facts and repetition checks. The offline suite also passed with the original published inputs. 17 short pages remain and no deep files were available. No production changes, scheduler or push. Next 06.

- 2026-12-16 · 06 · [Scheduled staging and manual fallback](../OPERATIONS.md#scheduled-review-and-recovery) are active for the product desk. After the December 15 live acquisition, the December 16 cycle reused all five captures inside 24 hours and replayed 16 newer newsroom samples through 20:47 UTC. The manual run at 21:21:15 UTC and the launchd run at 21:21:34 UTC produced matching files. The latter was started with kickstart. The next calendar run is December 16 at 22:58 Amsterdam time. Publication stays manual. The [freshness panel](../../../src/components/SourceChecks.astro) dates each daily feed separately. Tests covered a simulated source timeout, concurrent jobs, changed news and HEAD, and a local switch to the prior artifact and back. The previous Pages deployment 5e9a0615 matched both public sitemaps, the latest three stories, seven product pages and three CSVs. The isolated candidate from abef140 passed TypeScript, 159 pages, 325 fragments, compiled interactions, exports, facts and repetition checks. 17 short pages remain. No interactive browser QA or deep files.

- 2026-12-16 · Checkpoint A released. [Product commit 699bb2f](https://github.com/pfoy/aerospacequant/commit/699bb2f33be127eecd1c5675771843ef0d87f6d7) pushed to product/phase-2. The scoped branch built 151 pages. Local main 2359380 retained eight more newsroom pages in the 159-page [Pages deployment 690c5f53](https://690c5f53.aerospacequant.pages.dev/). Remote main was unchanged. The production [source checks](https://aerospacequant.com/changes/#source-checks), [launch schedule](https://aerospacequant.com/launches/), [orbital history](https://aerospacequant.com/satellites/), [annual launches](https://aerospacequant.com/launches/2026/), [financials](https://aerospacequant.com/defense/financials/), [annual filings](https://aerospacequant.com/defense/) and [federal revisions](https://aerospacequant.com/defense/contracts/#sources) matched the tested build. Both sitemap URL lists, the three latest stories and three CSVs matched. The second launchd start at 21:27:25 UTC exited zero with all six daily inputs current, including 141 schedule checks. Both launchd runs were manually triggered. The first calendar trigger remains due at 22:58 Amsterdam time. Next 07.

- 2026-12-17 · 07 · Local. The [comparison component](../../../src/lib/comparison.mjs) and [styles](../../../src/styles/comparison.css) now power both monthly attempts and group contributions on the annual launch page. Native radio controls switch between paired bars, signed changes and exact tables. The server renders the values before scripts run. [Fixtures](../../../tests/comparison-chart.mjs) distinguish missing, zero and negative values and reconcile all rows to the CSV. The compiled interaction test kept the selected view while filtering. TypeScript, 180 pages, 327 fragments, facts, exports and repetition checks passed from e443c51. 17 short pages remain and no deep files were available. Chrome attachment was blocked by the desktop app's network policy. Verify the 360 px width and physical keyboard behavior before Checkpoint B. No deployment. Next 08.
- Scheduler follow-up · The first calendar run finished December 16 at 21:59:40 UTC. It staged 43 distinct launch identities, 17 station-feed objects and 11,145 Starlink, 683 OneWeb and 427 Kuiper catalog IDs in .runs/daily-jzrsyyz1. No input failed. This candidate remains private.

- 2026-12-17 · 08 · Local. The [annual comparison](../../../src/lib/annual.mjs) now links each closed UTC month to its contributor breakdown. The URL, saved view, evidence and CSV use the same filters. An unpublished month cannot be saved or exported as zero activity. The frozen January–November comparison fell from 284 to 281 attempts. Gains of 27 and losses of 30 across providers reconcile to −3. SpaceX fell from 152 to 130. Excluding it changes the comparison to 132 versus 151, or +19. [All 88 month, grouping and exclusion combinations](../../../tests/launch-months.mjs) reconciled to the selected IDs and CSV. The isolated build from 1ea347f passed TypeScript, 185 pages, 327 fragments, saved revisits, Back, reset, facts and repetition checks. 17 short pages remain and no deep files were available. The 360 px and physical keyboard checks remain open from 07. No deployment. Next 09.

- 2026-12-17 · 09 · Local. The [issuer comparison](../../../src/components/FiscalPair.astro) uses [shared fiscal calculations](../../../src/lib/fiscal.mjs) for 21 issuers and six metrics. Select a fiscal year for each issuer. The default pairs Rocket Lab FY2026 with Planet FY2027. Q3 ended September 30 and October 31 respectively. Both Q4 values remain unavailable. Every available point links to the source cells and filing evidence, including prior filings used in calculations. The comparison CSV carries exact USD or unrounded percentages and places the gap on the second issuer row. [126 issuer and metric selections](../../../tests/fiscal-pair.mjs) reconciled. The compiled tests covered missing cash flow, invalid pairs, swapping, Back, reset, saved revisits, issuer anchors and unavailable storage. Isolated build from 833f946 passed TypeScript, 189 pages, 333 fragments, facts, exports and repetition checks. 17 short pages remain and no deep files were available. Mobile visual and physical keyboard checks remain open. No deployment. Next 10.

- 2026-12-17 · 10 · The [spending comparison](../../../src/components/SpendingComparison.astro) lets readers choose among 25,331 recipients by UEI or select a subagency. The chart, table, saved view and selected CSV share [one calculation](../../../src/lib/contract-share.mjs). [Tests](../../../tests/contract-share.mjs) cover duplicate names, negative obligations, unavailable shares and exact cents. Compiled interactions covered Back, reset and saved URLs. A manual staged refresh at 22:18 UTC fetched all five feeds after the scheduled job reused cached data. The build includes 15 additional newsroom captures. TypeScript, 203 pages, 391 fragment links, exports, facts and repetition checks passed. 17 short pages remain and no deep files were available. Chrome attachment was blocked by the desktop network policy. Mobile and physical keyboard checks remain open. The 129fa9e rollback build matched production before release. Next 11.

- 2026-12-17 · Checkpoint B live · Sprints 07–10 shipped in [aeefe221](https://aeefe221.aerospacequant.pages.dev) from d60610f. The scoped product commit 6a43aaf passed a separate 151-page build and test suite and was pushed to product/phase-2. The 203-page production build preserves the local newsroom history. Public checks matched both sitemaps, three recent stories, seven product pages, all three static CSVs and all ten JavaScript files. Open [launch attempts](https://aerospacequant.com/launches/2026/?by=vehicle&exclude=1), [issuer quarters](https://aerospacequant.com/defense/financials/?left=RKLB&right=PL&fyA=2026&fyB=2027&metric=revenue) or [recipient share](https://aerospacequant.com/defense/contracts/?uei=WMXDDH6HJNA5). Saved URL behavior and selection exports passed in the compiled DOM suite. The 360 px and physical keyboard checks remain outstanding. Next 11.

- 2026-12-18 · 11 · Local. The [directory](../../../src/pages/defense/companies.astro) links 21 companies and 158 quarterly records through [CIK-based paths](../../../src/data/issuer-paths.json). All 12 annual URLs survive. Nine new quarterly summaries remain outside the sitemap and site search with noindex until editorial review. The [resolver](../../../src/lib/issuerDirectory.mjs) distinguishes PL from PLTR and dates SATS from [January 2, 2008](https://www.sec.gov/Archives/edgar/data/1001082/000114036108004989/form10k.htm) until [ECHO took effect](https://ir.echostar.com/news-releases/news-release-details/echostar-changing-stocker-ticker-sats-echo-marking-companys-next). Both SATS URL forms point directly to /defense/echo/. [Identity fixtures](../../../tests/directory.mjs) and [static checks](../../../tests/profiles.py) passed. The isolated build from b6be1ed passed TypeScript, 213 pages, 440 fragments, interactions, facts and repetition checks with zero broken links. 27 pages under 500 words include the directory and nine summaries. No deep files were available. SEC and federal observations remain dated December 16. Mobile visual, physical keyboard and public redirect checks remain open. No deployment until Checkpoint C. Next 12.

- 2026-12-19 · 12 · Local. Planet and Rocket Lab now share an [eight-quarter history](../../../src/components/defense/QuarterHistory.astro) with SEC links, exact USD exports, coverage gaps, dated news and [annual reconciliation](../../../src/lib/profileHistory.mjs). A verified replay of December 16 CompanyFacts added Rocket Lab FY2024 through the [quarterly importer](../../../scripts/quarters.py). All 158 earlier rows were unchanged. The prior ledger was archived. The December 19 annual snapshot matched the replay apart from timestamps and was retained. Planet FY2026 ended January 31 and Rocket Lab FY2025 ended December 31. Both four-quarter sums matched their respective 10-K revenue and operating cash flow. [Fixtures](../../../tests/profileHistory.mjs) also exercised missing periods, amendments and signed differences. The isolated build from 6666259 passed TypeScript, 236 pages, 469 fragments, rendered exports, interactions, facts and repetition checks with zero broken links. 27 pages remain short, no deep files were available and Planet remains noindex pending editorial review. The mobile visual and physical keyboard checks remain open. No deployment. Next 13.

- 2026-12-19 · 13 · Local. The [earnings calendar](../../../src/pages/defense/earnings.astro) and [CSV](../../../src/pages/earnings.csv.ts) distinguish issue dates, scheduled releases, fiscal periods and SEC filings across 21 issuers. The [notice history](../../../src/data/earnings.json) includes ten results announcements for six issuers and four scheduling notices. [Northrop Grumman](https://www.globenewswire.com/news-release/2026/12/17/3423995/189/en/northrop-grumman-announces-date-for-fourth-quarter-and-full-year-2026-financial-results-and-webcast.html) confirmed January 26, 2027. The other 20 issuers have no next date recorded here. No sourced estimates were published. The original AeroVironment 10-Q and 10-Q/A both appear for January 31, 2026. [Tests](../../../tests/earnings.mjs) used fixtures for estimates, rescheduling and overdue dates. Isolated build from ed71845 passed TypeScript, 239 pages, 508 fragments, static CSV checks, interactions, facts and repetition checks. Zero broken links, 27 short pages and no deep files. Quarterly data remains dated December 16. Mobile visual and physical keyboard checks remain open. No deployment. Next 14.

- 2026-12-21 · 14 · Local. Rechecked the eight existing releases and added [Northrop Grumman and RTX](../../../src/data/outlooks.json) for July and October. [The table](../../../src/components/Outlook.astro) and CSV compare forecast ranges only within a fiscal year, scope and measure. Backlog changes require the same definition, issuer and scope and a later quarter. Northrop’s midpoint was flat while backlog rose $4,905 million. RTX forecasts adjusted sales. Tests cover gaps and scope changes. Isolated build 67453f0 passed TypeScript, 267 pages, 516 fragments, interactions, exports, facts and repetition checks. 27 short pages and no deep files. Browser checks remain open. Next 15.

- 2026-12-21 · 15 · Local. [Quarterly results](../../../src/components/defense/QuarterHistory.astro) now cover all 21 issuers. All 168 fiscal slots were tested against the ledger, including missing cash flow, annual residuals, the AeroVironment amendment and both EchoStar aliases. Nine quarterly profiles remain noindex pending editorial review. The isolated 67453f0 build passed TypeScript, 267 pages, 710 fragment links, static exports, interactions, facts and repetition checks. Defense repetition was 13%. 27 pages remain short and no deep files were available. Schedule and operator snapshots are dated December 17 and due for review in D. Mobile and physical keyboard checks remain open. Next 16.

- 2026-12-21 · Checkpoint C live · [Deployment 3aa24b3b](https://3aa24b3b.aerospacequant.pages.dev) from 15d195a. Product commit bd01638 passed a separate 162-page build. The 267-page production build matched all 21 profiles, [directory](https://aerospacequant.com/defense/companies/), [earnings](https://aerospacequant.com/defense/earnings/), [outlooks](https://aerospacequant.com/defense/financials/#outlook-RTX), both sitemaps, three stories, remaining product routes, four CSVs and ten scripts. SATS redirected once to EchoStar. Previous deployment 06bad55a was verified before release. Browser checks remain open. Next 16.

- 2026-12-21 · 16 · Local. [The earlier year collector](../../../scripts/annual.py) used four of six allowed calls. Three pages supplied all 260 orbital attempts in 2024. The fourth reopened October through December 2025 and combined with 228 earlier observations for 324 attempts. The [archive](../../../src/data/annual/2025.json) contains 584 distinct IDs. All 284 shared records retain first-seen dates and families, with no reclassifications detected. All ordinals and 12 monthly pairs reconciled. The 565-row fixture is unchanged. Earlier years link from the manifest and annual pages. Unavailable months are labeled. TypeScript, 268 pages, 711 fragments, exports, interactions, facts and repetition checks passed. 27 short pages and no deep files. Browser checks remain open. Next 17.

- 2026-12-21 · 17 · Local. [Mission history](../../../src/components/Schedules.astro) now searches names and filters last known provider and any observed precision. Verified original receipts for 45 captures and replayed 39 more through December 21 12:37 UTC. All five civilian histories preserve gaps. Invalid dates, gaps and changes in precision cannot produce signed shifts. Tests passed for Back, reset, saved filters, empty results and individual missions following a correction to the search form ID. TypeScript, 268 pages, 711 fragments, facts, exports and repetition passed. 27 short pages and no deep files. Browser checks remain open. Next 18.

- 2026-12-21 · 18 · Local. [Daily plots](../../../src/components/OrbitPlot.astro) and tables share the last UTC check per source. Verified and merged the December 19 and 21 operator captures. Seven days cover six station dates and five group dates. The longer windows contain nine and six dates respectively. Missing days stay blank and older epochs are flagged. Tests reconcile all 635 chart slots, distinguish changed membership at a constant count and check old epochs. TypeScript, 268 pages, 711 fragments, interactions, facts, exports and repetition passed. 27 short pages and no deep files. Browser checks remain open. Next 19.

- 2026-12-21 · 19 · Local. [Four dated decisions](../../../src/data/fcc.json) identify the FCC call sign, release date, scope, system size and source. Checked five original orders including Amazon’s later Gen1 clarification. The Starmind partial grant concerns backup and emergency telemetry, tracking and command. No related group is assigned to it. None of the four have a verified system-specific numerator. Tests reject inferred ratios, duplicate systems and unknown groups. Isolated c7655c1 build passed TypeScript, 268 pages, 718 fragments, interactions, exports, facts and repetition checks. 27 short pages and no deep files. Browser checks remain open. Next 20.

- 2026-12-21 · Checkpoint D live · [Deployment ce7a7193](https://ce7a7193.aerospacequant.pages.dev) from f22fbb0. Product commit eb5d3ac passed a separate 163-page build. The branch’s earlier station and operator samples were verified unchanged in the merged history. The 268-page production build matched [both](https://aerospacequant.com/launches/2025/) [years](https://aerospacequant.com/launches/2026/), [mission search](https://aerospacequant.com/launches/?provider=SpaceX&precision=Second), [orbit plots](https://aerospacequant.com/satellites/#station-history), [FCC records](https://aerospacequant.com/satellites/#regulatory), all issuer and other release routes, both sitemaps, three stories, four CSVs and eleven scripts. SATS redirected once. Browser checks remain open. Next 20.
