"""Offline age boundaries, capture replay, and source preservation."""
import json
import os
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,'scripts')
from product_health import inspect, instant

with tempfile.TemporaryDirectory() as work:
    root=Path(work)
    data=root/'src/data'
    (data/'annual').mkdir(parents=True)
    def write(name,obj):
        (data/(name+'.json')).write_text(json.dumps(obj))

    at='2026-12-14T18:00:00+00:00'
    write('launches',{'fetchedAt':at})
    write('defense_primes',{'fetchedAt':at})
    write('quarters',[{'checked':at}])
    write('prime-months',{'sources':[{'checked':at,'end_date':'2026-07-31'}]})
    write('annual/2026',{'observed':at,'stop':'2026-12-01T00:00:00Z'})
    write('orbit-history',{'stations':{at:{}},'groups':{'a':{'group':'oneweb','checked':at}}})
    report=dict(net='2026-12-20T12:00:00Z',precision='Minute',status='Go')
    write('schedules',{'a':{'events':[dict(first=at,checked=at,checks=[at],report=report)]}})
    def capture(hour,mission):
        file=root/'.runs'/str(hour)/'ll2_upcoming.json'
        file.parent.mkdir(parents=True)
        rows=[dict(id=str(n),name='Other',url='https://ll.thespacedevs.com/',net=report['net'],
                   net_precision={'name':'Minute'},status={'abbrev':'Go'}) for n in range(12)]
        if mission:
            rows[0].update(id='a',name='Example | Metop-SG')
        for row in rows:
            row['url']=f"https://ll.thespacedevs.com/2.2.0/launch/{row['id']}/"
        file.write_text(json.dumps(rows))
        stamp=instant(f'2026-12-14T{hour}:00:00Z').timestamp()
        os.utime(file,(stamp,stamp))
        return file

    capture(19,False)
    final=capture(20,True)
    baseline={p:p.read_bytes() for p in root.rglob('*.json')}
    result=inspect(root,instant('2026-12-15T18:00:00Z'))
    assert [r['kind'] for r in result['changes']]==['gap','return']
    assert result['feeds']['manifest']['status']=='due'
    assert result['feeds']['kuiper']['status']=='missing'
    assert result['feeds']['annualLaunches']['status']=='current'
    assert inspect(root,instant('2026-12-15T17:59:59Z'))['feeds']['manifest']['status']=='current'
    assert inspect(root,instant('2027-01-02T18:00:00Z'))['feeds']['annualLaunches']['status']=='due'
    assert inspect(root,instant('2027-02-02T18:00:00Z'))['feeds']['annualLaunches']['status']=='missing'
    assert inspect(root,instant('2026-12-14T17:00:00Z'))['feeds']['manifest']['status']=='future'
    assert all(p.read_bytes()==body for p,body in baseline.items())
    stamp=final.stat().st_mtime
    final.write_text('[]')
    os.utime(final,(stamp,stamp))
    assert inspect(root,instant('2026-12-15T18:00:00Z'))['errors']
print('Product inventory and capture replay passed')
