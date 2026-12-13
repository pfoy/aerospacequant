#!/usr/bin/env python3
"""Fetch primary-source visuals for AerospaceQuant news (never decorative).

Stories live in src/data/news.json (one array). In-story visuals go in a story's "exhibits" list; each entry sits
after body paragraph "after" (0-based, -1 = before the first paragraph):
  "exhibits": [{"after": 1, "figure": {"fetch": "<https image or PDF URL>", "page": 2, "alt": "...",
                "caption": "Fact-first caption.", "source": "NASA", "sourceUrl": "https://..."}}]
Running this script downloads every pending "fetch", converts it to a <=1400px JPEG at
public/images/news/fig/<slug>-<n>.jpg, sets "src" and removes "fetch". PDFs need "page" (1-indexed, pdftoppm).

Usage:
  python3 pipeline/news_figures.py                         # process pending figure specs in every story
  python3 pipeline/news_figures.py --nasa-search "artemis sls pad 39b" [--n 12]
        # list NASA Image and Video Library hits (nasa_id, date, center, credit, title)
  python3 pipeline/news_figures.py --nasa <nasa_id> --slug <story-slug> --cover
        # make that NASA photo the story cover (public/images/<slug>.jpg, sets imageCredit/imageCreditUrl)
  python3 pipeline/news_figures.py --nasa <nasa_id> --slug <story-slug> --after N [--caption "..."]
        # add it as an in-story figure after body paragraph N
  python3 pipeline/news_figures.py --nasa <nasa_id> --guide <guide-slug> --cover   # same, for a guide cover

NASA imagery is generally not copyrighted (https://www.nasa.gov/nasa-brand-center/images-and-media/), but the
library also hosts partner photos (SpaceX, Boeing, ESA, Roscosmos...). The script refuses an image whose credit
names a non-NASA organization unless you pass --allow-partner (then check that partner's terms yourself).
Only official/primary sources (NASA, Space Force, DoD/DVIDS, agencies, companies' own posts). Every figure links
to its source.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NEWS = ROOT / 'src' / 'data' / 'news.json'
GUIDES = ROOT / 'src' / 'data' / 'guides.json'
FIG_DIR = ROOT / 'public' / 'images' / 'news' / 'fig'
COVER_DIR = ROOT / 'public' / 'images'
UA = {'User-Agent': 'AerospaceQuantNewsroom/1.0 (in-article source figures; https://aerospacequant.com/about/)'}
MAX_W = 1400
NASA_API = 'https://images-api.nasa.gov'
PARTNERS = ('spacex', 'boeing', 'blue origin', 'esa', 'roscosmos', 'jaxa', 'lockheed', 'northrop', 'axiom',
            'rocket lab', 'united launch alliance', 'ula', 'getty', 'reuters', 'ap photo', 'aurich')


def fetch(url: str) -> tuple[bytes, str]:
    if not url.startswith('https://'):
        raise ValueError(f'not https: {url}')
    url = urllib.parse.quote(url, safe=':/?&=%~#+,;@')  # NASA asset paths can contain spaces
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90)
    return r.read(), (r.headers.get('Content-Type') or '').lower()


def to_jpeg(raw: bytes, ctype: str, url: str, page: int | None, out: Path) -> None:
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        if 'pdf' in ctype or url.lower().split('?')[0].endswith('.pdf'):
            if not page:
                raise ValueError('PDF figure needs "page"')
            (d / 'f.pdf').write_bytes(raw)
            subprocess.run(['pdftoppm', '-r', '130', '-f', str(page), '-l', str(page), '-jpeg', '-singlefile',
                            str(d / 'f.pdf'), str(d / 'p')], check=True, capture_output=True)
            src = d / 'p.jpg'
        else:
            if not (ctype.startswith('image/') or url.lower().split('?')[0].endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff'))):
                raise ValueError(f'not an image ({ctype})')
            src = d / 'img'
            src.write_bytes(raw)
        dims = subprocess.run(['sips', '-g', 'pixelWidth', str(src)], capture_output=True, text=True).stdout
        w = int(dims.strip().split()[-1])
        args = ['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82']
        if w > MAX_W:
            args += ['--resampleWidth', str(MAX_W)]
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(args + [str(src), '--out', str(out)], check=True, capture_output=True)


import fcntl  # noqa: E402

LOCK = ROOT / 'pipeline' / '.news.lock'  # shared with pipeline/news_upsert.py so parallel agents never clobber
_lockf = None


def load(path: Path) -> list:
    global _lockf
    if _lockf is None:  # held until the process exits, so load..save is one atomic edit
        _lockf = open(LOCK, 'w')
        fcntl.flock(_lockf, fcntl.LOCK_EX)
    return json.loads(path.read_text())


def save(path: Path, data: list) -> None:
    tmp = path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
    tmp.replace(path)


def process_all() -> int:
    stories = load(NEWS)
    changed = 0
    for a in stories:
        n = 0
        for ex in a.get('exhibits', []):
            fg = ex.get('figure')
            if not fg:
                continue
            n += 1
            if not fg.get('fetch') or fg.get('src'):
                continue
            out = FIG_DIR / f"{a['slug']}-{n}.jpg"
            try:
                raw, ctype = fetch(fg['fetch'])
                to_jpeg(raw, ctype, fg['fetch'], fg.get('page'), out)
            except Exception as e:  # never block a publish: report and leave the spec for a human
                print(f"FAIL {a['slug']} figure {n}: {e}")
                continue
            fg['src'] = f'/images/news/fig/{out.name}'
            fg.pop('fetch', None)
            fg.pop('page', None)
            changed += 1
            print(f"ok {a['slug']} figure {n} -> {fg['src']}")
    if changed:
        save(NEWS, stories)
    return changed


# ---------- NASA Image and Video Library ----------

def nasa_search(q: str, n: int = 12) -> None:
    url = f'{NASA_API}/search?' + urllib.parse.urlencode({'q': q, 'media_type': 'image'})
    items = json.loads(fetch(url)[0])['collection']['items'][:n]
    for it in items:
        m = it['data'][0]
        credit = m.get('photographer') or m.get('secondary_creator') or ''
        print(f"{m['nasa_id']:<32} {m.get('date_created', '')[:10]}  {m.get('center', ''):<5} "
              f"{credit[:28]:<28} {m.get('title', '')[:70]}")


def nasa_meta(nasa_id: str) -> dict:
    url = f'{NASA_API}/search?' + urllib.parse.urlencode({'nasa_id': nasa_id})
    items = json.loads(fetch(url)[0])['collection']['items']
    if not items:
        sys.exit(f'no NASA image {nasa_id}')
    return items[0]['data'][0]


def nasa_image_url(nasa_id: str) -> str:
    hrefs = [i['href'] for i in json.loads(fetch(f'{NASA_API}/asset/{urllib.parse.quote(nasa_id)}')[0])['collection']['items']]
    for suffix in ('~large.jpg', '~orig.jpg', '~medium.jpg'):
        for h in hrefs:
            if h.lower().endswith(suffix):
                return h.replace('http://', 'https://')
    sys.exit(f'no jpg asset for {nasa_id}: {hrefs[:5]}')


def nasa_credit(m: dict, allow_partner: bool) -> str:
    who = ' / '.join(x for x in (m.get('photographer'), m.get('secondary_creator')) if x)
    if any(re.search(rf'\b{re.escape(p)}\b', who.lower()) for p in PARTNERS) and not allow_partner:
        sys.exit(f'credit "{who}" names a partner organization: not NASA public domain. '
                 'Pick another image or pass --allow-partner after checking their terms.')
    who = who.replace('NASA/', '').replace('NASA /', '').strip()
    return f'NASA/{who}' if who and who.upper() != 'NASA' else 'NASA'


def add_nasa(nasa_id: str, argv: list[str]) -> None:
    allow = '--allow-partner' in argv
    m = nasa_meta(nasa_id)
    credit = nasa_credit(m, allow)
    page = f'https://images.nasa.gov/details/{urllib.parse.quote(nasa_id)}'
    url = nasa_image_url(nasa_id)
    title = (m.get('title') or '').strip()
    is_guide = '--guide' in argv
    path = GUIDES if is_guide else NEWS
    slug = argv[argv.index('--guide' if is_guide else '--slug') + 1]
    data = load(path)
    item = next((x for x in data if x['slug'] == slug), None)
    if not item:
        sys.exit(f'no {"guide" if is_guide else "story"} {slug}')
    raw, ctype = fetch(url)
    if '--cover' in argv:
        out = COVER_DIR / f'{slug}.jpg'
        to_jpeg(raw, ctype, url, None, out)
        item['image'] = f'/images/{out.name}'
        item['imageCredit'] = credit
        item['imageCreditUrl'] = page
        print(f'cover {slug} -> {item["image"]} ({credit}: {title})')
        print('Now write a specific imageAlt describing what the photo shows.')
    else:
        if is_guide:
            sys.exit('guides take covers only (--cover)')
        after = int(argv[argv.index('--after') + 1])
        cap = argv[argv.index('--caption') + 1] if '--caption' in argv else f'{title}.'
        exs = item.setdefault('exhibits', [])
        n = sum(1 for e in exs if e.get('figure')) + 1
        out = FIG_DIR / f'{slug}-{n}.jpg'
        to_jpeg(raw, ctype, url, None, out)
        exs.append({'after': after, 'figure': {'src': f'/images/news/fig/{out.name}', 'alt': title,
                                                'caption': cap, 'source': credit, 'sourceUrl': page}})
        exs.sort(key=lambda e: e['after'])
        print(f'figure {slug} #{n} after paragraph {after} -> /images/news/fig/{out.name} ({credit})')
    save(path, data)


if __name__ == '__main__':
    argv = sys.argv[1:]
    if argv[:1] == ['--nasa-search']:
        nasa_search(argv[1], int(argv[argv.index('--n') + 1]) if '--n' in argv else 12)
    elif argv[:1] == ['--nasa']:
        add_nasa(argv[1], argv)
    else:
        print(f'{process_all()} figure(s) fetched')
