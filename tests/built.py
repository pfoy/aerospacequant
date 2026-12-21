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
current_year=[r for r in json.loads(Path('src/data/annual/2026.json').read_text())['rows'] if r['net'].startswith('2026')]
success=sum(r['status']=='Success' for r in current_year)
resolved=sum(r['status']!='Unresolved' for r in current_year)
assert all(label in annual for label in (f'{len(current_year)} attempts',f'{success}/{resolved}','LL2 families','Matching attempts','Download CSV'))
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
current=json.loads(Path('src/data/prime-months.json').read_text())
amounts=[Decimal(c)/100 for c in current['total']]
contracts=read('defense/contracts')
for revision in current.get('revisions',[]):
    caption=revision['month']+' revisions by award type'
    assert caption in contracts
    table=contracts.split(caption,1)[1].split('</table>',1)[0]
    cells=re.findall(r'<td[^>]*>([^<]*)</td>',table)
    expected=[Decimal(revision['byType'][code][field])/100 for code in 'ABCD'
              for field in ('prior','added','removed','revisions','current')]
    assert [Decimal(c.replace('$','').replace(',','')) for c in cells]==expected
for filename,totals in [('obligations.csv',amounts),('purchase-orders.csv',['1077162381.49','983015140.94'])]:
    records=list(csv.DictReader((dist/filename).open()))
    for basis in ['recipient','subagency']+(['award type'] if filename=='obligations.csv' else []):
        for i,k in enumerate(['June2026USD','July2026USD']):
            assert sum(Decimal(r[k]) for r in records if r['basis']==basis)==Decimal(totals[i])
assert f'{amounts[1]:,.2f}' in read('defense/contracts')
assert 'Same catalog IDs' in read('satellites')
assert '2.07 million above' in finance
print('Static HTML, canonical routes, manifest parity and both financial exports passed')
hub=read('defense')
bridge=list(csv.DictReader(io.StringIO(unquote(re.search(r'data:text/csv;charset=utf-8,([^"]+)',hub).group(1)))))
assert len(bridge)==12 and len({r['year'] for r in bridge})==1
for row in bridge:
    assert row['source'] in hub
    for annual_key,quarter_key,diff_key in [('revenue','sales','salesGap'),('operatingCash','flow','cashGap')]:
        if row[quarter_key]:
            assert int(row[annual_key])-int(row[quarter_key])==int(row[diff_key])
assert 'still uses FY2024' not in hub
for story in json.loads(Path('src/data/news.json').read_text()):
    if story['category']!='Defense Primes & Earnings':continue
    html=read('news/'+story['slug'])
    assert '/defense/financials/' in html
    if '444.2' in story['title']:
        assert all(v in html for v in ['#GE','#PLTR','/defense/#common','Data update'])
    if 'Planet Labs' in story['title']:assert '/defense/financials/#PL' in html
latest_by_ticker={r['ticker']:r for r in sorted(rows,key=lambda r:r['end'])}
eligible=[r for r in latest_by_ticker.values() if r['growthPct'] and r['operatingCashUSD']]
positive=[r for r in eligible if Decimal(r['growthPct'])>0 and Decimal(r['operatingCashUSD'])>0]
assert f'{len(positive)} of {len(eligible)} issuers with comparable figures' in finance
assert all(r['revenueUSD'] for r in rows if int(r['fiscalYear'])==2025 and r['ticker'] in ('LUNR','AVAV'))
satellites=read('satellites')
for order in ('DA-26-36','DA-23-362','DA-24-224','DA-26-553','DA-26-1273'):
    assert 'https://docs.fcc.gov/public/attachments/'+order+'A1.pdf' in satellites
assert 'no matched catalog sample for Starmind' in satellites
weekly=read('changes')
assert '/changes/#launch-week' in annual and 'id="launch-week"' in weekly
for anchor in re.findall(r'href="/launches/#(report-[^"]+)"',weekly):
    assert f'id="{anchor}"' in manifest
starmind=read('news/1-million-spacex-starmind-satellites-approved-by-fcc-with-2040-deadline')
assert starmind.count('href="/satellites/#regulatory"')==1
forecasts=list(csv.DictReader((dist/'outlooks.csv').open()))
source_rows=json.loads(Path('src/data/outlooks.json').read_text())
assert len(forecasts)==len(source_rows) and 'href="/outlooks.csv"' in finance
prior={}
for row in forecasts:
    key=row['issuer']
    release=next(r for r in source_rows if r['issuer']==key and r['disclosed']==row['disclosed'])
    assert row['outlookSource']==release['url'] and row['outlookSource'] in finance
    assert row['backlogBasis']==release['backlogBasis'] and row['backlogBasis'] in finance
    assert Decimal(row['midpointUSDm'])==(Decimal(release['low'])+Decimal(release['high']))/2
    if row['priorDisclosure']:
        assert row['priorDisclosure']==prior[key]['disclosed']
        assert Decimal(row['midpointChangeUSDm'])==Decimal(row['midpointUSDm'])-Decimal(prior[key]['midpointUSDm'])
    prior[key]=row
    quarter=next(r for r in rows if r['ticker']==key and r['end']==row['quarterEnd'])
    assert Decimal(row['quarterRevenueUSDm'])*1000000==Decimal(quarter['revenueUSD'])
    assert row['revenueSources'] and all(url in quarter['filings'] for url in row['revenueSources'].split())
    assert f'id="outlook-{key}"' in finance

calendar=read('defense/earnings')
assert '/defense/earnings/' in (dist/'sitemap-index.xml').read_text()
assert '/defense/earnings/' in (dist/'search-index.json').read_text()
assert 'href="/earnings.csv"' in calendar
events=json.loads(Path('src/data/earnings.json').read_text())['events']
records=list(csv.DictReader((dist/'earnings.csv').read_text().splitlines()))
for e in events:
    assert e['url'] in calendar and e['date'] in calendar
    assert any((r['CIK'],r['periodEnd'],r['record'],r['published'],r['releaseDate'],r['source'])==
               (e['cik'],e['end'],e['status'],e['published'],e['date'],e['url']) for r in records)
for f in ['0001104659-26-025979','0001104659-26-076141']:
    assert f in calendar and sum(r['accession']==f for r in records)==1
latest={r['ticker']:r for r in json.loads(Path('src/data/quarters.json').read_text())}
for ticker,row in latest.items():
    assert f'id="{ticker}"' in calendar
    r,=[r for r in records if r['ticker']==ticker and r['record']=='latest ledger']
    assert r['periodEnd']==row['end'] and r['CIK']==row['cik']
    assert r['revenueUSD']==str(row['revenue']) and not r['releaseDate']
    assert r['operatingCashUSD']==('' if row['operatingCash'] is None else str(row['operatingCash']))
print('Static earnings calendar, notice evidence, 21 issuer exports and amendment history passed')
