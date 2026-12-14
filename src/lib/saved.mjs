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
    if(a===b)continue
    let kind=a===undefined?'New to view':b===undefined?'Left view':'Revised'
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
