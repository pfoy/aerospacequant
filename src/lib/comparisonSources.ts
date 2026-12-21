import report from '../data/prime-months.json'
import {money,codes,summary} from './contracts'
import {outlookRecord} from './outlooks.mjs'
import ledger from '../data/quarters.json'
import outlooks from '../data/outlooks.json'
const {table,services}=summary(false)
const vintage=report.sources.map(s=>s.checked).sort().at(-1)
const metrics=[
  ...services.map(([name,v])=>({name,v,anchor:'#services'})),
  ...table.map(([id,n,v])=>({name:id||n,v,anchor:'#recipients'})),
  ...Object.entries(codes).map(([k,name])=>({name,v:report.types[k as keyof typeof codes],anchor:'#types'}))
]
export const contractView={vintage,scope:'DoD-ABCD-2026-06-07',
  evidence:Object.fromEntries(metrics.map(m=>[m.name,m.anchor])),
  records:Object.fromEntries(metrics.map(({name,v})=>[name,money(v[0])+' / '+money(v[1])]))}
const millions=(n:number|null)=>n==null?'Missing':(n/1e6).toLocaleString('en-US',{maximumFractionDigits:3})
export const financialView={
  vintage:[...ledger.map(r=>r.checked),...outlooks.map(r=>r.disclosed)].sort().at(-1),
  dates:Object.fromEntries([
    ...ledger.map(r=>[r.ticker+' FY'+r.year+' Q'+r.quarter,r.checked]),
    ...outlooks.map(r=>[r.issuer+' outlook '+r.disclosed,r.disclosed])
  ]),
  evidence:Object.fromEntries([
    ...ledger.map(r=>[r.ticker+' FY'+r.year+' Q'+r.quarter,'#'+r.ticker+r.end]),
    ...outlooks.map(r=>[r.issuer+' outlook '+r.disclosed,'#outlook-'+r.issuer])
  ]),
  records:Object.fromEntries([
    ...ledger.map(r=>[r.ticker+' FY'+r.year+' Q'+r.quarter,
      'USD m · Revenue '+millions(r.revenue)+' · Operating income '+millions(r.income)+' · Cash flow '+millions(r.operatingCash)+' · Cash '+millions(r.cash)]),
    ...outlooks.map(r=>[r.issuer+' outlook '+r.disclosed,outlookRecord(r)])
  ])
}
