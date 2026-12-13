# Evergreen push: runbook (AerospaceQuant)

Trigger: the owner says "next evergreen push" (or similar). Ongoing, never "done".
Goal: topical authority for space and defense: the reference people bookmark (free data pages + sourced
explainers), not a pile of templated pages. Written so any model can run it.
Model: DollarQuant's routine (`/Users/peterfoy/code/dollarquant/pipeline/evergreen/`, read only).

## What exists (2026-12-13)
- Evergreen sections: /vehicles/<slug>/ (14), /defense/<ticker>/ (12), /guides/<slug>/ (6), /calculators/<slug>/ (8),
  hubs /launches/, /satellites/, /defense/, /vehicles/.
- Data: `scripts/fetch_data.py` pulls Launch Library 2 (launches.json), CelesTrak stations (satellites.json) and
  SEC EDGAR 10-K facts for 12 primes (defense_primes.json). `scripts/check_facts.py` checks the built site
  (em dashes, broken links, NaN, primes sum). `src/data/facts.ts` holds cited physical/RF constants.
- Thin pages (under ~250 words unique to the page) render `noindex, follow` and stay out of the sitemap until
  rewritten: every vehicle and defense-prime page without `src/data/deep/<section>/<slug>.json`
  (`src/lib/deep.ts`). Adding the deep file re-indexes the page automatically.

## Each push (about 30-45 min)

1. **Sync.** `git log --oneline -15`; note what changed since the last line of `log.md`.
2. **Data + facts.** `python3 scripts/fetch_data.py` (LL2 free tier: ~15 requests/hour, so at most once per
   push), then `npm run build && python3 scripts/check_facts.py`. Fix every finding. Check the launches page lists
   no flown launch as upcoming.
3. **Repeated text.** `python3 pipeline/evergreen/dupe_check.py dist vehicles defense guides calculators`.
   Gate: under ~5% repeated per section (the data tape and nav cards are fine). Remove template blocks that
   repeat across pages; never add shared "padding" paragraphs.
4. **P1 slice** (one data page per push, see priorities).
5. **P2 rewrites.** `python3 pipeline/evergreen/backlog.py`, take the next 12 from `queue.md`. Launch 4
   general-purpose writer agents in parallel, 3 pages each, prompt: "Follow pipeline/evergreen/DEEP_BRIEF.md
   exactly for these pages: defense/lmt, defense/rtx, defense/noc. Today is YYYY-MM-DD." Writers may use
   WebFetch/WebSearch for primary sources; never the owner's Chrome, never work around blocked sites.
6. **Review.** `npm run build && python3 pipeline/evergreen/check_deep.py`. Spot-read at least 2 pages end to
   end and redo one worked example's arithmetic. Fix or drop anything wrong.
7. **Ship.** `npm run build` must pass; commit only our files with the Peter Foy identity and the
   Co-Authored-By trailer. Deploying is the owner's main chat's job unless the owner says otherwise.
8. **Log.** Append one line to `log.md`: date, push #, data page, pages rewritten, fixes, commit.
9. **Report** in plain words: what changed, what's next, counts left (`queue.md` header).

## Priority order

- **P1. Free data pages** built from public data we already pull (or can pull in one script):
  1. **Launch tracker** `/launches/2026/` (then one per year): orbital launches this year by provider, by
     country and by vehicle, success/failure, month-by-month chart, table of every launch, "what changed this
     week" linking our news. Source: LL2 `/launch/previous/?net__gte=2026-01-01` (paginate, 100 per page;
     cache to `src/data/launches_year.json` in fetch_data.py). Methodology + dated "as of".
  2. **Defense primes financials tracker** `/defense/financials/`: revenue, net income, margin, OCF and R&D by
     year for the 12 primes (5 fiscal years from the same SEC XBRL companyfacts calls fetch_data.py already
     makes), margin and cash-conversion rankings, per-company sparkline, fiscal-year caveats (L3Harris FY2025
     annual revenue is not tagged in XBRL; fetch_data.py now pairs every metric with the revenue year).
  3. **Orbital objects / ISS tracker** upgrade of /satellites/: ISS and Tiangong altitude history (store each
     fetch's elements in a small history file), reboost events visible as steps, objects by group (stations,
     Starlink, OneWeb counts from CelesTrak GP groups), plain explanation of decay and reboosts.
  4. DoD contracts tracker `/defense/contracts/` from the USAspending API (war.gov listings are 403 to us;
     label the ~90-day DoD reporting lag). Aim and order of all P1 builds: `pipeline/CATEGORY_KING.md`.
- **P2. Rewrites** of thin vehicle and prime pages, 12 per push from `queue.md` (DEEP_BRIEF.md).
- **P3. Guides:** new explainers people search (how NSSL Phase 3 lanes work, what a static fire tests, how DoD
  contract announcements are read, orbital debris rules), same bar as P2, each tied to our data or calculators.
- **P4. Calculators/tools:** review the 8 calculators against `facts.ts`; add worked examples and sources.
- **Every push:** data refresh + facts check, repeated-text check, merges if two pages cover the same thing
  (301 in `public/_redirects`, both slash forms).

## Known issues (oldest first; delete when fixed)
- L3Harris: SEC XBRL has no full-year FY2025 revenue tag, so /defense/lhx/ shows fiscal 2024 (ended 2025-01-03)
  until fetch_data.py learns to read the 10-K's annual total another way.
- 11 news covers committed before 2026-12-13 have no recorded source and several look AI-generated (story-specific
  scenes of real hardware). Replace with credited official photos (news_figures.py --nasa, DVIDS, Commons).
- Many older news sources cite homepages (congress.gov, rtx.com/news, sec.gov EDGAR search) instead of the
  exact page. `python3 pipeline/news_qa.py <slug>` prints a NOTE for each.
