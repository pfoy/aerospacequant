from pathlib import Path
import csv,io,re,json,sys
from urllib.parse import unquote
from decimal import Decimal
dist=Path(sys.argv[1])
def read(route):
    html=(dist/route/'index.html').read_text()
    assert f'https://aerospacequant.com/{route}/' in html
    return html
annual=read('launches/2026')
assert all(label in annual for label in ('281 attempts','273/281','Matching attempts','Download CSV'))
assert 'No sample' in read('satellites')
assert 'Saved comparisons' in read('changes')
manifest=read('launches')
ids=lambda h:re.findall(r'data-id="([^"]+)',h)
home=ids((dist/'index.html').read_text())
assert home==ids(manifest)[:len(home)] and len(set(ids(manifest)))==len(ids(manifest))
finance=read('defense/financials')
content=unquote(re.search(r'data:text/csv;charset=utf-8,([^"]+)',finance).group(1))
rows=list(csv.DictReader(io.StringIO(content)))
assert len(rows)==len(json.loads(Path('src/data/quarters.json').read_text()))
assert sum(int(r['revenueUSD']) for r in rows if r['ticker']=='LHX' and r['fiscalYear']=='2025')==21865000000
assert '983,015,140.94' in read('defense/contracts')
for filename,totals in [('obligations.csv',['44455781955.52','46075995357.22']),('purchase-orders.csv',['1077162381.49','983015140.94'])]:
    records=list(csv.DictReader((dist/filename).open()))
    for basis in ['recipient','subagency']+(['award type'] if filename=='obligations.csv' else []):
        for i,k in enumerate(['June2026USD','July2026USD']):
            assert sum(Decimal(r[k]) for r in records if r['basis']==basis)==Decimal(totals[i])
assert '46,075,995,357.22' in read('defense/contracts')
assert 'Same catalog IDs' in read('satellites')
assert '2.07 million above' in finance
print('Static HTML, canonical routes, manifest parity and both financial exports passed')
