import assert from 'node:assert/strict'
import {JSDOM} from 'jsdom'
import report from '../src/data/prime-months.json' with {type:'json'}
import {selection,spendingChart,spendingCSV,change,share,quote} from '../src/lib/contract-share.mjs'
const fixture={total:[20000,10000],sources:[{checked:'2026-12-16'}],
  primes:[['ABC','Shared',[-100,0]],['DEF','Shared',[1200,1100]]],services:[['A & B',[0,-400]]]}
assert.equal(share(0,200),0)
assert.equal(share(200,0),null)
assert.equal(change([0,5],[0,10]),null)
assert.equal(quote('=1+2'),'"\'=1+2"')
for(const query of ['uei=invalid','agency=invalid','uei=ABC&agency=A','uei=']){
  assert.equal(selection(fixture,query),null)
}
for(const [query,delta] of [['uei=ABC',0.5],['uei=DEF',5],['agency=A+%26+B',-4]]){
  const model=selection(fixture,query+'&utm_source=test')
  assert.equal(model.view.path,'/defense/contracts/?'+query)
  assert.equal(model.delta,delta)
  const chart=JSDOM.fragment(spendingChart(model))
  assert.ok(chart.querySelector('tbody th').textContent.includes(model.id))
  assert.equal(parseFloat(chart.querySelector('td:last-child').textContent),delta)
  const row=spendingCSV(model).split('\r\n')[1].split(',')
  assert.equal(Number(row[10]),delta)
  assert.equal(Math.round(Number(row[3])*100),model.values[0])
}
const missing=selection({...fixture,total:[0,100]},'uei=ABC')
assert.match(spendingChart(missing),/No data/)
assert.equal(spendingCSV(missing).split('\r\n')[1].split(',')[10],'')
assert.equal(new Set(report.primes.map(r=>r[0])).size,report.primes.length)
for(const [basis,rows] of [['uei',report.primes],['agency',report.services]]){
  for(const [id,...rest] of [rows[0],rows.at(-1),rows.find(r=>r.at(-1)[1]<0)]){
    const model=selection(report,new URLSearchParams({[basis]:id}))
    assert.deepEqual(model.values,rest.at(-1))
    assert.equal(model.delta,change(model.values,report.total))
    assert.ok(spendingCSV(model).includes(model.view.path))
  }
}
console.log('Signed shares, duplicate names, stable identifiers and missing denominators passed')
