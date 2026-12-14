import assert from 'node:assert/strict'
import {issuerNames,storyIssuers} from '../src/lib/storyIssuers.mjs'
import issuers from '../src/data/issuers.json' with {type:'json'}
assert.deepEqual(Object.keys(issuerNames).sort(),Object.keys(issuers.companies).sort())
assert.deepEqual(storyIssuers("Planet Labs and Boeing’s results, Boeing outlook"),['PL','BA'])
assert.deepEqual(storyIssuers("Palantir and GE Aerospace"),['PLTR','GE'])
assert.deepEqual(storyIssuers("Planet science and geometry"),[])
for(const [ticker,names] of Object.entries(issuerNames))
  for(const name of names.split('|'))assert.deepEqual(storyIssuers(name),[ticker])
