import assert from 'node:assert/strict'
import guides from '../src/data/guides.json' with {type:'json'}
import annual from '../src/data/annual/2026.json' with {type:'json'}
import ledger from '../src/data/quarters.json' with {type:'json'}
import primes from '../src/data/defense_primes.json' with {type:'json'}
import {fiscalBridge} from '../src/lib/fiscal.mjs'
import {compare} from '../src/lib/annual.mjs'

const table=slug=>guides.find(g=>g.slug===slug).worksheet.rows
const value=s=>Number(s.replaceAll(',','').replace('−','-').replace('%',''))
const sample={...annual,rows:annual.rows.filter(r=>r.net.slice(5,7)<='11')}
const all=compare(sample,new URLSearchParams())
const rest=compare(sample,new URLSearchParams('exclude=1'))
const launch=table('launch-growth-without-spacex')
for(const [i,[before,after]] of [all.spaceX,rest.counts,all.counts].entries()){
  assert.deepEqual(launch[i].slice(1).map(value),[before,after,after-before,Number(((after-before)*100/before).toFixed(1))])
}
const {rows}=fiscalBridge(ledger.filter(r=>r.year===2025),primes.companies)
const figures=table('reconcile-fiscal-year-sales')
for(const [i,t] of ['GE','TDG',null].entries()){
  const data=rows.filter(r=>!t||r.ticker===t)
  assert.deepEqual(figures[i].slice(1).map(value),['sales','revenue','salesGap'].map(key=>data.reduce((n,r)=>n+r[key],0)/1e6))
}
assert.equal(rows.reduce((n,r)=>n+r.operatingCash,0),46869852000)
console.log('Worked guides match underlying launch and fiscal rows')
