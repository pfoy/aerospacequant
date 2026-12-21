export const groups={starlink:'Starlink',oneweb:'OneWeb',kuiper:'Amazon Leo (Kuiper)'}
export const groupSeries=(history,key)=>Object.values(history.groups)
  .filter(s=>s.group===key).sort((a,b)=>Date.parse(a.checked)-Date.parse(b.checked))

export function groupDifference(previous,current){
  if(!current)return 'No sample'
  if(!previous)return 'First check'
  if(previous.group!==current.group || Date.parse(previous.checked)>=Date.parse(current.checked))
    return 'No comparable pair'
  const delta=current.count-previous.count
  const membership=delta ? (delta>0?'+':'')+delta+' IDs' :
    previous.digest===current.digest?'Same catalog IDs':'Same count, different IDs'
  const stale=previous.olderThan48h===current.olderThan48h ?
    'unchanged count over 48 hours old' : 'over 48 hours old went from '+previous.olderThan48h+' to '+current.olderThan48h
  return membership+' · '+stale
}

export function orbitView(history){
  const records={},dates={}
  const times=Object.keys(history.stations)
  for(const [stamp,rows] of Object.entries(history.stations).sort()){
    for(const id of ['25544','48274']){
      const r=rows[id]
      dates[id+' at '+(r?.epoch||stamp)]=stamp
      if(r)records[id+' at '+r.epoch]=r.perigeeKm+' × '+r.apogeeKm+' km'
      else records[id+' at '+stamp]='Missing from station sample'
    }
  }
  for(const key of Object.keys(groups)){
    const latest=groupSeries(history,key).at(-1)
    if(!latest)continue
    times.push(latest.checked)
    dates[groups[key]]=latest.checked
    records[groups[key]]=latest.count+' catalog IDs · '+latest.olderThan48h+' over 48 hours old · ID set '+latest.digest.slice(0,12)
  }
  return {dates,evidence:Object.fromEntries(Object.keys(records).map(k=>[k,k.includes(' at ')?'#station-history':'#operator-groups'])),vintage:times.sort((a,b)=>Date.parse(a)-Date.parse(b)).at(-1),records}
}

export function orbitDays(history,span){
  if(![7,30,90].includes(span))throw Error('Unsupported orbit window')
  const rows=[
    ...Object.entries(history.stations).map(([at,stations])=>({at,stations})),
    ...Object.values(history.groups).map(s=>({at:s.checked,group:s.group,sample:s}))
  ].sort((a,b)=>Date.parse(a.at)-Date.parse(b.at))
  const utc=at=>new Date(at).toISOString().slice(0,10)
  const end=Date.parse(utc(rows.at(-1).at))
  const days=Array.from({length:span},(_,i)=>({date:utc(end-(span-1-i)*86400000),groups:{}}))
  const index=new Map(days.map(d=>[d.date,d]))
  for(const r of rows){
    const day=index.get(utc(r.at))
    if(!day)continue
    if(r.stations){
      day.at=r.at
      day.stations=Object.fromEntries(Object.entries(r.stations).map(([id,s])=>{
        const epoch=Date.parse(/Z|[+-]\d\d:\d\d$/.test(s.epoch)?s.epoch:s.epoch+'Z')
        return [id,{...s,stale:Date.parse(r.at)-epoch>172800000}]
      }))
    }else day.groups[r.group]=r.sample
  }
  return days
}

export function orbitSeries(days,key){
  const points=days.map(day=>{
    const station=day.stations?.[key],sample=day.groups[key]
    if(station)return {date:day.date,low:station.perigeeKm,high:station.apogeeKm,stale:station.stale,
      label:station.perigeeKm+' to '+station.apogeeKm+' km'+(station.stale?' · epoch over 48h old':'')}
    if(sample)return {date:day.date,low:sample.count,high:sample.count,stale:sample.olderThan48h>0,
      label:sample.count+' IDs · '+sample.olderThan48h+' over 48h old'}
    return {date:day.date,label:'No sample'}
  })
  const observed=points.filter(p=>p.low!=null)
  return {points,count:observed.length,min:observed.length?Math.min(...observed.map(p=>p.low)):null,
    max:observed.length?Math.max(...observed.map(p=>p.high)):null,
    staleDays:observed.filter(p=>p.stale).length}
}

// A related source group is useful for navigation, never a deployment numerator.
export function regulatoryRecords(orders,history){
  const seen=new Set()
  return orders.map(order=>{
    if(!order.id||seen.has(order.id)||!order.definition||!order.callSign||
       !/^DA-\d\d-\d+$/.test(order.order)||!Number.isSafeInteger(order.satellites)||order.satellites<=0||
       !/^\d{4}-\d{2}-\d{2}$/.test(order.released)||new Date(order.released).toISOString().slice(0,10)!==order.released||
       (order.group!==null&&!Object.hasOwn(groups,order.group)))throw Error('Invalid regulatory record')
    seen.add(order.id)
    const sample=order.group?groupSeries(history,order.group).at(-1):null
    return {...order,url:'https://docs.fcc.gov/public/attachments/'+order.order+'A1.pdf',
      related:sample?{label:groups[order.group],checked:sample.checked}:null,
      observed:null,ratio:null}
  })
}
