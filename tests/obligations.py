import sys,json
sys.path.insert(0,'scripts')
from obligations import latest,bridge,root
a=dict(contract_transaction_unique_key='x',award_type_code='B',recipient_uei='one',last_modified_date='2026-10-01',federal_action_obligation='100.00')
b=dict(a,last_modified_date='2026-11-01',recipient_uei='two',federal_action_obligation='-5.01')
c=dict(b,contract_transaction_unique_key='y')
assert latest([b,a,a])=={'x':b}
assert bridge(latest([a]),latest([b,c]))==dict(added=-501,removed=0,revisions=-10501,changed=1,reassigned=1)
assert bridge(latest([b]),{})['removed']==501
report=json.loads((root/'src/data/obligations.json').read_text())
assert report['total'][1]==report['revised']==98301514094
for key in ['services','primes']:
    assert [sum(r[-1][i] for r in report[key]) for i in [0,1]]==report['total']
from prime_months import windows,archive
from copy import deepcopy
from hashlib import sha256
packets=[json.loads(path.read_text()) for path in sorted(archive.glob('2026-*.json'))]
for month,period,status,packet in windows(packets):
    assert sha256((archive/status['file_name']).read_bytes()).hexdigest()==packet['sha256']
altered=deepcopy(packets)
altered[0]['query']['filters']['award_type_codes']=['B']
for invalid in [packets[1:],packets[:-1],packets+packets,altered]:
    try:list(windows(invalid))
    except ValueError: continue
    raise AssertionError('Accepted malformed monthly download')
alltypes=json.loads((root/'src/data/prime-months.json').read_text())
if 'history' not in alltypes:
    assert alltypes['count']==675390 and alltypes['types']['B']==report['total']
    assert alltypes['total']==[4445578195552,4607599535722]
for k in ['primes','services']:
    assert [sum(r[-1][i] for r in alltypes[k]) for i in [0,1]]==alltypes['total']
for i,d in enumerate(alltypes['ordersBridge']):
    assert report['total'][i]+d['added']+d['removed']+d['revisions']==alltypes['types']['B'][i]
from prime_months import reconcile,later,folder_for,snapshot_id,read_packets
assert snapshot_id(packets)=='ea5a0ebc60ba032447011d86b19a12fd59412c7b8a33b67b84a6d4049e18ac91'
if 'history' in alltypes:
    for key in alltypes['history'][1:]:
        folder=folder_for(key)
        saved=read_packets(folder)
        assert snapshot_id(saved)==key
        for _,_,status,packet in windows(saved):
            assert sha256((folder/status['file_name']).read_bytes()).hexdigest()==packet['sha256']
    later(alltypes['previousSources'],alltypes['sources'])
    for i,d in enumerate(alltypes['revisions']):
        assert d['prior']+d['added']+d['removed']+d['revisions']==d['current']==alltypes['total'][i]
june=dict(a,action_date='2026-06-30')
july=dict(b,action_date='2026-07-01')
old={'x':june,'y':july,'z':july}
new={'x':dict(june,recipient_uei='two'),'y':dict(july,federal_action_obligation='1.02'),'w':july}
d,e=reconcile(old,new,[10000,-1002],[10000,-399])
assert d['reassigned']==1 and d['revisions']==0 and e['addedCount']==e['removedCount']==1
assert e['revisions']==603 and e['added']==-501 and e['removed']==501
d,e=reconcile({'x':june},{'x':july},[10000,0],[0,-501])
assert d['removed']==-10000 and e['added']==-501
s=[dict(checked='2026-07-01T22:00:00+00:00',file='a')]
t=[dict(checked='2026-07-02T00:00:00+00:00',file='b')]
later(s,t)
for invalid in [s,s+t,[dict(t[0],file='a')],[dict(t[0],checked='2026-07-02T01:00:00+03:00')]]:
    try:later(s,invalid)
    except ValueError:continue
    raise AssertionError('Accepted mixed, reused or stale downloads')

# Identical monthly totals can hide both a code change and a cross-month move.
old={'x':june,'y':july,'z':june}
new={'x':dict(june,award_type_code='D'),'y':dict(july,action_date='2026-06-03'),'z':dict(june,action_date='2026-07-01')}
prior=dict(A=[0,0],B=[20000,-501],C=[0,0],D=[0,0])
current=dict(A=[0,0],B=[-501,10000],C=[0,0],D=[10000,0])
u,v=reconcile(old,new,[20000,-501],[9499,10000],prior,current)
assert u['movedIn']==u['movedOut']==v['movedIn']==v['movedOut']==1
assert u['reclassified']==1 and u['byType']['D']['added']==10000
assert u['byType']['B']['removed']==-20000
try:reconcile(old,new,[20000,-501],[9499,10000],prior,dict(current,B=[-502,10000]))
except ValueError:pass
else:raise AssertionError('Accepted one-cent type discrepancy')
