"""Private daily refresh. Default mode reads the inventory without network or writes."""
import argparse
import fcntl
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import product_health
import schedules
import stage_daily

ROOT = Path(__file__).resolve().parents[1]
read, write, digest = stage_daily.read, stage_daily.write, stage_daily.digest


def version(root):
    head = subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    return dict(head=head, news=digest((root/'src/data/news.json').read_bytes()))


def schedule_stage(root, folder, inventory):
    dest = folder/'src/data/schedules.json'
    dest.parent.mkdir(parents=True)
    source = root/'src/data/schedules.json'
    shutil.copyfile(source,dest)
    original = digest(dest.read_bytes())
    receipts = folder/'pipeline/schedule-captures'
    receipts.mkdir(parents=True)
    filename = original+'.json'
    shutil.copyfile(root/'pipeline/schedule-captures'/filename, receipts/filename)
    if inventory['errors']:
        raise ValueError(str(inventory['errors']))
    files = [root/'.runs'/slot/'ll2_upcoming.json' for slot in inventory['captures']]
    history = schedules.replay(files,dest)
    latest = max(m['events'][-1]['checked'] for m in history.values())
    return dict(outcome='staged' if files else 'current', captures=inventory['captures'],
                checked=latest, baseline=original, sha256=digest(dest.read_bytes()), error=None)


def run(root):
    runs = root/'.runs'
    runs.mkdir(exist_ok=True)
    with (runs/'product-refresh.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        start = version(root)
        inventory = product_health.inspect(root, datetime.now(timezone.utc))
        report = stage_daily.stage(root,runs,True)
        folder = Path(report['candidate'])
        try:
            schedule = schedule_stage(root,folder,inventory)
        except (ValueError,TypeError,KeyError,OSError) as exc:
            schedule = dict(outcome='failed',error=str(exc))
        failed = [k for k,v in report['feeds'].items() if v['error']]
        if schedule['error']:
            failed.append('schedules')
        collision = start != version(root)
        result = dict(report, schedules=schedule, started=inventory['asOf'], baselineVersion=start,
                      finished=datetime.now(timezone.utc).isoformat(), failed=failed,
                      state='conflict' if collision else 'partial' if failed else 'review')
        write(folder/'cycle.json',result)
        write(runs/'product-latest.json',result)
        return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true',help='Collect due daily sources into .runs only')
    if parser.parse_args().stage:
        report = run(ROOT)
        print(json.dumps({k:report[k] for k in ('candidate','finished','state','failed')}))
        raise SystemExit(0 if report['state']=='review' else 1)
    report = product_health.inspect(ROOT,datetime.now(timezone.utc))
    print(json.dumps(report,indent=2))
    raise SystemExit(int(bool(report['errors']) or any(
        item['status'] in ('missing','failed','future') for item in report['feeds'].values())))
