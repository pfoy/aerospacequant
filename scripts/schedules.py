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
        events[-1]['checked']=at
    else:
        events.append(dict(first=at,checked=at,report=report))


if __name__=='__main__':
    history=json.loads(target.read_text()) if target.exists() else {}
    for file in sorted(map(Path,sys.argv[1:]),key=lambda p:p.stat().st_mtime):
        observe(history,json.loads(file.read_text()),datetime.fromtimestamp(file.stat().st_mtime,timezone.utc).isoformat(timespec='seconds'))
    tmp=target.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(history,indent=2))
    tmp.replace(target)
