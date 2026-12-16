"""Offline job boundary, upstream failure and publication conflict checks."""
import fcntl
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,'scripts')
import product_refresh as job

with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    runs = root/'.runs'
    runs.mkdir()
    with (runs/'product-refresh.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        try:
            job.run(root)
        except BlockingIOError:
            pass
        else:
            raise AssertionError('A concurrent job acquired the same lock')
    version = dict(head='a',news='original')
    report = dict(candidate=str(runs),feeds=dict(oneweb=dict(error=None)))
    with patch.object(job.product_health,'inspect',return_value=dict(asOf='first')), \
         patch.object(job.stage_daily,'stage',return_value=report), \
         patch.object(job,'schedule_stage',return_value=dict(error=None)) as sample, \
         patch.object(job,'version',side_effect=[version,dict(version,news='new'),version,dict(version,head='b'),
                                                version,version,version,version]):
        assert job.run(root)['state']=='conflict'
        assert job.run(root)['state']=='conflict'
        report['feeds']['oneweb']['error']='timeout'
        sample.side_effect=ValueError('bad input')
        failed=job.run(root)
        assert failed['state']=='partial' and failed['failed']==['oneweb','schedules']
        sample.side_effect=None
        report['feeds']['oneweb']['error']=None
        assert job.run(root)['state']=='review'
        assert json.loads((runs/'product-latest.json').read_text())['failed']==[]
print('Concurrent job, newsroom collisions, partial failure and recovery passed')
