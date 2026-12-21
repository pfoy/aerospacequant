import releases from '../data/outlooks.json'
import ledger from '../data/quarters.json'
import {timeline,midpoint} from '../lib/outlooks.mjs'

export function GET(){
  const rows=[['issuer','disclosed','fiscalYear','scope','measure','lowUSDm','highUSDm','midpointUSDm',
    'priorDisclosure','midpointChangeUSDm','quarterEnd','quarterRevenueUSDm','backlogBasis','backlogUSDm',
    'nextQuarterLowUSDm','nextQuarterHighUSDm','outlookSource','revenueSources','priorBacklogEnd','backlogChangeUSDm']]
  for(const {entry:r,prior,delta,backlogDelta} of timeline(releases)){
    const q=ledger.find(q=>q.ticker===r.issuer && q.end===r.end)
    rows.push([r.issuer,r.disclosed,r.year,r.scope,r.measure,r.low,r.high,midpoint(r),
      delta==null?'':prior.disclosed,delta,r.end,q?.revenue==null?'':q.revenue/1e6,r.backlogBasis,r.backlog,
      r.nextQuarter?.[0],r.nextQuarter?.[1],r.url,q?.sources.revenue.map(c=>c.url).join(' '),backlogDelta==null?'':prior.end,backlogDelta].map(v=>String(v??'')))
  }
  return new Response(rows.map(row=>row.map(v=>'"'+v.replaceAll('"','""')+'"').join(',')).join('\r\n'),
    {headers:{'Content-Type':'text/csv;charset=utf-8'}})
}
