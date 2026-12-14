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
