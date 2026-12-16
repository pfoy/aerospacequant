"""Publish only fully reconciled signed federal contract aggregates."""
from datetime import date,timedelta,datetime,timezone
import argparse,calendar,hashlib,json,shutil,tempfile
from pathlib import Path
from obligations import root,months,load,cents,summarize,bridge

types=('A','B','C','D')
archive=root/'pipeline'/'prime-downloads'
stage=root/'.runs'/'prime-downloads'


def windows(packets):
    """Check coverage against the approved monthly queries before reading any rows."""
    cursor=date.fromisoformat(months[0]+'-01')
    for packet in sorted(packets,key=lambda p:p['query']['filters']['time_period'][0]['start_date']):
        month=cursor.isoformat()[:7]
        if month not in months:
            raise ValueError('Unexpected month')
        expected=json.loads((root/'scripts'/f'contracts-{month}.json').read_text())
        query=packet['query']
        period,=query['filters']['time_period']
        expected['filters']['time_period']=[period]
        end=date.fromisoformat(period['end_date'])
        if (period['start_date']!=cursor.isoformat() or end<cursor or end.isoformat()[:7]!=month
                or expected!=query or packet['response']['download_request']['filters']!=query['filters']):
            raise ValueError('Incomplete or unapproved window')
        status=packet['status']
        if (status['status']!='finished' or status['file_name']!=packet['response']['file_name']
                or Path(status['file_name']).name!=status['file_name']):
            raise ValueError('Unverified download')
        yield month,period,status,packet
        cursor=end+timedelta(days=1)
    year,month=map(int,months[-1].split('-'))
    if cursor-timedelta(days=1)!=date(year,month,calendar.monthrange(year,month)[1]):
        raise ValueError('Missing closing window')


def monthly(directory,packets,orders,records=None):
    if records is None:
        records={}
    sources=[]
    breakdown={k:[0,0] for k in types}
    bridges=[]
    for month,period,status,packet in list(windows(packets)):
        i=months.index(month)
        source=directory/status['file_name']
        digest=hashlib.sha256(source.read_bytes()).hexdigest()
        if digest!=packet['sha256']:
            raise ValueError('Archive differs from download manifest')
        rows=load(source,status['total_rows'],types)
        if records.keys() & rows.keys():
            raise ValueError('Transaction moved between windows, investigate before promotion')
        for r in rows.values():
            if not period['start_date']<=r['action_date']<=period['end_date']:
                raise ValueError('Transaction outside requested range')
            breakdown[r['award_type_code']][i]+=cents(r)
        sources.append(dict(file=source.name,count=status['total_rows'],month=month,
                            sha256=digest,checked=packet['retrieved'],**period))
        records.update(rows)
    for i,month in enumerate(months):
        if {v['award_type_code'] for v in records.values() if v['action_date'].startswith(month)}!=set(types):
            raise ValueError('Missing award category')
        before={k:v for k,v in orders.items() if v['action_date'].startswith(month)}
        after={k:v for k,v in records.items() if v['action_date'].startswith(month) and v['award_type_code']=='B'}
        changes=bridge(before,after)
        if sum(map(cents,before.values()))+sum(changes[k] for k in ('added','removed','revisions'))!=breakdown['B'][i]:
            raise ValueError('Order reconciliation failed')
        bridges.append(changes)
    report=summarize(records)
    if [sum(v[i] for v in breakdown.values()) for i in [0,1]]!=report['total']:
        raise ValueError('Unexplained signed obligation difference')
    return dict(**report,types=breakdown,sources=sources,ordersBridge=bridges)


def signed_change(a, b, prior, current):
    diff = bridge(a, b)
    if (sum(map(cents,a.values())) != prior or sum(map(cents,b.values())) != current
            or prior + sum(diff[k] for k in ('added','removed','revisions')) != current):
        raise ValueError('Unreconciled signed revision')
    return dict(prior=prior, current=current, addedCount=len(b.keys()-a.keys()),
                removedCount=len(a.keys()-b.keys()), **diff)


def reconcile(before,after,old_totals,new_totals,old_types=None,new_types=None):
    result=[]
    for i,month in enumerate(months):
        a={k:v for k,v in before.items() if v['action_date'].startswith(month)}
        b={k:v for k,v in after.items() if v['action_date'].startswith(month)}
        diff=signed_change(a,b,old_totals[i],new_totals[i])
        if old_types is not None:
            breakdown={}
            for code in types:
                left={k:v for k,v in a.items() if v['award_type_code']==code}
                right={k:v for k,v in b.items() if v['award_type_code']==code}
                breakdown[code]=signed_change(left,right,old_types[code][i],new_types[code][i])
            for field in ('prior','current'):
                if sum(d[field] for d in breakdown.values())!=diff[field]:
                    raise ValueError('Type amounts differ from monthly total')
            timestamp_only=sum(a[k]!=b[k] and all(a[k][field]==b[k][field] for field in a[k]
                               if field!='last_modified_date') for k in a.keys() & b.keys())
            diff.update(byType=breakdown, timestampOnly=timestamp_only,
                        reclassified=sum(a[k]['award_type_code']!=b[k]['award_type_code'] for k in a.keys() & b.keys()),
                        movedOut=sum(k in after and k not in b for k in a),
                        movedIn=sum(k in before and k not in a for k in b))
        result.append(dict(month=month,**diff))
    return result


def read_packets(folder):
    return [json.loads(path.read_text()) for path in sorted(folder.glob('2026-*.json'))]


def snapshot_id(packets):
    return hashlib.sha256(json.dumps(packets,sort_keys=True).encode()).hexdigest()


def later(previous,current):
    def instant(s):
        dt=datetime.fromisoformat(s['checked'])
        if dt.tzinfo is None or dt>datetime.now(timezone.utc):
            raise ValueError('Invalid retrieval time')
        return dt.astimezone(timezone.utc).date()
    if (min(map(instant,current))<=max(map(instant,previous))
            or {s['file'] for s in previous} & {s['file'] for s in current}):
        raise ValueError('Need a complete new set of downloads from a later UTC day')


def folder_for(key):
    if key=='baseline':
        return archive
    if len(key)!=64 or any(c not in 'abcdef0123456789' for c in key):
        raise ValueError('Invalid archive key')
    return archive/key


def replay(key,orders):
    folder=folder_for(key)
    packets=read_packets(folder)
    if key!='baseline' and snapshot_id(packets)!=key:
        raise ValueError('Archive manifest mismatch')
    rows={}
    report=monthly(folder,packets,orders,rows)
    return report,rows


def preserve(packets,key):
    folder=folder_for(key)
    if not folder.exists():
        with tempfile.TemporaryDirectory(dir=archive) as tmp:
            candidate=Path(tmp)/'snapshot'
            candidate.mkdir()
            for packet in packets:
                name=packet['status']['file_name']
                shutil.copy2(stage/name,candidate/name)
                start=packet['query']['filters']['time_period'][0]['start_date']
                (candidate/(start+'.json')).write_text(json.dumps(packet,indent=2))
            if snapshot_id(read_packets(candidate))!=key:
                raise ValueError('Staged manifest changed')
            for packet in packets:
                if hashlib.sha256((candidate/packet['status']['file_name']).read_bytes()).hexdigest()!=packet['sha256']:
                    raise ValueError('Staged ZIP changed')
            candidate.rename(folder)
    else:
        if snapshot_id(read_packets(folder))!=key:
            raise ValueError('Conflicting archive')
        for packet in packets:
            if hashlib.sha256((folder/packet['status']['file_name']).read_bytes()).hexdigest()!=packet['sha256']:
                raise ValueError('Conflicting ZIP')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true',help='Preview a later complete download without publishing')
    parser.add_argument('--promote',help='Promote the reviewed stage digest')
    args=parser.parse_args()
    target=root/'src/data/prime-months.json'
    active=json.loads(target.read_text()) if target.exists() else {}
    history=active.get('history',['baseline'])
    pilot=json.loads((root/'src/data/obligations.json').read_text())
    orders=load(root/'pipeline'/pilot['file'],92735)
    if args.stage or args.promote:
        packets=read_packets(stage)
        key=snapshot_id(packets)
        if args.promote and args.promote!=key:
            raise ValueError('Stage differs from reviewed digest')
        rows={}
        report=monthly(stage,packets,orders,rows)
        history=history+[key]
    else:
        report,rows=replay(history[-1],orders)
    print(report['count'],report['total'],report['types'],report['ordersBridge'])
    if len(history)>1:
        prior,before=replay(history[-2],orders)
        later(prior['sources'],report['sources'])
        diff=reconcile(before,rows,prior['total'],report['total'],prior['types'],report['types'])
        report.update(history=history,previousSources=prior['sources'],revisions=diff)
        print(json.dumps(diff,indent=2))
        if args.stage or args.promote:
            if any(json.loads(json.dumps(v))!=active.get(k) for k,v in prior.items()):
                raise ValueError('Published baseline differs from archived inputs')
            print('Review digest',key)
            if not args.promote:
                return
            preserve(packets,key)
    elif any(any(d.values()) for d in report['ordersBridge']):
        raise ValueError('Baseline order reconciliation failed')
    tmp=target.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(report))
    tmp.replace(target)


if __name__=='__main__':
    main()
