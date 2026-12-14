# AerospaceQuant product desk

Living Phase 1 plan · December 14, 2026

**Start here in a new chat.** Work in AerospaceQuant only. Read [the audit](RESEARCH.md), [the launch brief](LAUNCHES.md), [the existing strategy](../../pipeline/CATEGORY_KING.md), [evergreen process](../../pipeline/evergreen/EVERGREEN.md) and [newsroom rules](../../pipeline/AUTORUN.md). Open [the working comparison](report.html). Check git status and active work before editing. Pick the first unfinished pass, implement and test it, then update this log. If another desk has advanced the build, verify its output and move forward.

## Why someone would return

A solo founder has built a news-led portfolio. News brings a reader in. Give them a free, durable way to check the story, put it in perspective and see what changed the next time they visit. Keep maintenance realistic for a small team. Preserve the independent newsroom, existing URLs, editorial standards and publishing process. Leave MLQ and sibling projects untouched.

Aim to be the public record of the space business. A curious reader can check a claim about a record year. An industry analyst can reconcile a company's growth with its filings. A reporter can cite the exact period and download the underlying comparison. FlightQuant owns passenger travel, airline performance and commercial airliner orders. This desk owns orbital activity, space companies and historical aerospace spending. Keep procurement analysis at the level of public financial aggregates and orbital products civilian.

## Phase 1 scorecard

Four builds in the founder's strategy, eight reader tasks. **0/8 accepted on the public site under these new criteria.** All eight tasks now have local implementations with varying evidence coverage. See [refresh and recovery instructions](OPERATIONS.md). Count a task once readers can complete it on mobile, inspect sources and freshness, reproduce the answer and still get an honest result after a failed refresh.

|Task|Reader question|Evidence required for acceptance|
|---|---|---|
|1 · Launch pace|Who explains the change this year?|Matched periods, monthly totals, contribution by provider, geography and vehicle, shareable filters and export reconcile.|
|2 · Outcomes|How often has this vehicle succeeded?|Show the exact cohort, sample size, separate outcomes, unknowns and evidence for family mappings.|
|3 · Schedule changes|Has this civilian mission moved since I checked?|A dated before/after record, date precision, latest confirmed status and explicit gaps.|
|4 · Financials|Which companies are growing and generating cash?|Quarterly comparisons tied to filings, comparable periods, units and missing values visible.|
|5 · Earnings history|What changed in management's outlook?|An issuer timeline compares two dated disclosures, separates guidance from actuals and explains revisions.|
|6 · Public spending|Which primes gained share of reported obligations?|Month, service and prime totals reconcile to a dated federal download with revisions and lag visible.|
|7 · Civilian orbit trends|How is a constellation or station changing?|Observed counts or altitude trends show coverage, missing days and separate regulatory context.|
|8 · Follow changes|What's changed since my last visit?|Save a view locally, reopen it after a new snapshot and inspect a sourced difference or an explicit unchanged state.|

## Local checkpoint · December 14

|Tasks|Working locally|Evidence still needed|
|---|---|---|
|1–2|/launches/2026/ with 565 attempts, matched filters, aggregate CSV and LL2 family evidence|Browser checks, reuse review and next real rollover after simulated close|
|3|/launches/ with 36 observations for four civilian missions and a separate refreshed manifest|First real date change. Repeated reports to date are unchanged|
|4–5|/defense/financials/ with 21 issuers, 158 fiscal periods and four issuer outlook histories with eight disclosures|All revenue cells covered. Verify remaining income and cash gaps on refresh. Annual hub shows both latest filings and common FY2025|
|6|/defense/contracts/ with 675,390 June and July transactions covering A/B/C/D and an independent purchase-order check|Synthetic revision and rollback passed. Repeat with a later reporting day|
|7|/satellites/ with station altitude changes and two checks per sampled operator and four dated FCC records|Continue collection for longer trends|
|8|/changes/ and local saved views across all five pages|Phone and keyboard verification after compiled DOM tests|

**Next pass** is live HTTP and export verification. The owner authorized production release on December 14 and waived the interactive browser checks for this release. Record those checks as skipped. Keep observed evidence and outstanding real refresh checks separate from deployment status.

## Sequence and checkpoints

Budget 22–28 focused passes. Split any pass when evidence or usability needs work. These are planning estimates. A complete, independently useful wave is a good place to pause or transfer desks.

### A · Launch Data Center, 5–6 passes

Follow [LAUNCHES.md](LAUNCHES.md) from A0 through A4, with A5 available for corrections. Start by aligning existing displays. Ship the annual record before expanding schedules. Pause when tasks 1–3 pass and a reader can explain the year without opening a news story.

### B · Space and defense companies, 5–7 passes

1. Audit the existing 12 issuers. Match the strategy's proposed expansion list by legal entity and CIK, including ticker changes. Resolve the ECHO entry before onboarding it. Pilot one incumbent and one space company with different disclosure patterns.
2. Build a quarter ledger keyed by CIK, period, fiscal basis, accession and concept. Preserve amendments and prior snapshots. Separate instant cash balances from period flows. Derive a standalone quarter only from aligned cumulative periods and disclose the calculation.
3. Launch /defense/financials/ with revenue, operating margin, operating cash flow and cash. Show source cells and export. Flag fiscal offsets. Resolve the known L3Harris gap against its filing before claiming a common year.
4. Add backlog and guidance from dated disclosures with original definitions. Leave gaps when issuers change scope. Do not rank incompatible measures.
5. Link earnings stories to issuer history. Test the same issuer across an amendment, a missing quarter and a fiscal rollover. Use extra passes to expand coverage and reconcile totals.

Checkpoint for tasks 4–5: reproduce two issuers' figures and one outlook revision from the linked documents. A stale input must leave the last verified period visible.

### C · Public obligations, 4–5 passes

1. Save a bounded USAspending extract and its query. Define agency scope, action date, prime award type, recipient identifiers, signed amounts and reporting cutoff.
2. Deduplicate transaction revisions, preserve negative changes and distinguish subsidiaries from parents using dated evidence. Compare a closed month with the official download.
3. Publish /defense/contracts/ with monthly obligations by prime and service, an incomplete-period marker and a bridge from prior to revised totals. Keep announcement values, ceilings, outlays and recognized revenue separate.
4. Backtest late reports and corrected recipients. Add a fifth reconciliation pass if necessary. Accept task 6 after reproducing the same month across two snapshots and explaining the difference. Keep blocked sources blocked.

### D · Civilian orbit history, 4–5 passes

1. Start collecting dated civilian station samples by stable catalog ID, retaining observation epoch and retrieval time. Remove positional fallbacks.
2. Show historical altitude trends on /satellites/ with units, method and gaps. Attribute events only with independent documentation.
3. Add civilian operator group histories with explicit inclusion rules. Explain changes in catalog coverage. A catalog entry alone cannot establish service status.
4. Link dated FCC orders separately, matching operator and generation before comparing counts. Test missing groups, duplicate IDs and stale epochs. Use another pass for coverage gaps. Accept task 7 once two real snapshots support a defensible comparison.

### E · Return visits and handoff, 4–5 passes

1. Give views stable URLs and save selected comparisons locally without accounts.
2. Compare saved snapshot IDs with the latest good release. Explain source corrections separately from new activity.
3. Add contextual story links and a weekly changes page built from verified differences. Keep news production independent.
4. Test cold starts, storage disabled, expired snapshots, mobile, keyboard, export, canonical URLs and refresh failure. Document recovery and optional additional fixes. Accept task 8 after a second visit works across a real refresh.

## Operating rhythm

Review weekly by entry page and cohort. Track visits from relevant articles, completed comparisons, evidence clicks, exports, saved views and seven-day returns alongside stale feeds, corrections and unexplained differences. Establish a baseline before setting targets. If readers open charts but cannot reproduce a number, improve definitions and drilldowns first. If one filter repeatedly attracts return visits, deepen that history before opening more categories. Keep core evidence free. Consider alerts or licensed exports only after demonstrated repeat use and a rights review.

At each checkpoint record the artifact, checks, public status, remaining gaps and next pass. Follow the existing release process. A local demo is never evidence of a public release.

## Release log

- 2026-12-14 · Discovery and local prototype complete. [Report](report.html) covers two matched windows. Offline checks and phone/desktop smoke tests passed. No public changes. **Next: A0**, shared launch status and freshness rules.
- 2026-12-14 · A0 · Local only. Shared manifest, header and homepage, 24-hour stale threshold and atomic bounded fetch. Offline tests/manifest.mjs and isolated 110-page build passed. All 18 scheduled IDs match in order across both pages, 35 unique reports. Legacy precision and default orbits remain uncertain until a new capture. Next A1.
- 2026-12-14 · A1 · Local LL2 2.3 ledger, six pages, 565 distinct IDs. All reduced fields matched the frozen files. tests/annual.py covers corrections, rollover, interruption, duplicates and paging. Run scripts/annual.py manually monthly with quota reserved, --full quarterly or for boundary corrections. Previous releases archived on refresh. Aggregate exports only pending rights review. Next A2.
- 2026-12-14 · A2 · Local annual route, story links, matched bars, four filters, URL state and aggregate CSV. tests/comparison.mjs reproduces 281 vs 284 and 151 vs 132, every breakdown nets to -3. Browser checks deferred to A5. Next A3.
- 2026-12-14 · A3 · Local outcomes and row evidence, including filtered exclusions. Mixed fixture returns 1/3, empty rate blank, 2026 returns 273/281. No family aggregation. Next A4.
- 2026-12-14 · A4 · Local civilian histories from seven existing LL2 file observations. Four missions, no observed moves. Earlier, later, timezone, precision, absence and return fixtures passed. Import new newsroom captures manually with scripts/schedules.py. A real move remains unverified. Next A5.
- 2026-12-14 · A5 · Isolated 111-page build, facts and annual HTML passed. Repetition 2/0/0/0% in runbook order. No deep files. No in-app browser connected, so phone, keyboard and live refresh acceptance remain open. No release. Next B1.
- 2026-12-14 · B1 · Local issuers.json reconciles 12 incumbent CIKs plus nine additions (RKLB and KTOS already present). ECHO is EchoStar CIK 1415404, formerly SATS from the [ticker notice](https://www.sec.gov/Archives/edgar/data/1976322/000182912626007057/themes_497.htm). Rocket Lab and Lockheed Martin pilot, L3Harris exception review. Next B2.
- 2026-12-14 · B2 · Local USD quarter ledger with accession history and aligned cumulative subtraction. Three FY2025 totals reconcile, missing quarter, amendment and balance fixtures passed. [L3Harris FY2025](https://www.sec.gov/Archives/edgar/data/202058/000020205826000015/hrs-20260102.htm) confirms $21,865m despite a three-month XBRL context. Next B3.
- 2026-12-14 · B3 · Local /defense/financials/ includes 21 quarters, exact dollar export, margin and year-over-year growth, source cells and dated CIKs. Annual legacy hub flags mixed years. Rechecked annual ties and balances. Next B4.
- 2026-12-14 · B4 · Local Lockheed Martin July and October 2026 guidance and backlog linked to both original disclosures. Both range endpoints and midpoint increased $250m. Other issuers unranked. Next B5.
- 2026-12-14 · B5 · Local issuer links on relevant stories, quarterly route in sitemap. Amendment and missing-quarter cases passed. First expansion download timed out. Retrying compressed files while working on C. No public changes. Next C1.
- 2026-12-14 · C1 · Local scripts/contracts-query.json and original federal ZIP in pipeline. 92,735 prime transactions for DoD as awarding agency, type B purchase orders, June and July 2026 by action date. December 14 download. No announcements or subawards. Next C2.
- 2026-12-14 · C2 · Local obligations.py reconciled service and recipient UEI sums to signed cents. 92,735 unique keys, 12,686 recipient buckets. June $1,077,162,381.49 and July $983,015,140.94. Subsidiaries remain separate. Next C3.
- 2026-12-14 · C3 · Local /defense/contracts/ shows UEI share changes for largest 30, residual, full CSV, service table, negative amounts, lag and source files. July check shows $0 bridge. Next C4.
- 2026-12-14 · C4 · July-only federal ZIP (52,588 transactions) ties to July subset with no differences. Offline duplicate, reassignment, removal, late and negative adjustments passed. Same-day repeat only, pending a later vintage. No public release. Next D1.
- 2026-12-14 · B6 · Local expansion reached 21 issuers and 158 fiscal periods, six revenue gaps. Direct quarter facts preferred after finding a $1,000 ASTS rounding difference. Three pilot FY totals, amendment, missing-quarter and balance tests still pass. Next D1.
- 2026-12-14 · D1 · Local station collection now keyed by 25544 and 48274 without positional fallbacks. Verified five dated samples from four historical commits and a fresh CelesTrak download. Three distinct epoch pairs. Next D2.
- 2026-12-14 · D2 · Daily UTC altitude table shows December 11, 12 and 14. December 13 explicitly missing. Last observed ISS apogee 421.9 km vs 422.1 km on Dec 12. No causal inference. Local only. Next D3.
- 2026-12-14 · D3 · Local CelesTrak groups show one baseline each. Starlink 11,152 IDs, OneWeb 683 and Kuiper 427. Missing, duplicate and stale epoch fixtures passed. No service-status or growth claims. Next D4.
- 2026-12-14 · D4 · Local FCC Gen1 context matched to Kuiper, March 8 modification and 2026 order linked separately. No ratio across unmatched generations. Station history spans three observed days. Operator changes await a later release. Next E1.
- 2026-12-14 · E1 · Local URL-keyed saved comparison store. Cold start, round trip, removal, invalid paths and unavailable storage covered in tests/saved.mjs. Next E2 reader controls.
- 2026-12-14 · E2 · Local follow controls for annual cohorts, civilian history, quarterly figures, obligations and stations. Explicit unchanged state and new, removed or revised records. Annual links to current LL2 evidence. Saved files stay in browser storage. Next E3.
- 2026-12-14 · E3 · Local /changes/ links back to observed station differences and civilian checks. News templates link relevant stories without touching news.json. Noindex for the personal utility. Next E4.
- 2026-12-14 · E4 · Local 114-page build and tests/built.py passed. Both monetary exports tie, canonical and no-script content verified. Interrupted annual and manifest writes retained last good figures. Storage tests passed across real station snapshots. Browser unavailable, leaving interactive mobile, back navigation and keyboard checks open. Next E5 hardening and handoff.
- 2026-12-14 · E5 · Local hardening and [operations handoff](OPERATIONS.md). Fresh 16:38 UTC LL2 manifest reconciled 45 rows to 42 missions, 10 scheduled, 15 resolved and 17 uncertain. Updated search, quarterly overview, export outcomes and saved correction labels. Moved existing exhibit interfaces into TypeScript to clear two import errors. Final isolated Astro build 114 pages, tsc, sh tests/check.sh .runs/phase/dist, facts and git diff --check passed. Repetition 2/0/0/0%, no deep files. Word-count review flagged 19 pages including the noindex changes utility. No deploy or newsroom edits to news.json. Next browser QA and later-vintage checks above.
- 2026-12-14 · F1 · Revalidated against newsroom HEAD 6497add. Eight dated LL2 captures now show unchanged schedules through 17:07 UTC. Isolated 117-page build, TypeScript, exports, facts and repeated-text gates pass. Four new public paths still 404. First checkpoint prepared. Next F2 operator comparisons.
- 2026-12-14 · F2 · Verified first GitHub checkpoint 83e3093 on product/phase-1, main unchanged. Two GP checks 121 minutes apart show identical ID membership in each group. Starlink epochs over 48 hours old rose from 58 to 62. Weekly and saved comparisons now separate age and membership. Real two-snapshot comparison and equal-count membership replacement fixture pass. Next F3 schedule and saved evidence.
- 2026-12-14 · F3 · Civilian histories now show dated before and after reports, precision, latest confirmed status, gaps and mission anchors. Saved changes link to source sections for schedules, quarterly filings and orbits. Paired, first-only, absent and moved cases pass. Four real pairs remain unchanged. Next F4 broaden signed prime transactions.
- 2026-12-14 · B7 · Added Planet Labs FY2027 history from September 3 and December 10 SEC exhibits. Paired forecast versus reported Q3, verified $2.07m above range and $3m lower full-year midpoint. LMT midpoint test also passed. Both timelines are now at issuer anchors and included in saved comparisons. Next F4.
- 2026-12-14 · E6 · Saved URL normalization now ignores campaign tags, orders annual filters and scopes issuer, quarter and civilian mission anchors. Tests distinguish PL from PLTR and keep expired annual selections visible. Next F4.
- 2026-12-14 · E7 · Dev-only jsdom tests exercise built modules against rendered HTML. URL restoration, Back, reset, empty filters, CSV, storage denial, deletion, issuer and mission scoping, and a return visit across two real group checks pass. No personal Chrome use or physical viewport claim. The 117-page build and all prior gates pass. Next F4.
- 2026-12-14 · F4 · Verified checkpoint 1ac9ab6 on product/phase-1. June bulk job failed upstream. Three contiguous June extracts plus the July extract delivered 675,390 prime transactions across A/B/C/D. Independent raw decimal sums and integer-cent sums agree at $44,455,781,955.52 and $46,075,995,357.22. Type B matched all 92,735 previous records. Next F5 public aggregate tables and exports.
- 2026-12-14 · F5 · Full obligation tables and exports are local. 25,328 recipient buckets and all subagencies tie to monthly totals. Existing purchase order comparison remains downloadable separately. 117-page build, TypeScript, facts, duplicate text, saved views and both CSV totals passed. Next F6 harden repeated snapshots and evidence.
- 2026-12-14 · F6 · Folded in mobile table scrolling, skip navigation, focus preservation and accessible annual totals. Updated federal runbook. Local production build, TypeScript, rendered DOM tests and fact checks pass. No interactive browser or production acceptance claimed. Next F7 verify replay from the original archives and push the checkpoint.
- 2026-12-14 · F7 · Rebuilt both obligation datasets offline from the six original federal ZIPs in the product/phase-1 worktree. Both matched byte for byte. The 117-page release candidate passed TypeScript, exports, static routes, compiled DOM tests, facts and 2/0/0/0% repetition. No deep files. Checkpoint ready for branch push. Awaiting live browser and site release decisions, plus a later federal vintage and civilian schedule move.
- 2026-12-14 · G1 · Rechecked f21aa89. Four new routes still return 404. Chrome attachment and tab cleanup failed on a desktop network policy error after owner approval. Federal replay matched byte for byte. Added staged comparisons with dated manifests, separate archive keys and tests for signed corrections, reassignments and moved action dates. Next G2 show the reconciliation to readers.
- 2026-12-14 · G2 · Added reader-facing prior and current amounts, adjustments, UEI changes and prior file links for future downloads. First release now explicitly identifies the missing later comparison. Updated recovery instructions and CSV tests. TypeScript, signed reconciliation fixtures and whitespace checks passed. Next G3 retain every civilian observation for weekly reporting.
- 2026-12-14 · G3 · Replayed eight original captures and preserved all 32 dated observations for the same four missions. Original endpoints and reports match. Partial feeds are rejected before creating false gaps. Recovery test passed. Next G4 constrain weekly summaries to actual observations.
- 2026-12-14 · G4 · Weekly changes now use seven UTC dates across the latest desk observations. Compared the first and last in-week operator checks, made schedule gaps explicit and linked both Planet disclosures. Tested week boundaries, year changes, reversals, gaps and missing pairs. 117-page build and export checks passed after fixing an Astro expression. Next G5 add LL2 family evidence.
- 2026-12-14 · G5 · Added source family and ID labels to annual evidence and a single-family filter. All families including unmapped match independent row selections and URL and CSV scope. Current data includes 440 overlapping memberships and 57 unmapped attempts. G4 full checks passed including compiled DOM interactions. Next G6 rehearse December rollover and verify saved family views.
- 2026-12-14 · G6 · Tested January rollover with a simulated two-year December close. Both windows reopen October, retain prior checks and advance to the correct January boundary. Preserved frozen audit assertions against the dated archive while making active UI totals release-aware. Next G7 rehearse promotion and rollback with synthetic ZIPs.
- 2026-12-14 · G7 · Temporary ZIPs exercised both months and all four award types through dry run, wrong digest, signed and recipient revisions, identical replay, repeated vintage rejection and rollback. Real 117-page build, TypeScript, filters including saved Falcon 9, CSV, facts and compiled DOM passed. 19 word-count flags, 2/0/0/0% repetition. Next check Chrome after the desktop update, confirm release path and collect later evidence.
- 2026-12-14 · H1 · Rechecked 5624ff5 and reconciled all 12 latest annual revenue and operating cash cells to the quarterly ledger by accession, interval and USD. L3Harris annual now uses the verified FY2025 context. Combined totals use exact dollars. Tested unrelated contexts and dates. Next H2 expose a common year and report quarter-to-annual residuals.
- 2026-12-14 · H2 · Added annual sources and a common FY2025 comparison with an exact-dollar CSV. Across 12 issuers annual revenue was $443,077,045,000 and operating cash flow $46,869,852,000. Annual less summed quarterly revenue was −$1m for GE and +$1m for TDG. All cash flows tie. Unit fixtures passed. Next H3 recover six historical revenue gaps with explicitly scoped concepts.
- 2026-12-14 · H3 · Recovered six revenue amounts through exact FY2025 AVAV and LUNR concept changes and comparative disclosures. All 158 revenue rows populated. Verified original snapshot against archived bytes. Tested duplicate periods, stale inputs, lost rows and lost cells. Next H4 link every covered issuer in earnings headlines and label the old aggregate story.
- 2026-12-14 · H4 · All 21 issuer names and multi-company headline matches tested. Added dated context for the $444.2B story without editing newsroom data. Built annual comparison passed facts and interaction tests. Next H5 run full release verification, check remaining missing financial fields and document refresh.
- 2026-12-14 · H5 · Reviewed all remaining missing cells. 14 operating income, 15 balance and two operating cash flow gaps. GE and HII restricted-cash totals and GD continuing operations are different measures. Documented paired annual and quarterly refresh. Next H6 expose coverage and exclusions and run final checks.
- 2026-12-14 · H6 · Growth screen now counts only issuers with comparable revenue and cash flow and identifies excluded rows. Recalculated the count from the built CSV. 117-page build, TypeScript, unit tests, compiled interactions and exports passed. Zero broken links, 18 word-count flags and 2/3/0/0% repetition. Chrome read a blank tab but blocked local navigation and cleanup. Viewport reset and server stopped. Next release work awaits working browser navigation, release direction and later observations.
- 2026-12-14 · I1 · Verified 59efcaa and four public 404s. One bounded LL2 list request at 19:06 UTC added the ninth observation of each civilian mission. All dates remain unchanged. The provider documents free API access and 15 requests per hour, without explicit downstream reuse terms on that page. Next I2 review other civilian operator orders.
- 2026-12-14 · I2 · Reviewed FCC orders DA 26-36, DA 23-362 and DA 26-1273. Added dated Gen2, OneWeb US market access and Starmind context alongside Kuiper. Starmind has no matched catalog observation. Used the published copy of the order for verification when the FCC PDF did not open in the research tool. Added reciprocal story links and a built-page source check. Next I3 add weekly launch outcomes and newsroom context.
- 2026-12-14 · I3 · Added weekly resolved outcomes with manifest anchors, a separate publication-date story list and links from the latest annual page. Tests passed for duplicate records, pending reports, cutoffs, empty weeks and all three outcomes. Next I4 protect manifest refresh and check real schedule revisits.
- 2026-12-14 · I4 · Rejected truncated, duplicate and uncounted manifest slices before replacement. UTC date labels now convert offsets, reject impossible dates and avoid assuming the host time zone. Unit checks and interrupted refresh tests passed. Next I5 verify compiled weekly links and an unchanged revisit across real schedule captures.
- 2026-12-14 · I5 · Fixed operator link compilation and removed repeated main-story links from unrelated news cards. Built 117 pages with seven weekly outcome anchors, four unchanged nine-check histories and all operator sources. Compiled saved mission comparison passed across the 17:07 and 19:06 UTC releases. TypeScript, exports, facts, offline tests and 2/3/0/0% repetition passed with 17 short pages. No change to release or Chrome access. Next verify phone and keyboard, release routing and later-source changes.
- 2026-12-14 · J1 · Reviewed September and December AVAV and August and November LUNR SEC exhibits. Eight original disclosures now span four issuers. Added scope and backlog definitions, with tests for duplicate dates, incomplete evidence, fiscal rollovers and measure changes. Weekly comparisons now use the same validated timeline. Next J2 render guidance, revisions and recorded results.
- 2026-12-14 · J2 · Replaced the two-issuer template with per-disclosure target, interval, change and actual rows. Added AVAV and LUNR story links, backlog definitions and a source-linked forecast CSV with missing fields left empty. TypeScript and diff checks passed. Next J3 check scoped saved revisions and CSV against the SEC ledger.
- 2026-12-14 · J3 · Verified eight CSV rows against quarterly dollar amounts, sources, date links and forecast midpoints. A saved AVAV outlook reopens with the December disclosure only and the appropriate issuer anchor. Compiled interactions, 117 pages, TypeScript, exports and factual checks passed. Next J4 audit every product evidence link and deep anchor.
- 2026-12-14 · J4 · Checked all 309 product fragments across 117 HTML pages for a unique destination and added the audit to tests/check.sh. No missing or duplicate targets. Next J5 compare deployed product evidence with the candidate build and document the outstanding gates.
- 2026-12-14 · J5 · Added read-only release comparison for canonical URLs, main content, evidence destinations and three CSVs. Local tests accepted the exact build and rejected changed evidence, links, canonical and CSV data. Public check stopped on /launches/2026/ HTTP 404. Last Chrome QA tab no longer exists. Next J6 verify checkpoint and release status.
- 2026-12-14 · J6 · Owner authorized production and waived browser checks. All 86 current sitemap entries remain, with three indexable product additions. Newsroom JSON matches current main. Exact output passed TypeScript, 117 pages, 309 anchors, exports, offline checks, facts and compiled interactions. 17 short pages, 2/3/0/0% repetition. Next J7 production upload and HTTP verification.
