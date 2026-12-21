// Offline only. A caller supplies already partitioned synthetic visits.
// No timestamps, selectors, identifiers or input payloads in the event vocabulary.
const vocabulary=new Set(['select','render','invalid','source','download','storage','confirmed','reopen'])
function requireShape(item,keys){
  if(!item||Object.getPrototypeOf(item)!==Object.prototype||Object.keys(item).sort().join()!==keys)
    throw Error('Unexpected fixture fields')
}

export function simulate(profiles,cutoff){
  if(!Number.isSafeInteger(cutoff)||cutoff<0)throw Error('Use an exclusive UTC day index')
  const totals={visits:0,starts:0,completed:0,sources:0,downloads:0,available:0,saved:0,
    initial:0,partial:0,gaps:0,mature:0,reopened:0}
  for(const profile of new Set(profiles)){
    requireShape(profile,'observed,role,visits')
    if(profile.role!=='fixture')continue
    const observed=new Set(profile.observed)
    const saves=[],opens=new Set()
    for(const visit of new Set(profile.visits)){
      requireShape(visit,'day,events')
      if(!Number.isSafeInteger(visit.day)||visit.day<0||!Array.isArray(visit.events))throw Error('Invalid fixture')
      if(visit.day>=cutoff)continue
      const flags=new Set(['visits'])
      let active=false,ready=false,writable=false
      for(const event of visit.events){
        if(!vocabulary.has(event))throw Error('Unknown event')
        if(event==='reopen')opens.add(visit.day)
        if(event==='select'){active=true;ready=false;flags.add('starts')}
        if(event==='invalid'){active=false;ready=false}
        if(event==='storage')writable=true
        if(event==='render'&&active){ready=true;flags.add('completed')}
        if(!ready)continue
        if(writable)flags.add('available')
        if(event==='source')flags.add('sources')
        if(event==='download')flags.add('downloads')
        if(event==='confirmed'&&writable)flags.add('saved')
      }
      for(const key of flags)totals[key]++
      if(flags.has('saved'))saves.push(visit.day)
    }
    if(!saves.length)continue
    totals.initial++
    const first=Math.min(...saves)
    if(first+8>cutoff){totals.partial++;continue}
    if(!Array.from({length:8},(_,offset)=>observed.has(first+offset)).every(Boolean)){
      totals.gaps++
      continue
    }
    totals.mature++
    if(opens.has(first+7))totals.reopened++
  }
  return totals
}

export function rates(t){
  const ratio=(n,d)=>d?n/d:null
  return {completion:ratio(t.completed,t.starts),inspection:ratio(t.sources,t.completed),
    exportIntent:ratio(t.downloads,t.completed),exportCompletion:null,
    storageCoverage:ratio(t.available,t.completed),saving:ratio(t.saved,t.available),
    daySeven:ratio(t.reopened,t.mature)}
}
