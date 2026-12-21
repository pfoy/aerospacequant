import {comparison} from './comparison.mjs'

export const metrics={
  revenue:'Revenue',income:'Operating income',operatingCash:'Operating cash flow',
  cash:'Closing cash',growth:'Revenue growth YoY',margin:'Operating margin'
}
export const margin=r=>r.income!=null&&r.revenue?100*r.income/r.revenue:null
export function previous(ledger,r){
  return ledger.find(p=>p.cik===r.cik&&p.ticker===r.ticker&&p.year===r.year-1&&p.quarter===r.quarter)
}
export function growth(ledger,r){
  const prior=previous(ledger,r)
  return prior?.revenue&&r.revenue!=null?100*(r.revenue/prior.revenue-1):null
}
const percent=metric=>metric==='margin'||metric==='growth'
const escaped=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const amount=n=>n.toLocaleString('en-US',{maximumFractionDigits:2})
const pointValue=(n,metric)=>percent(metric)?n.toFixed(2)+'%':amount(n)

// Keep current and subtracted filing URLs. Older versions stay in the source ledger.
export function fiscalRows(ledger){
  const identities=new Map(),periods=new Set()
  return ledger.map(r=>{
    const key=[r.ticker,r.year,r.quarter].join('/')
    if(periods.has(key)||identities.has(r.ticker)&&identities.get(r.ticker)!==r.cik)
      throw new Error('Ambiguous issuer or quarter '+key)
    identities.set(r.ticker,r.cik)
    periods.add(key)
    const {ticker,cik,year,quarter,start,end,checked,revenue,income,cash,operatingCash}=r
    const sources=Object.fromEntries(Object.entries(r.sources).map(([key,cells])=>[key,
      [...new Set(cells.filter((c,i)=>c.subtract||i===cells.length-1).map(c=>c.url))]]))
    return {ticker,cik,year,quarter,start,end,checked,revenue,income,cash,operatingCash,sources,
      margin:margin(r),growth:growth(ledger,r)}
  })
}

export const yearsFor=(rows,ticker)=>[...new Set(rows.filter(r=>r.ticker===ticker).map(r=>r.year))].sort((a,b)=>b-a)
export function fiscalSelection(rows,search){
  const request=new URLSearchParams(search)
  const symbols=[...new Set(rows.map(r=>r.ticker))]
  const left=request.get('left')||'RKLB',right=request.get('right')||'PL'
  const metric=request.get('metric')||'revenue'
  if(!symbols.includes(left)||!symbols.includes(right)||left===right||!Object.hasOwn(metrics,metric))return null
  const year=(key,ticker)=>request.get(key)||String(yearsFor(rows,ticker)[0])
  const fyA=year('fyA',left),fyB=year('fyB',right)
  if(!yearsFor(rows,left).map(String).includes(fyA)||!yearsFor(rows,right).map(String).includes(fyB))return null
  return {left,right,fyA,fyB,metric}
}

function filings(rows,r,metric){
  if(metric==='margin')return [...new Set([...r.sources.income,...r.sources.revenue])]
  if(metric==='growth')return [...new Set([...r.sources.revenue,...(previous(rows,r)?.sources.revenue||[])])]
  return r.sources[metric]
}

export function fiscalPair(rows,selection){
  const {left,right,fyA,fyB,metric}=selection
  const columns=[[left,fyA],[right,fyB]]
  const points=[1,2,3,4].map(quarter=>columns.map(([ticker,fy])=>{
    const r=rows.find(row=>row.ticker===ticker&&row.year===Number(fy)&&row.quarter===quarter)
    const label=ticker+' FY'+fy+' Q'+quarter
    if(!r)return {label,ticker,fy,quarter,cik:rows.find(item=>item.ticker===ticker).cik,value:null,links:[]}
    return {label,ticker,fy,quarter,cik:r.cik,start:r.start,end:r.end,checked:r.checked,
      value:r[metric],links:filings(rows,r,metric),anchor:'#'+ticker+r.end}
  }))
  const paired=points.filter(pair=>pair.every(p=>p.value!=null))
  const offset=points.filter(([a,b])=>a.end&&b.end&&a.end!==b.end).length
  const path='/defense/financials/?'+new URLSearchParams(selection)
  const records={},evidence={}
  for(const p of points.flat()){
    const value=p.value==null?'No data':p.value+(percent(metric)?'%':' USD')
    records[p.label]=metrics[metric]+' · '+value+' · '+(p.end||'No period')
    if(p.anchor)evidence[p.label]=p.anchor
  }
  const vintage=points.flat().map(p=>p.checked).filter(Boolean).sort().at(-1)
  return {selection,points,paired,offset,view:{path,records,evidence,vintage,dates:Object.fromEntries(points.flat().map(p=>[p.label,p.checked]))}}
}

export function fiscalCSV({points,selection:{metric}}){
  const lines=[['quarter','ticker','CIK','fiscalYear','start','end','metric','unit','value','checked','filings','secondMinusFirst','gapUnit']]
  for(const p of points.flat()){
    const [a,b]=points[p.quarter-1]
    const gap=p===b&&a.value!=null&&b.value!=null?b.value-a.value:null
    lines.push([p.quarter,p.ticker,p.cik,p.fy,p.start,p.end,metric,percent(metric)?'percent':'USD',
      p.value,p.checked,p.links.join(' '),gap,gap==null?'':percent(metric)?'percentage points':'USD'])
  }
  return lines.map(row=>row.map(v=>'"'+String(v??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
}

export function fiscalChart({points,paired,offset,selection:{left,right,fyA,fyB,metric}}){
  const last=paired.at(-1)
  const summary=last?metrics[metric]+' · Latest paired quarter · Q'+last[0].quarter+' · '+last.map(p=>p.ticker+' '+
    (percent(metric)?'':'$')+pointValue(p.value,metric)).join(' vs '):'No quarter has both values.'
  const note=offset?'<p class="offset">Fiscal calendars differ. Compare the dates below before interpreting the gap.</p>':''
  const metadata=(i,j)=>{
    const p=points[i][j]
    if(!p.end)return '<small>No period</small>'
    const links=p.links.map((url,k)=>'<a href="'+escaped(url)+'" aria-label="'+escaped(p.label)+' SEC filing '+(k+1)+'">SEC'+(p.links.length>1?' '+(k+1):'')+'</a>')
    return '<small><a href="'+escaped(p.anchor)+'">'+escaped(p.end)+'</a><br>'+links.join(' · ')+'</small>'
  }
  return '<p class="pair-summary" role="status">'+escaped(summary)+' · '+paired.length+' of 4 paired</p>'+note+
    comparison({id:'fiscal-chart',title:metrics[metric],category:'Quarter',periods:[left+' FY'+fyA,right+' FY'+fyB],
      rows:points.map(([a,b])=>['Q'+a.quarter,a.value,b.value]),unit:percent(metric)?'Percent':'USD',
      format:(n,change)=>percent(metric)?n.toFixed(2)+(change?' pp':'%'):amount(n),
      difference:'Gap',directions:left+' higher ← · 0 · → '+right+' higher',metadata})
}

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
