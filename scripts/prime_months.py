"""Publish only fully reconciled signed federal contract aggregates."""
from datetime import date,timedelta
import argparse,calendar,hashlib,json,shutil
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


def monthly(directory,packets,orders):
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


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true',help='Validate new downloads before archiving')
    args=parser.parse_args()
    folder=stage if args.stage else archive
    packets=[json.loads(path.read_text()) for path in folder.glob('2026-*.json')]
    pilot=json.loads((root/'src/data/obligations.json').read_text())
    report=monthly(folder,packets,load(root/'pipeline'/pilot['file'],92735))
    print(report['count'],report['total'],report['types'],report['ordersBridge'])
    if any(d['changed'] or d['added'] or d['removed'] for d in report['ordersBridge']):
        raise ValueError('Order sample changed. Review before publishing')
    if args.stage:
        archive.mkdir(exist_ok=True)
        for packet in packets:
            name=packet['status']['file_name']
            shutil.copy2(stage/name,archive/name)
            start=packet['query']['filters']['time_period'][0]['start_date']
            (archive/(start+'.json')).write_text(json.dumps(packet,indent=2))
    target=root/'src/data/prime-months.json'
    tmp=target.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(report))
    tmp.replace(target)


if __name__=='__main__':
    main()
