"""Offline inventory of product observations and later local schedule captures."""
import argparse
import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from schedules import import_capture

ROOT = Path(__file__).resolve().parents[1]
UTC = timezone.utc


def instant(value):
    stamp = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if stamp.tzinfo is None:
        raise ValueError('Expected timezone in '+value)
    return stamp.astimezone(UTC)


def inspect(root, now):
    data = root/'src/data'
    def read(name):
        return json.loads((data/(name+'.json')).read_text())

    feeds = {}
    def add(name, stamp, threshold=None):
        age = (now-instant(stamp)).total_seconds()
        status = 'future' if age < 0 else 'dated'
        if threshold and age >= 0:
            status = 'due' if age >= threshold*3600 else 'current'
        feeds[name] = dict(checked=stamp, hours=round(age/3600, 2), status=status)

    add('manifest', read('launches')['fetchedAt'], 24)
    history = read('schedules')
    last = max(instant(m['events'][-1]['checked']) for m in history.values())
    add('schedules', last.isoformat(), 24)
    orbit = read('orbit-history')
    add('stations', max(orbit['stations'], key=instant), 24)
    for group in ('starlink', 'oneweb', 'kuiper'):
        stamps = [s['checked'] for s in orbit['groups'].values() if s['group']==group]
        if stamps:
            add(group, max(stamps, key=instant), 24)
        else:
            feeds[group] = dict(status='missing')
    quarters = read('quarters')
    add('oldestIssuerCheck', min((q['checked'] for q in quarters), key=instant))
    add('annualFinancials', read('defense_primes')['fetchedAt'])
    packets = read('prime-months')['sources']
    add('federal', max((s['checked'] for s in packets), key=instant))
    feeds['federal']['through'] = max(s['end_date'] for s in packets)
    year = now.year-int(now.month==1)
    annual = data/'annual'/f'{year}.json'
    if annual.is_file():
        record = read('annual/'+str(year))
        add('annualLaunches', record['observed'])
        cutoff = instant(record['stop'])
        start = datetime(now.year, now.month, 1, tzinfo=UTC)
        state = 'due' if cutoff < start else 'future' if cutoff > start else 'current'
        if record.get('failedAt'):
            state = 'failed'
        if feeds['annualLaunches']['status']!='future':
            feeds['annualLaunches'].update(status=state, stop=record['stop'])
    else:
        feeds['annualLaunches'] = dict(status='missing', year=year)

    # Replay into an in-memory copy only. Never change news files or stored observations.
    changes = []
    captures = []
    digest=hashlib.sha256((data/'schedules.json').read_bytes()).hexdigest()
    receipt=root/'pipeline'/'schedule-captures'/(digest+'.json')
    receipts=json.loads(receipt.read_text()) if receipt.exists() else {}
    errors = []
    for path in sorted((root/'.runs').glob('*/ll2_upcoming.json'), key=lambda p:p.stat().st_mtime):
        at = datetime.fromtimestamp(path.stat().st_mtime, UTC).replace(microsecond=0)
        if at <= last:
            continue
        if at > now:
            errors.append([path.parent.name, 'future capture'])
            continue
        before = {k:v['events'][-1]['report'] for k,v in history.items()}
        try:
            if not import_capture(history, path, receipts):
                continue
        except (KeyError, TypeError, ValueError, AttributeError) as err:
            errors.append([path.parent.name, str(err)])
            break
        captures.append(path.parent.name)
        for key, mission in history.items():
            prior = before.get(key)
            report = mission['events'][-1]['report']
            if prior==report:
                continue
            if key not in before:
                kind = 'first'
            elif report is None:
                kind = 'gap'
            elif prior is None:
                kind = 'return'
            elif prior['precision']!=report['precision']:
                kind = 'precision'
            elif prior['net']!=report['net']:
                kind = 'reported date'
            else:
                kind = 'status'
            changes.append(dict(id=key, kind=kind, at=at.isoformat(), before=prior, after=report))
    return dict(asOf=now.isoformat(), feeds=feeds, captures=captures, changes=changes, errors=errors)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--at', type=instant, help='UTC reference for age calculations')
    args = parser.parse_args()
    result = inspect(ROOT, args.at or datetime.now(UTC))
    print(json.dumps(result, indent=2))
    if result['errors'] or any(f['status'] in ('missing','failed','future') for f in result['feeds'].values()):
        raise SystemExit(1)
