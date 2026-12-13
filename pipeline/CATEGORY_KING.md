# AerospaceQuant: category-king spec (one page, 2026-12-13)

Same template as every Quant site: follow the leaders, beat them on primary documents + free data, ship big
things. Additive only: nothing here replaces AUTORUN.md, WRITER_BRIEF.md or EVERGREEN.md; it sets their aim.

## Leaders we follow (and what we copy)
| Leader | What readers get there | Our version |
|---|---|---|
| SpaceNews / Payload | Space business, launch and policy news, daily | Same beats, every story built on the primary document (release, filing, bill text) with a chart/table |
| Breaking Defense | Programs, contracts, budget | Same, contract stories only with a reachable primary source |
| Next Spaceflight / RocketLaunch.live | Launch schedule and history | Launch Data Center (below) |
| GovConWire / HigherGov | Who won which contract | Defense Contracts Tracker (below), from USAspending |
| Quilty / BryceTech (paid) | Space economy numbers | Free company financials from SEC XBRL |

## The 4 big builds (in order; each one is a data page that news stories link into)
1. **Launch Data Center** `/launches/2026/` (EVERGREEN P1.1): every orbital launch this year by provider,
   country, vehicle and site; success rate; month-by-month chart; upcoming NETs with slip history. Source: LL2
   (cached once per push; free tier ~15 req/h).
2. **Space & Defense Financials** `/defense/financials/` (P1.2), extended to the space names the scanner
   already tracks (RKLB, ASTS, PL, LUNR, RDW, BKSY, IRDM, VSAT, ECHO, KTOS, AVAV): revenue, backlog, margin,
   cash by quarter from SEC XBRL. Every earnings story links to its company row.
3. **Defense Contracts Tracker** `/defense/contracts/` (P1.4, upgraded): DoD contract obligations by prime,
   service and month from the USAspending API (`api.usaspending.gov`, official, works for us; war.gov listings
   return 403). Label the lag: DoD procurement data in USAspending is published with a ~90-day delay. Data page
   only; daily contract news still needs a reachable primary source per AUTORUN.
4. **Orbit Tracker** `/satellites/` (P1.3): stations' altitude history, constellation counts by operator from
   CelesTrak, set against FCC-authorized totals (Starlink, Amazon Leo, OneWeb, Starmind).

## News refocus: big stuff
Priority in every slot: (1) launches that matter (national security, crewed, NASA, new vehicle, failures),
(2) contracts/deals with dollar values and a primary source, (3) earnings/guidance of tracked companies,
(4) laws, budgets and FCC/FAA decisions. Skip filler. Each story ends by pointing to the matching data page.

## Headlines (applies now; also in WRITER_BRIEF.md)
Write the news as a plain sentence a reader would say: who did what, with the number. Ban the robotic
"Number: Generic Tag" / "Name: What It Means" colon formula. Good: "Blue Origin Raises $10B+ at $140B
Valuation After 120 New Glenn Orders". Bad: "$10B Raise: What It Means for New Glenn".

## Quality gates (unchanged)
No templated or thin pages (thin stays noindex), every number dated and sourced, own math labeled, never work
around a blocked site, evergreen runs only on "next evergreen push".
