"""Offline concurrency, rate-limit and rotation checks."""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, 'scripts')
import ll2_budget as budget
import fetch_data

url = 'https://ll.thespacedevs.com/2.2.0/launch/previous/?limit=15'
now = datetime.fromisoformat('2026-12-15T14:40:00+01:00').timestamp()


def rejected(action, error=budget.Deferred):
    try:
        action()
    except error:
        return
    raise AssertionError('Expected rejection')


with tempfile.TemporaryDirectory() as work, patch.dict(os.environ, AQ_LL2_ROOT=work):
    root = Path(work)
    rotation = root / 'pipeline/desks/rotation.json'
    rotation.parent.mkdir(parents=True)
    rotation.write_text(json.dumps({'weekday_slots': {'14:41': {}, '15:37': {}},
                                    'slots': {'12:17': {}}}))
    assert len(budget.slots(root, now)) == 2
    assert len(budget.slots(root, datetime.fromisoformat('2026-12-19T12:00+01:00').timestamp())) == 1
    slot = root / '.runs/sample'
    slot.mkdir(parents=True)
    for name in ('previous', 'upcoming'):
        file = slot / f'll2_{name}.json'
        file.touch()
        os.utime(file, (now-1, now-1))
    path = root / '.runs/ll2-budget.json'
    preview = json.loads(subprocess.check_output([sys.executable, '-B', 'scripts/ll2_budget.py',
                                                 '--at', '2026-12-15T14:40:00+01:00']))
    assert preview['remainingAfterPlan'] == -1 and not preview['fits']
    assert not path.exists()
    with patch.object(budget.time, 'time', return_value=now):
        with budget.batch('evergreen', lambda _: {'results': []}) as get:
            get(url)
            rejected(lambda: budget.batch('annual').__enter__())
        state = budget.read(root, now)
        assert len(state['calls']) == 3 and state['calls'][-1]['records'] == 0
        assert 'limit=15' not in path.read_text()
        assert len(budget.read(root, now+3599)['calls']) == 1
        assert not budget.read(root, now+3600)['calls']

    # Two independent processes race for the final pair. Winner holds both
    # until the loser has reported its decision.
    stamp = budget.time.time()
    path.write_text(json.dumps(dict(calls=[dict(at=stamp,source='newsroom')]*13, blockedUntil=0)))
    child = """
import sys
sys.path.insert(0, 'scripts')
import ll2_budget as b
print('ready', flush=True)
input()
try:
    with b.batch('newsroom'):
        print('held', flush=True)
        input()
except b.Deferred:
    print('denied', flush=True)
"""
    workers = [subprocess.Popen([sys.executable, '-B', '-c', child], text=True,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE) for _ in range(2)]
    try:
        for proc in workers:
            assert proc.stdout.readline().strip() == 'ready'
        for proc in workers:
            print('start', file=proc.stdin, flush=True)
        assert sorted(p.stdout.readline().strip() for p in workers) == ['denied','held']
        assert len(json.loads(path.read_text())['calls']) == 15
    finally:
        for proc in workers:
            proc.communicate('finish\n',timeout=10)
            assert proc.returncode == 0
    assert len(json.loads(path.read_text())['calls']) == 13

    sample = root / 'launches.json'
    sample.write_text('prior')
    for status, headers, delay in [(429, {'Retry-After':'90'}, 90), (429, {}, 3600),
                                   (401, {}, 3600), (403, {}, 3600)]:
        path.write_text('{"calls":[], "blockedUntil":0}')
        error = HTTPError(url, status, 'blocked', headers, None)
        with patch.object(budget.time,'time',return_value=now), patch.object(fetch_data,'DATA_DIR',work), \
             patch.object(budget,'download',side_effect=error) as transport:
            with budget.batch('newsroom') as pending:
                rejected(fetch_data.pull_launches, HTTPError)
                rejected(lambda: pending(url))
                rejected(fetch_data.pull_launches)
            assert sample.read_text() == 'prior' and transport.call_count == 1
            state = budget.read(root, now)
            assert len(state['calls']) == 1 and state['calls'][0]['error'] == str(status)
            assert state['blockedUntil'] == now + delay
            with patch.object(budget.time, 'time', return_value=now+delay):
                with budget.batch('newsroom'):
                    pass
    path.write_text('{broken')
    rejected(fetch_data.pull_launches, ValueError)
    assert path.read_text() == '{broken'
print('LL2 rotation, dry run, cross-process reservations, expiry and blocked responses passed')
