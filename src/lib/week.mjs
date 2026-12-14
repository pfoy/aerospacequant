import {shift} from './schedule.mjs'

const day=stamp=>new Date(stamp).toISOString().slice(0,10)
export function weekEnding(stamps){
  const end=stamps.map(day).sort().at(-1)
  if(!end)throw new Error('No dated evidence')
  const start=day(Date.parse(end)-6*86400000)
  return {start,end,includes:stamp=>day(stamp)>=start && day(stamp)<=end}
}

export function weeklySchedule(events,week){
  const checks=events.flatMap(e=>e.checks.filter(week.includes).map(stamp=>({stamp,report:e.report})))
  if(!checks.length)return 'No checks this week'
  const first=checks[0],last=checks.at(-1)
  const gaps=checks.filter(c=>!c.report).length
  const changes=[]
  for(let i=1;i<checks.length;i++){
    const a=checks[i-1].report,b=checks[i].report
    if(a && b && a!==b)changes.push(shift(a,b))
  }
  const state=changes.length?changes.join(', '):gaps?'No continuous comparison':
    checks.length===1?'One check':'Unchanged'
  return [state,checks.length+' checks',gaps+' outside sample',day(first.stamp)+' to '+day(last.stamp)].join(' · ')
}

export function weeklyOutlooks(rows,week){
  const previous=new Map(),result=[]
  for(const entry of [...rows].sort((a,b)=>a.disclosed.localeCompare(b.disclosed))){
    const key=[entry.issuer,entry.year,entry.measure].join('/')
    const prior=previous.get(key)
    if(prior && prior.disclosed<entry.disclosed && week.includes(entry.disclosed))
      result.push({prior,entry,delta:(entry.low+entry.high-prior.low-prior.high)/2})
    previous.set(key,entry)
  }
  return result
}

import {manifest} from './manifest.mjs'
export function weeklyLaunches(data,period){
  const at=Date.parse(data.fetchedAt)
  const reports=manifest(data,at).recent.filter(r=>period.includes(r.net))
  const results=['Success','Partial Failure','Failure'].map(status=>({
    status,count:reports.filter(r=>r.status===status).length
  }))
  return {reports,results}
}
