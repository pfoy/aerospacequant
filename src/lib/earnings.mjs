const validDate=d=>typeof d==='string' && /^\d{4}-\d{2}-\d{2}$/.test(d) &&
  Number.isFinite(Date.parse(d)) && new Date(d).toISOString().slice(0,10)===d

// Count only explicit release evidence. EDGAR dates belong to the separate filing history.
export function calendar(directory,{reviewed,events}){
  if(!validDate(reviewed)) throw Error('Invalid calendar review date')
  const companies=new Map(directory.map(e=>[e.cik,e]))
  const groups=new Map()
  for(const event of [...events].sort((a,b)=>a.published.localeCompare(b.published))){
    const {cik,year,quarter,end,status,published,date,url}=event
    const issuer=companies.get(cik)
    if(!issuer||![end,published,date].every(validDate)||!Number.isInteger(year)||
      ![1,2,3,4].includes(quarter)||published>reviewed||date<=end||
      !['confirmed','estimated','reported'].includes(status)||
      (status==='reported'?published!==date:published>date)||
      typeof url!=='string'||!url.startsWith('https://')||!new URL(url).hostname)
      throw Error('Invalid earnings notice '+cik+' '+end)
    const key=cik+'/'+end
    const row=issuer.quarters.find(r=>r.end===end)
    const same=(r)=>r.year===year&&r.quarter===quarter
    if((row&&!same(row))||issuer.quarters.some(r=>same(r)&&r.end!==end))
      throw Error('Fiscal period mismatch '+key)
    const group=groups.get(key)??{issuer,year,quarter,end,row,history:[]}
    const prior=group.history.at(-1)
    if(!same(group)||prior?.published===published||prior?.status==='reported'||
      prior?.status==='confirmed'&&status==='estimated'||
      [...groups.values()].some(g=>g.issuer===issuer&&same(g)&&g.end!==end))
      throw Error('Ambiguous earnings revision '+key)
    group.history.push(event)
    groups.set(key,group)
  }
  const notices=[...groups.values()].map(g=>({...g,current:g.history.at(-1),filings:g.row?periodFilings(g.row):[]}))
  const reported=notices.filter(g=>g.current.status==='reported').sort((a,b)=>b.current.date.localeCompare(a.current.date))
  const pending=notices.filter(g=>g.current.status!=='reported'&&!g.row).sort((a,b)=>a.current.date.localeCompare(b.current.date))
  const upcoming=pending.filter(g=>g.current.date>=reviewed)
  const latest=directory.map(issuer=>{
    const row=issuer.latest
    const release=reported.find(g=>g.issuer===issuer&&g.end===row.end)
    return {issuer,row,release,next:upcoming.filter(g=>g.issuer===issuer),
      filings:periodFilings(row)}
  })
  const amendments=directory.flatMap(issuer=>issuer.quarters.map(row=>({issuer,row,filings:periodFilings(row)})))
    .filter(g=>g.filings.some(f=>f.form.endsWith('/A')))
  return {reviewed,notices,reported,latest,upcoming,amendments,overdue:pending.filter(g=>g.current.date<reviewed)}
}

function periodFilings(row){
  const filings=new Map()
  for(const cells of Object.values(row.sources)){
    for(const f of cells)if(!f.subtract&&f.end===row.end)filings.set(f.accession,f)
  }
  return [...filings.values()].sort((a,b)=>a.filed.localeCompare(b.filed))
}

export function earningsCSV({reviewed,notices,latest,amendments}){
  const rows=[['reviewed','ticker','CIK','fiscalYear','quarter','periodEnd','record','published','releaseDate',
    'source','accession','revenueUSD','operatingCashUSD']]
  for(const {issuer,year,quarter,end,history} of notices){
    for(const e of history)rows.push([reviewed,issuer.ticker,issuer.cik,year,quarter,end,e.status,e.published,e.date,e.url])
  }
  const filed=new Map()
  for(const group of [...latest,...amendments,...notices]){
    if(group.row)filed.set(group.issuer.cik+'/'+group.row.end,group)
  }
  for(const {issuer,row,filings} of filed.values()){
    for(const f of filings){
      rows.push([reviewed,issuer.ticker,issuer.cik,row.year,row.quarter,row.end,f.form,f.filed,null,f.url,f.accession])
    }
  }
  for(const {issuer,row,next} of latest){
    rows.push([reviewed,issuer.ticker,issuer.cik,row.year,row.quarter,row.end,'latest ledger',null,null,
      'https://aerospacequant.com/defense/financials/#'+issuer.ticker+row.end,null,row.revenue,row.operatingCash])
    if(!next.length)rows.push([reviewed,issuer.ticker,issuer.cik,null,null,null,'no next date recorded'])
  }
  return rows.map(row=>rows[0].map((_,i)=>'"'+String(row[i]??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
}
