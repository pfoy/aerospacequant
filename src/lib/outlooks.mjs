const date=s=>/^\d{4}-\d{2}-\d{2}$/.test(s)&&new Date(s).toISOString().slice(0,10)===s
export function midpoint(r){return (r.low+r.high)/2}

export function timeline(rows){
  const priorByIssuer=new Map()
  return [...rows].sort((a,b)=>a.disclosed.localeCompare(b.disclosed)||a.issuer.localeCompare(b.issuer)).map(entry=>{
    if(!date(entry.disclosed)||!date(entry.end)||entry.end>=entry.disclosed ||
      !entry.scope||!entry.measure||!entry.issuer||!Number.isInteger(entry.year)||
      !Number.isFinite(entry.low)||!Number.isFinite(entry.high)||entry.low>entry.high||
      !entry.backlogBasis || (entry.backlog!==null && !Number.isFinite(entry.backlog))||
      !entry.url.startsWith('https://'))throw Error('Invalid outlook disclosure')
    const prior=priorByIssuer.get(entry.issuer)
    if(prior?.disclosed===entry.disclosed)throw Error('Duplicate issuer disclosure')
    priorByIssuer.set(entry.issuer,entry)
    const comparable=prior && ['year','scope','measure'].every(k=>prior[k]===entry[k])
    const delta=comparable?midpoint(entry)-midpoint(prior):null
    const sameBacklog=prior && prior.backlogBasis===entry.backlogBasis && prior.scope===entry.scope &&
      prior.end<entry.end && prior.backlog!=null && entry.backlog!=null
    const backlogDelta=sameBacklog?Number((entry.backlog-prior.backlog).toFixed(6)):null
    return {entry,prior,delta,backlogDelta}
  })
}

export function outlookRecord(r){
  const next=r.nextQuarter?' · next quarter '+r.nextQuarter.join(' to '):''
  return 'FY'+r.year+' '+r.scope+' '+r.measure+' · USD m '+r.low+' to '+r.high+
    next+' · '+r.backlogBasis+' '+(r.backlog??'Missing')+' at '+r.end
}
