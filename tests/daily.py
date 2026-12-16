"""Simulate daily captures, recovery, shared caches and replay without network access."""
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0,'scripts')
import stage_daily as s

now = datetime(2026,12,16,12,tzinfo=timezone.utc)
stamp = now.isoformat()
key = '204d06d4-dc38-4551-9f8b-129db30504c5'
mission = dict(id=key, name='Civilian test', net=stamp,
               url=f'https://ll.thespacedevs.com/2.2.0/launch/{key}/')
page = dict(count=1, results=[mission])
row = dict(EPOCH='2026-12-16T05:30:00', MEAN_MOTION=15, ECCENTRICITY=0.01, INCLINATION=50)
stations = [dict(row, NORAD_CAT_ID=i) for i in [25544,48274]]


def fake(name):
    if name == 'manifest':
        return [page,page]
    if name == 'stations':
        return stations
    return [dict(row, NORAD_CAT_ID=i, OBJECT_NAME=name.upper()+'-'+str(i)) for i in range(1,11)]


for name, raw in [('manifest',[page,dict(page,count=2)]),
                  ('manifest',[page,dict(page,results=[dict(mission,name='changed')])]),
                  ('manifest',[dict(page,results=[dict(mission,net=stamp[:19])]),page]),
                  ('manifest',[dict(page,results=[dict(mission,url='other')]),page]),
                  ('stations',stations[:1]), ('stations',stations*2),
                  ('starlink',fake('kuiper')), ('oneweb',fake('oneweb')[:8]),
                  ('kuiper',[dict(r,EPOCH='2027-12-31T12:00:00') for r in fake('kuiper')])]:
    try:
        s.validate(name,raw,stamp,10 if name in s.GROUPS[1:] else 0)
    except ValueError:
        continue
    raise AssertionError(name)

with tempfile.TemporaryDirectory() as work, patch.object(s,'clock',return_value=now) as tick:
    root = Path(work)
    runs = root/'.runs'
    data = root/'src/data'
    data.mkdir(parents=True)
    old = (now-timedelta(days=1)).isoformat()
    history = dict(stations={old:{}}, groups={n:dict(group=n,checked=old,count=10) for n in s.GROUPS[1:]})
    s.write(data/'orbit-history.json',history)
    s.write(data/'launches.json',dict(fetchedAt=old))
    s.write(data/'satellites.json',dict(fetchedAt=old,objectCount=2))
    original = {p:p.read_bytes() for p in data.iterdir()}
    assert all(r['due'] for r in s.stage(root,runs).values()) and not runs.exists()

    def partial(name):
        if name == 'oneweb':
            raise TimeoutError('no response')
        return fake(name)

    with patch.object(s,'download',side_effect=partial) as get:
        result = s.stage(root,runs,True)
        folder = Path(result['candidate'])
        assert get.call_count == 5 and result['feeds']['oneweb']['outcome']=='failed'
        assert result['feeds']['manifest']['records']==1
        updated = s.read(folder/'orbit-history.json')
        assert len(updated['stations'])==2 and len(updated['groups'])==5
        assert [g['checked'] for g in updated['groups'].values() if g['group']=='oneweb']==[old]
        assert all(p.read_bytes()==b for p,b in original.items())
        tick.return_value = now+timedelta(seconds=7199)
        replay = s.stage(root,runs,True)
        assert replay['files']==result['files'] and replay['feeds']['oneweb']['outcome']=='deferred'
        with patch.dict(os.environ,AQ_LL2_ROOT=work), patch.object(s,'ROOT',root), \
             patch.object(s.orbit_history,'file',data/'orbit-history.json'):
            assert s.evergreen('stations')['fetchedAt']==stamp
            assert s.evergreen('manifest')['fetchedAt']==stamp
        assert get.call_count==5
        get.side_effect = fake
        tick.return_value = now+timedelta(hours=2)
        recovered = s.stage(root,runs,True)
        assert get.call_count==6 and get.call_args.args==('oneweb',)
        assert recovered['feeds']['stations']['outcome']=='current'
        assert recovered['feeds']['starlink']['capturedAt']==stamp
        cache = runs/'daily-cache'
        (cache/(result['feeds']['starlink']['sha256']+'.raw')).write_bytes(b'bad')
        assert s.stage(root,runs,True)['feeds']['starlink']['outcome']=='failed'
        assert get.call_count==6
        tick.return_value = now+timedelta(days=2)
        get.side_effect = HTTPError('https://example.org',429,'blocked',{'Retry-After':'10800'},None)
        blocked = s.stage(root,runs,True)
        assert get.call_count==8 and blocked['feeds']['kuiper']['outcome']=='deferred'
        tick.return_value += timedelta(hours=2)
        assert s.collect(cache, 'oneweb', (old,10))[0]['outcome']=='deferred'
        assert get.call_count==8
        assert (Path(blocked['candidate'])/'satellites.json').read_bytes()==(data/'satellites.json').read_bytes()
print('Daily staging, validation, retention, cooldown, evergreen reuse and replay passed')
