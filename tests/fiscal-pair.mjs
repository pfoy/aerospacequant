import assert from 'node:assert/strict'
import {JSDOM} from 'jsdom'
import ledger from '../src/data/quarters.json' with {type:'json'}
import {fiscalRows,fiscalSelection,fiscalPair,fiscalCSV,fiscalChart,metrics,growth,margin} from '../src/lib/fiscal.mjs'

const rows=fiscalRows(ledger)
assert.throws(()=>fiscalRows([...ledger,ledger[0]]),/Ambiguous/)
assert.throws(()=>fiscalRows([ledger[0],{...ledger[0],quarter:2,cik:'other'}]),/Ambiguous/)
const model=search=>fiscalPair(rows,fiscalSelection(rows,search))
const example=model('?left=RKLB&right=PL&fyA=2026&fyB=2027&metric=revenue')
assert.equal(example.offset,3)
assert.equal(example.paired.length,3)
assert.deepEqual(example.points[2].map(p=>p.end),['2026-09-30','2026-10-31'])
assert.deepEqual(example.points[2].map(p=>p.value),[267834000,107070000])
assert.ok(example.points[3].every(p=>p.value===null))
assert.match(fiscalChart(example),/Fiscal calendars differ/)
for(const q of ['left=PL&right=PL','left=INVALID','metric=constructor','fyA=1990']){
  assert.equal(fiscalSelection(rows,q),null)
}
const partial=model('?left=GD&right=GE&fyA=2026&fyB=2025&metric=operatingCash')
assert.equal(partial.points[1][0].value,null)
assert.ok(partial.points[1][0].end)
assert.match(fiscalChart(partial),/No data/)
assert.equal(margin({income:0,revenue:1}),0)
assert.equal(margin({income:1,revenue:0}),null)
assert.equal(growth([{ticker:'ABC',year:2025,quarter:1,revenue:0}],{ticker:'ABC',year:2026,quarter:1,revenue:12}),null)
const cash=model('?left=RKLB&right=PL&fyA=2025&fyB=2026&metric=operatingCash')
assert.ok(cash.points[3][0].links.length>=2)
assert.ok(cash.points.flat().some(p=>p.value<0))
const yoy=model('?metric=growth')
assert.ok(yoy.points[0][0].links.length>=2)
assert.match(fiscalChart(yoy),/ pp/)
assert.notEqual(model('?left=PL&right=PLTR').view.path,model('?left=PLTR&right=PL').view.path)
let count=0
for(const metric of Object.keys(metrics)){
  for(const ticker of new Set(rows.map(r=>r.ticker))){
    const pair=model('?left='+ticker+'&right='+(ticker==='PL'?'RKLB':'PL')+'&metric='+metric)
    const exported=fiscalCSV(pair).split('\r\n').slice(1)
    assert.equal(exported.length,8)
    assert.equal(Object.keys(pair.view.records).length,8)
    const rendered=JSDOM.fragment(fiscalChart(pair))
    const cells=[...rendered.querySelectorAll('tbody tr')].flatMap(row=>[row.cells[2],row.cells[3]])
    for(const [i,p] of pair.points.flat().entries()){
      const values=exported[i].slice(1,-1).split('","')
      assert.equal(values[5],p.end||'')
      assert.equal(values[8],String(p.value??''))
      assert.equal(values[10],p.links.join(' '))
      const [a,b]=pair.points[p.quarter-1]
      assert.equal(values[11],i%2&&a.value!=null&&b.value!=null?String(b.value-a.value):'')
      assert.equal(values[2],p.cik)
      if(p.value!=null)assert.ok(p.links.length)
      if(p.end)assert.equal(cells[i].querySelector('a').getAttribute('href'),p.anchor)
      assert.deepEqual([...cells[i].querySelectorAll('a[href^="https:"]')].map(a=>a.href),p.links)
    }
    count++
  }
}
console.log(count,'issuer and metric selections tied to CSV, dates and filing links')
