"""Capture SEC evidence in a new private directory, then replay without network."""
import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from quarters import issuers, root

DIRECTORY = 'https://www.sec.gov/files/company_tickers.json'
FACTS = 'https://data.sec.gov/api/xbrl/companyfacts/CIK{}.json'


def sha(body):
    return hashlib.sha256(body).hexdigest()


def verify_directory(raw):
    pairs = {(r['ticker'], str(r['cik_str']).zfill(10),r['title']) for r in raw.values()}
    for ticker, company in issuers.items():
        if (ticker, company['cik'], company['name']) not in pairs:
            raise ValueError(f'Check SEC mapping for {ticker}')


def collect(folder):
    receipt = {}
    urls = {'directory': DIRECTORY, **{c['cik']: FACTS.format(c['cik']) for c in issuers.values()}}
    for key, url in urls.items():
        request = Request(url, headers={'User-Agent':'AerospaceQuant research editorial@aerospacequant.com',
                                        'Accept-Encoding':'gzip'})
        with urlopen(request, timeout=60) as response:
            body = response.read()
            if response.headers.get('Content-Encoding') == 'gzip':
                body = gzip.decompress(body)
        stamp = datetime.now(timezone.utc).isoformat()
        raw = json.loads(body)
        if key == 'directory':
            verify_directory(raw)
        elif int(raw['cik']) != int(key):
            raise ValueError('SEC issuer mismatch')
        (folder/(key+'.json')).write_bytes(body)
        receipt[key] = dict(queryHash=sha(url.encode()), sha256=sha(body), capturedAt=stamp)
        (folder/'captures.json').write_text(json.dumps(receipt, indent=2))
        print(key, stamp, flush=True)
        time.sleep(0.35)


def bridge(rows, annual):
    result = {}
    for c in annual['companies']:
        ticker = c['ticker']
        series = [q for q in rows if q['ticker']==ticker and q['year']==c['fiscalYear']]
        if sorted(q['quarter'] for q in series) != [1,2,3,4]:
            raise ValueError(f'Incomplete annual series for {ticker}')
        final = next(q for q in series if q['quarter']==4)
        delta = {}
        for k, metric in [('revenue','revenue'), ('cash','operatingCash')]:
            cell = final['sources'][metric][-1]
            if (cell['accession'],cell['start'],cell['end'],cell['amount']) != (
                    c['accession'],c['fiscalYearStart'],c['fiscalYearEnd'],c[k]):
                raise ValueError(f'Annual source mismatch for {ticker} {metric}')
            values = [q[metric] for q in series]
            delta[metric] = None if None in values else c[k]-sum(values)
        result[ticker] = dict(year=c['fiscalYear'], annualMinusQuarters=delta)
    if len(result)!=12:
        raise ValueError('Incomplete annual comparison')
    return result


def replay(folder):
    if not folder.is_relative_to((root/'.runs').resolve()):
        raise ValueError('Replay must stay inside the private .runs directory')
    receipt = json.loads((folder/'captures.json').read_text())
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        tree = Path(temp)
        cache = tree/'.runs'
        cache.mkdir()
        (tree/'pipeline').mkdir()
        data = tree/'src/data'
        data.mkdir(parents=True)
        for key in ['directory', *[c['cik'] for c in issuers.values()]]:
            info = receipt[key]
            body = (folder/(key+'.json')).read_bytes()
            url = DIRECTORY if key=='directory' else FACTS.format(key)
            stamp = datetime.fromisoformat(info['capturedAt'])
            if (sha(body)!=info['sha256'] or sha(url.encode())!=info['queryHash']
                    or not stamp.tzinfo or stamp > datetime.now(timezone.utc)):
                raise ValueError('Invalid capture '+key)
            if key=='directory':
                verify_directory(json.loads(body))
            else:
                file = cache/(key+'.json')
                file.write_bytes(body)
                os.utime(file, (stamp.timestamp(),stamp.timestamp()))
        shutil.copytree(root/'scripts',tree/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
        names = ('quarters.json','defense_primes.json','issuers.json')
        original = {name:(root/'src/data'/name).read_bytes() for name in names}
        for name, body in original.items():
            (data/name).write_bytes(body)
        subprocess.run([sys.executable,'-B','scripts/quarters.py'],cwd=tree,check=True)
        subprocess.run([sys.executable,'-B','-c',
                        "import sys; sys.path.insert(0,'scripts'); import fetch_data; fetch_data.pull_sec_defense('.runs')"],
                       cwd=tree,check=True)
        directory = json.loads(original['issuers.json'])
        directory['checked'] = receipt['directory']['capturedAt'][:10]
        (data/'issuers.json').write_text(json.dumps(directory,indent=2)+'\n')
        rows = json.loads((data/'quarters.json').read_text())
        annual = json.loads((data/'defense_primes.json').read_text())
        old = {(r['ticker'],r['end']):r for r in json.loads(original['quarters.json'])}
        changes = []
        for r in rows:
            prior = old.get((r['ticker'],r['end']))
            fields = [k for k in r if k!='checked' and (not prior or r[k]!=prior.get(k))]
            if fields:
                changes.append(dict(ticker=r['ticker'],end=r['end'],fields=fields))
        report = dict(issuers=len(issuers), periods=len(rows), changes=changes, annual=bridge(rows,annual),
                      baseline={k:sha(v) for k,v in original.items()},
                      files={k:sha((data/k).read_bytes()) for k in names})
        (data/'report.json').write_text(json.dumps(report,indent=2))
        target = folder/'candidate'
        if target.exists():
            if any((target/k).read_bytes()!=(data/k).read_bytes() for k in (*names,'report.json')):
                raise ValueError('Replay differs from staged evidence')
        else:
            data.rename(target)
        print('Reconciled',len(issuers),'issuers,',len(rows),'periods,',len(changes),'changes',target)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--collect',action='store_true')
    action.add_argument('--replay',type=Path)
    args = parser.parse_args()
    runs = root/'.runs'
    runs.mkdir(exist_ok=True)
    if args.collect:
        folder = Path(tempfile.mkdtemp(prefix='sec-',dir=runs))
        print(folder,flush=True)
        collect(folder)
    else:
        folder = args.replay.resolve()
    replay(folder)
