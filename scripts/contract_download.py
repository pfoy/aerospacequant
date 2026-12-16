"""Submit or resume bounded USAspending extracts. Only write local staging files."""
import calendar,hashlib,json,re,sys,time,urllib.request,zipfile
from pathlib import Path
from datetime import datetime,timezone

root=Path(__file__).resolve().parents[1]
stage=root/'.runs'/'prime-downloads'
base='https://api.usaspending.gov/api/v2/download/'
prefix='https://files.usaspending.gov/generated_downloads/'
months=['2026-06','2026-07']


def request(url,body=None):
    req=urllib.request.Request(url,data=json.dumps(body).encode() if body else None,
            headers={'User-Agent':'AerospaceQuant research editorial@aerospacequant.com','Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=60) as res:
        return json.load(res)


def windows(month):
    last=calendar.monthrange(*map(int,month.split('-')))[1]
    return [(f'{month}-{a:02}',f'{month}-{b:02}') for a,b in [(1,10),(11,20),(21,last)]]


def submit(month):
    for start,end in windows(month):
        filename=stage/(start+'.json')
        if filename.exists():
            continue
        query=json.loads((root/'scripts'/f'contracts-{month}.json').read_text())
        query['filters']['time_period']=[dict(start_date=start,end_date=end)]
        response=request(base+'transactions/',query)
        if response['download_request']['filters']!=query['filters']:
            raise ValueError('Unexpected response filters')
        filename.write_text(json.dumps(dict(query=query,response=response),indent=2))
        print(start,end,response['file_name'],flush=True)
        time.sleep(2)


def collect(job):
    packet=json.loads(job.read_text())
    name=packet['response']['file_name']
    if not re.fullmatch(r'PrimeTransactionsAndSubawards_[0-9_-]+H[0-9MS]+\.zip',name):
        raise ValueError('Unexpected filename')
    dest=stage/name
    if dest.exists() and packet.get('sha256')==hashlib.sha256(dest.read_bytes()).hexdigest():
        return True
    status=request(base+'status?file_name='+name)
    print(job.stem,status['status'],status.get('total_rows'),flush=True)
    if status['status']=='running':
        return False
    if status['status']!='finished' or not 0<status['total_rows']<500000 or status['file_url']!=prefix+name:
        raise ValueError(status)
    tmp=dest.with_suffix('.partial')
    with urllib.request.urlopen(prefix+name,timeout=150) as resp:
        tmp.write_bytes(resp.read())
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None:
            raise ValueError('Incomplete archive')
    tmp.replace(dest)
    packet.update(status=status,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
                  retrieved=datetime.now(timezone.utc).isoformat())
    job.write_text(json.dumps(packet,indent=2))
    return True


if __name__=='__main__':
    stage.mkdir(parents=True,exist_ok=True)
    for month in sys.argv[1:]:
        if month not in months:
            raise ValueError('Unsupported month')
        submit(month)
    for i in range(12):
        if all([collect(job) for job in sorted(stage.glob('2026-*.json'))]):
            break
        if i<11:
            time.sleep(45)
    else:
        raise SystemExit('Pending USAspending windows. Resume in this same workspace.')
