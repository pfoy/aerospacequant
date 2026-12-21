"""Read existing LL2 newsroom captures without modifying them."""
import hashlib,json,re,sys
from tempfile import NamedTemporaryFile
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
        provider=r.get('lsp_name')
        if isinstance(provider,str) and provider.strip():
            mission['provider']=provider.strip()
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


def import_capture(history, file, receipts=None):
    """Validate a whole capture before changing the in-memory history."""
    stamp=datetime.fromtimestamp(file.stat().st_mtime, timezone.utc)
    payload=file.read_bytes()
    rows=json.loads(payload)
    if stamp>datetime.now(timezone.utc) or not isinstance(rows,list) or len(rows)!=12:
        raise ValueError('Expected an original twelve-row capture')
    ids=set()
    for r in rows:
        key=r.get('id')
        net=r.get('net')
        fields=(key,r.get('name'),(r.get('status') or {}).get('abbrev'),
                (r.get('net_precision') or {}).get('name'),net)
        if (not all(isinstance(s,str) and s.strip() for s in fields)
                or not re.fullmatch(r'[A-Za-z0-9-]+',key) or key in ids
                or r.get('url')!=f'https://ll.thespacedevs.com/2.2.0/launch/{key}/'
                or 'T' not in net or datetime.fromisoformat(net.replace('Z','+00:00')).tzinfo is None):
            raise ValueError('Duplicate ID, invalid date or incomplete schedule entry')
        ids.add(key)
    at=stamp.isoformat(timespec='seconds')
    digest=hashlib.sha256(payload).hexdigest()
    if receipts is None:
        receipts={}
    if at in receipts:
        if receipts[at]['sha256']!=digest:
            raise ValueError('Conflicting captures at '+at)
        return False
    if history and at<=max(m['events'][-1]['checked'] for m in history.values()):
        raise ValueError('Unrecognized historical capture. Reconcile from the prior snapshot.')
    if any(v['sha256']==digest for v in receipts.values()):
        # Repeated content needs independent evidence of a scan in this slot.
        previous=file.with_name('ll2_previous.json')
        if not previous.is_file() or abs(previous.stat().st_mtime-file.stat().st_mtime)>5:
            raise ValueError('Repeated bytes without a contemporaneous newsroom scan')
    observe(history,rows,at)
    receipts[at]=dict(sha256=digest,slot=file.parent.name,observed=stamp.isoformat())
    return True


def publish(path,content):
    with NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(content)
    Path(tmp.name).replace(path)


def replay(files,dest=target):
    """Process all files before publishing. Retain a receipt set keyed to the output."""
    old=dest.read_bytes()
    history=json.loads(old)
    folder=dest.parents[2]/'pipeline'/'schedule-captures'
    def receipt_path(data):
        return folder/(hashlib.sha256(data).hexdigest()+'.json')
    receipts=json.loads(receipt_path(old).read_text())
    for file in sorted(files,key=lambda p:p.stat().st_mtime):
        import_capture(history,file,receipts)
    output=json.dumps(history,indent=2).encode()
    if old!=output:
        if old!=dest.read_bytes():
            raise ValueError('Schedule changed during replay')
        publish(receipt_path(output),json.dumps(receipts,indent=2).encode())
        publish(dest,output)
    return history


if __name__=='__main__':
    replay(list(map(Path,sys.argv[1:])))
