"""Small offline schedule fixture. No access to newsroom captures is needed."""
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0,'scripts')
import schedules

def digest(data):
    return hashlib.sha256(data).hexdigest()

def observations(history):
    return sum(len(e['checks']) for m in history.values() for e in m['events'])

with tempfile.TemporaryDirectory() as work:
    root=Path(work)
    dest=root/'src/data/schedules.json'
    receipts=root/'pipeline/schedule-captures'
    dest.parent.mkdir(parents=True)
    receipts.mkdir(parents=True)
    def row(key):
        return dict(id=key,name=('Example | Metop-SG '+key if key in 'abcde' else 'Other'),
                    url=f'https://ll.thespacedevs.com/2.2.0/launch/{key}/',
                    status={'abbrev':'Go'},net='2026-03-01T04:30:00Z',net_precision={'name':'Minute'})

    def file(hour,keys,slot=None):
        path=root/(slot or str(hour))/'ll2_upcoming.json'
        path.parent.mkdir(exist_ok=True)
        rows=[row(key) for key in keys]
        rows.extend(row(str(i)) for i in range(12-len(rows)))
        rows[0]['last_updated']=str(hour)
        path.write_text(json.dumps(rows))
        stamp=datetime(2026,1,1,hour,tzinfo=timezone.utc).timestamp()
        os.utime(path,(stamp,stamp))
        return path

    dest.write_bytes(b'{}')
    (receipts/(digest(b'{}')+'.json')).write_text('{}')
    baseline=schedules.replay([file(i,'abcd') for i in range(9)],dest)
    assert observations(baseline)==36
    prior=dest.read_bytes()
    batch=[file(9,'abce')]+[file(i,'abcde') for i in range(10,13)]
    final=batch[-1]
    good=final.read_bytes()
    stamp=final.stat().st_mtime
    for invalid in [b'[',b'[]',good.replace(b'"Minute"',b'null',1),
                    good.replace(b'30:00Z',b'30:00',1),good.replace(b'/a/',b'/wrong/',1),
                    good.replace(b'"id": "b"',b'"id": "a"',1)]:
        final.write_bytes(invalid)
        os.utime(final,(stamp,stamp))
        try:schedules.replay(batch,dest)
        except ValueError:pass
        else:raise AssertionError('Promoted corrupt final file')
        assert dest.read_bytes()==prior
    final.write_bytes(good)
    os.utime(final,(stamp,stamp))
    result=schedules.replay(reversed(batch),dest)
    assert len(result)==5 and observations(result)==56
    before,gap,after=result['d']['events']
    assert gap['report'] is None and before['report']==after['report']
    assert len(result['e']['events'])==1
    published=dest.read_bytes()
    schedules.replay(batch,dest)
    assert dest.read_bytes()==published
    copied=file(13,'abcde')
    copied.write_bytes(good)
    os.utime(copied,(stamp+3600,stamp+3600))
    for conflict in [copied,file(12,'abcd','conflict')]:
        try:schedules.replay([conflict],dest)
        except ValueError:pass
        else:raise AssertionError('Accepted redated or conflicting capture')
        assert dest.read_bytes()==published

raw=schedules.target.read_bytes()
published=json.loads(raw)
index=json.loads((schedules.target.parents[2]/'pipeline/schedule-captures'/(digest(raw)+'.json')).read_text())
assert set(index)=={t for m in published.values() for e in m['events'] for t in e['checks']}
assert all(len(r['sha256'])==64 and r['observed'][:19]==t[:19] for t,r in index.items())
print('Schedule replay, recovery, provenance and idempotence passed')
