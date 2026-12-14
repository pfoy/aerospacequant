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
  const records={}
  const times=Object.keys(history.stations)
  for(const [stamp,rows] of Object.entries(history.stations).sort()){
    for(const id of ['25544','48274']){
      const r=rows[id]
      if(r)records[id+' at '+r.epoch]=r.perigeeKm+' × '+r.apogeeKm+' km'
      else records[id+' at '+stamp]='Missing from station sample'
    }
  }
  for(const key of Object.keys(groups)){
    const latest=groupSeries(history,key).at(-1)
    if(!latest)continue
    times.push(latest.checked)
    records[groups[key]]=latest.count+' catalog IDs · '+latest.olderThan48h+' over 48 hours old · ID set '+latest.digest.slice(0,12)
  }
  return {evidence:Object.fromEntries(Object.keys(records).map(k=>[k,k.includes(' at ')?'#station-history':'#operator-groups'])),vintage:times.sort((a,b)=>Date.parse(a)-Date.parse(b)).at(-1),records}
}
