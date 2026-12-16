#!/usr/bin/env python3
"""AerospaceQuant hits desk scanner (owner 2026-12-15: "too cautious, do news the MLQ rotation way").
Adapted from DataCenterQuant's pipeline/desks/hitscan.py (itself from DollarQuant/MLQ; those repos are read only for us).
Free feeds, no keys, no AI.

Aerospace hits share traits: a household name (SpaceX/Musk, Starship, Boeing, NASA, Artemis, Blue Origin/Bezos, Lockheed,
the Pentagon/Hegseth, Trump, Golden Dome), ONE striking number ($B contract, launch count, satellites, jets, jobs), and
surprise/conflict (explodes, scrubs, fails, first, record, cancels, protest, lawsuit, delay).

Reads aerospace/defense Discover-machine sites, Google News top/business + hit-shaped search packs, and Google Trends US.
Clusters the same story across sources (more sources = more velocity), scores hit traits, marks coverage against
src/data/news.json (last 60 days). DEMAND signals only: write from the primary source or attributed reputable reports.
Usage: python3 pipeline/desks/hitscan.py <W> [--hours 8] [--top 60]
"""

import json, re, sys, time, html, gzip, zlib, urllib.request, urllib.parse, datetime as dt, argparse
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from pathlib import Path

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/130 Safari/537.36"
NOW = dt.datetime.now(dt.timezone.utc)
GN = "https://news.google.com/rss/search?q={}+when:1d&hl=en-US&gl=US&ceid=US:en"
FEEDS = {
    # aerospace / defense Discover machines (tested 2026-12-15; drop any that later return 403/404/402)
    "SpaceNews": "https://spacenews.com/feed/",
    "Breaking Defense": "https://breakingdefense.com/feed/",
    "Defense News": "https://www.defensenews.com/arc/outboundfeeds/rss/?outputType=xml",
    "The War Zone": "https://www.twz.com/feed",
    "Air & Space Forces": "https://www.airandspaceforces.com/feed/",
    "DefenseScoop": "https://defensescoop.com/feed/",
    "Space.com": "https://www.space.com/feeds/all",
    "Ars Space": "https://arstechnica.com/space/feed/",
    # Payload dropped 2026-12-16 (403)
    "Defense One": "https://www.defenseone.com/rss/all/",
    "Spaceflight Now": "https://spaceflightnow.com/feed/",
    "Naval News": "https://www.navalnews.com/feed/",
    "SpacePolicyOnline": "https://spacepolicyonline.com/feed/",
    # Via Satellite dropped 2026-12-16 (403 to the scanner)
    "NASASpaceflight": "https://www.nasaspaceflight.com/feed/",
    "CNBC Tech": "https://www.cnbc.com/id/19854910/device/rss/rss.html",
    "Fortune": "https://fortune.com/feed/",
    "Business Insider": "https://feeds.businessinsider.com/custom/all",
    "Newsweek": "https://www.newsweek.com/rss",
    "The Hill": "https://thehill.com/feed/",
    "AP (GN)": "https://news.google.com/rss/search?q=site:apnews.com+(SpaceX+OR+NASA+OR+Pentagon+OR+Boeing+OR+rocket)+when:1d&hl=en-US&gl=US&ceid=US:en",
    # general velocity
    "GN Top US": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
    "GN Business": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB?hl=en-US&gl=US&ceid=US:en",
    "GN Science": "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRFp0Y1RjU0FtVnVHZ0pWVXlnQVAB?hl=en-US&gl=US&ceid=US:en",
    "Trends US": "https://trends.google.com/trending/rss?geo=US",
    # hit-shaped Google News packs (last 24h)
    "GN SpaceX": GN.format("(SpaceX+OR+Starship+OR+Starlink+OR+Musk)+(launch+OR+explodes+OR+FAA+OR+billion+OR+IPO+OR+contract)"),
    "GN launch drama": GN.format("rocket+(explodes+OR+explosion+OR+scrub+OR+scrubbed+OR+failure+OR+anomaly+OR+delayed+OR+%22first+launch%22)"),
    "GN NASA": GN.format("NASA+(Artemis+OR+Isaacman+OR+budget+OR+astronauts+OR+%22moon+base%22+OR+delay+OR+cancel)"),
    "GN Pentagon money": GN.format("(Pentagon+OR+%22Air+Force%22+OR+Army+OR+Navy+OR+%22Space+Force%22)+(contract+OR+award)+(billion)"),
    "GN Golden Dome": GN.format("(%22Golden+Dome%22+OR+hypersonic+OR+%22drone+dominance%22+OR+interceptor)"),
    "GN primes": GN.format("(Lockheed+OR+Boeing+OR+RTX+OR+Northrop+OR+%22General+Dynamics%22+OR+L3Harris)+(billion+OR+jobs+OR+strike+OR+layoffs+OR+guidance)"),
    "GN nuclear+watchdogs": GN.format("(Sentinel+OR+ICBM+OR+%22nuclear+modernization%22+OR+GAO+OR+CBO+OR+%22inspector+general%22)+(Pentagon+OR+%22Air+Force%22+OR+Navy+OR+Army+OR+NASA+OR+%22Space+Force%22)"),
    "GN foreign deals": GN.format("(F-35+OR+Patriot+OR+NASAMS+OR+HIMARS+OR+Apache+OR+F-16+OR+Black+Hawk+OR+%22foreign+military+sale%22)+(buys+OR+orders+OR+approves+OR+deal+OR+sale)"),
    "GN Starlink service": GN.format("Starlink+(outage+OR+price+OR+%22down%22+OR+ban+OR+license+OR+approved+OR+subscribers)"),
    "GN exclusives": GN.format("(Reuters+OR+Bloomberg+OR+WSJ+OR+%22Financial+Times%22)+(exclusive+OR+%22people+familiar%22)+(SpaceX+OR+Boeing+OR+Pentagon+OR+Lockheed+OR+NASA+OR+Anduril+OR+%22Blue+Origin%22)"),
    "GN space business": GN.format("(space+OR+satellite+OR+rocket)+startup+(raises+OR+funding+OR+acquires+OR+IPO+OR+SPAC)"),
}
# Big names readers click (3) and other well-known names (2)
BIG3 = r"spacex|starship|musk|starlink|\bnasa\b|artemis|boeing|blue origin|bezos|pentagon|hegseth|golden dome|f-35|\bisaacman\b"
BIG2 = (r"trump|lockheed|northrop|\brtx\b|raytheon|general dynamics|l3harris|anduril|palantir|rocket lab|\bula\b|vulcan|new glenn|"
        r"space force|\bsda\b|air force|\barmy\b|\bnavy\b|\bfaa\b|\bfcc\b|\besa\b|amazon|kuiper|ast spacemobile|firefly|"
        r"relativity|stoke|sierra space|axiom|intuitive machines|planet labs|iridium|viasat|airbus|\bbae\b|ge aerospace|"
        r"hypersonic|\bdrone|b-21|\bccа\b|\bcca\b|patriot|nato|ukraine|china|iss\b|space station|moon|mars")
EVERYDAY = (r"jobs|layoffs|strike|plant|factory|tax|taxpayers|budget|shutdown|cost|overrun|price|ticket|flights?|airline|"
            r"internet|phone|gps|weather|debris|reentry|sonic boom|beach|closure|evacuat|safety|crash|injur")
SURPRISE = (r"first|record|largest|biggest|lawsuit|sues|sued|ban|bans|banned|pause|halts?|halted|blocks?|blocked|rejects?|rejected|"
            r"denied|approves?|approved|warns|warning|deadline|ends|cancels?|cancell?ed|scraps?|pulls out|withdraws?|"
            r"cut|cuts|hike|soar|surge|jump|doubles|triples|never|only|quietly|fined|probe|investigat|leak|delay|delayed|"
            r"explodes?|exploded|explosion|scrub|scrubbed|fails?|failed|failure|anomaly|lost|crash|grounded|protest|overturn|"
            r"reverses?|recall|shut|secret|fired|resigns?|ousted")
NUM = r"(\$\s?\d[\d,.]*\s?(billion|million|trillion|bn|m|k)?|\d[\d,.]*\s?(%|percent|satellites|launches|jets|aircraft|drones|missiles|jobs|years|months|days|tons|astronauts)\b|\b\d+(st|nd|rd|th)\b)"
BEAT = (r"space|rocket|launch|satellite|\borbit|\bnasa\b|artemis|\bmoon\b|\bmars\b|spacex|starship|starlink|blue origin|boeing|lockheed|"
        r"northrop|\brtx\b|raytheon|general dynamics|l3harris|anduril|pentagon|defense|military|air force|\barmy\b|\bnavy\b|"
        r"\bmarines?\b|space force|missile|\bdrones?\b|\bjets?\b|fighter|f-35|f-47|b-21|aircraft|bomber|tanker|helicopter|hypersonic|"
        r"golden dome|interceptor|\bnato\b|munitions|shipyard|submarine|warship|aerospace|astronaut|telescope|\bfaa\b|\bfcc\b|"
        r"kuiper|rocket lab|\bula\b|firefly|icbm|sentinel|nuclear|\bgao\b|\bcbo\b|warship|frigate|destroyer|carrier|radar|"
        r"munition|ammunition|artillery|tank\b|armou?r|hegseth|\bdod\b|war department|satellites?|space station|\biss\b")
# Beat-native feeds skip the beat filter (2026-12-16: it dropped Breaking Defense's Sentinel $185B story)
NATIVE = {"SpaceNews", "Breaking Defense", "Defense News", "The War Zone", "Air & Space Forces", "DefenseScoop", "Space.com",
          "Ars Space", "NASASpaceflight", "Defense One", "Spaceflight News", "Spaceflight Now", "Naval News", "SpacePolicyOnline", "Via Satellite"}
JUNK = r"price target|price prediction|stock is up|maintains .* at|outperform|underperform|shares (rise|fall|jump)|stock (to buy|pick)|best .* stocks?|should you buy|buy now|promo code|casino|sportsbook|betting|\bdeals?\b|% off|coupon|gift guide|review:|hands-on|how to watch|wordle|connections|horoscope|podcast|newsletter|quiz|giveaway|sponsored|webinar|whitepaper|^watch:|motley fool|space photo of the day|best .* games|telescope deals|night sky|meteor shower|skywatch"

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=15) as r:
        raw, enc = r.read(), (r.headers.get("Content-Encoding") or "").lower()
    if raw[:2] == b"\x1f\x8b": raw = gzip.decompress(raw)
    elif enc == "deflate": raw = zlib.decompress(raw)
    return raw.decode("utf-8", "ignore")


def strip(s): return html.unescape(re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", "", s or "")).strip()


def when(s):
    s = (s or "").strip()
    for f in (lambda x: parsedate_to_datetime(x), lambda x: dt.datetime.fromisoformat(x.replace("Z", "+00:00"))):
        try:
            t = f(s); return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)
        except Exception: pass
    return None


def feed(name, url, hours):
    xml = None
    for attempt in range(3):
        try:
            if "news.google.com" in url: time.sleep(1.5 * attempt + 0.4 * (hash(name) % 5))
            xml = get(url); break
        except Exception as e:
            err = f"error:{str(e)[:50]}"
            if "429" not in err: break
    if xml is None:
        return name, [], err
    out = []
    for blk in re.findall(r"<item\b.*?</item>|<entry\b.*?</entry>", xml, re.S)[:60]:
        t = re.search(r"<title[^>]*>(.*?)</title>", blk, re.S)
        l = re.search(r'<link[^>]*?href="([^"]+)"|<link[^>]*>(.*?)</link>', blk, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>|<updated>(.*?)</updated>|<published>(.*?)</published>|<dc:date>(.*?)</dc:date>", blk, re.S)
        traffic = re.search(r"<ht:approx_traffic>(.*?)</ht:approx_traffic>", blk)
        title = re.sub(r"\s+", " ", strip(t.group(1) if t else ""))
        if name.startswith("GN "): title = re.sub(r" - [^-]+$", "", title)
        ts = when(strip(next((g for g in (d.groups() if d else []) if g), "")))
        if not title or (ts and (NOW - ts).total_seconds() / 3600 > hours): continue
        if re.search(JUNK, title, re.I): continue
        if name != "Trends US" and name not in NATIVE and not re.search(BEAT, title, re.I): continue
        out.append(dict(src=name, title=title, url=strip((l.group(1) or l.group(2)) if l else ""),
                        age_h=round((NOW - ts).total_seconds() / 3600, 1) if ts else None,
                        traffic=strip(traffic.group(1)) if traffic else None))
    return name, out, f"ok {len(out)}" if out else "empty"


STOP = set("the a an and or of to in on for with at by from as is are was were be its it this that after over new says said us how what why your you will can could would has have just now get gets more than about into out up".split())
def toks(s): return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def score(title):
    t = title.lower(); s = 0; why = []
    if re.search(BIG3, t): s += 3; why.append("big3")
    elif re.search(BIG2, t): s += 2; why.append("big")
    if re.search(EVERYDAY, t): s += 1.5; why.append("everyday")
    if re.search(NUM, t, re.I): s += 1.5; why.append("number")
    if re.search(r"\b(" + SURPRISE + r")", t): s += 1.5; why.append("surprise")
    return s, why


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("W"); ap.add_argument("--hours", type=float, default=8); ap.add_argument("--top", type=int, default=60)
    a = ap.parse_args(); W = Path(a.W); W.mkdir(parents=True, exist_ok=True); t0 = time.time()
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(lambda kv: feed(kv[0], kv[1], a.hours), FEEDS.items()))
    items = [i for _, its, _ in res for i in its]; health = {n: h for n, _, h in res}
    # cluster by shared tokens
    clusters = []
    for it in items:
        tk = toks(it["title"]); placed = False
        for c in clusters:
            if len(tk & c["tok"]) >= max(3, int(0.5 * min(len(tk), len(c["tok"])))):
                c["items"].append(it); c["tok"] |= tk; placed = True; break
        if not placed: clusters.append(dict(tok=set(tk), items=[it]))
    import collections
    covered = []
    news = json.load(open(Path(__file__).resolve().parents[2] / "src" / "data" / "news.json"))
    cut = (NOW - dt.timedelta(days=60)).date().isoformat()
    for d in news:
        if (d.get("publishedAt") or "")[:10] < cut: continue
        covered.append((d["slug"], toks(" ".join([d.get("title", ""), d.get("excerpt", ""), d["slug"].replace("-", " ")]))))
    global DF
    DF = collections.Counter(w for _, ct in covered for w in ct)
    rows = []
    for c in clusters:
        best = max(c["items"], key=lambda i: score(i["title"])[0])
        s, why = score(best["title"]); srcs = sorted({i["src"] for i in c["items"]})
        s += min(len(srcs) - 1, 4) * 1.0
        if any(i.get("traffic") for i in c["items"]): s += 1; why.append("trends")
        tk = toks(best["title"])
        wt = lambda ws: sum(1 / (1 + DF[w]) ** 0.5 for w in ws)
        m = max(((wt(tk & ct) / max(wt(tk), 1e-9), sl) for sl, ct in covered if tk & ct), default=(0, ""))
        cov = "COVERED" if m[0] >= 0.55 else "maybe" if m[0] >= 0.35 else "new"
        rows.append(dict(score=round(s, 1), why=why, n_src=len(srcs), srcs=srcs, title=best["title"], url=best["url"],
                         age_h=best["age_h"], cov=cov, match=m[1] if m[0] >= 0.35 else "", also=[i["title"] for i in c["items"] if i is not best][:3]))
    rows.sort(key=lambda r: (r["cov"] == "COVERED", -r["score"]))
    out = dict(generated=NOW.isoformat(), hours=a.hours, n_items=len(items), clusters=rows, health=health, runtime_s=round(time.time() - t0, 1))
    (W / "hits_scan.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"== hits: {len(items)} items -> {len(rows)} stories (top {a.top}, uncovered first)")
    for r in rows[: a.top]:
        print(f"  {r['score']:4} [{r['cov']:7}] x{r['n_src']} {','.join(r['why'])[:28]:28} | {r['title'][:110]}" + (f"  -> {r['match'][:50]}" if r["match"] else ""))
    ok = [n for n, h in health.items() if h.startswith("ok")]; bad = [f"{n} ({h})" for n, h in health.items() if not h.startswith("ok")]
    print(f"== health: {len(ok)} ok, {len(bad)} empty/error, {out['runtime_s']}s" + (f" | {'; '.join(bad)}" if bad else ""))


if __name__ == "__main__":
    main()
