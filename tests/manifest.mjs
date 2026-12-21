import assert from 'node:assert/strict'
import {manifest} from '../src/lib/manifest.mjs'
const fetchedAt='2026-01-31T23:59:00Z', net='2026-02-01T00:00:00Z'
const row={id:'a',net,status:'Go'}
const check=(upcoming,recent=[],ms=0)=>manifest({upcoming,recent,fetchedAt},Date.parse(fetchedAt)+ms)
assert.equal(check([row,row]).scheduled[0].orbit,'Unknown')
assert.equal(check([row],[],60000).other[0].state,'Awaiting update')
assert(check([row],[],86400000).stale)
for(const status of ['Hold','Cancelled','Postponed','In Flight','Unknown','Awaiting Result'])
  assert.equal(check([{...row,status}]).other.length,1)
for(const precision of ['Month','Year',null])assert.equal(check([{...row,precision}]).other.length,1)
const win={...row,net:fetchedAt,status:'Success'}
assert.equal(check([row,win],[win]).recent.length,1)
assert.equal(check([win],[{...win,status:'Failure'}]).other[0].state,'Conflicting reports')
assert.equal(check([{...win,net:''}]).recent.length,0)
assert.equal(check([row], [{...row,status:'In Flight'}]).other[0].state,'Pending')
import {shift} from '../src/lib/schedule.mjs'
const a={net,precision:'Minute'}, b={net:'2026-02-01T01:30:00+01:00',precision:'Minute'}
assert.equal(shift(a,b),'+30 minutes')
assert.equal(shift(b,a),'-30 minutes')
assert.equal(shift({...a,precision:'Month'},b),'Precision changed')
assert.equal(shift(a,null),'Outside sample')
assert.match(shift(null,a),/return/)
import {dateLabel} from '../src/lib/manifest.mjs'
assert.equal(dateLabel({net,precision:'Quarter 1'}),'2026 Q1')
assert.equal(check([{...row,net:'2026-02-31T12:00:00Z'}]).scheduled.length,0)
assert.equal(check([{...row,updatedAt:'2026-01-02'}],[{...row,status:'Hold',updatedAt:'2026-01-03'}]).other[0].state,'Hold')
import {scheduleView,observationPair} from '../src/lib/schedule.mjs'
import missions from '../src/data/schedules.json' with {type:'json'}
const event={first:'2026-03-01',checked:'2026-03-02',report:a}
assert.equal(observationPair([event]).change,'Unchanged')
assert.equal(observationPair([{...event,checked:event.first}]),null)
const gap={first:'2026-03-03',checked:'2026-03-03',report:null}
assert.equal(observationPair([event,gap]).change,'Outside sample')
assert.equal(observationPair([event,{...gap,report:b}]).change,'+30 minutes')
const view=scheduleView(missions)
for(const id of Object.keys(missions)){
  assert.equal(view.evidence[id],'#mission-'+id)
  assert.ok(view.records[id].includes(' · '))
}
assert.equal(dateLabel({net:'2026-02-31T12:00:00Z',precision:'Day'}),'Unknown date')
assert.equal(dateLabel({net:'2026-03-01T00:15:00+01:00',precision:'Minute'}),'2026-02-28 23:15')
assert.equal(check([{...row,net:'2026-02-01T00:15:00+01:00',precision:'Minute'}]).other[0].state,'Awaiting update')
assert.equal(check([{...row,net:'2026-02-01T00:15:00'}]).other[0].state,'Uncertain')
assert.equal(shift(a,{...b,net:'2026-02-31T12:00:00Z'}),'Dates not comparable')
assert.equal(shift(a,{...b,net:'2026-02-01T00:01:30Z'}),'Dates not comparable')
