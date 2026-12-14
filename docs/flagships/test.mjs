import {readFileSync} from 'node:fs'
import {runInNewContext} from 'node:vm'
import assert from 'node:assert/strict'
import {inputs,prepare,summary,render} from './report.mjs'
const rows=prepare(inputs),html=render()
assert.equal(html+'\n',readFileSync(new URL('report.html',import.meta.url),'utf8'))
assert.equal(rows.length,565)
const totals=(...args)=>summary(rows,...args).years.map(r=>[r.n,r.success])
assert.deepEqual(totals(),[[284,277],[281,273]])
assert.deepEqual(totals('SpaceX'),[[152,152],[130,130]])
assert.deepEqual(totals('','',true),[[132,125],[151,143]])
assert.deepEqual(totals('Rocket Lab').map(r=>r[0]),[15,20])
assert.equal(summary(rows,'SpaceX','',true).years[1].rate,null)
for(const patch of [{status:'TBD'},{day:'2025-12-01'},{day:'2025-02-29'},{ordinal:0},{id:inputs[0].rows[1].id}]){
 const bad=structuredClone(inputs);Object.assign(bad[0].rows[0],patch);assert.throws(()=>prepare(bad))
}
const short=structuredClone(inputs);short[0].rows.pop();assert.throws(()=>prepare(short))
const providers=new Set(rows.map(r=>r.provider)),countries=new Set(rows.map(r=>r.country))
for(const provider of providers)for(const country of countries){
 for(const r of summary(rows,provider,country).years){
  assert.equal(r.n,inputs[r.year-2025].rows.filter(x=>x.provider===provider&&x.country===country).length)
  assert.equal(r.n,r.months.reduce((x,y)=>x+y))
 }
}
const els=Object.fromEntries(['stats','provider','country','exclude','by','chart','list','reset'].map(k=>[k,{value:''}]))
els.by.value='provider'
runInNewContext(html.match(/<script>([\s\S]+)<\/script>/)[1],{document:{getElementById:k=>els[k]}})
assert.equal(els.list.innerHTML.match(/<tr>/g).length,providers.size)
els.by.value='country';els.by.oninput()
assert.equal(els.list.innerHTML.match(/<tr>/g).length,countries.size)
els.exclude.checked=true;els.exclude.oninput()
assert.match(els.stats.innerHTML,/14.4%/)
els.provider.value='SpaceX';els.provider.oninput()
assert.match(els.list.innerHTML,/No matching/)
els.reset.onclick()
assert.match(els.stats.innerHTML,/97.2%/)
assert.equal(els.chart.innerHTML.match(/<div>/g).length,11)
console.log('Passed 565 IDs,',providers.size,'providers,',countries.size,'geographies,',providers.size*countries.size,'intersections, validation, controls and preview parity.')
