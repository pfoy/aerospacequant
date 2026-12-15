# AerospaceQuant newsroom slot (adapted from DollarQuant's AUTORUN.md; that repo is read-only for us)

Each run is one slot. Schedule (UTC, every day; cron times are local CET = UTC+1):
| UTC   | CET   | Label        | Focus |
|-------|-------|--------------|-------|
| 07:07 | 08:07 | Overnight    | Asia/NZ launches, ESA/JAXA, European defense and space business |
| 13:07 | 14:07 | Morning US   | NASA, company releases, launches since 07:00, FCC/policy |
| 17:07 | 18:07 | Midday US    | Space Force/SDA, Congress, Army/Navy/Air Force releases, launches |
| 22:37 | 23:37 | Close        | DoD contracts (posted ~22:00 UTC), after-close earnings 8-Ks, US evening launches |

**Coverage, not a quota.** Triage everything new since the last slot and write every item that clears the bar.
Zero is fine on a quiet slot; never lower the bar to fill one. Rules for stories, desks and visuals:
`pipeline/WRITER_BRIEF.md`. Only the 5 desks in `src/data/desks.ts`.

## Story bar (loosened 2026-12-14 to MLQ's bar; owner: "you are probably being too cautious")
A primary source (agency or service release, DoD contract announcement, SEC filing, FCC filing, bill text,
LL2 launch record plus the provider's own page, company release) **or two reputable outlets** that agree (attribute
them by name: "according to the Pentagon's Dec. 11 contract announcement, as reported by X and Y"), and at least one of:
a launch or test happened (or its NET moved materially), a contract or deal with a dollar value, an official schedule
or program change, a filing with numbers (earnings, guidance, backlog), a rule or law that changes what a program or
company can do, a leadership change at the top, or a big-name move with one striking number or conflict (SpaceX/Musk,
Blue Origin, NASA missions in trouble, Pentagon money). Science missions are in when there is a problem, a first or a
flagship result. Out of scope: opinion pieces, sponsored content, stock-promo pieces, foreign items with no US or
space-industry angle, rumors with nothing on record, routine Starlink/Chinese constellation batches (count them in
the launch tracker, not as stories, unless something went wrong).
Hit traits (MLQ data: top 10 stories = half of Discover clicks, 73% of a story's clicks come on days 0-1): big name +
one number + surprise/conflict, published fast. Headlines per WRITER_BRIEF.md (entity first, 55-75 chars).

## Steps
1. **Tree.** `git status --short`; only ever stage your own files. `W=/Users/peterfoy/code/aerospacequant/.runs/$(date +%m%d-%H%M)` (gitignored).
2. **Gather.** `python3 pipeline/desk_scan.py $W --hours <since last slot, 4-10>`.
   Then `python3 pipeline/wide_scan.py $W --hours <same>` (Google News, Spaceflight News API, USAspending
   NASA/DoD awards, Federal Register, more trade feeds and SEC names; clusters marked xN outlets / COVERED). Leads only. Read the `== health:` line;
   report any `error`, never work around a block. `tail -6 pipeline/desk_log.md` for what earlier slots did and skipped.
   - **DoD contracts:** the war.gov contract pages return 403 to us. Report an award from a service release, company
     release or SEC filing, or from two reputable outlets quoting the DoD announcement (attributed, link the war.gov
     announcement as the original). The Dec 11-type daily listings are worth a roundup story with a table.
   - **Blocked means blocked:** a 403/401/429 from one tool is final for that site. Don't retry it with another
     fetch tool, a mirror, cache or archive; use a different official source or drop the claim.
   - **What others shipped:** the outlet lists in leads.md are a dupe/demand check. Our own titles are at the bottom:
     a real new development on one of ours is an UPDATE (set `updatedAt`, add an "Update (Mon D)" first paragraph,
     fix text it makes wrong, same slug), not a new story.
   - **Launches:** any launch flown in the window that we previewed ("readies") gets an UPDATE with the result
     and the official webcast/X post embed. A flown national-security, crewed, NASA, new-vehicle or failed launch
     gets its own story if not previewed.
3. **Triage.** Official layer first. Pick every NEW and UPDATE that clears the bar.
4. **Write.** General-purpose writer agents in parallel, 1-3 items each, prompt: "Read and follow
   pipeline/WRITER_BRIEF.md. Today is <date>. Items: <desk, primary-source lead URL, angle, internal links>.
   Insert/patch only with `python3 pipeline/news_upsert.py <file>` (locked; never hand-edit news.json). Do not
   build, commit or deploy. Never open Chrome (the desk makes Gemini covers); never work around a 403." Writers re-check news.json
   titles right before writing.
4b. **Gemini covers (owner 2026-12-15, same as RatesQuant SKILL.md step 5).** `python3 pipeline/news_covers.py --todo`
   lists new stories with no cover or only a generic "File photo" one. Load the Chrome tools (one ToolSearch), open a
   NEW tab at gemini.google.com and check the signed-in account (avatar, top right): peter.foy5 Google account
   first, peter@mlq.ai as backup, **never a dealroom.co account** (if only that is signed in, stop and ask in chat).
   One prompt per image, "Generate an image (landscape 16:9): <imagePrompt>. No text, no letters, no logos, no people
   as the focus. Photorealistic." Reject any result with text, logos, garbled insignia or a person as the focus;
   regenerate once with a tighter prompt. Batch with an in-page async loop (the JS tool times out at 45s, so start it
   and poll): fill `[contenteditable="true"]` via `document.execCommand('insertText', ...)`, click
   `button[aria-label="Send message"]`, wait for a new `img` with naturalWidth > 500, record `Date.now()` per item, open the
   image's last visible `button[aria-label="More options"]` and click the menu item whose text ends "Download" (Gemini
   UI 2026-12-15; menu items are position:fixed, so test visibility with getClientRects(), not offsetParent; older UI
   had `button[aria-label="Download full size"]`; canvas.toBlob fails: tainted). If two images finish close together,
   "last" may be the wrong one: download by index and LOOK. Files land in ~/Downloads as
   `Gemini_Generated_Image (N).jpeg`. Other sessions share this account and folder: never move or delete a download
   you cannot prove is yours; match by click time (file mtime within -2..240s of the click), LOOK at every image,
   run `python3 pipeline/news_covers.py <slug> <file>` and delete only our own matched download. Close the tab when done. Real photos of the actual event stay; don't replace them.
5. **Review + QA.** Remove anything a writer flags unverified. `python3 pipeline/news_figures.py` then
   `python3 pipeline/news_qa.py <every new/updated slug>`: no FAIL, act on every NOTE. Spot-read one story.
6. **Build.** `npm run build && python3 scripts/check_facts.py`.
7. **Commit.** Stage only the new/updated `src/data/news.json`, `public/images/<slug>.jpg` (photo or Gemini cover), `public/images/news/fig/*`
   and pipeline files you changed. Message `newsroom: <label> <YYYY-MM-DD HH:MM> UTC (N new, M updated)` +
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Prefix with
   `GIT_AUTHOR_NAME="Peter Foy" GIT_AUTHOR_EMAIL="peterfoy@Peters-MacBook-Pro.local" GIT_COMMITTER_NAME="Peter Foy" GIT_COMMITTER_EMAIL="peterfoy@Peters-MacBook-Pro.local"`. Never push.
8. **Deploy.** `npm run build && npx wrangler pages deploy dist --project-name aerospacequant --branch main`, then
   `curl -s -o /dev/null -w '%{http_code}' https://aerospacequant.com/news/<slug>/` for each new/updated story: all 200.
9. **Log.** Append to `pipeline/desk_log.md`:
   `- YYYY-MM-DD HH:MM UTC <label> | published N: <slugs> | updated M: <slugs> | skipped: <reasons> | health: <line>`.
10. **Report** in short plain words: slot, stories (headline, desk, visual), updates, dropped and why, health.
11. **Top up the schedule.** CronList. Every slot in the next 24 hours must have a one-shot cron
    (`recurring: false`) with prompt `AerospaceQuant newsroom slot <HH:MM UTC> <label>: read
    /Users/peterfoy/code/aerospacequant/pipeline/AUTORUN.md and follow it exactly.` Create missing ones. Questions
    for the owner go in plain chat text, never a pop-up dialog (it blocks scheduled jobs).
