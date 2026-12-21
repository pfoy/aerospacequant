"""Reproduce the original 26 worksheets and verify what a static reader sees."""
from pathlib import Path
import json
import re
import sys
import html
from decimal import Decimal
from xml.etree import ElementTree

dist=Path(sys.argv[1])
origin='https://aerospacequant.com'
sitemap=[n.text for n in ElementTree.parse(dist/'sitemap-index.xml').findall('.//{*}loc')]
search=[x['url'] for x in json.loads((dist/'search-index.json').read_text())]
original=re.findall(r'`((?:vehicles|defense)/[a-z0-9-]+)`',Path('docs/flagships/phase-2/BATCHES.md').read_text())
assert len(original)==len(set(original))==26
quarters=json.loads(Path('src/data/quarters.json').read_text())
def number(s):
    return Decimal(s.replace(',',''))
for path in original:
    data=json.loads(Path('src/data/deep/'+path+'.json').read_text())
    page=html.unescape((dist/path/'index.html').read_text())
    assert data['title'] in page and data['metaDescription'] in page and 'noindex, follow' not in page,path
    assert sitemap.count(origin+'/'+path+'/')==search.count('/'+path+'/')==1,path
    assert all(ref['url'] in page for ref in data['sources'])
    tables=[s['table']['rows'] for s in data['sections'] if 'table' in s]
    assert all('>'+cell+'<' in page for table in tables for row in table for cell in row),path
    if path.startswith('vehicles/'):
        for label,mass,portion,operation,result in tables[1]:
            price,kg=map(number,operation.split(' ÷ '))
            assert kg==number(mass)
            assert abs(price/kg-number(result))<=Decimal('0.005'),path
            assert abs(100*kg/number(tables[1][0][1])-number(portion[:-1]))<=Decimal('0.005')
    else:
        ticker=path.split('/')[1].upper()
        cash=Decimal(0)
        for period,sales,flow,margin,cumulative in tables[1][:-1]:
            row,=[q for q in quarters if q['ticker']==ticker and q['end']==period[-10:]]
            assert row['revenue']==number(sales)*1000000 and row['operatingCash']==number(flow)*1000000,path
            cash+=number(flow)
            assert cash==number(cumulative)
            assert abs(100*number(flow)/number(sales)-number(margin[:-1]))<=Decimal('0.005')
        assert cash==number(tables[1][-1][2])
print('All 26 original routes, sources, rendered worksheet cells, quarterly flows and price divisions passed')
