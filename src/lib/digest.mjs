import {difference,savedPath,scopedView} from './saved.mjs'
import {compare} from './annual.mjs'
import {fiscalSelection,fiscalPair} from './fiscal.mjs'
import {selection} from './contract-share.mjs'

export function annualView(book,params,path){
  const {sample,months}=compare(book,params)
  if(!months.length)return null
  return {path,vintage:book.observed,stop:book.stop,failed:!!book.failedAt,
    evidence:Object.fromEntries(sample.map(r=>[r.id,r.url])),
    records:Object.fromEntries(sample.map(r=>[r.id,
      [r.net.slice(0,10),r.provider,r.country,r.vehicle,r.site,r.status].join(' · ')]))}
}

// Only fetch fixed public datasets. Query strings, labels and baselines stay on device.
export function resolver(targets,fetchJSON){
  const sources=new Map()
  return async raw=>{
    const path=savedPath(raw)
    if(!path||!targets.has(path.split('?')[0]))return null
    const url=new URL(path,'https://aerospacequant.com')
    const key=url.pathname.split('/').at(-2)
    const source=key==='contracts'&&url.search?'spending':key
    if(!sources.has(source))sources.set(source,fetchJSON('/comparisons/'+source+'.json'))
    const data=await sources.get(source)
    if(/^\d{4}$/.test(key))return annualView(data,url.searchParams,path)
    if(source==='spending')return selection(data,url.search)?.view??null
    if(key==='financials'&&url.search){
      const params=fiscalSelection(data.rows,url.search)
      return params?fiscalPair(data.rows,params).view:null
    }
    const view=scopedView(data.snapshot,url)
    return view.path===path?{...view,dates:data.snapshot.dates}:null
  }
}

const missing=v=>v==null||/Outside sample|Missing from station sample|No data|No period|Unavailable/.test(String(v))
export function review(before,now){
  const path=before.path
  if(!now||!Number.isFinite(Date.parse(now.vintage))||Date.parse(now.vintage)<Date.parse(before.vintage))
    return [{group:'Gap',kind:'Release unavailable',id:path,old:before.vintage,current:null,href:path}]
  if(before.scope!==now.scope)return [{group:'Scope changed',kind:'Comparison basis',id:path,old:before.scope,current:now.scope,href:path}]
  return difference(before,now).map(row=>{
    const group=missing(row.current)?'Gap':
      row.old===undefined||missing(row.old)?'New coverage':'Updated record'
    const source=now.evidence?.[row.id]
    const href=source?.startsWith('#')?path.split('#')[0]+source:
      source?.startsWith('https://ll.thespacedevs.com/')?source:path
    const release=now.dates?.[row.id]??now.transitions?.[row.id]?.at(-1)?.at??now.vintage
    return {...row,group,href,release}
  })
}

const alertKey='aerospacequant:alerts:1'
export function preferences(storage){
  const prefs=JSON.parse(storage.getItem(alertKey)??'{"enabled":false,"muted":[],"seen":[],"acknowledged":[]}')
  if(typeof prefs?.enabled!=='boolean'||!['muted','seen','acknowledged'].every(k=>Array.isArray(prefs[k])&&prefs[k].every(v=>typeof v==='string')))throw Error('Unreadable alert settings')
  return prefs
}
export function preference(storage,action,value){
  const p=preferences(storage)
  if(action==='enabled')p.enabled=value===true
  else if(action==='muted'&&savedPath(value))p.muted=p.muted.includes(value)?p.muted.filter(s=>s!==value):[...p.muted,value]
  else if(['seen','acknowledged'].includes(action)&&typeof value==='string')p[action]=[...new Set([...p[action],value])]
  else throw Error('Unsupported alert choice')
  const payload=JSON.stringify(p)
  storage.setItem(alertKey,payload)
  if(storage.getItem(alertKey)!==payload)throw Error('Unable to verify alert preference')
  return p
}

export function preview(prefs,entry,current,rows,clock=Date.now()){
  if(!prefs.enabled||prefs.muted.includes(entry.path)||!current||current.failed)return null
  for(const row of rows){
    if(!['Updated record','New coverage'].includes(row.group)||missing(row.current)||
      /Missing|Unknown date|after gap|No sample/.test(String(row.current))||!row.href)continue
    const release=row.release||current.vintage
    const age=clock-Date.parse(release)
    if(!Number.isFinite(age)||age<0||age>=86400000||!(Date.parse(release)>Date.parse(entry.vintage)))continue
    const id=JSON.stringify([entry.path,release,row.kind,row.id])
    if(!prefs.seen.includes(id)&&!prefs.acknowledged.includes(id))return {...row,idKey:id,release}
  }
  return null
}

export function recent(rows,clock=Date.now()){
  const start=Date.parse(new Date(clock).toISOString().slice(0,10))-6*86400000
  return rows.filter(r=>r.href&&Date.parse(r.release)>=start&&Date.parse(r.release)<=clock)
}
