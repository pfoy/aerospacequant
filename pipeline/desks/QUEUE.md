# Planned story queue (owner 2026-12-15: MLQ rotation; top up quiet slots from here after breaking news)

Use after the hits scan, official scans and desk research are done, when a slot has room. Before writing, grep `src/data/news.json` for the topic. Every piece needs a fresh hook or new data (a number that changed, a date that is coming), primary sources, and a chart or table. Mark picked items `[done <slug>]`. Add ideas when a story shows demand.

## Year-end data pieces (Dec 2026; LL2, USAspending, SEC, agency releases)
- 2026 orbital launches by country and provider: count, success rate, SpaceX share (LL2 previous launches); hook: record year [done spacex-flies-135-of-2026s-295-orbital-launches-down-from-165-in-2025]
- Every Starship flight so far: date, outcome, catch attempts, what Flight 16 tries next (LL2, SpaceX updates); hook: Flight 16 NET Dec 20 [done starship-has-caught-3-boosters-and-1-ship-in-15-flights-before-flight-16]
- Rocket Lab's 2026: Electron launch count, HASTE flights, Neutron status, backlog (LL2, 10-Q); hook: record Electron year [done rocket-lab-flies-record-24-launches-in-2026-as-neutron-slips-to-2027]
- Biggest Pentagon contracts of 2026 with a table (service/company releases, USAspending); hook: year end [done electric-boat-74-9b-sub-deal-leads-2026s-biggest-pentagon-contracts]
- Golden Dome money so far: awards, vendors, budget lines (DoD/MDA releases, budget docs) [done golden-dome-got-24-4b-from-congress-only-398m-is-in-its-fy27-base]
- SDA Tranche awards to date: vendor, satellites, value (SDA releases) [done sda-has-awarded-15-4-billion-for-554-satellites-across-four-tranches]
- Defense prime backlogs at Q3 2026, ranked (10-Qs via src/data/defense_primes.json) [done general-dynamics-backlog-doubles-to-220b-as-prime-backlogs-jump-36]
- Space SPAC/IPO class of 2026: who listed, how they trade vs listing price, filings due (SEC; no buy/sell advice) [done spacex-only-2026-space-listing-above-ipo-price-as-york-falls-88]

## Explainers with a news hook
- What a Starship two-stage catch involves and why it matters for cost (SpaceX updates, FAA license); hook: Flight 16 [done starship-has-caught-3-boosters-and-1-ship-in-15-flights-before-flight-16]
- What the FY27 continuing resolution to March means for NASA and Space Force programs (bill text, agency statements) [done 22b-for-subs-2b-for-ai-in-stopgap-signed-through-march-19-2027]
- How the FCC's satellite reciprocity rulemaking could hit foreign constellations (FCC draft, Dec 17 meeting) [done fcc-votes-3-0-to-reopen-1997-foreign-satellite-market-access-rules (Dec 21 update)]
- Artemis III before the Dec 28 SLS rollout: what's left (NASA updates) [done artemis-iii-sls-rolls-out-dec-28-with-both-lander-test-articles-in-build]
- Drone Dominance's eight product lines: who is bidding (Breaking Defense, company releases); follow-up to our Dec 15 story [dropped 2026-12-21: writer blocked by safeguards]
- 2026 year in review, defense primes (write Dec 30-31): backlog, revenue and share moves for LMT/RTX/NOC/GD/BA/LHX/HII from SEC 10-Qs (src/data/defense_primes.json) plus our year's biggest contract stories; table. Primes desk. [done defense-primes-enter-2027-with-1-85t-backlog-and-382b-revenue]
