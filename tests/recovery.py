"""Simulate interrupted refreshes entirely in temporary directories."""
import sys,tempfile,json
from pathlib import Path
from unittest.mock import patch
from datetime import datetime,timezone
sys.path.insert(0,'scripts')
import annual,fetch_data,schedules,ll2_budget
import os,shutil

def isolated(work):
    folder=Path(work)/'pipeline/desks'
    folder.mkdir(parents=True)
    shutil.copy('pipeline/desks/rotation.json',folder)
    os.environ['AQ_LL2_ROOT']=work

with tempfile.TemporaryDirectory() as work:
    isolated(work)
    folder=Path(work)
    now=datetime.now(timezone.utc)
    year=now.year-int(now.month==1)
    target=folder/f'{year}.json'
    seed=json.loads((annual.DATA/'2026.json').read_text())
    target.write_text(json.dumps(seed))
    with patch.object(annual,'DATA',folder),patch.object(ll2_budget,'download',side_effect=ConnectionError('interrupted')):
        try: annual.main()
        except ConnectionError: pass
        else: raise AssertionError
    retained=json.loads(target.read_text())
    assert retained.pop('failedAt') and retained==seed
    sample=folder/'launches.json'
    sample.write_text('prior')
    with patch.object(fetch_data,'DATA_DIR',work),patch.object(ll2_budget,'download',side_effect=[{'results':[]},ConnectionError()]):
        try: fetch_data.pull_launches()
        except ConnectionError: pass
    assert sample.read_text()=='prior'
assert fetch_data.parse_launch({})['orbit']=='Unknown'
history={}
mission=dict(id='a',url='https://ll.thespacedevs.com/',name='Example | Metop-SG',status={'abbrev':'Go'},net='2027-01-02T00:00:00Z')
for at,row in enumerate([mission,mission,dict(mission,id='b',name='Other'),mission],1):
    schedules.observe(history,[row],str(at))
events=history['a']['events']
assert len(events)==3 and events[0]['checked']=='2' and events[1]['report'] is None and events[-1]['report']
assert events[0]['checks']==['1','2']
with tempfile.TemporaryDirectory() as work:
    file=Path(work)/'ll2_upcoming.json'
    file.write_text(json.dumps([mission]))
    try:schedules.import_capture(history,file)
    except ValueError:pass
    else:raise AssertionError('Accepted partial schedule')
    assert len(history['a']['events'])==3
with tempfile.TemporaryDirectory() as work:
    isolated(work)
    sample=Path(work)/'launches.json'
    sample.write_text('prior')
    valid={'count':1,'results':[mission]}
    for bad in [dict(valid,count=2),dict(valid,count=2,results=[mission,mission]),dict(valid,count=None)]:
        with patch.object(fetch_data,'DATA_DIR',work),patch.object(ll2_budget,'download',side_effect=[valid,bad]):
            try:fetch_data.pull_launches()
            except ValueError:pass
            else:raise AssertionError('Accepted malformed manifest')
            assert sample.read_text()=='prior'
    with patch.object(fetch_data,'DATA_DIR',work),patch.object(ll2_budget,'download',side_effect=[valid,valid]):
        fetch_data.pull_launches()
        assert json.loads(sample.read_text())['recent'][0]['id']==mission['id']
