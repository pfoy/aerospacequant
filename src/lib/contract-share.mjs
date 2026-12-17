import {comparison} from './comparison.mjs'

export const money=c=>(c/100).toLocaleString('en-US',{style:'currency',currency:'USD'})
export const share=(value,total)=>total?100*value/total:null
export function change(values,totals){
  const [a,b]=values.map((v,i)=>share(v,totals[i]))
  return a===null||b===null?null:b-a
}
export const pp=value=>value===null?'N/A':(value>0?'+':'')+value.toFixed(3)
export function quote(v){
  return '"'+(/^[=+@-]/.test(v)?"'":'')+v.replaceAll('"','""')+'"'
}

export function selection(report,search){
  const params=new URLSearchParams(search)
  const keys=['uei','agency'].filter(key=>params.has(key))
  if(keys.length>1)return null
  const key=keys[0]||'uei'
  const id=params.get(key)??report.primes[0][0]
  const row=(key==='uei'?report.primes:report.services).find(r=>r[0]===id)
  if(!row)return null
  const name=key==='uei'?row[1]:id
  const values=row.at(-1),totals=report.total
  const shares=values.map((v,i)=>share(v,totals[i]))
  const delta=change(values,totals)
  const label=key==='uei'?name+' · '+id:name
  const path='/defense/contracts/?'+new URLSearchParams({[key]:id})
  const vintage=report.sources.map(s=>s.checked).sort().at(-1)
  const display=shares.map((n,i)=>money(values[i])+' · '+(n==null?'No share':n.toFixed(6)+'%'))
  const view={path,vintage,scope:'DoD-ABCD-2026-06-07',
    records:{[id]:label+' · '+display.join(' / ')+' · totals '+totals.map(money).join(' / ')},
    evidence:{[id]:'#spending-comparison'}}
  return {key,id,name,label,values,totals,shares,delta,view}
}

export function spendingCSV({key,id,name,values,totals,shares,delta,view}){
  const dollars=c=>(c/100).toFixed(2)
  return ['basis,UEI,name,June2026USD,July2026USD,changeUSD,JuneTotalUSD,JulyTotalUSD,JuneSharePct,JulySharePct,changePercentagePoints,checked,selection',
    [key==='uei'?'recipient':'subagency',quote(key==='uei'?id:''),quote(name),
      ...values.map(dollars),dollars(values[1]-values[0]),...totals.map(dollars),
      ...shares,delta,view.vintage,quote(view.path)].join(',')].join('\r\n')
}

export function spendingChart({label,values,shares,delta}){
  const units=delta==null?'Share unavailable':pp(delta)+' percentage points'
  const amount=values[1]-values[0]
  const metadata=(_,i)=>'<small>'+money(values[i])+'</small>'
  return comparison({id:'selected-share',title:'Share of net obligations',category:'Selection',
    periods:['June 2026','July 2026'],unit:'Share',rows:[[label,...shares]],
    format:(n,difference)=>n.toFixed(6)+(difference?' pp':'%'),metadata})+
    '<p role="status">July minus June · '+(amount>0?'+':'')+money(amount)+' · '+units+'</p>'
}
