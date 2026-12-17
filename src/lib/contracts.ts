import full from '../data/prime-months.json'
import orders from '../data/obligations.json'
import {change,quote} from './contract-share.mjs'
export {money,change,pp,share} from './contract-share.mjs'
export const codes={A:'Blanket purchase agreement calls',B:'Purchase orders',C:'Delivery orders',D:'Definitive contracts'}
type Prime=[string,string,number[]]
type Agency=[string,number[]]
export function summary(onlyOrders:boolean){
  const report=onlyOrders?orders:full
  const services=report.services as Agency[]
  const primes=report.primes as Prime[]
  const top=primes.slice(0,30).sort((a,b)=>(change(b[2],report.total)??0)-(change(a[2],report.total)??0))
  const rest=report.total.map((v,i)=>v-top.reduce((n,r)=>n+r[2][i],0))
  const table:Prime[]=[...top,['','Other recipients',rest]]
  return {services,primes,table,totals:report.total}
}

export function csv(onlyOrders:boolean){
  const {services,primes,totals}=summary(onlyOrders)
  const files=onlyOrders?orders.file:full.sources.map(s=>s.file).join(' ')
  const rows=['basis,UEI,name,June2026USD,July2026USD,changePercentagePoints,download']
  const add=(basis:string,id:string,name:string,v:number[])=>{
    rows.push([basis,quote(id),quote(name),(v[0]/100).toFixed(2),(v[1]/100).toFixed(2),change(v,totals)??'',files].join(','))
  }
  for(const [id,name,v] of primes)add('recipient',id,name,v)
  for(const [name,v] of services)add('subagency','',name,v)
  if(!onlyOrders)for(const [key,v] of Object.entries(full.types))add('award type','',key,v)
  return new Response(rows.join('\r\n'),{headers:{'Content-Type':'text/csv'}})
}
