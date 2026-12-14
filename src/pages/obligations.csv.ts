import report from '../data/obligations.json'
function quote(v:unknown){
  const text=String(v)
  return '"'+(/^[=+@-]/.test(text)?"'":'')+text.replaceAll('"','""')+'"'
}
export function GET(){
  const rows=[...report.primes.map(([id,name,v])=>['recipient',id,name,v]),
    ...report.services.map(([name,v])=>['subagency','',name,v])]
  const csv=rows.map(([basis,id,name,v])=>[basis,quote(id),quote(name),Number(v[0])/100,Number(v[1])/100,report.file].join(','))
  return new Response(['basis,UEI,name,June2026USD,July2026USD,download',...csv].join('\r\n'),{headers:{'Content-Type':'text/csv'}})
}
