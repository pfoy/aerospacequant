"""Preview daily product inputs. --collect stages a private candidate only."""
import argparse
import fcntl
import hashlib
import json
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, build_opener
from uuid import UUID

import fetch_data
import ll2_budget
import orbit_history
from product_health import instant

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ('stations', 'starlink', 'oneweb', 'kuiper')
QUERIES = {name: [f'https://celestrak.org/NORAD/elements/gp.php?GROUP={name}&FORMAT=json']
           for name in GROUPS}
QUERIES['manifest'] = list(fetch_data.LAUNCH_URLS)
DAY = timedelta(days=1)
INTERVAL = timedelta(hours=2)


def clock():
    return datetime.now(timezone.utc)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2, allow_nan=False))
    temp.replace(path)


def download(name):
    if name == 'manifest':
        return fetch_data.launch_pages()
    req = Request(QUERIES[name][0], headers=fetch_data.HEADERS)
    with build_opener(ll2_budget.NoRedirect).open(req, timeout=45) as response:
        return json.load(response)


def baseline(data):
    history = data['orbit-history']
    stations = data['satellites']
    if instant(stations['fetchedAt']) != max(map(instant, history['stations'])):
        raise ValueError('Station snapshot and history disagree')
    result = {'manifest': (data['launches']['fetchedAt'], 0),
              'stations': (stations['fetchedAt'], stations['objectCount'])}
    for name in GROUPS[1:]:
        latest = max((s for s in history['groups'].values() if s['group'] == name),
                     key=lambda s: instant(s['checked']))
        result[name] = (latest['checked'], latest['count'])
    return result


def validate(name, raw, stamp, prior_count):
    at = instant(stamp)
    if name == 'manifest':
        result = fetch_data.manifest(raw, stamp)
        seen = {}
        for page in raw:
            for row in page['results']:
                key = row['id']
                if str(UUID(key)) != key or row['url'] != f'https://ll.thespacedevs.com/2.2.0/launch/{key}/':
                    raise ValueError('Launch identity mismatch')
                instant(row['net'])
                if not row['name'].strip():
                    raise ValueError('Missing launch name or date')
                if row.get('last_updated'):
                    instant(row['last_updated'])
                if key in seen and seen[key] != fetch_data.parse_launch(row):
                    raise ValueError('Conflicting launch across slices')
                seen[key] = fetch_data.parse_launch(row)
        dates = [instant(row['net']) for row in seen.values()]
        return result, len(seen), [min(dates).isoformat(), max(dates).isoformat()]

    if not isinstance(raw, list) or not raw or len(raw) < prior_count * 0.9:
        raise ValueError('Incomplete GP coverage or decline over 10% requires review')
    for row in raw:
        key, epoch = row['NORAD_CAT_ID'], row['EPOCH']
        if type(key) is not int or key <= 0 or 'T' not in epoch:
            raise ValueError('Invalid catalog ID or epoch')
        dt = datetime.fromisoformat(epoch.removesuffix('Z'))
        if dt.tzinfo is not None or dt.replace(tzinfo=timezone.utc) > at:
            raise ValueError('Expected UTC GP epoch no later than capture')
        if name != 'stations' and not row['OBJECT_NAME'].startswith(name.upper() + '-'):
            raise ValueError('Wrong operator group')
    sample = orbit_history.group(raw, at)
    if name == 'stations':
        if not orbit_history.ids.issubset({r['NORAD_CAT_ID'] for r in raw}):
            raise ValueError('Missing tracked station')
        result = fetch_data.station_snapshot(raw, stamp)
    else:
        result = dict(group=name, checked=stamp, **sample)
    return result, len(raw), [sample['earliest'], sample['latest']]


def collect(folder, name, prior):
    """Serialize each request with its cache and persist the attempt before I/O."""
    folder.mkdir(parents=True, exist_ok=True)
    provider = 'gp' if name in GROUPS else 'manifest'
    with (folder / (provider+'.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return collect_locked(folder, name, prior)


def collect_locked(folder, name, prior):
    now = clock()
    last, count = prior
    state = folder / (name+'.json')
    query = digest(json.dumps(QUERIES[name]).encode())
    report = dict(source=name, queryHash=query, lastVerified=last, attemptedAt=None,
                  capturedAt=None, records=None, bounds=None, error=None)
    try:
        if instant(last) > now:
            raise ValueError('Future baseline')
        if now - instant(last) < DAY:
            return dict(report, outcome='current'), None
        if state.exists():
            previous = read(state)
            attempt = instant(previous['attemptedAt'])
            if attempt > now:
                raise ValueError('Future attempt')
            if previous['outcome'] == 'received' and now - instant(previous['capturedAt']) < DAY:
                if previous['queryHash'] != query:
                    raise ValueError('Cached query changed')
                body = (folder / (previous['sha256']+'.raw')).read_bytes()
                if digest(body) != previous['sha256'] or instant(previous['capturedAt']) > now:
                    raise ValueError('Invalid cached capture')
                sample, size, bounds = validate(name, json.loads(body), previous['capturedAt'], count)
                return dict(previous, lastVerified=last, outcome='cached', records=size, bounds=bounds), sample
            if now - attempt < INTERVAL:
                return dict(previous, lastVerified=last, outcome='deferred',
                            error=previous['error'] or 'Recent attempt'), None
        pause = folder/'gp-pause.json'
        if name in GROUPS and pause.exists() and instant(read(pause)['until']) > now:
            return dict(report, outcome='deferred', error='GP provider blocked'), None
        report.update(attemptedAt=now.isoformat(), outcome='attempting')
        write(state, report)
        raw = download(name)
        stamp = clock().isoformat()
        sample, size, bounds = validate(name, raw, stamp, count)
        body = json.dumps(raw, allow_nan=False).encode()
        key = digest(body)
        (folder / (key+'.raw')).write_bytes(body)
        report.update(outcome='received', sha256=key, capturedAt=stamp, records=size, bounds=bounds)
        write(state, report)
        return report, sample
    except (ValueError, KeyError, TypeError, AttributeError, OSError, ArithmeticError, HTTPException, ll2_budget.Deferred) as exc:
        report.update(outcome='failed', error=f'{type(exc).__name__} {exc}')
        if isinstance(exc, HTTPError):
            report['httpStatus'] = exc.code
            if name in GROUPS and exc.code in (401,403,429):
                stopped = clock()
                retry = datetime.fromtimestamp(ll2_budget.retry_time(exc, stopped.timestamp()), timezone.utc)
                write(folder/'gp-pause.json', dict(until=max(stopped+INTERVAL, retry).isoformat()))
        if report['attemptedAt']:
            write(state, report)
        return report, None


def evergreen(name):
    target = ROOT/'src/data'/('satellites.json' if name == 'stations' else 'launches.json')
    prior = read(target)
    folder = ll2_budget.workspace()/'.runs/daily-cache'
    report, sample = collect(folder, name, (prior['fetchedAt'], prior.get('objectCount', 0)))
    if report['error']:
        raise RuntimeError(report['error'])
    if sample:
        if name == 'stations':
            orbit_history.record(sample)
        write(target, sample)
    return sample or prior


def stage(root, runs, live=False):
    paths = {k: root/'src/data'/(k+'.json') for k in ('launches','satellites','orbit-history')}
    original = {k: p.read_bytes() for k,p in paths.items()}
    data = {k: json.loads(v) for k,v in original.items()}
    feeds = baseline(data)
    if not live:
        return {k: dict(checked=t, dueAt=(instant(t)+DAY).isoformat(), due=clock()>=instant(t)+DAY)
                for k,(t,_) in feeds.items()}
    reports = {}
    for name, prior in feeds.items():
        report, sample = collect(runs/'daily-cache', name, prior)
        reports[name] = report
        if sample is None:
            continue
        stamp = report['capturedAt']
        if name == 'manifest':
            data['launches'] = sample
        elif name == 'stations':
            data['satellites'] = sample
            data['orbit-history']['stations'][stamp] = orbit_history.station_sample(sample)
        else:
            data['orbit-history']['groups'][stamp+'_'+name] = sample

    if any(p.read_bytes()!=original[k] for k,p in paths.items()):
        raise RuntimeError('Baseline changed during collection. Rebuild candidate from cache.')
    folder = Path(tempfile.mkdtemp(prefix='daily-', dir=runs))
    for k,p in paths.items():
        if data[k] == json.loads(original[k]):
            (folder/p.name).write_bytes(original[k])
        else:
            write(folder/p.name, data[k])
    receipt = dict(candidate=str(folder), feeds=reports, baseline={k:digest(v) for k,v in original.items()},
                   files={p.name:digest((folder/p.name).read_bytes()) for p in paths.values()})
    write(folder/'report.json', receipt)
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--collect', action='store_true')
    args = parser.parse_args()
    result = stage(ROOT, ll2_budget.workspace()/'.runs', args.collect)
    print(json.dumps(result, indent=2))
    if args.collect and any(r['error'] for r in result['feeds'].values()):
        raise SystemExit(1)
