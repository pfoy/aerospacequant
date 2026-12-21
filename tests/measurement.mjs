import assert from 'node:assert/strict'
import {simulate,rates} from '../scripts/measurement.mjs'

const visit=(day,...events)=>({day,events})
const sample=(...visits)=>({role:'fixture',visits,observed:[0,1,2,3,4,5,6,7]})
const saved=visit(0,'render','source','select','storage','render','render','confirmed','confirmed','source','download','download')
const reopen=visit(7,'reopen','reopen')
const one=sample(saved,reopen)
const excluded=['staff','bot','unknown','preview','test'].map(role=>({...one,role}))
const once=simulate([one],8)
assert.deepEqual(once,{visits:2,starts:1,completed:1,sources:1,downloads:1,available:1,saved:1,
  initial:1,partial:0,gaps:0,mature:1,reopened:1})
assert.deepEqual(simulate([one,one,...excluded],8),once)
assert.deepEqual(simulate([sample(saved,saved,reopen,reopen)],8),once)
assert.deepEqual(simulate(structuredClone([one]),8),once)
assert.equal(simulate([one],7).partial,1)
assert.equal(simulate([{...one,observed:[0,1,2,4,5,6,7]}],8).gaps,1)
assert.equal(simulate([sample(saved,visit(6,'reopen'),visit(8,'reopen'))],9).reopened,0)
assert.equal(simulate([sample(saved,{...saved,day:1},reopen)],9).reopened,1)
const denied=visit(0,'select','render','confirmed','select','source','invalid','download')
const data=simulate([sample(denied,visit(1,'select'),visit(2,'select','render','storage'))],8)
assert.deepEqual(rates(data),{completion:2/3,inspection:0,exportIntent:0,exportCompletion:null,
  storageCoverage:1/2,saving:0,daySeven:null})
assert.ok(Object.values(rates(simulate([],8))).every(v=>v===null))
assert.throws(()=>simulate([sample({...saved,url:'/defense/'})],8))
assert.throws(()=>simulate([sample(visit(0,{name:'unexpected'}))],8))
assert.throws(()=>simulate([sample(visit(0,'ticker'))],8))
console.log('Synthetic visit replay, exclusions, storage gaps and UTC day-seven closure passed')
if(process.argv[2]){
  const {coverage}=await import('../scripts/measurement_baseline.mjs')
  const baseline=coverage(process.argv[2])
  assert.equal((Date.parse(baseline.stopExclusive)-Date.parse(baseline.start))/86400000,baseline.calendarDays)
  assert.equal((Date.parse(baseline.stopExclusive)-Date.parse(baseline.latestPotentialCohort))/86400000,8)
  assert.equal(baseline.eligibleDaysObserved,0)
  assert.equal(Object.keys(baseline.metrics).length,7)
  for(const metric of Object.values(baseline.metrics))assert.deepEqual(metric,{numerator:null,denominator:null,rate:null})
  console.log('Baseline workflow present. Zero covered days, seven unavailable measures.')
}
