"""Shared local Launch Library budget. Running this file only previews demand."""
import argparse
import fcntl
import hashlib
import json
import math
import os
import subprocess
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
ZONE = ZoneInfo('Europe/Amsterdam')
LIMIT, HOUR = 15, 3600
COST = {'newsroom': 2, 'evergreen': 2, 'annual': 8, 'archive': 6}


class Deferred(RuntimeError):
    pass


def workspace():
    if os.getenv('AQ_LL2_ROOT'):
        return Path(os.environ['AQ_LL2_ROOT']).resolve()
    if any((p / '.git').exists() for p in (ROOT, *ROOT.parents)):
        common = subprocess.check_output(
            ['git', 'rev-parse', '--path-format=absolute', '--git-common-dir'],
            cwd=ROOT, text=True).strip()
        return Path(common).parent
    return ROOT


def slots(root, now):
    rotation = json.loads((root / 'pipeline/desks/rotation.json').read_text())
    # Walk real minutes so repeated and skipped local hours follow the clock.
    times = []
    for minute in range(math.ceil(now / 60), math.ceil((now + HOUR) / 60)):
        local = datetime.fromtimestamp(minute * 60, ZONE)
        key = 'weekday_slots' if local.weekday() < 5 else 'slots'
        if local.strftime('%H:%M') in rotation[key]:
            times.append(local.isoformat())
    return times


def bootstrap(root, now):
    # Pre-ledger evidence. Use observation times, never git checkout times.
    calls = []
    for name in ('ll2_previous.json', 'll2_upcoming.json'):
        for file in (root / '.runs').glob('*/' + name):
            stamp = file.stat().st_mtime
            if now - HOUR < stamp <= now:
                calls.append(dict(source='newsroom', at=stamp, outcome='legacy'))
    for file in [root / 'src/data/launches.json', *(root / 'src/data/annual').glob('[0-9][0-9][0-9][0-9].json')]:
        if not file.exists():
            continue
        data = json.loads(file.read_text())
        annual = file.stem.isdigit()
        stamp = datetime.fromisoformat(data['observed' if annual else 'fetchedAt'].replace('Z', '+00:00')).timestamp()
        if now - HOUR < stamp <= now:
            count = sum(len(b['pages']) for b in data['batches']) if annual else 2
            calls.extend(dict(source='annual' if annual else 'evergreen', at=stamp, outcome='legacy')
                         for _ in range(count))
    return dict(calls=calls, blockedUntil=0)


def read(root, now):
    path = root / '.runs/ll2-budget.json'
    state = json.loads(path.read_text()) if path.exists() else bootstrap(root, now)
    if not isinstance(state['calls'], list) or not math.isfinite(state['blockedUntil']):
        raise ValueError('Invalid LL2 budget')
    for call in state['calls']:
        if not math.isfinite(call['at']) or call['at'] > now:
            raise ValueError('Check LL2 clock and budget')
    state['calls'] = [c for c in state['calls'] if c['at'] > now - HOUR]
    return state


@contextmanager
def locked(root):
    folder = root / '.runs'
    folder.mkdir(exist_ok=True)
    with (folder / 'll2-budget.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        now = time.time()
        state = read(root, now)
        yield state, now
        tmp = folder / 'll2-budget.tmp'
        tmp.write_text(json.dumps(state, allow_nan=False, indent=1))
        tmp.replace(folder / 'll2-budget.json')


def plan(root, state, now):
    upcoming = slots(root, now)
    used = len(state['calls'])
    room = LIMIT - used - COST['newsroom'] * len(upcoming)
    blocked = state['blockedUntil'] > now
    return dict(start=datetime.fromtimestamp(now, timezone.utc).isoformat(),
                usedOrReserved=used, limit=LIMIT, newsroomSlots=upcoming,
                newsroomCalls=COST["newsroom"] * len(upcoming), evergreenCalls=COST["evergreen"], annualMax=COST["annual"],
                blockedUntil=datetime.fromtimestamp(state['blockedUntil'], timezone.utc).isoformat() if blocked else None,
                remainingAfterPlan=room - COST['evergreen'] - COST['annual'],
                fits=not blocked and room >= COST['evergreen'] + COST['annual'])


def retry_time(error, now):
    value = (error.headers or {}).get('Retry-After', '')
    try:
        until = now + int(value) if value.isdigit() else parsedate_to_datetime(value).timestamp()
        if now < until < 253402300800:
            return until
    except (ValueError, TypeError, OverflowError, OSError):
        pass
    return now + HOUR


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url, timeout=30):
    req = Request(url, headers={'User-Agent': 'AerospaceQuant/1.0 (editorial@aerospacequant.com)'})
    with build_opener(NoRedirect).open(req, timeout=timeout) as response:
        return json.load(response)


@contextmanager
def batch(source, fetch=None):
    """Hold the maximum before starting. Charge only attempted calls on normal exit."""
    root, job = workspace(), uuid.uuid4().hex
    with locked(root) as (state, now):
        reserve = 0 if source == 'newsroom' else COST['newsroom'] * len(slots(root, now))
        if source in ('annual', 'archive') and not any(c['source'] == 'evergreen' for c in state['calls']):
            reserve += COST['evergreen']
        if state['blockedUntil'] > now or len(state['calls']) + COST[source] + reserve > LIMIT:
            raise Deferred('LL2 paused or insufficient budget. Keep the prior capture.')
        state['calls'].extend(dict(source=source, job=job, at=now, outcome='held')
                              for _ in range(COST[source]))

    def request(url):
        if not url.startswith('https://ll.thespacedevs.com/'):
            raise ValueError('Unexpected LL2 host')
        with locked(root) as (state, now):
            call = next((c for c in state['calls'] if c.get('job') == job and c['outcome'] == 'held'), None)
            if not call or state['blockedUntil'] > now:
                raise Deferred('LL2 paused or reservation exhausted')
            call.update(at=now, outcome='attempted', queryHash=hashlib.sha256(url.encode()).hexdigest())
        try:
            page = (fetch or download)(url)
        except Exception as exc:
            with locked(root) as (state, now):
                if isinstance(exc, HTTPError) and exc.code in (401, 403, 429):
                    state['blockedUntil'] = max(state['blockedUntil'], retry_time(exc, now))
                call.update(outcome='failed', error=str(exc.code) if isinstance(exc, HTTPError) else type(exc).__name__)
                record(state, call)
            raise
        with locked(root) as (state, now):
            call.update(outcome='received', capturedAt=now)
            if isinstance(page, dict) and isinstance(page.get('results'), list):
                call['records'] = len(page['results'])
            record(state, call)
        return page

    try:
        yield request
    finally:
        with locked(root) as (state, now):
            state['calls'] = [c for c in state['calls'] if c.get('job') != job or c['outcome'] != 'held']


def record(state, call):
    for entry in state['calls']:
        if entry.get('job') == call['job'] and entry['outcome'] == 'attempted':
            entry.update(call)
            return
    raise Deferred('Lost LL2 reservation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--at', type=datetime.fromisoformat, help='Zoned planning time')
    args = parser.parse_args()
    if args.at and not args.at.tzinfo:
        parser.error('Include a UTC offset')
    root = workspace()
    now = args.at.timestamp() if args.at else time.time()
    print(json.dumps(plan(root, read(root, now), now), indent=2))
