"""Manual LL2 reconciliation. Reserve up to eight calls alongside the newsroom and evergreen jobs."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'src/data/annual'
BASE = 'https://ll.thespacedevs.com/2.3.0/launches/previous/'


def get(url):
    return json.loads(subprocess.check_output(['curl','-fsS','--max-time','45','-A',
        'AerospaceQuant research (https://aerospacequant.com/contact/)',url]))


def collect(start, stop, fetch):
    query = f'{BASE}?net__gte={start}&net__lt={stop}&include_suborbital=false&ordering=net&limit=100'
    url, total, records, pages = query, None, [], []
    while url:
        params = parse_qs(urlsplit(url).query)
        offset = params.pop('offset',['0'])
        if (not url.startswith(BASE+'?') or url in pages or offset != [str(len(records))]
                or params != parse_qs(urlsplit(query).query) or len(pages)>=4):
            raise ValueError('Unexpected cursor')
        page = fetch(url)
        pages.append(url)
        if total is None:
            total = page['count']
        if page['count'] != total or len(page['results']) != min(100,total-len(records)):
            raise ValueError('Incomplete batch')
        records.extend(page['results'])
        url = page['next']
        if bool(url) != (len(records)<total):
            raise ValueError('Missing or extra page')
    return records, dict(start=start,stop=stop,count=total,pages=pages)


def normalize(r):
    provider = r.get('launch_service_provider') or {}
    config = (r.get('rocket') or {}).get('configuration') or {}
    site = (r.get('pad') or {}).get('location') or {}
    status = (r.get('status') or {}).get('abbrev')
    return dict(id=r['id'],url=r['url'],net=r['net'],precision=(r.get('net_precision') or {}).get('name'),
        ordinal=r['orbital_launch_attempt_count_year'],orbital=True,
        provider=provider.get('name'),providerId=provider.get('id'),
        country=(site.get('country') or {}).get('name'),site=site.get('name'),siteId=site.get('id'),
        vehicle=config.get('full_name'),vehicleId=config.get('id'),
        families=[[f['id'],f['name']] for f in config.get('families') or []],
        raw=status,status=status if status in ('Success','Failure','Partial Failure') else 'Unresolved')


def reconcile(old, year, stop, stamp, fetch, full=False):
    previous = {r['id']:r for r in old.get('rows',[])}
    batches, rows = [], {}
    for y in [year-1,year]:
        end = str(y+int(stop[:4])-year)+stop[4:]
        start = f'{y}-01-01T00:00:00Z'
        if not full and old and old['stop']<=stop:
            # Reopen the last two completed months and all newly closed months.
            month = max(1,int(old['stop'][5:7])-2) if old['stop'][:4]==str(year) else 11
            start = f'{y}-{month:02}-01T00:00:00Z'
        for key,v in previous.items():
            if v['net'][:4]==str(y) and v['net']<start:
                rows[key]=v
        records, batch = collect(start,end,fetch)
        batches.append(batch)
        for record in records:
            r=normalize(record)
            dt=datetime.fromisoformat(r['net'].replace('Z','+00:00'))
            if not (dt.tzinfo and r['net'].endswith('Z') and start<=r['net']<end and r['id']
                    and r['id'] not in rows and r['url'].startswith('https://ll.thespacedevs.com/')):
                raise ValueError('Invalid identity, evidence or date')
            prior=previous.get(r['id'],{})
            digest=hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()
            rows[r['id']]=dict(r,fingerprint=digest,firstSeen=prior.get('firstSeen',stamp),
                checked=stamp,changed=prior['changed'] if digest==prior.get('fingerprint') else stamp)
        cohort=[r for r in rows.values() if r['net'][:4]==str(y)]
        if not cohort or sorted(r['ordinal'] for r in cohort)!=list(range(1,len(cohort)+1)):
            raise ValueError(f'Check original {y} attempt ordinals before promotion')
    if len(rows)!=sum(b['count'] for b in batches)+sum(r['checked']!=stamp for r in rows.values()):
        raise ValueError('Cross-window identity collision')
    return dict(schema=1,year=year,stop=stop,observed=stamp,batches=batches,rows=list(rows.values()))


def main():
    now=datetime.now(timezone.utc)
    year=now.year if now.month>1 else now.year-1
    stop=now.strftime('%Y-%m-01T00:00:00Z')
    DATA.mkdir(exist_ok=True)
    file=DATA/f'{year}.json'
    old=json.loads(file.read_text()) if file.exists() else {}
    try:
        batch=reconcile(old,year,stop,now.isoformat(),get,'--full' in sys.argv)
        if old:
            archive=ROOT/'pipeline/annual-archive'
            archive.mkdir(exist_ok=True)
            (archive/(old['observed'].replace(':','-')+'.json')).write_bytes(file.read_bytes())
        temp=file.with_suffix('.json.tmp')
        temp.write_text(json.dumps(batch,ensure_ascii=False,indent=1))
        temp.replace(file)
    except Exception:
        if old:
            old['failedAt']=now.isoformat()
            temp=file.with_suffix('.json.tmp')
            temp.write_text(json.dumps(old,ensure_ascii=False,indent=1))
            temp.replace(file)
        raise
    print(year,len(batch['rows']),[b['count'] for b in batch['batches']])


if __name__=='__main__':
    main()
