import assert from 'node:assert/strict'
import {buildDirectory,resolveIssuer} from '../src/lib/issuerDirectory.mjs'
import issuers from '../src/data/issuers.json' with {type:'json'}
import primes from '../src/data/defense_primes.json' with {type:'json'}
import ledger from '../src/data/quarters.json' with {type:'json'}

const build=(rows=ledger,companies=issuers.companies)=>buildDirectory(companies,primes.companies,rows)
const directory=build([...ledger].reverse())
assert.equal(directory.length,21)
assert.equal(directory.filter(e=>e.company).length,12)
const get=(symbol,date)=>resolveIssuer(directory,symbol,date)
assert.equal(get('pl').cik,'0001836833')
assert.equal(get('PLTR').cik,'0001321655')
assert.equal(get('PLT'),null)
assert.equal(get('RKLB').path,'/defense/rklb/')
assert.equal(get('SATS','2008-01-02'),get('ECHO'))
assert.equal(get('sats','2026-06-23'),get('ECHO','2026-06-24'))
for(const date of [undefined,'2008-01-01','2026-02-29','2026-06-24','2026-10-12'])assert.equal(get('SATS',date),null)
assert.equal(get('ECHO','2026-06-23'),null)
const change=(cik,end,ticker)=>ledger.map(r=>r.cik===cik&&r.end===end?{...r,ticker}:r)
const echo=get('ECHO')
assert.equal(build(change(echo.cik,'2026-03-31','SATS')).find(e=>e.cik===echo.cik).quarters.length,echo.quarters.length)
assert.throws(()=>build(change(echo.cik,'2026-06-30','SATS')))
assert.throws(()=>build(change(get('PL').cik,get('PL').latest.end,'PLTR')))
assert.throws(()=>build([...ledger,ledger[0]]))
assert.throws(()=>build(ledger,{...issuers.companies,FAKE:issuers.companies.PL}))
const {PL,...rest}=issuers.companies
const renamed=build(ledger.map(r=>r.ticker==='PL'?{...r,ticker:'TEST'}:r),{...rest,TEST:PL})
assert.equal(resolveIssuer(renamed,'TEST').path,'/defense/pl/')
console.log('21 issuer paths, dated aliases, CIK joins, ticker changes and duplicate periods passed')
