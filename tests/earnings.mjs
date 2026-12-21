import assert from 'node:assert/strict'
import {calendar,earningsCSV} from '../src/lib/earnings.mjs'
import {buildDirectory} from '../src/lib/issuerDirectory.mjs'
import notices from '../src/data/earnings.json' with {type:'json'}
import issuers from '../src/data/issuers.json' with {type:'json'}
import annual from '../src/data/defense_primes.json' with {type:'json'}
import ledger from '../src/data/quarters.json' with {type:'json'}

const directory=buildDirectory(issuers.companies,annual.companies,ledger)
const model=calendar(directory,notices)
assert.equal(model.latest.length,21)
assert.equal(model.latest.filter(g=>!g.next.length).length,20)
assert.equal(model.reported.length,10)
assert.equal(model.upcoming[0].issuer.ticker,'NOC')
const av=model.latest.find(g=>g.issuer.ticker==='AVAV')
assert.equal(av.release.current.date,'2026-12-08')
assert.equal(av.filings[0].filed,'2026-12-09')
assert.equal(av.next.length,0)
const amended=model.amendments.find(g=>g.issuer.ticker==='AVAV'&&g.row.end==='2026-01-31')
assert.deepEqual(amended.filings.map(f=>f.form),['10-Q','10-Q/A'])
for(const f of amended.filings)assert.ok(earningsCSV(model).includes(f.accession))
const noc=model.upcoming[0].current
const estimate={...noc,status:'estimated',published:'2026-12-15',date:'2027-01-25'}
const revised={...noc,published:'2026-12-19',date:'2027-01-28'}
const run=(events,reviewed='2026-12-19')=>calendar(directory,{reviewed,events})
assert.equal(run([]).upcoming.length,0)
assert.equal(run([estimate]).upcoming[0].current.status,'estimated')
const changed=run([revised,estimate,noc])
assert.deepEqual(changed.upcoming[0].history.map(e=>e.date),[estimate.date,noc.date,revised.date])
assert.equal(changed.upcoming[0].current.date,revised.date)
assert.ok(earningsCSV(changed).includes(noc.date))
assert.equal(run([noc],'2027-02-01').overdue.length,1)
const result={...revised,status:'reported',published:revised.date}
const done=run([noc,revised,result],result.date)
assert.equal(done.upcoming.length,0)
assert.equal(done.reported[0].row,undefined)
for(const patch of [{date:'2027-02-29'},{published:'2027-01-01'},{date:noc.end},{cik:'unknown'},
  {status:'reported'},{url:'http://example.org'},{quarter:3},{status:'predicted'}]){
  assert.throws(()=>run([{...noc,...patch}]))
}
assert.throws(()=>run([noc,noc]))
assert.throws(()=>run([noc,{...revised,status:'estimated'}]))
console.log('Earnings notices, estimates, corrections, overdue dates, fiscal identity and real amendment passed')
