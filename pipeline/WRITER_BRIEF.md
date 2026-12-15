# AerospaceQuant Writer Brief (shared by every newsroom writer agent)

Repo: /Users/peterfoy/code/aerospacequant. Stories live in ONE file, `src/data/news.json` (an array, newest
first by `publishedAt`). Add your story as a new object; never edit another story unless told to.
Read 2 recent stories first (e.g. `us-air-force-16-1b-advanced-propulsion-idiq-and-bomber-awards`,
`norad-ephemeris-shows-iss-at-412x422-km-and-tiangong-at-382x392-km-in-leo`) and check the titles in news.json so
you never duplicate a story.

Coverage: space launches, satellites and orbital operations, defense programs and contracts, defense primes'
financials, space business and policy. Data the site already has (use it, link it): `src/data/launches.json`
(Launch Library 2 manifest, /launches/), `src/data/satellites.json` (CelesTrak NORAD station elements,
/satellites/), `src/data/defense_primes.json` (SEC 10-K figures for 12 primes, /defense/ and /defense/<ticker>/),
`src/data/launch_vehicles.ts` (/vehicles/<slug>/), calculators (/calculators/<slug>/), guides (/guides/<slug>/).

## Desks (the `category` field must be exactly one of these)
- **Launch & Exploration**: launches, test flights, static fires, NASA/Artemis, lunar and planetary missions, spaceports, launch vehicles.
- **Defense Programs & Contracts**: DoD contract awards, weapons and sensor programs, hypersonics and missile defense, counter-drone, defense manufacturing.
- **Satellites & Orbital Ops**: satellites and constellations, satcom and spectrum (FCC/ITU), orbital debris, station and orbit telemetry.
- **Space Business & Policy**: funding rounds, M&A, valuations, NDAA and space legislation, Space Force/SDA organization, licensing, land and environmental rulings.
- **Defense Primes & Earnings**: quarterly results, 10-K/10-Q figures, guidance, backlog, and margins of listed aerospace and defense companies.

One desk per story; pick by what the story is mainly about (a Falcon 9 launch for the Space Force is Launch &
Exploration; a launch *contract* award is Defense Programs & Contracts). The list lives in `src/data/desks.ts`
(the homepage renders one section per desk); a new desk needs the owner's approval.

## Hard rules
- Every fact, number, date and quote comes from a page you actually fetched. Prefer the primary source (DoD
  contract announcements at defense.gov/News/Contracts, NASA, Space Force/SSC/SDA, FCC filings, SEC filings,
  company releases, congress.gov bill text) plus one independent outlet. Your training data predates these events:
  never fill gaps from memory.
- Verification bar (owner 2026-12-15, MLQ parity): the core claim needs ONE primary source, OR two independent
  reputable reports, OR one reputable outlet's first-hand report (its own reporting, named or anonymous sources it
  describes, documents it read) attributed by name in the lead ("Bloomberg reported Monday, citing three people...").
  Reprints of one report count as one. If an official denies it on record, include the denial or drop the story.
  Say plainly what is not confirmed. Don't skip a story only because no official release exists yet.
- Cite the exact page (the specific contract announcement, release, filing or docket), never a homepage like
  `https://www.congress.gov/` or `https://www.rtx.com/news`. Never news.google.com redirects.
- If a page blocks you (403/401), do not use search-snippet text as fact: find another official source or drop the
  claim. Writers never open Chrome (only the desk does, for Gemini covers). If the story can't be verified, skip it and say why.
- Launch times: quote them in UTC with the date, say "no earlier than" (NET) for anything not yet flown, and check
  the current NET in Launch Library 2 (`https://ll.thespacedevs.com/2.2.0/launch/upcoming/`) right before you finish.
- Numbers from our data files are dated: say "as of <date>" for telemetry and manifest counts.
- Own math (cost per kg, margins, path loss) is fine; label it as AerospaceQuant's calculation.
- Zero em dashes. No hype (massive, stunning, unprecedented, revolutionary, titans, game-changer, skyrocket,
  plummet, landscape, delve). Headline: aim for 55-75 characters (not a hard cap; go longer only
  when accuracy needs it). Write it as a plain sentence that leads with the entity, then the concrete number or
  change (MLQ's Discover rule: front-load "who + number" so mobile cards don't cut the hook; secondary clauses go
  in the excerpt). Good: "Blue Origin Raises $10B+ at $140B Valuation After 120 New Glenn Orders". Avoid leading
  with a bare number ("$45.8M Moon Base Task Order Goes to...") and the "Number: Generic Tag" / "Name: What It
  Means" colon formula. The headline is the most newsworthy number or change, never "reports results". Never end
  with ", SpaceNews reports" (outlet in the title only for a genuine exclusive); "NASA says" is fine.
- `publishedAt` = when WE publish (now, ISO UTC), never the older date the news broke (owner 2026-12-14: back-dated
  stories hid a whole day's output and look stale to Discover). Say when the event happened in the text itself. `author`: "AerospaceQuant Launch Desk", "AerospaceQuant Orbit
  Desk" or "AerospaceQuant Defense Desk". `readTime`: "N min read". 3 `keyTakeaways`. `excerpt` <= 200 chars.
- `body`: 4-8 plain-text paragraphs (no HTML, no markdown). The last paragraph may point readers to the relevant
  tracker or calculator by name.
- **Cover** (owner 2026-12-15: we use Gemini covers like RatesQuant, plus real photos where they fit). Two paths:
  1. **Real photo of the actual event or thing** (this launch, this test, this spacecraft, this program's official
     photo): a NASA photo via `python3 pipeline/news_figures.py --nasa-search "<query>"` then
     `--nasa <nasa_id> --slug <slug> --cover`, or a US government public-domain / Commons (CC0/PD/CC BY/CC BY-SA,
     >= 1200 px, license checked) photo saved as `public/images/<slug>.jpg` with `image`, `imageAlt`, `imageCredit`,
     `imageCreditUrl` filled. Never reused from another story.
  2. **Otherwise (contracts, deals, policy, earnings, or only a generic "file photo" exists): a Gemini cover.** Leave
     `image` unset and give `imagePrompt`: one concrete photorealistic scene that fits the story (e.g. "a Patriot
     launcher battery on a snowy European airfield at dusk"), no text, no logos, no readable insignia, no real
     people, no named landmarks (Gemini refuses them), and not a scene recent covers used (`python3
     pipeline/news_covers.py --prompts`). Also give `imageAlt` describing that scene. The desk generates it in
     Gemini in Chrome; writers never open Chrome themselves.
- Finish with `python3 pipeline/news_qa.py <your-slug>` and fix every FAIL. Read the NOTEs.

## Visuals where they fit (adapted from MLQ.ai's and DollarQuant's newsroom rules)
Not a quota: a routine brief with nothing visual to show needs nothing. But never skip a visual on a story that
obviously calls for one. Every visual is official or primary-source, never decorative, and links to its source.
Put it next to the paragraph it supports: each entry of the story's `exhibits` array has `"after": N` (render
after body paragraph N, 0-based; -1 = before the first paragraph) plus ONE of the kinds below (schema in
`src/components/StoryExhibit.astro`).

1. **The launch or test is the story** (liftoff, static fire, landing, docking, splashdown): once it has happened,
   embed the provider's official webcast or post, e.g. `{"after": 1, "embed": {"type": "youtube", "url":
   "https://www.youtube.com/watch?v=<id>", "caption": "NASA's Artemis II launch webcast."}}` or
   `{"type": "x", "url": "https://x.com/SpaceX/status/<id>"}`. Only the original account (NASA, SpaceX, Rocket Lab,
   ULA, Blue Origin, Arianespace, Space Force units), never a repost, fan channel or screenshot. Before it happens,
   a photo of the vehicle on the pad from NASA or the Space Force, or nothing.
2. **NASA, Space Force or DoD photo** of the actual hardware, site or event (SLS on the pad, a satellite in the
   clean room, an aircraft from the program): `python3 pipeline/news_figures.py --nasa <nasa_id> --slug <slug>
   --after N --caption "Fact-first caption."` adds a credited figure (the script refuses partner-credited images
   such as SpaceX or Boeing photos). For a DVIDS/Space Force photo or an official document page (a GAO report
   table, a contract J&A, an FCC filing page), add `{"after": N, "figure": {"fetch": "<https image or PDF URL>",
   "page": 3, "alt": "...", "caption": "...", "source": "GAO-27-123", "sourceUrl": "<page URL>"}}` and run
   `python3 pipeline/news_figures.py`. Never a cover page or a wall of fine print.
3. **The story is a post**: when an official account announced it on X (an agency, a program office, a company
   CEO), embed that post (`"embed": {"type": "x", ...}`) instead of paraphrasing it.
4. **Contract awards**: a `table` with contractor, value, contract type or vehicle, work through, contracting
   office (<= 5 columns, one row per award; values exactly as in the DoD announcement).
5. **Numbers that compare or change** (revenue, margins, backlog, launch counts by provider/country, orbits): a
   `chart` (`hbar` for rankings, `bar` for magnitudes from zero, `line` for change over time; one measure, <= 4
   series, every number from a cited source or our data files; `footnote` says what was counted, from where, and
   the date). Prime financials come from `src/data/defense_primes.json`; launch counts from
   `src/data/launches.json`; orbits from `src/data/satellites.json`.
6. **A strong verbatim quote** from a named official, from a page you fetched: `"quote": {"text": "...",
   "attribution": "Name", "role": "Title, Organization"}`. Never paraphrase inside quote marks.
7. **Dates and windows** (launch windows, test campaign, contract milestones): `agenda`
   (`{"title": "...", "items": [{"date": "Dec 14", "title": "...", "detail": "..."}]}`).

In your report, say which visual each story got, or "none (why)".

## Report back
Per story: slug, desk, headline (chars), publishedAt, visuals, sources, cover + credit; then anything unverified,
dropped, or where the premise differed.
