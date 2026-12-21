export function shift(a,b){
  if(!b)return 'Outside sample'
  if(!a)return 'First report or return after gap'
  if(a.precision!==b.precision)return 'Precision changed'
  if([a,b].some(r=>dateLabel(r)==='Unknown date'))return 'Dates not comparable'
  if(a.net===b.net || Date.parse(a.net)===Date.parse(b.net))return a.status===b.status?'Unchanged':'Status changed'
  const unit={Day:86400,Hour:3600,Minute:60,Second:1}[b.precision]
  const delta=(Date.parse(b.net)-Date.parse(a.net))/1000/unit
  return Number.isInteger(delta)?(delta>0?'+':'')+delta+' '+b.precision.toLowerCase()+(Math.abs(delta)===1?'':'s'):'Dates not comparable'
}

import {dateLabel} from './manifest.mjs'
export function reportText(report){
  if(!report)return 'Outside sample'
  return [dateLabel(report),report.precision||'Unknown precision',report.status].join(' · ')
}
export function scheduleView(history){
  const entries=Object.entries(history)
  return {
    missions:Object.fromEntries(entries.map(([id,m])=>[id,{name:m.name,provider:m.provider||'Unknown',
      precision:[...new Set(m.events.flatMap(e=>e.report?[e.report.precision]:[]))]}])),
    vintage:entries.map(([,m])=>m.events.at(-1).checked).sort().at(-1),
    transitions:Object.fromEntries(entries.map(([id,m])=>[id,m.events.slice(1).map((e,i)=>({
      at:e.first,kind:shift(m.events[i].report,e.report),report:reportText(e.report)
    }))])),
    records:Object.fromEntries(entries.map(([id,m])=>[id,m.name+' · '+reportText(m.events.at(-1).report)])),
    evidence:Object.fromEntries(entries.map(([id])=>[id,'#mission-'+id]))
  }
}
export function observationPair(events){
  const last=events.at(-1)
  if(!last)return null
  const previous=events.at(-2)
  if(previous)return {before:previous.checked,from:previous.report,after:last.first,to:last.report,change:shift(previous.report,last.report)}
  if(last.first===last.checked)return null
  return {before:last.first,from:last.report,after:last.checked,to:last.report,change:'Unchanged'}
}
