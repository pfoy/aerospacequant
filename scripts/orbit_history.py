"""Store only station altitude samples and aggregate civilian catalog counts."""
import json,sys,hashlib
from pathlib import Path
from datetime import datetime,timezone

root=Path(__file__).resolve().parents[1]
file=root/'src/data/orbit-history.json'
ids={25544,48274}


def checked(path):
    return datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat(timespec='seconds')


def save(section,stamp,sample):
    history=json.loads(file.read_text()) if file.exists() else dict(stations={},groups={})
    history[section][stamp]=sample
    temp=file.with_suffix('.json.tmp')
    temp.write_text(json.dumps(history,indent=2,sort_keys=True))
    temp.replace(file)


def record(snapshot):
    rows=snapshot['objects']
    if not rows or len(set(r['noradId'] for r in rows))!=len(rows):
        raise ValueError('Missing or duplicate catalog IDs')
    save('stations',snapshot['fetchedAt'],station_sample(snapshot))


def station_sample(snapshot):
    return {str(r['noradId']):{k:r[k] for k in ('epoch','perigeeKm','apogeeKm')}
        for r in snapshot['objects'] if r['noradId'] in ids}


def group(rows,at):
    keys=sorted(r['NORAD_CAT_ID'] for r in rows)
    if not keys or len(set(keys))!=len(keys):
        raise ValueError('Missing or duplicate group IDs')
    epochs=[datetime.fromisoformat(r['EPOCH'].rstrip('Z')).replace(tzinfo=timezone.utc) for r in rows]
    return dict(count=len(keys),olderThan48h=sum((at-e).total_seconds()>172800 for e in epochs),
        earliest=min(epochs).isoformat(),latest=max(epochs).isoformat(),
        digest=hashlib.sha256(json.dumps(keys).encode()).hexdigest())


if __name__=='__main__':
    from fetch_data import save_stations
    for name in sys.argv[1:]:
        path=Path(name)
        rows=json.loads(path.read_text())
        if path.stem=='stations':
            save_stations(rows,checked(path))
        elif path.stem in ('starlink','oneweb','kuiper'):
            stamp=checked(path)
            stampkey=stamp+'_'+path.stem
            save('groups',stampkey,dict(group=path.stem,checked=stamp,**group(rows,datetime.fromisoformat(stamp))))
        else:
            raise ValueError('Unknown source')
