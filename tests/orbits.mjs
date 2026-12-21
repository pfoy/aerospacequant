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
import {orbitDays,orbitSeries} from '../src/lib/orbits.mjs'
for(const span of [7,30,90]){
  const days=orbitDays(history,span)
  assert.equal(days.length,span)
  for(const key of ['25544','48274',...Object.keys(groups)]){
    const series=orbitSeries(days,key)
    for(const point of series.points){
      const day=point.date
      const station=Object.entries(history.stations).filter(([at])=>at.startsWith(day)).sort().at(-1)?.[1][key]
      const group=groupSeries(history,key).filter(s=>s.checked.startsWith(day)).at(-1)
      assert.equal(point.low,station?.perigeeKm??group?.count)
      assert.equal(point.high,station?.apogeeKm??group?.count)
      if(!station&&!group)assert.equal(point.label,'No sample')
    }
  }
}
const stale={epoch:'2026-01-01T10:00:00',perigeeKm:400,apogeeKm:420}
const trial=orbitDays({groups:{},stations:{'2026-01-04T00:01:00Z':{25544:stale},'2026-01-02T00:01:00Z':{25544:stale}}},7)
assert.equal(orbitSeries(trial,'25544').staleDays,1)
assert.equal(orbitSeries(trial,'25544').count,2)
assert.equal(orbitSeries(trial,'25544').points.at(-2).low,undefined)
assert.throws(()=>orbitDays(history,8))
import orders from '../src/data/fcc.json' with {type:'json'}
import {regulatoryRecords} from '../src/lib/orbits.mjs'
const decisions=regulatoryRecords(orders,history)
assert.deepEqual(decisions.map(d=>[d.order,d.satellites,d.released]),[
  ['DA-26-36',15000,'2026-01-09'],['DA-23-362',716,'2023-04-28'],
  ['DA-24-224',3232,'2024-03-08'],['DA-26-1273',1000000,'2026-11-25']])
for(const d of decisions){
  assert.equal(d.observed,null)
  assert.equal(d.ratio,null)
  assert.equal(!!d.related,d.id!=='starmind')
}
assert.throws(()=>regulatoryRecords([...orders,orders[0]],history))
assert.throws(()=>regulatoryRecords([{...orders[0],group:'unmatched'}],history))
assert(regulatoryRecords(orders,{groups:{}}).every(d=>d.related===null))
