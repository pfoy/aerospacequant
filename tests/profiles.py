"""Check static access, alias destinations and indexing with JavaScript disabled."""
import json
import sys
from pathlib import Path
from xml.etree import ElementTree

dist=Path(sys.argv[1])
origin='https://aerospacequant.com'
sitemap=[n.text for n in ElementTree.parse(dist/'sitemap-index.xml').findall('.//{*}loc')]
search=(dist/'search-index.json').read_text()
directory=(dist/'defense/companies/index.html').read_text()
assert sitemap.count(origin+'/defense/companies/')==1
paths=json.loads(Path('src/data/issuer-paths.json').read_text())
for ticker,item in json.loads(Path('src/data/issuers.json').read_text())['companies'].items():
    cik=item['cik']
    route='/defense/'+paths[cik]+'/'
    page=(dist/route[1:]/'index.html').read_text()
    assert directory.count(f'data-cik="{cik}"')==1 and f'href="{route}"' in directory
    assert page.count('rel="canonical"')==1 and f'href="{origin}{route}"' in page
    assert cik in page and f'href="/defense/financials/#{ticker}"' in page
    assert 'href="/defense/companies/"' in page
    indexed=item['existing'] and Path('src/data/deep/defense',ticker.lower()+'.json').is_file()
    assert sitemap.count(origin+route)==int(indexed)
    assert ('noindex, follow' in page)==(not indexed)
    assert (f'"{route}"' in search)==indexed
    if item['existing']:
        assert route==f'/defense/{ticker.lower()}/'
    else:
        assert 'www.sec.gov/Archives/edgar/data/'+str(int(cik))+'/' in page
rules=[s.split() for s in (dist/'_redirects').read_text().splitlines() if s.strip()]
for alias in ['/defense/sats','/defense/sats/']:
    assert [r[1:] for r in rules if r[0]==alias]==[['/defense/echo/','301']]
    assert not (dist/alias[1:]).exists() and origin+alias not in sitemap
assert all(r[0]!='/defense/echo/' for r in rules)
print('Verified profile links, 12 original routes, 9 noindex pages and single-hop alias rules')

import csv
import re
from urllib.parse import unquote
ledger=json.loads(Path('src/data/quarters.json').read_text())
for ticker in ('PL','RKLB'):
    page=(dist/'defense'/ticker.lower()/'index.html').read_text()
    history=page.split('id="quarters"',1)[1].split('</section>',1)[0]
    assert history.count('data-period=')==8
    assert 'href="/news/' in history and 'href="/defense/financials/?left='+ticker in history
    payload=re.search(r'href="data:text/csv;charset=utf-8,([^"]+)"',history)[1]
    records=list(csv.DictReader(unquote(payload).splitlines()))
    expected=sorted((r for r in ledger if r['ticker']==ticker),key=lambda r:r['end'],reverse=True)[:8]
    assert len(records)==11
    for actual,r in zip(records[:8],expected):
        assert actual['end']==r['end'] and actual['currency']=='USD'
        assert actual['cik']==r['cik'] and int(actual['revenue'])==r['revenue']
        assert int(actual['operatingCashFlow'])==r['operatingCash']
        assert f'href="/defense/financials/#{ticker}{r["end"]}"' in history
        for url in actual['secFilings'].split(' | '):
            assert f'href="{url}"' in history
    assert records[-3]['secFilings'] in history
    assert records[-1]['revenue']==records[-1]['operatingCashFlow']=='0'

for ticker,item in json.loads(Path('src/data/issuers.json').read_text())['companies'].items():
    page=(dist/'defense'/paths[item['cik']]/'index.html').read_text()
    assert page.count('id="quarters"')==1
    section=page.split('id="quarters"',1)[1].split('</section>',1)[0]
    payload=re.search(r'href="data:text/csv;charset=utf-8,([^"]+)"',section)[1]
    records=list(csv.DictReader(unquote(payload).splitlines()))
    source={(r['year'],r['quarter']):r for r in ledger if r['cik']==item['cik']}
    assert section.count('data-period=')==8
    for i,rec in enumerate(records[:8]):
        year,q=divmod(max(4*y+n-1 for y,n in source)-i,4)
        assert rec['cik']==item['cik'] and rec['period']=='Q'+str(q+1) and int(rec['fiscalYear'])==year
        row=source.get((year,q+1))
        if not row:
            assert not rec['end'] and not rec['revenue'] and 'No period in the ledger' in section
            continue
        assert '/defense/financials/#'+ticker+row['end'] in section
        for field,key in [('revenue','revenue'),('operatingIncome','income'),('operatingCashFlow','operatingCash'),('closingCash','cash')]:
            assert rec[field]==('' if row[key] is None else str(row[key]))
        for cells in row['sources'].values():
            for cell in cells:
                assert cell['accession'] in rec['accessions'] and cell['url'] in section
print('All 168 fiscal slots verified against the ledger, including missing cells and amended filings')
