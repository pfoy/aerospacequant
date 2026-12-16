"""One-off historical snapshot. Manual only. Stop on any partial or blocked response."""
import json,collections,sys
year=sys.argv[1] if len(sys.argv)>1 else "2026"
if year not in ("2025","2026"):raise ValueError("Archived years only")
from urllib.parse import urlparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import ll2_budget
url='https://ll.thespacedevs.com/2.3.0/launches/previous/?net__gte=2026-01-01T00:00:00Z&net__lt=2026-12-01T00:00:00Z&include_suborbital=false&ordering=net&limit=100'
url=url.replace("2026-",year+"-")
first=url
target=Path(__file__).with_name('history.json' if year=='2026' else 'prior.json')
if target.exists():raise SystemExit('Frozen data exists')
rows=[]
total=None
with ll2_budget.batch('archive') as get:
 for i in range(6):
  if urlparse(url).hostname!='ll.thespacedevs.com' or not url.startswith('https://'):raise ValueError('Unexpected next page')
  page=get(url)
  if total is None:total=page['count']
  if total!=page['count']:raise ValueError('Count changed')
  items=page['results']
  if i==0:
   r=items[0];print(total,list(r.keys())[:40],list((r.get('launch_service_provider') or {}).keys())[:10],list(((r.get('pad') or {}).get('location') or {}).keys())[:12])
  for r in items:
   loc=(r.get('pad') or {}).get('location') or {}
   country=loc.get('country') or {}
   rows.append(dict(id=r['id'],day=r['net'][:10],provider=(r.get('launch_service_provider') or {}).get('name'),country=country.get('name') if isinstance(country,dict) else None,status=(r.get('status') or {}).get('abbrev'),ordinal=r.get('orbital_launch_attempt_count_year')))
  print(i,len(rows),rows[-1]['day'])
  if not page['next']:break
  url=page['next']
if not total or len(rows)!=total or len({r['id'] for r in rows})!=total or any(not year+'-01-01'<=r['day']<year+'-12-01' for r in rows):raise ValueError('Incomplete or unbounded response')
print(collections.Counter(r['status'] for r in rows),sum(r['ordinal'] is None for r in rows),sum(not r['country'] for r in rows),sum(not r['provider'] for r in rows))
target.write_text(json.dumps(dict(query=first,count=total,rows=rows),indent=1))
