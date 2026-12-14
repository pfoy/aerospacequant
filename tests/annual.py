import json,sys
from pathlib import Path
sys.path.insert(0,'scripts')
from annual import collect,reconcile,DATA
data=json.loads((DATA/'2026.json').read_text())
frozen=sum([json.loads(Path('docs/flagships/'+name+'.json').read_text())['rows'] for name in ['prior','history']],[])
assert len(data['rows'])==len(frozen)==565
for r,v in zip(data['rows'],frozen):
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
