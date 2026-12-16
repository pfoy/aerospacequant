# AerospaceQuant hits desk (owner 2026-12-15, modelled on MLQ's, DollarQuant's and DataCenterQuant's hits desks)

The hits lane runs in EVERY rotation slot (AUTORUN step 2). Trending aerospace and defense news is caught on every weekday slot and every 6 hours on weekends.

## What a hit looks like on this beat
- **Shared traits:**
  - a big name readers know: SpaceX/Musk/Starship/Starlink, Boeing, NASA/Artemis/Isaacman, Blue Origin/Bezos, the Pentagon/Hegseth, Trump, Golden Dome, the F-35, Lockheed, Anduril
  - an everyday stake: jobs and layoffs, a plant or factory, taxpayer cost and overruns, phone/internet service, GPS, airline or airspace closures, debris, safety
  - ONE striking number: $B contract, jobs cut, satellites, jets, launches this year, percent over budget
  - surprise or conflict: explodes, scrubs, fails, first, record, largest, cancels, protest, lawsuit, delay, fired
- **Proven shapes (from our own data and MLQ):**
  - big-name + one number + conflict, published fast (73% of a story's clicks come on days 0-1)
  - launch results and failures (Starship, New Glenn, Vulcan, Neutron), with the official webcast/X post
  - $1B+ Pentagon awards and contract fights
  - layoffs, strikes and plant openings at primes, with the WARN notice or company statement
  - NASA programs in trouble (delays, cost, cancellations), Artemis milestones

## Run (every slot)
1. `python3 pipeline/desks/hitscan.py $W --hours <since this slot's desks last ran, min 6, max 12>`.
   - Feeds (tested 2026-12-16): SpaceNews, Breaking Defense, Defense News, The War Zone, Air & Space Forces, DefenseScoop, Defense One, Naval News, Space.com, Ars Space, NASASpaceflight, Spaceflight Now, SpacePolicyOnline, CNBC Tech, Fortune, Business Insider, Newsweek, The Hill, AP via Google News, Google News top/business/science, eleven hit-shaped Google News packs (SpaceX, launch drama, NASA, Pentagon money, Golden Dome, primes, nuclear and watchdogs, foreign deals, Starlink service, exclusives, space business), Google Trends US. Dropped: Payload and Via Satellite (403). Beat-native feeds skip the beat filter (it had dropped Breaking Defense's Sentinel $185B story).
   - A beat filter drops non-aerospace headlines (Trends US is kept unfiltered as a demand signal). Drop any feed that starts returning 403, 404 or 402. Never work around a block.
   - Output: clusters (xN = sources), hit score, and new / maybe / COVERED against `src/data/news.json` (last 60 days). The matcher is rough: open the matched story for every `maybe`, and grep news.json for names on every `new`.
2. These sites are DEMAND signals. Write from the primary source (company release, 8-K, service or agency release, WARN notice, FCC/FAA filing, LL2 + provider page, official X post), or from attributed reputable reports per the AUTORUN verification bar.
3. Pick the hit-shaped `new` rows that clear the bar. **Default is to take them (MLQ hits standard, owner 2026-12-16 "look for more hits"):** read the FULL top-60 list (never `--top 15`), and a slot with x2+ big-name `new` clusters and zero picks needs a logged reason per cluster. Also writable:
   - **Exclusives from top-tier outlets** (Reuters, Bloomberg, WSJ, FT, NYT, The Information, The Air Current, Breaking Defense, Politico) about big names: their own reporting is the source; attribute in the lead and add any official confirmation or denial. If their site blocks us, use a second outlet that confirms it independently, or skip it.
   - **Company statements carried by the press:** a named spokesperson quote in a reputable outlet counts.
   - **Big-name outages and price/plan changes** (Starlink outage, Starlink price or plan change): the official status page, the company's statement, or two reputable reports.
   - **Watchdog numbers:** GAO, CBO, DoD IG, NASA OIG reports and cost estimates (Sentinel, Golden Dome, F-35, SLS): write from the report.
   - **Foreign deals with a US or industry angle** and **launch results** (see AUTORUN "Volume").
   - **Follow-ups with an official move** (letter, hearing, agency action, company response, new number): an UPDATE when small, a new story when it changes the picture.
   - **Skip:** stock price targets, "should you buy" pieces and stock moves with no news behind them; analyst notes; foreign items with no US or industry angle; anything unverifiable; resurfaced old news (a real uncovered event stays writable about 7 days if it still matters: lead with the next step); anything already covered.
4. **Headline:** 55-75 characters, the big name and ONE number up front, the payoff in paragraph 1. Never clickbait: the number must be in the source. Read the last 10 headlines first and vary the opening word and pattern.
5. **Follow-ups to our live stories:** an UPDATE when there's a hard new fact (result, new date, filing, number, official move).
6. Log the hits picks in the slot's `desk_log.md` line as `hits: ...`.
