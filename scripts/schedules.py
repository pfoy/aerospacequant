"""Read existing LL2 newsroom captures without modifying them."""
import json,re,sys
from pathlib import Path
from datetime import datetime, timezone

target=Path(__file__).resolve().parents[1]/'src/data/schedules.json'


def observe(history, rows, at):
    if not rows or len({r['id'] for r in rows})!=len(rows):
        raise ValueError('Empty or duplicate feed')
    seen=set()
    for r in rows:
        key=r['id']
        if key not in history and not re.search(r'\| (Metop-SG|Amazon Leo|Starlink Group)',r['name']):
            continue
        seen.add(key)
        mission=history.setdefault(key,dict(name=r['name'],url=r['url'],events=[]))
        add(mission,at,dict(net=r['net'],precision=(r.get('net_precision') or {}).get('name'),
                            status=r['status']['abbrev']))
    for key in history.keys()-seen:
        add(history[key],at,None)


def add(mission,at,report):
    events=mission['events']
    if events and events[-1]['checked']>=at:
        return
    if events and events[-1]['report']==report:
        events[-1]['checks'].append(at)
        events[-1]['checked']=at
    else:
        events.append(dict(first=at,checked=at,report=report,checks=[at]))


def import_capture(history,file):
    stamp=datetime.fromtimestamp(file.stat().st_mtime,timezone.utc)
    rows=json.loads(file.read_text())
    if stamp>datetime.now(timezone.utc) or not isinstance(rows,list) or len(rows)!=12:
        raise ValueError('Expected an original twelve-row capture')
    for r in rows:
        if (not r['id'] or not r['name'] or not r['status']['abbrev']
                or datetime.fromisoformat(r['net'].replace('Z','+00:00')).tzinfo is None
                or not r['url'].startswith('https://ll.thespacedevs.com/')):
            raise ValueError('Incomplete schedule entry')
    at=stamp.isoformat(timespec='seconds')
    if history and at<=max(m['events'][-1]['checked'] for m in history.values()):
        return
    observe(history,rows,at)


if __name__=='__main__':
    history=json.loads(target.read_text()) if target.exists() else {}
    for file in sorted(map(Path,sys.argv[1:]),key=lambda p:p.stat().st_mtime):
        import_capture(history,file)
    tmp=target.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(history,indent=2))
    tmp.replace(target)
