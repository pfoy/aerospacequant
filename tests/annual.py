import json,sys
from pathlib import Path
sys.path.insert(0,'scripts')
from annual import collect,reconcile,DATA
data=json.loads((DATA/'2026.json').read_text())
frozen=sum([json.loads(Path('docs/flagships/'+name+'.json').read_text())['rows'] for name in ['prior','history']],[])
observed='2026-12-14T16:16:07.605958+00:00'
baseline=data if data['observed']==observed else json.loads((Path('pipeline/annual-archive')/(observed.replace(':','-')+'.json')).read_text())
assert len(baseline['rows'])==len(frozen)==565
assert len({r['id'] for r in data['rows']})==len(data['rows'])
for y in [2025,2026]:
    cohort=[r for r in data['rows'] if r['net'].startswith(str(y))]
    assert sorted(r['ordinal'] for r in cohort)==list(range(1,len(cohort)+1))
for r,v in zip(baseline['rows'],frozen):
    assert all(r[k]==v[k] for k in ('id','provider','country','ordinal','status')) and r['net'][:10]==v['day']
def fetch(url):
    y=url.split('net__gte=')[1][:4]
    r=dict(id=y,net=y+'-01-01T12:00:00Z',orbital_launch_attempt_count_year=1,
           url='https://ll.thespacedevs.com/'+y,status={'abbrev':'Success'})
    return dict(count=1,results=[r],next=None)
def run(old,fn):
    return reconcile(old,2026,'2027-01-01T00:00:00Z','b' if old else 'a',fn,True)
old=run({},fetch)
def revise(url):
    p=fetch(url)
    p['results'][0]['status']['abbrev']='Failure'
    return p
assert run(old,revise)['rows'][0]['changed']=='b'
assert run(old,fetch)['rows'][0]['changed']=='a'
for fn in [lambda url:dict(fetch(url),next=url),lambda url:dict(fetch(url),count=3),
           lambda url:dict(fetch(url),results=fetch(url)['results']*2,count=2),
           lambda url:(_ for _ in ()).throw(ConnectionError('429'))]:
    try: run(old,fn)
    except (ValueError,ConnectionError):continue
    raise AssertionError
# Reopen October and November, then close December for both years.
def rollover(url):
    start=url.split('net__gte=')[1][:10]
    assert start[4:]=='-10-01'
    year=start[:4]
    records=[]
    for n,month in enumerate(['10','11','12'],2):
        records.append(dict(id=year+month,net=f'{year}-{month}-04T00:00:00Z',
            orbital_launch_attempt_count_year=n,url='https://ll.thespacedevs.com/'+year+month,
            status={'abbrev':'Success'}))
    return dict(count=3,results=records,next=None)
partial=reconcile({},2026,'2026-12-01T00:00:00Z','initial',fetch)
closed=reconcile(partial,2026,'2027-01-01T00:00:00Z','january',rollover)
assert [b['stop'] for b in closed['batches']]==['2026-01-01T00:00:00Z','2027-01-01T00:00:00Z']
assert len(closed['rows'])==8 and sum(r['checked']=='initial' for r in closed['rows'])==2
