# Local data desk handoff

The site builds from local snapshots. No new cron jobs, publication hooks, analytics or reader-side API calls were added. The release log in [README.md](README.md) records work by pass. Frozen evidence and the offline prototype remain in this folder.

## Checks before release

After installing the locked dependencies, run `sh tests/check.sh` without network access. The optional dist path also exercises compiled client modules with jsdom. This covers DOM state and navigation logic. Use a real browser to evaluate layout and keyboard focus. The December 14 regression assertions deliberately pin the initial evidence. Review those assertions against revised source captures before changing expected results. Keep the two reduced prototype files frozen.

Use a fresh ignored directory under .runs for the production build. Copy src, public, scripts, pipeline, docs, package files, astro.config.mjs and tsconfig.json into it. Symlink the project's node_modules there. Run the four release commands in [LAUNCHES.md](LAUNCHES.md) from that directory. From the repository root pass the built dist path to `sh tests/check.sh .runs/phase/dist` to validate HTML, canonical URLs and exports.

For interactive acceptance use a phone and keyboard. Start at /launches/2026/, exclude SpaceX, group by vehicle and compare the total to the CSV. Open the copied URL, change provider, use Back and Reset, then use an empty intersection. Test navigation to the evidence tables. Disable scripts for the default cohort. Save a view, reopen via /changes/ and check it after a later release. Verify the bookmark fallback with storage disabled. Remove the view. Repeat with a fiscal issuer anchor and the station page. Record mobile overflow, stale observations and corrections in the release log. Keep publication separate.

## Refreshing an isolated copy

- **Manifest.** The existing evergreen fetch calls pull_launches once. Allow two LL2 requests. The page labels observations older than 24 hours stale. Reconcile IDs across both source slices before comparing display counts. The manifest includes suborbital rows, while the annual ledger excludes them.
- **Annual.** Check the [LL2 budget](https://thespacedevs.com/llapi) against newsroom, research and evergreen requests in the preceding hour. Run `python3 scripts/annual.py` monthly after UTC month end. It checks the prior two months plus newly closed months. Allow up to eight requests. Use `--full` quarterly and for boundary moves. January closes the preceding year. A failed annual refresh leaves rows intact and marks the failed attempt. Investigate duplicate IDs, changed ordinals and unexpected counts against source records before promotion. Old annual files go to pipeline/annual-archive. Recheck redistribution terms before public release.
- **Civilian schedules.** Run `python3 scripts/schedules.py .runs/<slot>/ll2_upcoming.json` against original newsroom list captures with intact file modification times. The observation time is the file write time. Keep copied or redated files out. Missing from the first twelve is a sample gap. The historical schedule series and broader evergreen manifest can have different check times.
- **Quarterly.** Use the [SEC directory](https://www.sec.gov/files/company_tickers.json) to check src/data/issuers.json. Retrieve each [CompanyFacts](https://data.sec.gov/api/xbrl/companyfacts/CIK0001819994.json) using the ten-digit padded CIK, a named user agent with editorial contact, compression and sequential requests. Store complete JSON as .runs/CIKNUMBER.json using digits only for CIKNUMBER. Preserve download timestamps. Run `python3 scripts/quarters.py` then review every changed concept, duration and missing value. The script archives earlier derived ledgers in pipeline/quarters-archive. Review a new fiscal year, changed accounting policies and any amendments against the original filings. Update src/data/outlooks.json and the explanatory text in Outlook.astro only from comparable issuer releases. The older 12-company annual file has a separate refresh and still includes FY2024 for L3Harris.
- **Obligations.** Follow the reconciliation steps below. The [reporting delay](https://www.usaspending.gov/data/about-the-data-download.pdf#page=9) does not guarantee completeness.
- **Civilian orbits.** Station pulls append dated observations. For manual checks use the dated GP files from the group URLs linked on /satellites/ and run `python3 scripts/orbit_history.py .runs/stations.json .runs/starlink.json .runs/oneweb.json .runs/kuiper.json`. Use original timestamps. Each operator sample records the unique ID count, digest, epoch range and count over 48 hours old. Only compare matching group definitions. Keep FCC orders separate.

Stop at a blocked response. Keep incomplete files out of src/data. If a checked release is wrong, restore its previous verified copy in the isolated build, rerun the checks and document the correction with its source and discovery time. Never use a failed check time as a successful data vintage.


## Federal release evidence

The four prime contract award types are grouped by awarding agency and transaction action date. The December 14 capture uses three June windows and one July window. The full June export failed upstream. Each smaller file passed its official count, archived SHA-256 digest and coverage checks. Signed cents reconcile to the recipient, subagency and award-type totals. Retain the purchase order subset independently so corrections can be investigated.

In an isolated tree with the committed archives, reproduce both ledgers offline.

```sh
python3 -B scripts/obligations.py pipeline/PrimeTransactionsAndSubawards_2026-12-14_H16M29S25660724.zip 52588
python3 -B scripts/prime_months.py
python3 -B tests/obligations.py
```

For a later vintage, start in a fresh isolated copy so prior staging files stay intact. The optional command `python3 -B scripts/contract_download.py 2026-06 2026-07` submits smaller windows and resumes outstanding jobs in .runs/prime-downloads. The [transaction download API](https://api.usaspending.gov/api/v2/download/transactions/) returns a status URL and a generated ZIP. The collector stores each exact request, response, completed count, retrieval time and hash. A running job can outlive the poll loop. Running the collector again resumes existing jobs. Inspect terminal failures before changing the scope. Leave capped, missing or conflicting data out.

Preview with `python3 -B scripts/prime_months.py --stage`. This leaves the published file alone. Each packet must come from a later UTC day than every prior packet. Review both signed monthly bridges, including the independent B comparison, changed UEIs and transactions crossing months. Investigate discrepancies at the original transaction key. Run `python3 -B scripts/prime_months.py --promote DIGEST` with the printed digest to archive the exact reviewed inputs under pipeline/prime-downloads/DIGEST and atomically replace the report. Keep the original files at the archive root and commit every new referenced directory with the report. Offline replay uses the report’s history to load the latest two downloads. Compare the replay byte for byte before release. To roll back, restore the previous report from git and replay it. Both original order downloads were made on the same day. A later vintage remains outstanding.
