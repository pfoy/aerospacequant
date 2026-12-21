import assert from 'node:assert/strict'
import {read,save,difference} from '../src/lib/saved.mjs'
const values=new Map()
const storage={getItem:k=>values.get(k)??null,setItem:(k,v)=>values.set(k,v)}
const old={path:'/launches/2026/?exclude=1',vintage:'a',records:{x:'Failure',y:'Success'}}
assert.deepEqual(read(storage),[])
save(storage,old)
assert.deepEqual(read(storage),[old])
assert.deepEqual(difference(old,{...old,vintage:'b'}),[])
assert.deepEqual(difference(old,{records:{x:'Success',z:'Success'}}).map(c=>c.kind),['Revised','Left view','New to view'])
save(storage,old,true)
assert.deepEqual(read(storage),[])
assert.throws(()=>save({getItem(){throw Error()}},old))
values.clear()
values.set('aerospacequant:comparisons:1','[{"path":"//example.org","records":{},"vintage":"a"}]')
assert.deepEqual(read(storage),[])
import orbit from '../src/data/orbit-history.json' with {type:'json'}
const snapshots=Object.entries(orbit.stations)
function snapshot(index){
 const [vintage,s]=snapshots[index]
 return {path:'/satellites/',vintage,records:Object.fromEntries(Object.entries(s).map(([k,v])=>[k,v.apogeeKm]))}
}
save(storage,snapshot(1))
assert.deepEqual(difference(read(storage)[0],snapshot(2)),[])
assert.equal(difference(read(storage)[0],snapshot(-1+snapshots.length)).length,2)
const prior={stop:'2026-11-01',records:{a:'2025-02-10 · old'}}
const next={stop:'2026-12-01',records:{a:'2025-02-10 · new',b:'2025-11-03',c:'2026-02-01'}}
assert.deepEqual(difference(prior,next).map(c=>c.kind),['Source revision','Newly covered month','Added to a previously covered period'])
import {scopedView} from '../src/lib/saved.mjs'
const financial={records:{'PL Q1':20,'PL Q2':32,'PLTR Q1':3},evidence:{'PL Q1':'#PL2026-04-30','PL Q2':'#PL2026-07-31','PLTR Q1':'#PLTR2026-03-31'}}
const selected=hash=>scopedView(financial,{pathname:'/defense/financials/',hash})
assert.deepEqual(selected('#PL').records,{'PL Q1':20,'PL Q2':32})
assert.deepEqual(selected('#PL2026-07-31').records,{'PL Q2':32})
assert.equal(selected('#unknown').path,'/defense/financials/')
const missionView=scopedView({records:{a:'Go',b:'Hold'},evidence:{a:'#mission-a',b:'#mission-b'}},{pathname:'/launches/',hash:'#mission-a'})
assert.deepEqual(missionView.records,{a:'Go'})
const disclosure='PL outlook 2026-12-10'
const item={records:{[disclosure]:'new'},dates:{[disclosure]:'2026-12-10'},evidence:{[disclosure]:'#outlook-PL'},vintage:'2026-12-14'}
const savedOutlook=scopedView(item,{pathname:'/defense/financials/',hash:'#outlook-PL'})
assert.equal(savedOutlook.vintage,'2026-12-10')
for(const [vintage,label] of [['2026-12-11','Newly covered disclosure'],['2026-09-03','New disclosure']])
  assert.equal(difference({vintage,records:{}},savedOutlook)[0].kind,label)
assert.equal(difference({records:{[disclosure]:'previous'}},savedOutlook)[0].kind,'Updated disclosure record')
import {scheduleView} from '../src/lib/schedule.mjs'
const report={net:'2026-12-22T20:16:00Z',precision:'Minute',status:'Go'}
const historyView=reports=>scheduleView({test:{name:'Example',events:reports.map((report,i)=>({
  first:'2026-12-'+(10+i)+'T10:00:00Z',checked:'2026-12-'+(10+i)+'T10:00:00Z',report
}))}})
const baseline=historyView([report])
for(const [events,label] of [
  [[report,null,report],/Outside sample.*return after gap/i],
  [[report,{...report,status:'Hold'}],/Status changed/],
  [[report,{...report,net:'2026-12-22T20:46:00Z'}],/\+30 minutes/],
  [[report,{...report,precision:'Day'}],/Precision changed/]
]){
  const latest=historyView(events)
  const [change]=difference(baseline,latest)
  assert.match(change.current,label)
  assert.deepEqual(difference(latest,latest),[])
}
