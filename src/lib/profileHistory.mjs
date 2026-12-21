import {fiscalBridge,growth} from './fiscal.mjs'

// Preserve gaps inside the last eight fiscal slots, including across year boundaries.
export function profileHistory(entry){
  const {cik,ticker,quarters}=entry
  const bySlot=new Map()
  for(const r of quarters){
    const key=r.year*4+r.quarter-1
    if(r.cik!==cik||bySlot.has(key)||!Number.isInteger(r.year)||![1,2,3,4].includes(r.quarter))
      throw Error('Invalid fiscal series '+ticker)
    bySlot.set(key,r)
  }
  if(!bySlot.size)throw Error('Missing fiscal series '+ticker)
  const newest=Math.max(...bySlot.keys())
  const periods=Array.from({length:8},(_,i)=>{
    const slot=newest-i
    const row=bySlot.get(slot)
    const sources=new Map()
    if(row)for(const cells of Object.values(row.sources)){
      for(const cell of cells)sources.set(cell.accession,cell)
    }
    return {year:Math.floor(slot/4),quarter:slot%4+1,row,
      growth:row?growth(quarters,row):null,filings:[...sources.values()].sort((a,b)=>b.filed.localeCompare(a.filed))}
  })
  const window=periods.flatMap(p=>p.row?[p.row]:[])
  const annual=fiscalBridge(window,[entry])?.rows[0]??null
  return {cik,ticker,periods,annual}
}

export function profileCSV({cik,ticker,periods,annual}){
  const rows=[['ticker','cik','fiscalYear','period','start','end','currency','revenue','operatingIncome',
    'operatingCashFlow','closingCash','checked','accessions','secFilings']]
  for(const {year,quarter,row,filings} of periods){
    rows.push([ticker,cik,year,'Q'+quarter,row?.start,row?.end,'USD',row?.revenue,row?.income,
      row?.operatingCash,row?.cash,row?.checked,filings.map(f=>f.accession).join(' | '),filings.map(f=>f.url).join(' | ')])
  }
  if(annual){
    for(const [label,sales,cash] of [['10-K',annual.revenue,annual.operatingCash],
      ['Four quarters',annual.sales,annual.flow],['Annual minus quarters',annual.salesGap,annual.cashGap]]){
      rows.push([ticker,cik,annual.year,label,annual.start,annual.end,'USD',sales,null,cash,null,null,null,annual.source])
    }
  }
  return rows.map(row=>row.map(v=>v==null?'':String(v)).join(',')).join('\r\n')
}
