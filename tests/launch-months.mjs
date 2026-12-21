import assert from 'node:assert/strict'
import prior from '../docs/flagships/prior.json' with {type:'json'}
import current from '../docs/flagships/history.json' with {type:'json'}
import {cohortParams,compare,csv,dimensions,draw} from '../src/lib/annual.mjs'

const data={year:2026,stop:'2026-12-01T00:00:00Z',rows:[...prior.rows,...current.rows].map(r=>({...r,net:r.day}))}
const sums=rows=>[1,2].map(i=>rows.reduce((total,row)=>total+row[i],0))
const params=cohortParams('?by=vehicle&exclude=1')
assert.deepEqual(compare(data,params).counts,[132,151])
params.delete('exclude')
assert.deepEqual(compare(data,params).counts,[284,281])
assert.deepEqual(compare(data,params).spaceX,[152,130])
assert.deepEqual(compare(data,params).others,[132,151])
assert.equal(cohortParams('?month=13&exclude=1').toString(),'exclude=1')
assert.equal(cohortParams('?month=03&by=site').toString(),'month=03&by=site')
for(const by of Object.keys(dimensions)){
  for(const excluded of [true,false]){
    const query=cohortParams('?by='+by+(excluded?'&exclude=1':''))
    const report=compare(data,query)
    const [a,b]=report.counts
    assert.equal(b-a,excluded?19:-3)
    assert.deepEqual(sums(report.months),[a,b])
    assert.deepEqual(sums(report.groups),[a,b])
    assert.equal(report.byMonth.length,11)
    const breakdown=csv(data,query).split('\r\n').filter(line=>line.startsWith('"monthly '+by+'"'))
    const ids=[]
    for(const m of report.byMonth){
      const selected=new URLSearchParams(query)
      selected.set('month',m.code)
      const focus=compare(data,cohortParams(selected))
      assert.deepEqual(focus.counts,m.counts)
      assert.deepEqual(focus.counts,sums(m.groups))
      assert.deepEqual(focus.groups,m.groups)
      assert.equal(focus.months.length,1)
      for(const row of focus.sample){
        assert.equal(row.net.slice(5,7),m.code)
        ids.push(row.id)
      }
      const exported=breakdown.filter(line=>line.endsWith('"'+m.code+'"'))
      assert.equal(exported.length,m.groups.length)
      for(const [i,[name,x,y]] of m.groups.entries()){
        assert.ok(exported[i].includes([name,x,y,y-x].map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')))
      }
    }
    assert.deepEqual(ids.sort(),report.sample.map(r=>r.id).sort())
    for(const [name,x,y] of report.groups){
      assert.deepEqual(sums(report.byMonth.flatMap(m=>m.groups.filter(row=>row[0]===name))),[x,y])
    }
  }
}
const missing=cohortParams('?month=12')
assert.match(draw(data,missing),/outside the published comparison/)
assert.equal(csv(data,missing),'')
const empty=cohortParams('?month=03&provider=SpaceX&exclude=1')
assert.deepEqual(compare(data,empty).counts,[0,0])
assert.match(draw(data,empty),/No matching records/)
assert.match(draw({...data,rows:current.rows.map(r=>({...r,net:r.day}))},cohortParams('?month=05')),/no baseline/)
assert.deepEqual(compare({...data,stop:'2027-01-01'},missing).months,[['Dec',0,0]])
console.log('All 88 monthly grouping comparisons, signed totals, IDs and CSV rows reconciled')

import archive from '../src/data/annual/2025.json' with {type:'json'}
for(let i=1;i<=12;i++){
  const month=String(i).padStart(2,'0')
  const rows=archive.rows.filter(r=>r.net.slice(5,7)===month)
  const params=new URLSearchParams({month})
  assert.deepEqual(compare(archive,params).counts,[2024,2025].map(y=>rows.filter(r=>r.net.startsWith(String(y))).length))
  assert(csv(archive,params).includes('2024,2025')||csv(archive,params).includes('"2024","2025"'))
}
