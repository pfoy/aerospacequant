"""Read-only comparison of public product pages and CSVs with a tested static build."""
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree

origin='https://aerospacequant.com'


class Evidence(HTMLParser):
    """Compare visible main content, evidence destinations and saved comparison data."""
    def __init__(self,body):
        super().__init__()
        self.in_main=False
        self.canonical=[]
        self.parts=[]
        self.feed(body.decode())
        self.close()

    def handle_starttag(self,tag,attrs):
        values=dict(attrs)
        if tag=='link' and values.get('rel')=='canonical':
            self.canonical.append(values.get('href'))
        if tag=='main':
            self.in_main=True
        if self.in_main:
            for name in ['href','data-id','id','download','src']:
                if values.get(name):
                    self.parts.append((name,values[name]))

    def handle_endtag(self,tag):
        if tag=='main':
            self.in_main=False

    def handle_data(self,data):
        if self.in_main and data.strip():
            self.parts.append(('text',' '.join(data.split())))


def verify(route,candidate,live):
    if route=='/rss.xml':
        if not ElementTree.fromstring(candidate).findall('./channel/item') or candidate!=live:
            raise ValueError('RSS differs')
        return
    if route.endswith('.xml'):
        if not locations(candidate) or locations(candidate)!=locations(live):
            raise ValueError('Sitemap locations differ')
        return
    if route.endswith(('.csv','.json')):
        if not candidate or hashlib.sha256(candidate).digest()!=hashlib.sha256(live).digest():
            raise ValueError('Export bytes differ')
        return
    a,b=Evidence(candidate),Evidence(live)
    if a.canonical!=[origin+route] or b.canonical!=a.canonical:
        raise ValueError('Canonical mismatch')
    if not a.parts or a.parts!=b.parts:
        raise ValueError('Main content or evidence links differ')


def locations(body):
    return [node.text for node in ElementTree.fromstring(body).findall('.//{*}loc')]


def routes(dist):
    annual=sorted('/launches/'+p.parent.name+'/' for p in (dist/'launches').glob('[0-9][0-9][0-9][0-9]/index.html'))
    if not annual:
        raise ValueError('No annual build')
    stories=locations((dist/'news-sitemap.xml').read_bytes())[:3]
    if any(not url.startswith(origin+'/news/') for url in stories):
        raise ValueError('Unexpected news URL')
    profiles=sorted('/defense/'+p.parent.name+'/' for p in (dist/'defense').glob('*/index.html')
                    if p.parent.name not in ('financials','contracts'))
    library=sorted('/'+folder+'/'+p.parent.name+'/' for folder in ('vehicles','guides','calculators')
                   for p in (dist/folder).glob('*/index.html'))
    return [*library,'/vehicles/','/guides/','/search/','/search-index.json',*profiles,'/sitemap-index.xml','/news-sitemap.xml',*[url[len(origin):] for url in stories],*annual,'/defense/financials/','/defense/contracts/','/rss.xml','/launches/','/defense/','/satellites/',
            '/earnings.csv','/outlooks.csv','/obligations.csv','/purchase-orders.csv']


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('dist',type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        output=Path(work)/'response'
        for route in routes(args.dist):
            candidate=(args.dist/route[1:]/'index.html' if route.endswith('/') else args.dist/route[1:]).read_bytes()
            status=subprocess.check_output(['curl','-sS','--max-time','45','--compressed','-o',str(output),
                                            '-w','%{http_code}',origin+route],text=True)
            if status!='200':
                raise SystemExit(f'{route} HTTP {status}. Stopping before further requests.')
            try:
                verify(route,candidate,output.read_bytes())
            except ValueError as exc:
                raise SystemExit(f'{route} {exc}') from exc
            print('Matched',route)


if __name__=='__main__':
    main()
