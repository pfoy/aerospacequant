import issuers from '../data/issuers.json' with {type:'json'}

export const legacyKey='aerospacequant:comparisons:1'
export const watchKey='aerospacequant:comparisons:2'
const cleanName=s=>typeof s==='string'&&s.trim().length>0&&s.trim().length<=80&&!/[\x00-\x1f]/.test(s)
const issuer=t=>Object.hasOwn(issuers.companies,t)
const allowed={
  '/launches/':['mission','provider','precision'],
  '/defense/financials/':['left','right','fyA','fyB','metric'],
  '/defense/contracts/':['uei','agency'],
  '/satellites/':[]
}
const annualKeys=['provider','country','vehicle','site','family','month','by','exclude']

export function savedPath(raw){
  if(typeof raw!=='string'||!raw.startsWith('/')||/[\\\x00-\x1f]/.test(raw)||raw.startsWith('//'))return null
  const {pathname,searchParams:p,hash}=new URL(raw,'https://aerospacequant.com')
  if(pathname!==raw.split(/[?#]/)[0])return null
  const keys=/^\/launches\/20\d\d\/$/.test(pathname)?annualKeys:allowed[pathname]
  if(!keys)return null
  if(hash){
    if(p.size)return null
    if(pathname==='/launches/')return /^#mission-[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(hash)?pathname+hash:null
    if(pathname!=='/defense/financials/')return null
    const m=hash.match(/^#(outlook-)?([A-Z]+)(\d{4}-\d{2}-\d{2})?$/)
    if(!m||!issuer(m[2])||m[1]&&m[3])return null
    if(m[3]&&(!Number.isFinite(Date.parse(m[3]))||new Date(m[3]).toISOString().slice(0,10)!==m[3]))return null
    return pathname+hash
  }
  const normalized=new URLSearchParams()
  for(const key of keys){
    if(!p.has(key))continue
    const value=p.get(key)
    if(!value||p.getAll(key).length!==1||/[\x00-\x1f]/.test(value))return null
    normalized.set(key,value)
  }
  if(normalized.size!==p.size)return null
  if(keys===annualKeys&&((p.has('month')&&!/^(0[1-9]|1[0-2])$/.test(p.get('month')))||
     (p.has('exclude')&&p.get('exclude')!=='1')||(p.has('by')&&!annualKeys.slice(0,4).includes(p.get('by')))))return null
  if(pathname==='/defense/contracts/'&&p.size>1)return null
  if(pathname==='/defense/financials/'&&p.size&&
     (p.size!==5||!issuer(p.get('left'))||!issuer(p.get('right'))||p.get('left')===p.get('right')||
      !['fyA','fyB'].every(k=>/^20\d\d$/.test(p.get(k)))||
      !['revenue','income','operatingCash','cash','growth','margin'].includes(p.get('metric'))))return null
  return pathname+(normalized.size?'?'+normalized:'')
}

function validView(v){
  return savedPath(v?.path)&&typeof v.vintage==='string'&&v.records&&
    typeof v.records==='object'&&!Array.isArray(v.records)&&(v.name===undefined||cleanName(v.name))
}

function validate(state){
  if(state?.version!==2||!Array.isArray(state.lists)||!state.lists.length)throw Error('Unsupported watchlist format')
  const names=new Set(),paths=new Set()
  for(const list of state.lists){
    if(!cleanName(list.name)||!Array.isArray(list.views)||names.has(list.name.toLowerCase()))throw Error('Invalid watchlist')
    names.add(list.name.toLowerCase())
    for(const entry of list.views){
      if(!validView(entry)||savedPath(entry.path)!==entry.path||paths.has(entry.path))throw Error('Invalid saved view')
      paths.add(entry.path)
    }
  }
  return state
}

function write(storage,state,expected){
  const value=JSON.stringify(validate(state))
  if(storage.getItem(watchKey)!==expected)throw Error('Watchlists changed in another tab')
  storage.setItem(watchKey,value)
  // Compare the entire serialization, including all baseline records, identities and order.
  if(storage.getItem(watchKey)!==value)throw Error('Could not verify watchlists')
  return state
}

export function watchlists(storage){
  const current=storage.getItem(watchKey)
  if(current!=null)return validate(JSON.parse(current))
  const raw=storage.getItem(legacyKey)
  const entries=raw==null?[]:JSON.parse(raw)
  if(!Array.isArray(entries))throw Error('Unsupported saved format')
  const views=entries.filter(validView).map(v=>({...v,path:savedPath(v.path)}))
  const state=validate({version:2,lists:[{name:'My comparisons',views}]})
  if(raw==null||!views.length)return state
  // Leave the original bytes intact, even after a successful upgrade.
  try{
    // Verify a separate staging key before making v2 the active copy.
    const staging=watchKey+':migration'
    const encoded=JSON.stringify(state)
    storage.setItem(staging,encoded)
    if(storage.getItem(staging)!==encoded)throw Error('Could not verify watchlists')
    storage.removeItem?.(staging)
    if(storage.getItem(legacyKey)!==raw)throw Error('Original saved views changed')
    return write(storage,state,current)
  }
  catch(error){
    if(storage.getItem(watchKey)==null&&storage.getItem(legacyKey)===raw&&
       error.message!=='Could not verify watchlists')return state
    throw error
  }
}
export const read=storage=>watchlists(storage).lists.flatMap(l=>l.views)

export function editLists(storage,operation){
  const state=watchlists(storage)
  const expected=storage.getItem(watchKey)
  if(expected!=null&&JSON.stringify(state)!==expected)throw Error('Watchlists changed in another tab')
  const {type,list,path,value}=operation
  const target=state.lists.find(l=>l.name===list)
  const view=target?.views.find(v=>v.path===path)
  if(['add','rename','label'].includes(type)&&!cleanName(value))throw Error('Enter a name of 1 to 80 characters')
  if(type==='add')state.lists.push({name:value.trim(),views:[]})
  else if(!target)throw Error('Watchlist no longer exists')
  else if(type==='rename')target.name=value.trim()
  else if(type==='delete'){
    if(target.views.length||state.lists.length===1)throw Error('Move saved views before deleting a list')
    state.lists.splice(state.lists.indexOf(target),1)
  }else if(type==='up'||type==='down'){
    const items=path?target.views:state.lists
    const i=items.indexOf(path?view:target),j=i+(type==='up'?-1:1)
    if(i<0||j<0||j>=items.length)throw Error('Invalid position')
    ;[items[i],items[j]]=[items[j],items[i]]
  }else if(!view)throw Error('Saved view no longer exists')
  else if(type==='label')view.name=value.trim()
  else if(type==='move'){
    const dest=state.lists.find(l=>l.name===value)
    if(!dest||dest===target)throw Error('Choose a different list')
    target.views.splice(target.views.indexOf(view),1)
    dest.views.push(view)
  }else if(type==='remove')target.views.splice(target.views.indexOf(view),1)
  else throw Error('Unsupported edit')
  return write(storage,state,expected)
}

export function save(storage,view,remove=false,destination){
  const state=watchlists(storage)
  const expected=storage.getItem(watchKey)
  if(expected!=null&&JSON.stringify(state)!==expected)throw Error('Watchlists changed in another tab')
  const path=savedPath(view.path)
  if(!path)throw Error('Invalid comparison link')
  const owner=state.lists.find(l=>l.views.some(v=>v.path===path))
  const list=owner||(destination?state.lists.find(l=>l.name===destination):state.lists[0])
  if(!list)throw Error('Watchlist no longer exists')
  const i=list.views.findIndex(v=>v.path===path)
  if(remove){
    if(i>=0)list.views.splice(i,1)
  }else if(i>=0)list.views[i]={...view,path,name:list.views[i].name}
  else list.views.unshift({...view,path})
  return write(storage,state,expected)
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

// Export comparison baselines only. Alert state and browser settings never travel.
export function portable(storage){
  return JSON.stringify(watchlists(storage))
}
export function restore(storage,text,targets){
  const incoming=validate(JSON.parse(text))
  const fields=(obj,allowed)=>Object.keys(obj).every(k=>allowed.includes(k))
  if(!fields(incoming,['lists','version']))throw Error('Unknown file fields')
  for(const list of incoming.lists){
    if(!fields(list,['name','views']))throw Error('Unknown list fields')
    for(const entry of list.views){
      if(!fields(entry,['name','scope','path','stop','focus','vintage','records','dates','failed'])||
        !targets.has(entry.path.split('?')[0])||!Number.isFinite(Date.parse(entry.vintage))||
        entry.focus&&entry.focus!==new URL(entry.path,'https://aerospacequant.com').hash||
        entry.scope!=null&&typeof entry.scope!=='string'||
        entry.stop!=null&&!Number.isFinite(Date.parse(entry.stop))||
        entry.failed!=null&&typeof entry.failed!=='boolean'||
        entry.dates!=null&&(!entry.dates||Array.isArray(entry.dates)||typeof entry.dates!=='object'||
          !Object.values(entry.dates).every(v=>v==null||typeof v==='string'&&Number.isFinite(Date.parse(v))))||
        !Object.values(entry.records).every(v=>v===null||Number.isFinite(v)||typeof v==='string'))
        throw Error('Unsupported or invalid comparison')
    }
  }
  const state=watchlists(storage)
  const expected=storage.getItem(watchKey)
  if(expected!=null&&JSON.stringify(state)!==expected)throw Error('Storage changed')
  if(state.lists.length===1&&state.lists[0].name==='My comparisons'&&!state.lists[0].views.length)state.lists=[]
  for(const list of incoming.lists){
    const match=state.lists.find(l=>l.name===list.name)
    if(match)match.views.push(...list.views)
    else state.lists.push(list)
  }
  return write(storage,state,expected)
}
