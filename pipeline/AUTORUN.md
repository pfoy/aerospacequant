# AerospaceQuant newsroom slot (MLQ-style desk rotation plus a hits desk; owner 2026-12-15)

Adapted from DataCenterQuant's and DollarQuant's AUTORUN.md (those repos are read only for us). Each run is one slot of
`pipeline/desks/rotation.json`. The cron prompt names the slot (CET time, label, desks). If it doesn't, pick it yourself:
Mon-Fri CET use the latest `weekday_slots` time at or before now; Sat/Sun use `slots` (00:17, 06:17, 12:17, 18:17 CET).
CET = UTC+1, ET = CET-6. Rules for stories, desks and visuals: `pipeline/WRITER_BRIEF.md`. Only the 5 desks in
`src/data/desks.ts` (rotation keys: launch, defense, sats, business, primes; FULL = all).

**Coverage, not a quota.** Every slot triages everything new since the last slot and writes every item that clears the
bar. 0 on a quiet desk slot is fine; 5-10 on a busy FULL slot is normal. Never write filler. Publishing nothing is fine,
but only after the hits scan, the official scans, the trending read and the desk research have all been done.

**One newsroom.** Only this Claude session runs AerospaceQuant slots. Other sessions may share the account, Chrome,
Gemini and ~/Downloads: never touch their files or downloads.

## Story bar (owner 2026-12-15: "too cautious, do it the MLQ rotation way"; same bar as DataCenterQuant/MLQ.ai)
Verify the core claim from ONE primary source (agency or service release, DoD contract announcement, SEC filing, FCC
filing, bill text, WARN notice, LL2 launch record plus the provider's page or official X post, company release) OR two
independent reputable reports OR one reputable outlet that reported it first-hand (its own reporting, named sources,
documents it read), attributed by name in the lead ("Bloomberg reported, citing people familiar..."). Reprints of one
report count as one source. If an official denies it on record, say so or drop it.
And at least one of: a launch or test happened (or its NET moved materially), a contract or deal with a dollar value,
an official schedule or program change, a filing with numbers, a rule or law that changes what a program or company
can do, a leadership change, jobs/layoffs/plants with a number, or a big-name move with one striking number or
conflict (SpaceX/Musk, Boeing, Blue Origin, NASA in trouble, Pentagon money).
**Freshness:** reject resurfaced old news. A real event we have NOT covered (award, filing, launch, rule) stays
writable for about 7 days when it still matters; put the event date in the text and lead with what's next.
**Out of scope:** opinion, sponsored, stock-price-target and "should you buy" pieces, foreign items with no US or
industry angle, unverifiable rumors, routine Starlink/Chinese constellation batches (launch tracker only, unless
something went wrong). Hit traits (MLQ data: top 10 stories = half of Discover clicks, 73% of a story's clicks on
days 0-1): big name + one number + surprise/conflict, published fast. Headlines per WRITER_BRIEF.md (55-75 chars).

**Volume (owner 2026-12-16: "increase volume a bit more like mlq"; target about 12-20 new stories a day).** Same bar,
no workarounds; these are now IN scope and should be written, short (300-450 words) is fine:
1. **Foreign deals with a US or industry angle:** big foreign orders for US-built or allied systems (F-35 weapons,
   Patriot, NASAMS, Kongsberg, Saab, Rheinmetall, Airbus, Leonardo) and major foreign military news (e.g. a new ICBM or
   carrier milestone). One primary source (ministry/company release) or the outlet's first-hand report is enough.
2. **Week-old backfill:** every FULL slot sweeps the last 7 days (desk research + `desk_log.md` skips) for real events
   we never covered and writes them, leading with what's next and giving the event date in the text.
3. **Launch results:** every non-routine launch flown gets a short result story (Chinese commercial and new vehicles,
   European, Indian, Japanese, national-security, NASA, crewed, failures). Routine Starlink/Chinese constellation
   batches stay tracker-only.
4. **News-driven stock moves:** a big move (about 5%+) on a named aerospace/defense company is writable when a filing,
   award, test or approval explains it; lead with the event. Still no price targets or "should you buy" pieces.
5. **Planned pieces:** any slot with 0-1 stories adds at least one item from `pipeline/desks/QUEUE.md`.
A weekday FULL slot normally publishes 2-5; a desk slot 1-2. Fewer needs named rejects in the log.

## Steps
1. **Tree.** `git status --short`; only ever stage your own files. `W=/Users/peterfoy/code/aerospacequant/.runs/$(date +%m%d-%H%M)` (gitignored).
2. **Gather.** All required:
   - **Hits desk:** `python3 pipeline/desks/hitscan.py $W --hours <since this slot's desks last ran, min 6, max 12>` (default top 60: read it all), then follow `pipeline/desks/HITS.md`.
   - **Official layer:** `python3 pipeline/desk_scan.py $W --hours <since last slot, 3-10>` (DoD contracts index, NASA, trade feeds, LL2, SEC) and `python3 pipeline/wide_scan.py $W --hours <same>` (Google News clusters, Spaceflight News API, USAspending, Federal Register, more SEC names). Read every `== health:` line; report any `error`; never work around a block.
   - **Catalysts:** `python3 pipeline/desks/catalysts.py` (OUT items first; add dates you learn to `pipeline/desks/calendar.json`; events not out yet go to `pipeline/desks/carryover.txt`).
   - **Desk research:** WebSearch for the slot's desks (`desks` in rotation.json; FULL = all), plus carryover and the last slots' skips. Favour primary layers: service/agency newsrooms, SEC 8-Ks, FCC/FAA filings, company newsrooms, LL2.
   - **Trending read:** the hits scan's top clusters (high xN, `trends`) and Google Trends US. A trending aerospace item with a verifiable core gets a story even with no filing trigger.
   - **What earlier runs did:** `tail -8 pipeline/desk_log.md`. Leads skipped earlier get a second look under the current bar.
   - **What we already have:** grep `src/data/news.json` for every lead's names. A real new development on one of ours is an UPDATE (set `updatedAt`, add an "Update (Mon D)" first paragraph, fix text it makes wrong, same slug).
   - **DoD contracts:** war.gov returns 403 to us. Report an award from a service/company release or SEC filing, or from reputable outlets quoting the DoD announcement (attributed; link the war.gov announcement as the original). Big days get a roundup with a table.
   - **Launches:** any launch flown in the window that we previewed ("readies") gets an UPDATE with the result and the official webcast/X post. A flown national-security, crewed, NASA, new-vehicle or failed launch gets its own story if not previewed.
   - **Blocked means blocked:** a 403/401/429 from one tool is final for that site. Don't retry it with another fetch tool, a mirror, cache or archive, or Chrome; use another source or drop the claim.
3. **Triage.** Official layer and OUT catalysts first, then hits, then desk research. Pick every NEW and UPDATE that clears the bar. With room left in a slot, add planned pieces from `pipeline/desks/QUEUE.md` (mark `[done <slug>]`). **Sanity check:** a weekday FULL slot that publishes 0-1 says why in the log (quiet hour or named rejects).
4. **Write.** General-purpose writer agents in parallel, 1-3 items each, prompt: "Read and follow
   pipeline/WRITER_BRIEF.md. Today is <date>. Items: <desk, primary-source lead URL, angle, internal links>.
   Use a fresh dedicated scratch directory .runs/<mmdd-HHMM>/w-<name>/ and write only there.
   Insert/patch only with `python3 pipeline/news_upsert.py <file>` (locked; never hand-edit news.json). Do not
   build, commit or deploy. Never open Chrome (the desk makes Gemini covers); never work around a 403. Verification
   bar: one primary source, or two independent reputable reports, or one reputable outlet's first-hand report
   attributed by name in the lead." Writers re-check news.json titles right before writing. Leave `image` unset and give
   `imagePrompt` + `imageAlt` unless a real photo of the actual event exists.
5. **Review.** Remove anything a writer flags unverified; fix premises they flag wrong. Spot-read one story.
6. **Gemini covers (owner 2026-12-15, same as RatesQuant).** `python3 pipeline/news_covers.py --todo`
   lists new stories with no cover or only a generic "File photo" one. Load the Chrome tools (one ToolSearch), open a
   NEW tab at gemini.google.com and check the signed-in account (avatar, top right): peter.foy5 Google account
   first, peter@mlq.ai as backup, **never a dealroom.co account** (if only that is signed in, stop and ask in chat).
   One prompt per image, "Generate an image (landscape 16:9): <imagePrompt>. No text, no letters, no logos, no people
   as the focus. Photorealistic." Reject any result with text, logos, garbled insignia or a person as the focus;
   regenerate once with a tighter prompt. Batch with `pipeline/gemini_loop.js` (paste it into the tab with the javascript tool; the JS tool times out at 45s, so start the loop
   and poll `window.__nLog`). It does this: fill `[contenteditable="true"]` via `document.execCommand('insertText', ...)`, click
   `button[aria-label="Send message"]`, wait for a new `img` with naturalWidth > 500, record `Date.now()` per item, open the
   image's last visible `button[aria-label="More options"]` and click the menu item whose text ends "Download" (Gemini
   UI 2026-12-15; menu items are position:fixed, so test visibility with getClientRects(), not offsetParent; older UI
   had `button[aria-label="Download full size"]`; canvas.toBlob fails: tainted). If two images finish close together,
   "last" may be the wrong one: download by index and LOOK. Files land in ~/Downloads as
   `Gemini_Generated_Image (N).jpeg`. Other sessions share this account and folder: never move or delete a download
   you cannot prove is yours; match by click time (file mtime within -2..240s of the click), LOOK at every image,
   run `python3 pipeline/news_covers.py <slug> <file>` and delete only our own matched download. Close the tab when done. Real photos of the actual event stay; don't replace them.
7. **QA.** `python3 pipeline/news_figures.py` then `python3 pipeline/news_qa.py <every new/updated slug>`: no FAIL; act on every NOTE or say why not.
8. **Build.** `npm run build && python3 scripts/check_facts.py`.
9. **Commit.** Stage only the new/updated `src/data/news.json`, `public/images/<slug>*.jpg` (photo or Gemini `-ai` cover), `public/images/news/fig/*`
   and pipeline files you changed. Message `newsroom: <label> <YYYY-MM-DD HH:MM> UTC (N new, M updated)` +
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Prefix with
   `GIT_AUTHOR_NAME="Peter Foy" GIT_AUTHOR_EMAIL="peterfoy@Peters-MacBook-Pro.local" GIT_COMMITTER_NAME="Peter Foy" GIT_COMMITTER_EMAIL="peterfoy@Peters-MacBook-Pro.local"`. Never push.
10. **Deploy** from a clean worktree (the working tree may hold another session's files): `git worktree add --detach <tmp> HEAD`,
   symlink node_modules, `npm run build && npx wrangler pages deploy dist --project-name aerospacequant --branch main --commit-dirty=true`,
   remove the worktree, then
   `curl -s -o /dev/null -w '%{http_code}' https://aerospacequant.com/news/<slug>/` for each new/updated story: all 200.
11. **Log.** Append to `pipeline/desk_log.md`:
   `- YYYY-MM-DD HH:MM UTC <slot CET> <label> | published N: <slugs> | updated M: <slugs> | hits: <picks> | skipped: <reasons> | health: <lines>`.
12. **Report** in short plain words: slot, stories (headline, desk, visual), updates, dropped and why, health.
13. **Top up the schedule.** CronList. Every rotation slot in the next 24 hours must have a one-shot cron
    (`recurring: false`; recurring crons fire up to 30 min late): `weekday_slots` Mon-Fri CET (15 slots), `slots` Sat/Sun.
    Prompt: `AerospaceQuant newsroom slot <HH:MM CET> <label> (desks: <desks>): read
    /Users/peterfoy/code/aerospacequant/pipeline/AUTORUN.md and follow it exactly.` Create missing ones; after a restart
    recreate the full 24 hours. If a slot is still running when the next fires, finish it, then run the next with a
    window covering both. Questions for the owner go in plain chat text, never a pop-up dialog (it blocks scheduled jobs).
