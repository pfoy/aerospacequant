#!/usr/bin/env python3
"""Gather leads for one AerospaceQuant newsroom slot (official layer first, outlets as demand/dupe signal).

  python3 pipeline/desk_scan.py <run_dir> [--hours 12]

Writes <run_dir>/leads.md and prints it. Sources:
  - DoD daily contract announcements (war.gov RSS: titles + links only; the article pages return 403 to us,
    so never quote an award from them; use service/company releases or SEC filings instead)
  - Launch Library 2: launches flown in the window + next 10 upcoming (2 requests; LL2 free tier ~15/hour)
  - NASA news-release feed
  - SEC EDGAR 8-K filings in the window for the 12 primes in src/data/defense_primes.json + space names
  - Outlet feeds (SpaceNews, Breaking Defense, Defense News, NASASpaceflight, SpacePolicyOnline, Payload,
    Space.com): demand signal and "already shipped elsewhere" check only; never cite them as the source
  - Our own recent titles (src/data/news.json) so nothing is written twice
Every source that fails is listed on the "health" line; a failure is reported, never worked around.
"""
from __future__ import annotations

import datetime as dt
import email.utils
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import ll2_budget

UA = {'User-Agent': 'AerospaceQuant/1.0 (editorial@aerospacequant.com)'}
NOW = dt.datetime.now(dt.timezone.utc)

FEEDS = {
    'DoD contracts': 'https://www.war.gov/DesktopModules/ArticleCS/RSS.ashx?ContentType=400&Site=945&max=10',
    'DoD releases': 'https://www.war.gov/DesktopModules/ArticleCS/RSS.ashx?ContentType=9&Site=945&max=15',
    'NASA releases': 'https://www.nasa.gov/news-release/feed/',
    'NASA all': 'https://www.nasa.gov/feed/',
    'SpaceNews': 'https://spacenews.com/feed/',
    'Breaking Defense': 'https://breakingdefense.com/feed/',
    'Defense News': 'https://www.defensenews.com/arc/outboundfeeds/rss/',
    'NASASpaceflight': 'https://www.nasaspaceflight.com/feed/',
    'SpacePolicyOnline': 'https://spacepolicyonline.com/feed/',
    'Payload': 'https://payloadspace.com/feed/',
    'Space.com': 'https://www.space.com/feeds/all',
}
# Listed space names we cover often, beyond the primes file (CIKs resolved from SEC's ticker map)
EXTRA_TICKERS = ['RKLB', 'LUNR', 'ASTS', 'PL', 'RDW', 'IRDM', 'VSAT', 'KTOS', 'AVAV', 'BKSY', 'ECHO']  # SATS now maps to Strive in SEC's ticker file; EchoStar trades as ECHO


def get(url: str, timeout: int = 30) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()


def rss(url: str, since: dt.datetime) -> list[tuple[dt.datetime, str, str]]:
    t = get(url).decode('utf-8', 'ignore')
    out = []
    for it in re.findall(r'<item>(.*?)</item>', t, re.S):
        def g(k: str) -> str:
            m = re.search(rf'<{k}>(.*?)</{k}>', it, re.S)
            return html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', m[1])).strip() if m else ''
        try:
            d = email.utils.parsedate_to_datetime(g('pubDate'))
        except Exception:
            continue
        if d >= since:
            out.append((d, g('title'), g('link')))
    return out


def main() -> None:
    run = Path(sys.argv[1])
    run.mkdir(parents=True, exist_ok=True)
    hours = int(sys.argv[sys.argv.index('--hours') + 1]) if '--hours' in sys.argv else 12
    since = NOW - dt.timedelta(hours=hours)
    lines = [f'# Leads {NOW:%Y-%m-%d %H:%M} UTC (window {hours}h, since {since:%m-%d %H:%M})', '']
    health = {}

    for name, url in FEEDS.items():
        try:
            items = rss(url, since if name != 'DoD contracts' else NOW - dt.timedelta(days=4))
            health[name] = f'ok {len(items)}'
            lines.append(f'## {name}')
            lines += [f'- {d:%m-%d %H:%M} {t} | {l}' for d, t, l in items] or ['- (none)']
            lines.append('')
        except Exception as e:
            health[name] = f'error {e}'

    try:
        with ll2_budget.batch('newsroom') as launch:
            prev = launch(f'https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=30&mode=list'
                          f'&net__gte={since:%Y-%m-%dT%H:%M:%SZ}')['results']
            up = launch('https://ll.thespacedevs.com/2.2.0/launch/upcoming/?limit=12&mode=list')['results']
        (run / 'll2_previous.json').write_text(json.dumps(prev, indent=1))
        (run / 'll2_upcoming.json').write_text(json.dumps(up, indent=1))
        health['LL2'] = f'ok {len(prev)} flown, {len(up)} upcoming'
        lines.append('## Launches flown in window (LL2)')
        lines += [f"- {l['net']} {l['status']['abbrev']} {l['name']} | {l.get('lsp_name')} | {l.get('location')} | "
                  f"https://ll.thespacedevs.com/2.2.0/launch/{l['id']}/" for l in prev] or ['- (none)']
        lines += ['', '## Upcoming (LL2, quote as NET in UTC)']
        lines += [f"- {l['net']} {l['status']['abbrev']} {l['name']} | {l.get('lsp_name')} | {l.get('location')}"
                  for l in up]
        lines.append('')
    except Exception as e:
        health['LL2'] = f'error {e}'

    ciks = {p.get('name', p.get('ticker')): str(p.get('cik', '')).zfill(10)
            for p in json.loads((ROOT / 'src/data/defense_primes.json').read_text())['companies'] if p.get('cik')}
    try:
        tmap = {v['ticker']: (v['title'], str(v['cik_str']).zfill(10))
                for v in json.loads(get('https://www.sec.gov/files/company_tickers.json')).values()}
        ciks.update({tmap[t][0]: tmap[t][1] for t in EXTRA_TICKERS if t in tmap})
    except Exception as e:
        health['SEC tickers'] = f'error {e}'
    filings, errs = [], 0
    for name, cik in ciks.items():
        try:
            sub = json.loads(get(f'https://data.sec.gov/submissions/CIK{cik}.json'))['filings']['recent']
            for form, fdate, acc, doc, items in zip(sub['form'], sub['filingDate'], sub['accessionNumber'],
                                                    sub['primaryDocument'], sub.get('items', [''] * len(sub['form']))):
                if form in ('8-K', '10-Q', '10-K', 'S-1', '8-K/A') and fdate >= f'{since - dt.timedelta(days=1):%Y-%m-%d}':
                    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}/{doc}"
                    filings.append(f'- {fdate} {name} {form} items {items} | {url}')
        except Exception:
            errs += 1
    health['SEC'] = f'ok {len(ciks) - errs}/{len(ciks)} companies, {len(filings)} filings'
    lines += ['## SEC filings (primary source for earnings/deals)'] + (filings or ['- (none)']) + ['']

    ours = json.loads((ROOT / 'src/data/news.json').read_text())
    lines += ['## Already on AerospaceQuant (newest 25)']
    lines += [f"- {s['publishedAt'][:16]} [{s['category']}] {s['title']} | {s['slug']}" for s in ours[:25]]
    lines += ['', '== health: ' + '; '.join(f'{k}: {v}' for k, v in health.items())]
    (run / 'leads.md').write_text('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
