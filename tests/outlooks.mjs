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
