import assert from 'node:assert/strict'
import {groups,groupDifference,groupSeries,orbitView} from '../src/lib/orbits.mjs'
import {difference} from '../src/lib/saved.mjs'
import history from '../src/data/orbit-history.json' with {type:'json'}
const before=structuredClone(history)
for(const key of Object.keys(groups)){
  const [a,b]=groupSeries(history,key)
  assert.ok(Date.parse(b.checked)-Date.parse(a.checked)>=7200000)
  assert.match(groupDifference(a,b),/Same catalog IDs/)
  assert.match(groupDifference(a,{...b,digest:'different'}),/different IDs/)
  assert.equal(groupDifference(null,null),'No sample')
  assert.equal(groupDifference(b,a),'No comparable pair')
}
for(const [k,v] of Object.entries(before.groups))if(v.checked>'2026-12-14T18:00')delete before.groups[k]
for(const stamp of Object.keys(before.stations))if(stamp>'2026-12-14T18:00')delete before.stations[stamp]
const first=orbitView(before)
const dec14=structuredClone(history)
for(const [k,v] of Object.entries(dec14.groups))if(v.checked>'2026-12-14T23:59:59')delete dec14.groups[k]
for(const stamp of Object.keys(dec14.stations))if(stamp>'2026-12-14T23:59:59')delete dec14.stations[stamp]
const second=orbitView(dec14)
assert.notEqual(first.vintage,second.vintage)
const changes=difference(first,second)
assert.equal(changes.length,1)
assert.equal(changes[0].id,'Starlink')
assert.match(changes[0].old,/58 over/)
assert.match(changes[0].current,/62 over/)
