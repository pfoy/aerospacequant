#!/usr/bin/env python3
"""Wide lead scan (ported from MLQ.ai's space/defense/hits desk scanners, 2026-12-14).

Adds what desk_scan.py misses: Spaceflight News API aggregator, Google News queries (demand + coverage check),
USAspending new NASA (>= $5M, 21 days) and DoD (>= $50M, 14 days) awards, Federal Register space/defense docs,
more trade feeds, and SEC filings for more listed space/defense names. Leads only: write from the primary source,
or from two reputable outlets with attribution (AUTORUN story bar).

Usage: python3 pipeline/wide_scan.py <run_dir> [--hours N]   -> <run_dir>/wide.md
"""
import concurrent.futures as cf, datetime as dt, html, json, re, sys, urllib.parse, urllib.request
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UA_SEC = 'AerospaceQuant/1.0 (editorial@aerospacequant.com)'
UA = 'Mozilla/5.0 (compatible; AerospaceQuant/1.0)'
NOW = dt.datetime.now(dt.timezone.utc)

FEEDS = {
    'Spaceflight Now': 'https://spaceflightnow.com/feed/', 'Ars space': 'https://arstechnica.com/space/feed/',
    'European Spaceflight': 'https://europeanspaceflight.com/feed/', 'Via Satellite': 'https://www.satellitetoday.com/feed/',
    'Universe Today': 'https://www.universetoday.com/feed/', 'Teslarati SpaceX': 'https://www.teslarati.com/category/spacex/feed/',
    'NASA Watch': 'https://nasawatch.com/feed/', 'Defense One': 'https://www.defenseone.com/rss/all/',
    'The War Zone': 'https://www.twz.com/feed', 'Air & Space Forces': 'https://www.airandspaceforces.com/feed/',
    'DefenseScoop': 'https://defensescoop.com/feed/', 'C4ISRNET': 'https://www.c4isrnet.com/arc/outboundfeeds/rss/',
    'Naval News': 'https://www.navalnews.com/feed/', 'USNI News': 'https://news.usni.org/feed',
}
QUERIES = [
    'SpaceX Starship OR Starlink', 'SpaceX Starshield OR orbital data center', 'Rocket Lab Neutron OR Electron',
    'Blue Origin New Glenn OR "Amazon Leo"', 'ULA Vulcan launch', 'NASA Artemis', 'NASA contract award',
    'NASA mission problem OR anomaly OR safe mode OR delayed', 'Space Force launch contract OR NSSL OR SDA satellite',
    'FAA launch license OR mishap investigation', 'FCC satellite Starlink OR spectrum',
    'AST SpaceMobile OR Firefly Aerospace OR Intuitive Machines', 'space startup raises funding',
    'satellite company acquisition OR merger', 'China space launch OR Chang\'e OR Guowang',
    'Pentagon contract awarded billion', 'Navy shipbuilding contract OR submarine', 'Air Force contract award OR CCA',
    'Lockheed Martin OR RTX OR Northrop OR General Dynamics', 'Anduril OR Palantir defense contract',
    'missile defense Golden Dome OR Patriot', 'hypersonic missile test', 'defense budget Congress NDAA',
    'foreign military sale State Department approves',
]
TICKERS = ['FLY', 'VOYG', 'SPIR', 'GSAT', 'KRMN', 'SATL', 'SPCE', 'LDOS', 'SAIC', 'BAH', 'CACI', 'HEI', 'TXT',
           'BWXT', 'DRS', 'RCAT', 'SPCX']
SEC_FORMS = re.compile(r'^(8-K|8-K/A|6-K|10-Q|10-K|S-1|S-3|424B\d|SC 13D)')
FR_TITLE = re.compile(r'space|launch|reentry|satellite|orbit|spectrum|missile|defense', re.I)
JUNK = re.compile(r'Stock Price|Price Forecast|Stocks? To (Buy|Own|Watch)|Better Buy|Should You Buy|Millionaire', re.I)


def get(url, ua=UA, data=None, headers=None, timeout=20):
    h = {'User-Agent': ua, **(headers or {})}
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
        return r.read().decode('utf-8', 'ignore')


def when(s):
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        except Exception:
            return None
    return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)


def feed(name, url, hours):
    x = get(url)
    out = []
    for it in re.findall(r'<item\b.*?</item>|<entry\b.*?</entry>', x, re.S):
        t = re.search(r'<title[^>]*>(.*?)</title>', it, re.S)
        l = re.search(r'<link[^>]*?(?:href="([^"]+)"[^>]*/?>|>([^<]+)</link>)', it)
        p = re.search(r'<(?:pubDate|updated|published|dc:date)>(.*?)<', it)
        d = when(p.group(1)) if p else None
        if t and d and (NOW - d).total_seconds() <= hours * 3600:
            title = html.unescape(re.sub(r'<!\[CDATA\[|\]\]>|<[^>]+>', '', t.group(1))).strip()
            out.append((d, name, title, (l.group(1) or l.group(2)).strip() if l else ''))
    return out


def snapi(hours):
    since = (NOW - dt.timedelta(hours=hours)).strftime('%Y-%m-%dT%H:%M:%SZ')
    rows = json.loads(get(f'https://api.spaceflightnewsapi.net/v4/articles/?limit=100&published_at_gte={since}'))['results']
    return [(when(r['published_at']), r['news_site'], r['title'], r['url']) for r in rows]


def gnews(q, hours):
    w = f'when:{max(1, round(hours))}h' if hours < 24 else f'when:{round(hours / 24)}d'
    x = get('https://news.google.com/rss/search?q=' + urllib.parse.quote(f'{q} {w}') + '&hl=en-US&gl=US&ceid=US:en')
    items = re.findall(r'<item><title>(.*?)</title><link>(.*?)</link>.*?<pubDate>(.*?)</pubDate>.*?<source[^>]*>(.*?)</source>', x, re.S)
    return [(when(p), html.unescape(s), html.unescape(t), l) for t, l, p, s in items[:8] if not JUNK.search(t)]


def awards(agency, days, floor):
    end = dt.date.today()
    body = {'filters': {'agencies': [{'type': 'awarding', 'tier': 'toptier', 'name': agency}],
                        'award_type_codes': ['A', 'B', 'C', 'D'],
                        'time_period': [{'start_date': str(end - dt.timedelta(days=days)), 'end_date': str(end),
                                         'date_type': 'new_awards_only'}],
                        'award_amounts': [{'lower_bound': floor}]},
            'fields': ['Award ID', 'Recipient Name', 'Award Amount', 'Description', 'Start Date', 'generated_internal_id'],
            'sort': 'Award Amount', 'order': 'desc', 'limit': 15, 'page': 1}
    rows = json.loads(get('https://api.usaspending.gov/api/v2/search/spending_by_award/', ua=UA_SEC,
                          data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}, timeout=30))['results']
    return [f"- {r.get('Start Date')} {r.get('Recipient Name')} ${(r.get('Award Amount') or 0) / 1e6:,.1f}M obligated: "
            f"{(r.get('Description') or '').strip()[:120]} | https://www.usaspending.gov/award/{r.get('generated_internal_id')}/"
            for r in rows]


def fedreg(days=5):
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    ag = '&'.join(f'conditions[agencies][]={a}' for a in
                  ['federal-communications-commission', 'federal-aviation-administration',
                   'national-aeronautics-and-space-administration', 'defense-department', 'national-oceanic-and-atmospheric-administration'])
    rows = json.loads(get(f'https://www.federalregister.gov/api/v1/documents.json?per_page=100&conditions[publication_date][gte]={since}&{ag}'))['results']
    return [f"- {r['publication_date']} [{r.get('type')}] {r['title'][:130]} | {r['html_url']}" for r in rows if FR_TITLE.search(r['title'])]


def sec(tmap, hours):
    out = []
    cutoff = (NOW - dt.timedelta(hours=max(hours, 24))).date().isoformat()
    for tk in TICKERS:
        if tk not in tmap:
            continue
        name, cik = tmap[tk]
        try:
            rec = json.loads(get(f'https://data.sec.gov/submissions/CIK{cik}.json', ua=UA_SEC))['filings']['recent']
        except Exception:
            continue
        for form, fdate, acc, doc, items in zip(rec['form'], rec['filingDate'], rec['accessionNumber'], rec['primaryDocument'], rec['items']):
            if fdate < cutoff:
                break
            if SEC_FORMS.match(form):
                out.append(f"- {fdate} {tk} ({name}) {form} items {items} | https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{doc}")
    return out


WORD = re.compile(r'[a-z0-9$.]{3,}')
STOP = set('the and for with from that this after over new says said how what why its are was were has have will into amid as'.split())


def words(t):
    return {w for w in WORD.findall(t.lower()) if w not in STOP}


def main():
    run = Path(sys.argv[1]); run.mkdir(parents=True, exist_ok=True)
    hours = float(sys.argv[sys.argv.index('--hours') + 1]) if '--hours' in sys.argv else 12
    ours = [words(s['title']) for s in json.loads((ROOT / 'src/data/news.json').read_text())[:60]]
    health, items = {}, []
    with cf.ThreadPoolExecutor(12) as ex:
        futs = {ex.submit(feed, n, u, hours): n for n, u in FEEDS.items()}
        futs[ex.submit(snapi, hours)] = 'SNAPI'
        futs.update({ex.submit(gnews, q, hours): f'GN:{q[:20]}' for q in QUERIES})
        f_nasa = ex.submit(awards, 'National Aeronautics and Space Administration', 21, 5_000_000)
        f_dod = ex.submit(awards, 'Department of Defense', 14, 50_000_000)
        f_fr = ex.submit(fedreg)
        for f in cf.as_completed(futs):
            try:
                r = f.result(); items += r; health[futs[f]] = len(r)
            except Exception as e:
                health[futs[f]] = f'error {str(e)[:40]}'
    try:
        tmap = {v['ticker']: (v['title'], str(v['cik_str']).zfill(10)) for v in
                json.loads(get('https://www.sec.gov/files/company_tickers.json', ua=UA_SEC)).values()}
        filings = sec(tmap, hours)
    except Exception as e:
        filings, health['SEC'] = [], f'error {e}'
    # cluster by title word overlap; xN = number of distinct outlets (demand signal)
    items = [i for i in items if i[0]]
    items.sort(key=lambda i: i[0], reverse=True)
    clusters = []
    for it in items:
        w = words(it[2])
        for c in clusters:
            if len(w & c['w']) >= max(3, int(0.5 * min(len(w), len(c['w'])))):
                c['src'].add(it[1]); c['items'].append(it); break
        else:
            clusters.append({'w': w, 'src': {it[1]}, 'items': [it]})
    for c in clusters:
        c['covered'] = any(len(c['w'] & o) >= max(3, int(0.5 * min(len(c['w']), len(o)))) for o in ours)
    clusters.sort(key=lambda c: (c['covered'], -len(c['src']), -c['items'][0][0].timestamp()))
    L = [f'# Wide scan {NOW:%Y-%m-%d %H:%M} UTC (window {hours:g}h). Leads only; cite primary docs or 2 reputable outlets.', '',
         '## Story clusters (xN = outlets; COVERED = close to one of our titles)']
    for c in clusters[:90]:
        d, s, t, u = c['items'][0]
        L.append(f"- x{len(c['src'])}{' COVERED' if c['covered'] else ''} {d:%m-%d %H:%M} {t[:120]} | {', '.join(sorted(c['src']))[:80]} | {u}")
    for title, fut in (('NASA new awards >= $5M, 21 days (USAspending, obligations to date)', f_nasa),
                       ('DoD new awards >= $50M, 14 days (USAspending; DoD data lags ~90 days)', f_dod),
                       ('Federal Register (FCC/FAA/NASA/DoD/NOAA, 5 days)', f_fr)):
        try:
            rows = fut.result(); health[title.split(' ')[0] + ' ' + title.split(' ')[1]] = len(rows)
        except Exception as e:
            rows = [f'- error {e}']
        L += ['', f'## {title}'] + (rows or ['- (none)'])
    L += ['', '## SEC filings, extra names'] + (filings or ['- (none)'])
    errs = {k: v for k, v in health.items() if isinstance(v, str)}
    L += ['', f"== health: {sum(1 for v in health.values() if not isinstance(v, str))} sources ok, "
              f"{len(items)} items, {len(clusters)} clusters; errors: {errs or 'none'}"]
    (run / 'wide.md').write_text('\n'.join(L) + '\n')
    print(L[-1])


if __name__ == '__main__':
    main()
