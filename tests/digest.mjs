import assert from 'node:assert/strict'
import {review,resolver} from '../src/lib/digest.mjs'
const path='/launches/',vintage='2026-12-20T08:00:00Z'
const old={path,vintage,records:{keep:'A',fix:'1',lost:'2'}}
const now={path,vintage:'2026-12-21T09:00:00Z',records:{keep:'A',fix:'3',added:'4'},evidence:{fix:'#mission-test'}}
const rows=review(old,now)
assert.deepEqual(rows.map(r=>r.group),['Updated record','Gap','New coverage'])
assert.equal(rows[0].href,'/launches/#mission-test')
assert.equal(rows[0].old,'1')
assert.equal(rows[0].current,'3')
assert.deepEqual(review(old,old),[])
assert.equal(review(old,{...now,scope:'different'})[0].group,'Scope changed')
assert.equal(review(old,null)[0].group,'Gap')
assert.equal(review(now,old)[0].group,'Gap')
assert.equal(review(old,{...now,records:{...now.records,fix:'Outside sample'}})[0].group,'Gap')
const load=resolver(new Set([path]),async u=>{assert.equal(u,'/comparisons/launches.json');return {snapshot:now}})
assert.deepEqual((await load(path)).records,now.records)
assert.equal(await load('//unsafe.invalid'),null)
import {preview,preferences,preference} from '../src/lib/digest.mjs'
let data
const storage={getItem:()=>data,setItem:(k,v)=>{data=v}}
const clock=Date.parse(now.vintage)+1
const alert=()=>preview(preferences(storage),old,now,[rows[0]],clock)
assert.equal(alert(),null)
preference(storage,'enabled',true)
const notice=alert()
assert.equal(notice.current,'3')
assert.equal(notice.old,'1')
assert.equal(preview(preferences(storage),old,now,rows,clock+86400000),null)
assert.equal(preview(preferences(storage),old,now,[rows[1]],clock),null)
assert.equal(preview(preferences(storage),old,{...now,failed:true},rows,clock),null)
assert.equal(preview(preferences(storage),old,now,[{...rows[0],release:old.vintage}],clock),null)
preference(storage,'muted',path)
assert.equal(alert(),null)
preference(storage,'muted',path)
preference(storage,'seen',notice.idKey)
assert.equal(alert(),null)
preference(storage,'acknowledged',notice.idKey)
assert.equal(alert(),null)
assert.equal(old.records.fix,'1')
console.log('Opt-in, freshness, gaps, suppression, acknowledgement and muting passed')
import {recent} from '../src/lib/digest.mjs'
assert.deepEqual(recent(['2026-12-14','2026-12-15','2026-12-21','2026-12-22'].map(release=>({href:path,release})),clock).map(r=>r.release),['2026-12-15','2026-12-21'])
