// The reported 10-K amount is authoritative for the year. Keep quarter residuals visible.
export function fiscalBridge(ledger,companies){
  const years=[...new Set(ledger.map(r=>r.year))].sort((a,b)=>b-a)
  for(const year of years){
    const rows=[]
    for(const c of companies){
      const quarters=ledger.filter(r=>r.ticker===c.ticker&&r.cik===c.cik&&r.year===year).sort((a,b)=>a.quarter-b.quarter)
      if(quarters.length!==4 || quarters.some((q,i)=>q.quarter!==i+1))break
      const last=quarters[3]
      const annual=last.sources.revenue.at(-1),cash=last.sources.operatingCash.at(-1)
      if(!annual||!cash||!['10-K','10-K/A'].includes(annual.form)||annual.accession!==cash.accession||
        annual.start!==cash.start||annual.end!==cash.end||annual.start!==quarters[0].start||annual.end!==last.end)break
      const sum=k=>quarters.every(q=>Number.isSafeInteger(q[k]))?quarters.reduce((n,q)=>n+q[k],0):null
      const sales=sum('revenue'),flow=sum('operatingCash')
      rows.push({ticker:c.ticker,year,start:annual.start,end:annual.end,revenue:annual.amount,
        sales,salesGap:sales===null?null:annual.amount-sales,operatingCash:cash.amount,
        flow,cashGap:flow===null?null:cash.amount-flow,source:annual.url})
    }
    if(rows.length===companies.length)return {year,rows}
  }
  return null
}
