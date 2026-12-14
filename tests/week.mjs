import assert from 'node:assert/strict'
import {weekEnding,weeklySchedule,weeklyOutlooks} from '../src/lib/week.mjs'
import outlooks from '../src/data/outlooks.json' with {type:'json'}
const week=weekEnding(['2026-12-15T00:01:00+02:00','2026-12-09'])
assert.equal(week.start,'2026-12-08')
assert.equal(week.end,'2026-12-14')
const a={net:'2026-12-17T00:00:00Z',precision:'Day',status:'Go'}
const b={...a,net:'2026-12-18T00:00:00Z'}
const one={checks:['2026-12-07','2026-12-08'],report:a}
const next={checks:['2026-12-10'],report:b}
assert.match(weeklySchedule([one],week),/One check/)
assert.match(weeklySchedule([one,next],week),/^\+1 day/)
assert.match(weeklySchedule([one,{checks:['2026-12-09'],report:null},next],week),/^No continuous comparison/)
assert.match(weeklySchedule([one,next,{checks:['2026-12-11'],report:a}],week),/^\+1 day, -1 day/)
assert.match(weeklySchedule([one],weekEnding(['2027-01-03'])),/^No checks/)
assert.deepEqual(weeklyOutlooks(outlooks,week).map(r=>[r.entry.issuer,r.delta]),[['AVAV',50],['PL',-3]])
assert.deepEqual(weeklyOutlooks([outlooks[0],{...outlooks[1],year:2028}],week),[])
import {weeklyLaunches} from '../src/lib/week.mjs'
const win={id:'a',status:'Success',net:'2026-12-08T00:00:00Z',precision:'Minute'}
const sample={fetchedAt:'2026-12-14T17:00:00Z',upcoming:[win],recent:[
  win,{...win,id:'b',status:'Partial Failure'},{...win,id:'c',status:'Failure'},
  {...win,id:'d',net:'2026-12-07T23:59:59Z'},{...win,id:'e',status:'In Flight'},
  {...win,id:'f',net:'2026-12-14T18:00:00Z'}]}
assert.deepEqual(weeklyLaunches(sample,week).results.map(r=>r.count),[1,1,1])
assert.equal(weeklyLaunches(sample,weekEnding(['2026-12-22'])).reports.length,0)
