# Evergreen rewrite brief (for writer agents)

You turn one thin AerospaceQuant reference page (a launch vehicle at /vehicles/<slug>/ or a defense prime at
/defense/<ticker>/) into a page a reader would bookmark: the clearest, best-sourced explanation of this vehicle or
company on the web, with real numbers, a worked example, and the official sources. The page's existing spec
tables and KPI cards stay; your text renders below them and is what gets the page indexed.

## What you write

One file per page: `src/data/deep/vehicles/<slug>.json` or `src/data/deep/defense/<ticker>.json` (lowercase
ticker). Write nothing else. Do not edit `src/data/launch_vehicles.ts`, `defense_primes.json`,
`defense_prime_profiles.ts` or any page; if you find a wrong number there, report it.

```json
{
  "slug": "falcon-9",
  "updated": "YYYY-MM-DD (today)",
  "title": "Falcon 9 Block 5: Payload, Price per kg and Reuse Record",
  "metaDescription": "110-165 chars, says what the reader gets",
  "sections": [
    { "h": "Plain or question-style heading", "paras": ["...", "..."],
      "table": { "headers": ["..."], "rows": [["..."]] } }
  ],
  "faqs": [ { "q": "Real question people search", "a": "2-4 sentence direct answer" } ],
  "sources": [ { "title": "Falcon User's Guide (2025)", "url": "https://...", "publisher": "SpaceX" } ]
}
```

- `table` is optional per section. `paras` may contain `<a href="/...">` links to real AerospaceQuant pages
  (check `dist/<path>/index.html` exists: /launches/, /satellites/, /defense/<ticker>/, /vehicles/<slug>/,
  /calculators/<slug>/, /guides/<slug>/, /news/<slug>/) and `<strong>`. No other HTML.
- `title` at most 65 characters. No "Ultimate", "Complete Guide", year stuffing.

## What good looks like

700-1,200 words across 4-7 sections, every paragraph specific to THIS vehicle or company (if a paragraph would
read the same on another page, cut it). Depth comes from substance:

**Launch vehicle**
1. What it is and who flies it, in two plain sentences.
2. Performance: payload to LEO/SSO/GTO with the configuration (expendable vs. booster recovery), fairing size,
   from the provider's user's guide or official vehicle page.
3. Flight record: launches, failures, reuse (booster flights, turnaround), as of a stated date (Launch Library 2,
   provider page, or FAA/NASA records).
4. Price and cost per kg: list price if published, AerospaceQuant's cost-per-kg math shown step by step (a table
   is ideal; label it as our calculation), and how rideshare pricing compares where relevant.
5. Who uses it (NASA, NSSL/Space Force, commercial constellations) and what is next (upgrades, retirement).
6. Link our launch manifest, the cost-per-kg and delta-v calculators, and close competitors' pages.

**Defense prime**
1. What the company makes and who pays it (government vs. commercial share), in two plain sentences.
2. The latest 10-K: revenue, net income, margin, operating cash flow, backlog, by segment, with the fiscal year.
   Headline figures MUST match `src/data/defense_primes.json` (check_deep.py checks); add segment detail from the
   10-K itself (cite the filing's exact sec.gov URL, not the EDGAR search page).
3. A worked example from the numbers: cash conversion (OCF / net income), margin vs. peers, or backlog cover
   (backlog / annual revenue), shown step by step.
4. The programs that drive the numbers (named contracts and platforms, with DoD announcement links).
5. Risks the 10-K itself names (fixed-price charges, program delays, customer concentration).
6. Link our 10-K scoreboard, peers' pages and relevant news.

Both: 4-6 FAQs genuinely different from the headings (what people type into Google), each answered in the first
sentence. 2-6 sources, primary first: SEC filings (sec.gov/Archives/...), DoD contract announcements, NASA,
Space Force/SSC, FAA, the provider's user's guide or official page. Only cite a URL you actually opened and that
says what you claim; never a homepage.

## Rules

- Never write a figure from memory. If you cannot verify a number, leave it out.
- Say which date or fiscal year every number applies to ("as of December 2026", "fiscal 2025").
- No investment advice (no "buy", price targets). Explain the business and the physics.
- Plain American English, short sentences. No em dashes. No hype words (massive, stunning, unprecedented,
  revolutionary, titans, game-changer, unlock, supercharge, landscape, delve).
- Do not use the owner's Chrome; do not work around a site that blocks you (403/401): use another official source.

## Before you finish

`npm run build && python3 pipeline/evergreen/check_deep.py <section>/<slug>`; fix everything it reports.
Report back: section/slug, word count, sources used, anything you could not verify or that looks wrong in the
site's data files.
