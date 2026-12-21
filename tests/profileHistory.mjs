import assert from 'node:assert/strict'
import {profileHistory,profileCSV} from '../src/lib/profileHistory.mjs'
import ledger from '../src/data/quarters.json' with {type:'json'}
const model=(ticker,quarters=ledger.filter(r=>r.ticker===ticker))=>profileHistory({ticker,cik:quarters[0].cik,quarters})
for(const [ticker,end,year,sales,flow] of [['PL','2026-10-31',2026,307727000,134362000],['RKLB','2026-09-30',2025,601799000,-165521000]]){
  const h=model(ticker)
  assert.equal(h.periods[0].row.end,end)
  assert.equal(h.periods.length,8)
  assert.deepEqual([h.annual.year,h.annual.sales,h.annual.flow,h.annual.salesGap,h.annual.cashGap],[year,sales,flow,0,0])
  const csv=profileCSV(h).split('\r\n').map(s=>s.split(','))
  assert.ok(csv.every(row=>row.length===14))
  for(const [i,p] of h.periods.entries()){
    const row=csv[i+1]
    assert.equal(row[6],'USD')
    assert.deepEqual(row.slice(7,11).map(Number),[p.row.revenue,p.row.income,p.row.operatingCash,p.row.cash])
    assert.ok(p.filings.every(f=>row[12].includes(f.accession)&&row[13].includes(f.url)))
  }
  assert.equal(Number(csv[9][7]),sales)
  assert.equal(Number(csv[9][9]),flow)
  assert.equal(csv[11][7],'0')
  const rows=structuredClone(h.periods.map(p=>p.row))
  rows.splice(4,1)
  const gap=model(ticker,rows)
  assert.equal(gap.periods[4].row,undefined)
  assert.equal(gap.periods[0].growth,null)
  assert.equal(gap.annual,null)
  assert.equal(profileCSV(gap).split('\r\n')[5].split(',')[7],'')
  rows.splice(4,0,structuredClone(h.periods[4].row))
  rows[4].revenue+=1
  rows[4].operatingCash=null
  rows[0].sources.revenue.push({...rows[0].sources.revenue.at(-1),form:'10-Q/A',accession:'amended',url:'https://example.org/amended'})
  const edited=model(ticker,rows)
  assert.equal(edited.annual.salesGap,-1)
  assert.equal(edited.annual.cashGap,null)
  assert.ok(edited.periods[0].filings.some(f=>f.accession==='amended'))
  assert.ok(edited.periods[0].filings.some(f=>f.accession===h.periods[0].row.sources.revenue.at(-1).accession))
  assert.throws(()=>model(ticker,[...rows,rows[0]]))
}
console.log('Eight-quarter pilots reconcile signed USD, fiscal offsets, missing periods, amendments and residuals')
