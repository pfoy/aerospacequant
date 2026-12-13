#!/usr/bin/env python3
"""Validate rewritten evergreen entries in src/data/deep/<section>/<slug>.json.

Usage (after `npm run build`, so internal links can be checked):
  python3 pipeline/evergreen/check_deep.py                 # every deep file
  python3 pipeline/evergreen/check_deep.py defense/lmt vehicles/falcon-9
Exit 1 on any problem.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEEP = os.path.join(ROOT, 'src', 'data', 'deep')
BANNED = ['massive', 'stunning', 'game-changer', 'game changer', 'unlock', 'supercharge', 'skyrocket', 'plummet',
          'landscape', 'delve', 'titans', 'unprecedented', 'revolutionary', 'in conclusion', 'ultimate guide']

ts = open(os.path.join(ROOT, 'src/data/launch_vehicles.ts')).read()
primes = json.load(open(os.path.join(ROOT, 'src/data/defense_primes.json')))['companies']
LIVE = {'vehicles': set(re.findall(r"slug: '([^']+)'", ts)), 'defense': {c['ticker'].lower() for c in primes}}
PRIME = {c['ticker'].lower(): c for c in primes}


def words_of(e):
    n = sum(len(re.sub('<[^>]+>', ' ', p).split()) for s in e.get('sections', []) for p in s.get('paras', []))
    n += sum(len(' '.join(c for r in s['table']['rows'] for c in r).split()) for s in e.get('sections', []) if s.get('table'))
    return n


def check(section, slug):
    p = os.path.join(DEEP, section, slug + '.json')
    errs = []
    try:
        e = json.load(open(p))
    except Exception as x:  # noqa: BLE001
        return [f'cannot read: {x}'], 0
    if e.get('slug') != slug:
        errs.append('slug field does not match filename')
    if slug not in LIVE.get(section, set()):
        errs.append(f'{slug} is not a live {section} page')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', e.get('updated', '')):
        errs.append('updated must be YYYY-MM-DD')
    t = e.get('title', '')
    if t and len(t) > 65:
        errs.append(f'title {len(t)} chars (max 65)')
    md = e.get('metaDescription', '')
    if md and not 110 <= len(md) <= 165:
        errs.append(f'metaDescription {len(md)} chars (110-165)')
    secs = e.get('sections', [])
    w = words_of(e)
    if not 3 <= len(secs) <= 8:
        errs.append(f'{len(secs)} sections (3-8)')
    if w < 600:
        errs.append(f'{w} words in sections (min 600)')
    if len(e.get('faqs', [])) < 3:
        errs.append('need 3+ faqs')
    srcs = e.get('sources', [])
    if len(srcs) < 2:
        errs.append('need 2+ sources')
    for s in srcs:
        u = s.get('url', '')
        if not u.startswith('https://'):
            errs.append(f'source url not https: {u}')
        elif re.fullmatch(r'https://[^/]+/?', u):
            errs.append(f'source is only a homepage, cite the exact page: {u}')
    for sec in secs:
        for para in sec.get('paras', []):
            for tag in re.findall(r'<\s*/?\s*([a-zA-Z0-9]+)', para):
                if tag.lower() not in ('a', 'strong'):
                    errs.append(f'HTML tag <{tag}> not allowed (only <a href> and <strong>)')
            for href in re.findall(r'href="([^"]+)"', para):
                if href.startswith('/') and not os.path.exists(os.path.join(ROOT, 'dist', href.strip('/').split('#')[0], 'index.html')):
                    errs.append(f'internal link not found in dist: {href}')
    blob = json.dumps(e, ensure_ascii=False)
    if '—' in blob:
        errs.append('contains em dash')
    low = blob.lower()
    errs += [f'banned phrase "{b}"' for b in BANNED if re.search(rf'\b{re.escape(b)}\b', low)]
    # Defense pages: headline 10-K figures quoted in the text must match src/data/defense_primes.json.
    if section == 'defense' and slug in PRIME:
        c = PRIME[slug]
        for label, key in (('revenue', 'revenueB'), ('net income', 'netIncomeB')):
            for m in re.finditer(rf'\$(\d+(?:\.\d+)?) ?(?:billion|B) (?:in |of )?(?:annual |fiscal \d{{4}} |total )?{label}', blob, re.I):
                if abs(float(m.group(1)) - c[key]) > 0.06:
                    errs.append(f'{label} ${m.group(1)}B does not match defense_primes.json ({c[key]}B); '
                                'use the data file or say which fiscal year you mean')
    return errs, w


def main():
    args = sys.argv[1:]
    targets = [tuple(a.split('/', 1)) for a in args] if args else \
        [(p.split(os.sep)[-2], os.path.basename(p)[:-5]) for p in sorted(glob.glob(os.path.join(DEEP, '*', '*.json')))]
    if not targets:
        print('no deep files yet')
        return 0
    bad = 0
    for section, slug in targets:
        errs, w = check(section, slug)
        if errs:
            bad += 1
            print(f'FAIL {section}/{slug}:\n  - ' + '\n  - '.join(errs))
        else:
            print(f'ok   {section}/{slug} ({w} words)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
