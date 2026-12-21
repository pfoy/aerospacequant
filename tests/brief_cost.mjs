import {monthlyCost} from '../scripts/brief_cost.mjs'
import assert from 'node:assert/strict'
for(const [review,cost] of [[20,218],[45,327],[90,522]]){
  const scenario=monthlyCost({review})
  assert.equal(Math.round(scenario.total),cost)
  assert.equal(scenario.total,scenario.labor+scenario.compute+scenario.service)
}
assert.throws(()=>monthlyCost({delivery:-1}))
assert.throws(()=>monthlyCost({support:NaN}))
console.log('Weekly brief monthly cost sensitivity passed')
