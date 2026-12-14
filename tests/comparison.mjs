import assert from 'node:assert/strict'
import data from '../src/data/annual/2026.json' with {type:'json'}
import {compare,csv,draw,dimensions} from '../src/lib/annual.mjs'
for(const by of Object.keys(dimensions)){
 const p=new URLSearchParams({by})
 const r=compare(data,p)
 assert.deepEqual(r.counts,[284,281])
 for(const rows of [r.months,r.groups])assert.equal(rows.reduce((n,[v,x,y])=>n+y-x,0),-3)
 assert.equal(csv(data,p).split('\r\n').length,17+r.groups.length)
 assert(draw(data,p).includes('281 attempts'))
 p.set('exclude','1')
 assert.deepEqual(compare(data,p).counts,[132,151])
 p.set('provider','SpaceX')
 assert(draw(data,p).includes('No matching'))
}
import {outcomes} from '../src/lib/annual.mjs'
assert.deepEqual(outcomes(['Failure','Partial Failure','Success','Pending'].map(status=>({status}))),[1,1,1,1,'1/3 (33.3%)'])
assert.deepEqual(outcomes([]),[0,0,0,0,''])
assert(draw(data,new URLSearchParams()).includes('273/281'))
const p=new URLSearchParams({country:'United States of America',exclude:'1',by:'vehicle'})
const reopened=new URL('https://aerospacequant.com/launches/2026/?'+p).searchParams
assert.deepEqual(compare(data,p),compare(data,reopened))
const leap={year:2025,stop:'2025-03-01T00:00:00Z',rows:[{net:'2024-02-29',provider:'A'},{net:'2025-02-28',provider:'B'}]}
assert.deepEqual(compare(leap,new URLSearchParams()).months,[['Jan',0,0],['Feb',1,1]])
assert(draw(leap,new URLSearchParams({provider:'B'})).includes('no baseline'))
import {cohortParams} from '../src/lib/annual.mjs'
assert.equal(cohortParams('?exclude=1&utm_source=test&by=provider&country=India').toString(),'country=India&exclude=1')
assert.equal(cohortParams('?by=vehicle&provider=Rocket+Lab&by=site').toString(),'provider=Rocket+Lab&by=vehicle')
