import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
const load=f=>JSON.parse(readFileSync(new URL(f,import.meta.url)))
export const inputs=[load('prior.json'),load('history.json')]
export function prepare(inputs){
 const seen=new Set()
 if(inputs.length!==2)throw Error('Two matched windows required')
 return inputs.flatMap(({count,rows},index)=>{
  const year=2025+index,numbers=new Set()
  if(!count||rows.length!==count)throw Error('Incomplete period')
  return rows.map(({id,provider,country,status,day,ordinal})=>{
   if(!id||seen.has(id)||!provider||!country||!['Success','Failure','Partial Failure'].includes(status))throw Error('Check record')
   if(!Number.isInteger(ordinal)||ordinal<1||ordinal>count||numbers.has(ordinal))throw Error('Attempt series gap')
   if(!/^\d{4}-\d{2}-\d{2}$/.test(day)||new Date(day).toISOString().slice(0,10)!==day||!day.startsWith(year+'-')||day.slice(5,7)==='12')throw Error('Wrong period')
   numbers.add(ordinal);seen.add(id)
   return {year,month:Number(day.slice(5,7)),provider,country,status}
  })
 })
}
export function summary(rows,provider='',country='',exclude=false){
 const sample=rows.filter(r=>(!provider||r.provider===provider)&&(!country||r.country===country)&&(!exclude||r.provider!=='SpaceX'))
 const years=[2025,2026].map(year=>{
  const data=sample.filter(r=>r.year===year)
  const n=data.length,success=data.filter(r=>r.status==='Success').length
  const months=Array(11).fill(0)
  for(const r of data)months[r.month-1]++
  return {year,n,success,rate:n?100*success/n:null,months}
 })
 return {sample,years}
}
export function mount(rows,summary,document){
 const el=id=>document.getElementById(id)
 const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
 const delta=n=>n>0?'+'+n:String(n)
 function draw(){
  const {sample,years:[a,b]}=summary(rows,el('provider').value,el('country').value,el('exclude').checked)
  const fmt=r=>r.rate===null?'No records':r.rate.toFixed(1)+'%'
  const growth=a.n?delta(Number((100*(b.n-a.n)/a.n).toFixed(1)))+'%':'No baseline'
  el('stats').innerHTML=[['2026 attempts',b.n,a.n+' in 2025'],['Change',delta(b.n),growth],['Reported successes',b.success,a.success+' in 2025'],['Success share',fmt(b),fmt(a)+' in 2025']].map(([label,v,note])=>'<div>'+label+'<b>'+v+'</b><small>'+note+'</small></div>').join('')
  const max=Math.max(1,...a.months,...b.months)
  el('chart').innerHTML='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov'.split(' ').map((name,i)=>'<div><strong>'+name+'</strong>'+[a,b].map(y=>'<span style="--pct:'+100*y.months[i]/max+'%">'+y.months[i]+'</span>').join('')+'<strong>'+delta(b.months[i]-a.months[i])+'</strong></div>').join('')
  const k=el('by').value
  const names=[...new Set(sample.map(r=>r[k]))]
  const counts=names.map(name=>[name,...[2025,2026].map(year=>sample.filter(r=>r.year===year&&r[k]===name).length)])
  el('list').innerHTML=counts.sort((x,y)=>y[2]-x[2]||y[1]-x[1]||x[0].localeCompare(y[0])).map(([name,x,y])=>'<tr><th scope="row">'+esc(name)+'</th><td>'+x+'</td><td>'+y+'</td><td>'+delta(y-x)+'</td></tr>').join('')||'<tr><td colspan="4">No matching records. Try another combination.</td></tr>'
 }
 for(const id of ['provider','country','exclude','by'])el(id).oninput=draw
 el('reset').onclick=()=>{el('country').value='';el('provider').value='';el('by').value='provider';el('exclude').checked=false;draw()}
 draw()
}
export function render(){
 const rows=prepare(inputs)
 const options=k=>[...new Set(rows.map(r=>r[k]))].sort().map(v=>'<option>'+v.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</option>').join('')
 return `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Orbital launch report | AerospaceQuant</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#122d45;background:#f2f5f7;font:16px/1.5 system-ui}main{max-width:1060px;margin:auto;padding:20px 16px}
header,nav,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{border-top:5px solid #006c70;font-weight:750;letter-spacing:.07em;padding:13px 0;font-size:13px}
h1,h2{letter-spacing:-.04em;line-height:1.13}h1{font-size:clamp(34px,6vw,58px);margin:18px 0 10px}h2{font-size:26px;margin:26px 0 8px}
p{margin:8px 0 16px;max-width:78ch}a{color:#00615e;font-weight:650}nav{justify-content:flex-start;margin:18px 0}
label{font-weight:650;font-size:14px;max-width:100%}select,button{padding:10px;border:1px solid #94a5ab;background:white;color:inherit;font:16px system-ui;border-radius:4px;max-width:100%}
select{display:block;width:100%;margin-top:5px}input{accent-color:#00635d;width:18px;height:18px;vertical-align:middle}
button{cursor:pointer}button:hover{color:white;background:#143d47}form,#stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
#stats{grid-template-columns:repeat(4,1fr);background:#102b42;color:white;padding:18px;border-radius:7px;font-size:14px}
b{font-size:clamp(26px,4vw,36px);display:block;font-variant-numeric:tabular-nums}small{display:block;color:#465965;font-size:14px}#stats small{color:#b4d7e4}
#chart,table{background:white;font-size:14px;font-variant-numeric:tabular-nums}#chart{padding:14px}
#chart div{display:grid;grid-template-columns:34px 1fr 1fr 30px;gap:8px;margin:4px 0}span{background:linear-gradient(to right,#cfdef0 var(--pct),transparent 0);padding-left:6px}span+span{background:linear-gradient(to right,#8bdecd var(--pct),transparent 0)}
table{width:100%;border-collapse:collapse;margin:12px 0 24px}td,th{padding:10px 6px;border-bottom:1px solid #d5dee3;text-align:right}th:first-child{text-align:left;overflow-wrap:anywhere}tbody th{font-weight:500}footer{margin-top:24px}
@media(max-width:640px){form{grid-template-columns:1fr}#stats{grid-template-columns:1fr 1fr}td,th{padding:9px 5px}}
</style><main><header>AEROSPACEQUANT <div>RESEARCH EDITION · DEC 14, 2026</div></header>
<h1>Orbital launches in 2026</h1>
<p>January through November compared with the same months of 2025. The global count fell by three attempts. SpaceX recorded 22 fewer, while all other providers together recorded 19 more.</p>
<form onsubmit="return false"><label>Provider<select id="provider"><option value="">All providers</option>${options('provider')}</select></label>
<label>Launch geography<select id="country"><option value="">All locations</option>${options('country')}</select></label></form>
<nav><label><input id="exclude" type="checkbox"> Exclude SpaceX in both years</label><button id="reset">Reset filters</button></nav>
<section id="stats" aria-live="polite"></section>
<h2>Attempts by month</h2><p>Left · 2025 &nbsp; / &nbsp; Right · 2026 &nbsp; / &nbsp; Change in attempts</p><div id="chart"></div>
<footer><h2>Contribution to change</h2><label>Group by<select id="by"><option value="provider">Provider</option><option value="country">Launch geography</option></select></label></footer>
<table><thead><tr><th scope="col">Group</th><th scope="col">2025</th><th scope="col">2026</th><th scope="col">Change</th></tr></thead><tbody id="list"></tbody></table>
<noscript>Enable JavaScript for the historical comparison.</noscript>
<small>Source · <a href="https://thespacedevs.com/llapi">The Space Devs, Launch Library 2</a>. Historical sample of 565 distinct launch IDs using the source’s orbital scope and UTC NET date. Geography follows the launch location. Each attempt counts once regardless of payload count. Success share is reported successes divided by attempts. Small groups can vary widely. A blank baseline has no growth rate. December is excluded from both years.</small></main>
<script>(${mount})(${JSON.stringify(rows).replaceAll('<','\\u003c')},${summary},document)</script></html>`
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url)console.log(render())
