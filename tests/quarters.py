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
