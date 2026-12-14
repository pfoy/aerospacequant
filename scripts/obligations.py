"""Reconcile bounded federal downloads in cents. Keep transaction detail off the public site."""
import csv,io,zipfile,json,hashlib,sys
from datetime import date,datetime
from decimal import Decimal
from pathlib import Path
from collections import defaultdict

root=Path(__file__).resolve().parents[1]
months=['2026-06','2026-07']


def latest(rows,allowed=('B',)):
    by_id={}
    for row in rows:
        key=row['contract_transaction_unique_key']
        if not key or row['award_type_code'] not in allowed:
            raise ValueError('Unexpected type or missing key')
        prev=by_id.get(key)
        modified=datetime.fromisoformat(row['last_modified_date'].replace('+00','+00:00') if row['last_modified_date'].endswith('+00') else row['last_modified_date'])
        if prev and modified==prev[0] and prev[1]!=row:
            raise ValueError('Unresolved conflicting revision')
        if not prev or modified>prev[0]:
            by_id[key]=(modified,row)
    return {k:v for k,(_,v) in by_id.items()}


def load(file,expected,allowed=('B',)):
    with zipfile.ZipFile(file) as z:
        records=[]
        for n in z.namelist():
            if n.startswith('Contracts_PrimeTransactions_') and n.endswith('.csv'):
                with z.open(n) as stream:
                    records.extend(csv.DictReader(io.TextIOWrapper(stream,encoding='utf-8-sig')))
    if len(records)!=expected or expected>=500000:
        raise ValueError('Download count mismatch or capped')
    return latest(records,allowed)


def cents(r):
    amount=Decimal(r['federal_action_obligation'])*100
    if not amount.is_finite() or amount!=int(amount):
        raise ValueError('Invalid amount')
    return int(amount)


def summarize(rows):
    service,prime=defaultdict(lambda:[0,0]),defaultdict(lambda:[0,0])
    names={}
    total=[0,0]
    negative=[0,0]
    for r in rows.values():
        idx=months.index(date.fromisoformat(r['action_date']).isoformat()[:7])
        key=r['recipient_uei'] or 'Unknown'
        names[key]=max(names.get(key,('','')),(r['last_modified_date'],r['recipient_name']))
        amount=cents(r)
        total[idx]+=amount
        negative[idx]+=min(0,amount)
        service[r['awarding_sub_agency_name'] or 'Unknown'][idx]+=amount
        prime[key][idx]+=amount
    for table in (service,prime):
        if [sum(v[i] for v in table.values()) for i in [0,1]]!=total:
            raise ValueError('Unreconciled')
    return dict(count=len(rows),total=total,negative=negative,services=sorted(service.items()),
                primes=sorted([(key,names[key][1] if key!='Unknown' else key,v) for key,v in prime.items()],key=lambda r:-sum(r[2])))


def bridge(before,after):
    a,b=set(before),set(after)
    changed=[k for k in a&b if before[k]!=after[k]]
    return dict(added=sum(cents(after[k]) for k in b-a),removed=-sum(cents(before[k]) for k in a-b),
                revisions=sum(cents(after[k])-cents(before[k]) for k in changed),
                changed=len(changed),reassigned=sum(before[k]['recipient_uei']!=after[k]['recipient_uei'] for k in changed))


def main():
    file=root/'pipeline'/'PrimeTransactionsAndSubawards_2026-12-14_H16M25S04022860.zip'
    rows=load(file,92735)
    report=summarize(rows)
    report.update(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    if len(sys.argv)!=3:
        raise ValueError('Provide the independent July comparison and expected count')
    if len(sys.argv)==3:
        check=Path(sys.argv[1])
        new=load(check,int(sys.argv[2]))
        if not new or any(not r['action_date'].startswith(months[1]) for r in new.values()):
            raise ValueError('Unexpected check window')
        diff=bridge({k:r for k,r in rows.items() if r['action_date'].startswith(months[1])},new)
        revised=sum(map(cents,new.values()))
        if revised!=report['total'][1]+sum(diff[k] for k in ['added','removed','revisions']):
            raise ValueError('Revision mismatch')
        report.update(check=check.name,revised=revised,diff=diff)
    print(report['total'],report['negative'],len(report['primes']),report.get('diff'))
    dest=root/'src/data/obligations.json'
    tmp=dest.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(report))
    tmp.replace(dest)


if __name__=='__main__':
    main()
