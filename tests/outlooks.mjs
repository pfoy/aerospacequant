import assert from 'node:assert/strict'
import releases from '../src/data/outlooks.json' with {type:'json'}
import ledger from '../src/data/quarters.json' with {type:'json'}
for(const t of ['PL','LMT']){
 const [a,b]=releases.filter(r=>r.issuer===t)
 assert.equal(a.year,b.year)
 assert.equal(a.measure,b.measure)
 assert(a.disclosed<b.disclosed)
 assert.equal((b.low+b.high-a.low-a.high)/2,t==='PL'?-3:250)
 for(const r of [a,b]){
   assert(r.disclosed>r.end && r.url.startsWith('https://'))
   const q=ledger.find(q=>q.ticker===t && q.end===r.end)
   assert(q && q.revenue>0 && q.year===r.year)
   if(t==='PL'&&r===b)assert.equal(q.revenue-a.nextQuarter[1]*1e6,2070000)
 }
}
import {timeline,midpoint,outlookRecord} from '../src/lib/outlooks.mjs'
const revised=timeline([...releases].reverse()).filter(r=>r.delta!==null)
assert.deepEqual(revised.map(r=>[r.entry.issuer,r.delta]),[['NOC',0],['RTX',1750],['LMT',250],['LUNR',-15],['AVAV',50],['PL',-3]])
for(const r of releases){
  assert(ledger.some(q=>q.ticker===r.issuer&&q.end===r.end&&q.revenue!=null))
  assert(outlookRecord(r).includes(r.backlogBasis))
}
const [a,b]=releases
assert.equal(midpoint(a),435.5)
for(const field of [{year:2028},{scope:'segment'},{measure:'earnings'}])
  assert.equal(timeline([a,{...b,...field}])[1].delta,null)
for(const field of [{low:1000},{disclosed:a.disclosed},{scope:''},{end:'2026-02-31'}])
  assert.throws(()=>timeline([a,{...b,...field}]))
assert.match(outlookRecord({...b,backlog:null}),/Missing/)
assert.equal(revised.find(r=>r.entry.issuer==='NOC').backlogDelta,4905)
assert.equal(revised.find(r=>r.entry.issuer==='RTX').backlogDelta,51000)
assert.equal(timeline([a,b])[1].backlogDelta,-36.754)
for(const field of [{scope:'segment'},{backlogBasis:'Funded only'},{backlog:null},{end:a.end}])
  assert.equal(timeline([a,{...b,...field}])[1].backlogDelta,null)
