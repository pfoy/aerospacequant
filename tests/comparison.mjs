import assert from 'node:assert/strict'
import data from '../src/data/annual/2026.json' with {type:'json'}
import {compare,csv,draw,dimensions} from '../src/lib/annual.mjs'
const counts=exclude=>[2025,2026].map(y=>data.rows.filter(r=>r.net.startsWith(String(y))&&(!exclude||r.provider!=='SpaceX')).length)
const [prior,total]=counts(false)
for(const by of Object.keys(dimensions)){
 const p=new URLSearchParams({by})
 const r=compare(data,p)
 assert.deepEqual(r.counts,[prior,total])
 for(const rows of [r.months,r.groups])assert.equal(rows.reduce((n,[v,x,y])=>n+y-x,0),total-prior)
 assert.equal(csv(data,p).split('\r\n').length,6+r.months.length+r.groups.length+r.byMonth.reduce((n,m)=>n+m.groups.length,0))
 assert(draw(data,p).includes(total+' attempts'))
 p.set('exclude','1')
 assert.deepEqual(compare(data,p).counts,counts(true))
 p.set('provider','SpaceX')
 assert(draw(data,p).includes('No matching'))
}
import {outcomes} from '../src/lib/annual.mjs'
assert.deepEqual(outcomes(['Failure','Partial Failure','Success','Pending'].map(status=>({status}))),[1,1,1,1,'1/3 (33.3%)'])
assert.deepEqual(outcomes([]),[0,0,0,0,''])
assert(draw(data,new URLSearchParams()).includes(outcomes(data.rows.filter(r=>r.net.startsWith('2026')))[4]))
const p=new URLSearchParams({country:'United States of America',exclude:'1',by:'vehicle'})
const reopened=new URL('https://aerospacequant.com/launches/2026/?'+p).searchParams
assert.deepEqual(compare(data,p),compare(data,reopened))
const leap={year:2025,stop:'2025-03-01T00:00:00Z',rows:[{net:'2024-02-29',provider:'A'},{net:'2025-02-28',provider:'B'}]}
assert.deepEqual(compare(leap,new URLSearchParams()).months,[['Jan',0,0],['Feb',1,1]])
assert(draw(leap,new URLSearchParams({provider:'B'})).includes('no baseline'))
import {cohortParams} from '../src/lib/annual.mjs'
assert.equal(cohortParams('?exclude=1&utm_source=test&by=provider&country=India').toString(),'country=India&exclude=1')
assert.equal(cohortParams('?by=vehicle&provider=Rocket+Lab&by=site').toString(),'provider=Rocket+Lab&by=vehicle')
import {memberships,familyOptions} from '../src/lib/annual.mjs'
for(const family of familyOptions(data.rows)){
 const params=cohortParams('?family='+encodeURIComponent(family))
 const filtered=compare(data,params)
 const expected=data.rows.filter(r=>family==='Unmapped'?!r.families.length:r.families.some(([id,name])=>family===name+' #'+id))
 assert.deepEqual(filtered.sample,expected)
 assert.equal(new Set(filtered.sample.map(r=>r.id)).size,expected.length)
 assert(csv(data,params).includes(params.toString()))
}
assert.deepEqual(memberships({}),['Unmapped'])
