from unittest.mock import patch
import sys,json
sys.path.insert(0,'scripts')
from quarters import ledger,tags,data
rows=json.loads((data/'quarters.json').read_text())
for ticker,total in [('LHX',21865),('LMT',75048),('RKLB',601.799)]:
    sample=[r for r in rows if r['ticker']==ticker and r['year']==2025]
    assert sum(r['revenue'] for r in sample)==round(total*1e6)
    assert sample[-1]['cash']==sample[-1]['sources']['cash'][-1]['amount']
raw=dict(cik=1819994,facts={'us-gaap':{}})
for k,t in tags.items():
    first=dict(form='10-Q',start='2025-01-01',end='2025-03-31',val=1,accn='1',fy=2025,fp='Q1',filed='2025-05-01')
    if k=='cash':first.pop('start')
    raw['facts']['us-gaap'][t]=dict(units=dict(USD=[first,dict(first,form='10-Q/A',val=2,accn='2',filed='2025-05-02'),
        dict(first,fp='Q3',end='2025-09-30',val=6,accn='3',filed='2025-11-01')]))
a,b=ledger('RKLB',raw)
assert a['revenue']==2 and len(a['sources']['revenue'])==2
assert b['revenue'] is None and b['cash']==6

from sec_periods import annual_filing,contract
annual=json.loads((data/'defense_primes.json').read_text())
for c in annual['companies']:
    target=next(q for q in rows if q['ticker']==c['ticker'] and q['quarter']==4 and q['year']==c['fiscalYear'])
    for k,j in [('revenue','revenue'),('cash','operatingCash')]:
        v=target['sources'][j][-1]
        assert (v['accession'],v['start'],v['end'],v['amount'])==(c['accession'],c['fiscalYearStart'],c['fiscalYearEnd'],c[k])
    assert c['netMarginPct']==round(c['income']/c['revenue']*100,1)
sample=dict(form='10-K',fp='FY',fy=2025,start='2025-01-04',end='2026-01-02',filed='2026-02-12',accn='0000202058-26-000015',val=1)
facts={k:dict(units=dict(USD=[dict(sample)])) for k in ('NetIncomeLoss',tags['operatingCash'],contract)}
revenue=facts[contract]['units']['USD'][0]
revenue.update(start='2025-10-04',val=21865000000)
raw={'cik':202058,'facts':{'us-gaap':facts}}
assert annual_filing(raw,'LHX','0000202058')['fiscalYearStart']=='2025-01-04'
for change in [dict(val=1),dict(accn='other')]:
    with patch.dict(revenue,change):
        try:annual_filing(raw,'LHX','0000202058')
        except ValueError:continue
        raise AssertionError('Accepted unrelated quarterly context')
from quarters import validate_refresh
assert [r['revenue'] for r in rows if r['ticker']=='AVAV' and r['year']==2025]==[189483000,188458000,167636000,275050000]
assert [r['revenue'] for r in rows if r['ticker']=='LUNR' and r['year']==2025]==[62524000,50313000,52437000,44785000]
validate_refresh(rows,rows)
for invalid in [rows[:-1],rows+rows[:1],[dict(rows[0],revenue=None),*rows[1:]],[dict(rows[0],checked='2020'),*rows[1:]]]:
    try:validate_refresh(rows,invalid)
    except ValueError:continue
    raise AssertionError('Accepted incomplete refresh')

from stage_sec import bridge,verify_directory,issuers
directory={t:dict(ticker=t,cik_str=int(c['cik']),title=c['name']) for t,c in issuers.items()}
verify_directory(directory)
assert len(bridge(rows,annual))==12
with patch.dict(directory['BA'],cik_str=1):
    try:verify_directory(directory)
    except ValueError:pass
    else:raise AssertionError('Accepted changed SEC mapping')
with patch.dict(annual['companies'][0],accession='mismatch'):
    try:bridge(rows,annual)
    except ValueError:pass
    else:raise AssertionError('Accepted mixed annual evidence')
