import assert from 'node:assert/strict'
import {fiscalBridge} from '../src/lib/fiscal.mjs'
import ledger from '../src/data/quarters.json' with {type:'json'}
import primes from '../src/data/defense_primes.json' with {type:'json'}
const rows=ledger.filter(r=>r.year===2025)
const bridge=fiscalBridge(rows,primes.companies)
assert.equal(bridge.year,2025)
assert.equal(bridge.rows.length,12)
assert.deepEqual(bridge.rows.filter(r=>r.salesGap).map(r=>[r.ticker,r.salesGap]).sort(),[['GE',-1000000],['TDG',1000000]])
assert.ok(bridge.rows.every(r=>r.cashGap===0))
const missing=structuredClone(rows)
missing.find(r=>r.ticker==='BA'&&r.quarter===2).revenue=null
assert.equal(fiscalBridge(missing,primes.companies).rows.find(r=>r.ticker==='BA').salesGap,null)
assert.equal(fiscalBridge(rows.filter(r=>r.ticker!=='TDG'),primes.companies),null)
console.log('Annual bridge',bridge.rows.reduce((n,r)=>n+r.revenue,0),bridge.rows.reduce((n,r)=>n+r.operatingCash,0))
