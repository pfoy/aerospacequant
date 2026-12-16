"""Rehearse preview, rejected promotion, promotion and replay with tiny private fixtures."""
import csv,hashlib,io,json,shutil,sys,tempfile,zipfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,'scripts')
import prime_months as m

def fixture(folder,revision):
    folder.mkdir(parents=True)
    for month in m.months:
        query=json.loads((m.root/'scripts'/f'contracts-{month}.json').read_text())
        start=month+'-01'
        day='2026-09-0'+str(1+revision)
        name=f'{start}-{day}.zip'
        buf=io.StringIO()
        out=csv.DictWriter(buf,fieldnames=query['columns'])
        out.writeheader()
        for code in m.types:
            out.writerow(dict(contract_transaction_unique_key=month+code,award_type_code=code,
                action_date=start,last_modified_date=day,recipient_name='Example',
                awarding_sub_agency_name='Sample',recipient_uei='changed' if revision and code=='C' else 'initial',
                federal_action_obligation='-2.00' if revision and code=='A' else '1.00'))
        with zipfile.ZipFile(folder/name,'w') as z:
            z.writestr('Contracts_PrimeTransactions_sample.csv',buf.getvalue())
        packet=dict(query=query,response=dict(download_request=query,file_name=name),
            status=dict(status='finished',file_name=name,total_rows=4),retrieved=day+'T12:00:00+00:00',
            sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest())
        (folder/(start+'.json')).write_text(json.dumps(packet))

def run(*args):
    with patch.object(sys,'argv',['prime_months.py',*args]),redirect_stdout(io.StringIO()):
        m.main()

real_load=m.load
def load(file,count,*args):
    if file.name=='pilot.zip':
        return {k:v for k,v in baseline.items() if v['award_type_code']=='B'}
    return real_load(file,count,*args)

with tempfile.TemporaryDirectory() as work:
    root=Path(work)
    (root/'scripts').mkdir()
    for month in m.months:
        shutil.copy(m.root/'scripts'/f'contracts-{month}.json',root/'scripts')
    data=root/'src/data'
    data.mkdir(parents=True)
    (data/'obligations.json').write_text(json.dumps(dict(file='pilot.zip')))
    target=data/'prime-months.json'
    with patch.multiple(m,root=root,archive=root/'archive',stage=root/'stage',load=load):
        fixture(m.archive,0)
        fixture(m.stage,1)
        baseline={}
        for file in m.archive.glob('*.zip'):
            baseline.update(real_load(file,4,m.types))
        run()
        original=target.read_bytes()
        run('--stage')
        assert target.read_bytes()==original
        try:run('--promote','wrong')
        except ValueError:pass
        else:raise AssertionError('Promoted unreviewed digest')
        assert target.read_bytes()==original
        key=m.snapshot_id(m.read_packets(m.stage))
        corrupted=json.loads(original)
        corrupted['types']['A'][0]+=1
        target.write_text(json.dumps(corrupted))
        try:run('--promote',key)
        except ValueError:pass
        else:raise AssertionError('Accepted tampered published breakdown')
        target.write_bytes(original)
        run('--promote',key)
        promoted=target.read_bytes()
        for revision in json.loads(promoted)['revisions']:
            assert set(revision['byType'])==set(m.types) and revision['timestampOnly']==2
            assert revision['byType']['A']['revisions']==-300
            assert revision['byType']['C']['reassigned']==1
        report=json.loads(promoted)
        assert report['total']==[100,100] and all(d['reassigned']==1 and d['revisions']==-300 for d in report['revisions'])
        run()
        assert target.read_bytes()==promoted
        try:run('--stage')
        except ValueError:pass
        else:raise AssertionError('Accepted repeated vintage')
        assert target.read_bytes()==promoted
        target.write_bytes(original)
        run()
        assert target.read_bytes()==original
