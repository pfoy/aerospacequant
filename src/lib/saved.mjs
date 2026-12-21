const key='aerospacequant:comparisons:1'
export function read(storage){
  const entries=JSON.parse(storage.getItem(key)||'[]')
  if(!Array.isArray(entries))throw Error('Unsupported saved format')
  return entries.filter(v=>typeof v?.path==='string' && /^\/(launches\/(\d{4}\/)?|defense\/(financials|contracts)\/|satellites\/)([?#].*)?$/.test(v.path)
    &&typeof v.vintage==='string' && v.records && typeof v.records==='object')
}
export function save(storage,view,remove=false){
  const next=read(storage).filter(v=>v.path!==view.path)
  if(!remove)next.unshift(view)
  storage.setItem(key,JSON.stringify(next))
}
export function difference(before,now){
  const changes=[]
  for(const id of new Set([...Object.keys(before.records),...Object.keys(now.records)])){
    const a=before.records[id],b=now.records[id]
    const updates=now.transitions?.[id]?.filter(e=>Date.parse(e.at)>Date.parse(before.vintage) &&
      Date.parse(e.at)<=Date.parse(now.vintage))
    if(a!==undefined && b!==undefined && updates?.length){
      const trail=updates.map(e=>e.at.slice(0,19).replace('T',' ')+' UTC · '+e.kind+' · '+e.report)
      changes.push({id,kind:'Schedule history',old:a,current:trail.join(' → ')})
      continue
    }
    if(a===b)continue
    let kind=a===undefined?'New to view':b===undefined?'Left view':'Revised'
    if(/^\w+ outlook \d{4}-\d{2}-\d{2}$/.test(id)){
      if(a===undefined)kind=id.slice(-10)>before.vintage.slice(0,10)?'New disclosure':'Newly covered disclosure'
      else if(b!==undefined)kind='Updated disclosure record'
    }
    if(before.stop && now.stop){
      // Both years expand by the same number of months.
      const lastMonth=Number(before.stop.slice(5,7))||1
      if(a===undefined)kind=lastMonth!==1 && Number(String(b).slice(5,7))>=lastMonth ?
        'Newly covered month':'Added to a previously covered period'
      else kind=b===undefined?'Removed or reclassified':'Source revision'
    }
    changes.push({id,kind,old:a,current:b})
  }
  return changes
}

// Resolve anchors against the rendered evidence map, so an issuer or mission
// bookmark tracks only its own figures. Ignore tracking query parameters.
export function scopedView(data,location){
  const {pathname,hash}=location
  const entries=Object.entries(data.records)
  const evidence=data.evidence||{}
  let focus='',selected=entries
  if(hash && pathname==='/defense/financials/'){
    const exact=entries.filter(([key])=>evidence[key]===hash)
    const issuer=entries.filter(([key])=>key.split(' ')[0]===hash.slice(1))
    if(exact.length || issuer.length){
      selected=exact.length?exact:issuer
      focus=hash
    }
  }else if(hash && pathname==='/launches/' && hash.startsWith('#mission-')){
    const mission=entries.filter(([key])=>evidence[key]===hash)
    if(mission.length){selected=mission;focus=hash}
  }
  let suffix=''
  if(pathname==='/launches/'&&!focus&&data.missions){
    const params=new URLSearchParams(location.search)
    const clean=new URLSearchParams()
    for(const k of ['mission','provider','precision']){
      const value=params.get(k)?.trim()
      if(value)clean.set(k,value)
    }
    selected=entries.filter(([id])=>{
      const m=data.missions[id]
      return (!clean.has('provider')||clean.get('provider')===m.provider)&&
        (!clean.has('precision')||m.precision.includes(clean.get('precision')))&&
        m.name.toLowerCase().includes((clean.get('mission')||'').toLowerCase())
    })
    if(clean.size)suffix='?'+clean
  }
  const {dates,missions,...view}=data
  const vintage=dates?selected.map(([id])=>dates[id]).filter(Boolean).sort().at(-1)??data.vintage:data.vintage
  return {...view,vintage,path:pathname+suffix+focus,records:Object.fromEntries(selected),focus}
}
