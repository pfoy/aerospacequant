"""Build the issuer ledger from local SEC CompanyFacts downloads, in USD."""
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
data=root/'src/data'
issuers=json.loads((data/'issuers.json').read_text())['companies']
tags={'revenue':'RevenueFromContractWithCustomerExcludingAssessedTax',
      'income':'OperatingIncomeLoss','operatingCash':'NetCashProvidedByUsedInOperatingActivities',
      'cash':'CashAndCashEquivalentsAtCarryingValue'}
from sec_periods import corrected_start,lhx


def ledger(ticker,raw):
    cik=issuers[ticker]['cik']
    if int(cik)!=int(raw['cik']):
        raise ValueError('Issuer mismatch')
    # Include the prior annual filing and nine-month base for the eight-quarter profile.
    first_year=2024 if ticker=="RKLB" else 2025
    values={}
    direct={}
    for metric,concept in tags.items():
        if ticker in ('BA','GE','LMT','NOC','HII','TDG','LUNR') and metric=='revenue':
            concept='Revenues'
        if ticker=='ASTS' and metric=='revenue':
            concept='RevenueFromContractWithCustomerIncludingAssessedTax'
        concepts=[concept]
        if metric=='revenue' and ticker in ('AVAV','LUNR'):
            concepts.append('RevenueFromContractWithCustomerIncludingAssessedTax' if ticker=='AVAV' else tags['revenue'])
        candidates=((tag,item) for tag in concepts
                    for item in raw['facts']['us-gaap'].get(tag,{}).get('units',{}).get('USD',[]))
        for concept,item in candidates:
            fy=item.get('fy')
            if not fy or fy<first_year or item['form'] not in ('10-K','10-K/A','10-Q','10-Q/A'):
                continue
            q={'Q1':1,'Q2':2,'Q3':3,'FY':4}.get(item['fp'])
            if not q:
                continue
            if len(concepts)>1:
                historical=fy==2025 and (ticker=='AVAV' or q<=2)
                if concept!=concepts[int(historical)]:
                    continue
            end=date.fromisoformat(item['end'])
            month={'PL':2,'AVAV':5,'VSAT':4,'TDG':10}.get(ticker,1)
            base=date(fy-int(month!=1),month,1)
            if abs((end-base).days-91*q)>14:
                continue
            acc=item['accn']
            url=f'https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace("-","")}/{acc}-index.htm'
            start=item.get('start')
            if corrected_start(ticker,concept,item)!=start:
                start,concept_name,url='2025-01-04','10-K consolidated revenue (manual period correction)',lhx
            else:
                concept_name=concept
            cell=dict(concept=concept_name,start=start,end=item['end'],amount=item['val'],
                      accession=acc,form=item['form'],filed=item['filed'],url=url)
            if metric!='cash' and (not start or abs((date.fromisoformat(start)-base).days)>7):
                if start and q in (2,3) and 77<=(end-date.fromisoformat(start)).days<=105:
                    direct.setdefault((fy,q,metric),[]).append(cell)
                continue
            values.setdefault((fy,q,metric),[]).append(cell)
    result=[]
    for fy,q in sorted({(y,n) for y,n,k in values}):
        row=dict(ticker=ticker,cik=cik,year=fy,quarter=q,sources={})
        for metric in tags:
            items=sorted(values.get((fy,q,metric),[]),key=lambda x:(x['filed'],x['accession']))
            standalone=direct.get((fy,q,metric),[])
            if standalone:
                items=sorted(standalone,key=lambda x:(x['filed'],x['accession']))
            row['sources'][metric]=items
            row[metric]=None
            if not items:
                continue
            cell=items[-1]
            if len({v['amount'] for v in items if v['accession']==cell['accession']})>1:
                raise ValueError('Conflicting facts')
            if metric=='cash' or q==1 or standalone:
                row[metric]=cell['amount']
                continue
            prior=sorted(values.get((fy,q-1,metric),[]),key=lambda x:(x['filed'],x['accession']))
            if not prior:
                continue
            prev=prior[-1]
            days=(date.fromisoformat(cell['end'])-date.fromisoformat(prev['end'])).days
            if prev['start']==cell['start'] and prev['filed']<=cell['filed'] and 77<=days<=105:
                row[metric]=cell['amount']-prev['amount']
                row['sources'][metric]=[dict(prev,subtract=True),*items]
        ends={v[-1]['end'] for v in row['sources'].values() if v}
        starts={v[-1]['start'] for v in row['sources'].values() if v and v[-1]['start'] and (q==1 or (date.fromisoformat(v[-1]['end'])-date.fromisoformat(v[-1]['start'])).days>105)}
        if len(ends)!=1 or len(starts)>1:
            raise ValueError('Period mismatch')
        row['end']=ends.pop()
        row['start']=next(iter(starts),None) if q==1 else None
        if q>1 and result and result[-1]['year']==fy and result[-1]['quarter']==q-1:
            row['start']=(date.fromisoformat(result[-1]['end'])+timedelta(days=1)).isoformat()
        result.append(row)
    return result


def validate_refresh(old,rows):
    current={(r['ticker'],r['end']):r for r in rows}
    if len(current)!=len(rows):
        raise ValueError('Duplicate fiscal period')
    for prior in old:
        row=current.get((prior['ticker'],prior['end']))
        if not row or row['checked']<prior['checked']:
            raise ValueError('Period lost or older source')
        for metric in tags:
            if prior[metric] is not None and row[metric] is None:
                raise ValueError(f"Lost {prior['ticker']} {prior['end']} {metric}")


def build():
    rows=[]
    for t in issuers:
        file=root/'.runs'/(issuers[t]['cik']+'.json')
        sample=ledger(t,json.loads(file.read_text()))
        if not sample or not any(r['revenue'] for r in sample):
            raise ValueError('No verified periods')
        checked=datetime.fromtimestamp(file.stat().st_mtime,timezone.utc).isoformat()
        rows.extend(dict(r,checked=checked) for r in sample)
    dest=data/'quarters.json'
    if dest.exists():
        old=json.loads(dest.read_text())
        validate_refresh(old,rows)
        if rows==old:
            return
        archive=root/'pipeline/quarters-archive'
        archive.mkdir(exist_ok=True)
        (archive/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.json')).write_bytes(dest.read_bytes())
    tmp=dest.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(rows,indent=2))
    tmp.replace(dest)


if __name__=='__main__':
    build()
