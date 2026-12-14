const outcomes = new Map([
  ['Success','Success'], ['Launch Successful','Success'], ['Failure','Failure'],
  ['Launch Failure','Failure'], ['Partial Failure','Partial Failure'],
  ['Launch was a Partial Failure','Partial Failure']
])
const pending = ['In Flight','Launch in Flight','Awaiting Result','Pending']
const scheduled = ['Go','TBD','TBC']
const stopped = ['Hold','Postponed','Cancelled','Canceled']
const priority = r => outcomes.has(r.status) ? 3 : pending.includes(r.status) ? 2 :
  [...scheduled,...stopped].includes(r.status) ? 1 : 0

export function dateLabel({net, precision}) {
  if (!Number.isFinite(Date.parse(net))) return 'Unknown date'
  if (/^Quarter [1-4]$/.test(precision)) return net.slice(0,4)+' Q'+precision.at(-1)
  const length = {Year:4,Month:7,Day:10,Hour:13,Minute:16,Second:19}[precision]
  return length ? net.slice(0,length).replace('T',' ') + (length===13?'h':'') :
    precision ? net.slice(0,4)+' · '+precision : net.slice(0,10)+' (precision unknown)'
}

export function manifest(data, now) {
  const asOf = Date.parse(data.fetchedAt)
  const stale = !(now >= asOf && now-asOf < 86400000)
  const groups = new Map()
  for (const r of [...data.upcoming,...data.recent]) {
    if (!r.id) continue
    if (!groups.has(r.id)) groups.set(r.id,[])
    groups.get(r.id).push(r)
  }
  const rows = []
  for (const group of groups.values()) {
    const stamp = r => Date.parse(r.updatedAt) || 0
    group.sort((a,b)=>priority(b)-priority(a)||stamp(b)-stamp(a))
    const [r] = group
    const terminal = outcomes.get(r.status)
    const conflict = group.some(x=>terminal ? outcomes.has(x.status) && (outcomes.get(x.status)!==terminal ||
      (stamp(x)===stamp(r) && x.net!==r.net)) :
      priority(x)===priority(r) && stamp(x)===stamp(r) && (x.net!==r.net || x.status!==r.status))
    const date = Date.parse(r.net)
    const valid = Number.isFinite(date) && /^\d{4}-\d{2}-\d{2}T/.test(r.net) &&
      new Date(date).toISOString().slice(0,10)===r.net.slice(0,10)
    let state = 'Uncertain'
    if (conflict) state='Conflicting reports'
    else if (pending.includes(r.status)) state='Pending'
    else if (stopped.includes(r.status)) state=r.status
    else if (valid && [undefined,'Day','Hour','Minute','Second'].includes(r.precision)) {
      if (terminal && date<=asOf) state='Reported outcome'
      if (scheduled.includes(r.status)) state=date>now?'Scheduled':'Awaiting update'
    }
    rows.push({...r,orbit:!r.orbit || r.orbit==='N/A'?'Unknown':r.orbit,state,label:dateLabel(r),status:terminal||r.status})
  }
  rows.sort((a,b)=>String(a.net).localeCompare(String(b.net)))
  return {stale, scheduled:rows.filter(r=>r.state==='Scheduled'),
    recent:rows.filter(r=>r.state==='Reported outcome').reverse(),
    other:rows.filter(r=>!['Scheduled','Reported outcome'].includes(r.state))}
}
