export function shift(a,b){
  if(!b)return 'Outside sample'
  if(!a)return 'First report or return after gap'
  if(a.precision!==b.precision)return 'Precision changed'
  if(a.net===b.net)return a.status===b.status?'Unchanged':'Status changed'
  const unit={Day:86400,Hour:3600,Minute:60,Second:1}[b.precision]
  const delta=(Date.parse(b.net)-Date.parse(a.net))/1000/unit
  return Number.isInteger(delta)?(delta>0?'+':'')+delta+' '+b.precision.toLowerCase()+(Math.abs(delta)===1?'':'s'):'Dates not comparable'
}
