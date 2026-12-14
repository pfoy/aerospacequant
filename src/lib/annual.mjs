export const dimensions={provider:'Provider',country:'Launch geography',vehicle:'Vehicle configuration',site:'Launch site'}
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
export const value=(r,k)=>(r[k]||'Unknown')+(k==='vehicle'&&r.vehicleId?' #'+r.vehicleId:'')
export const options=(rows,k)=>[...new Set(rows.map(r=>value(r,k)))].sort()
const signed=x=>x>0?'+'+x:String(x)
export function memberships(row){
  return row.families?.length?row.families.map(([id,name])=>name+' #'+id):['Unmapped']
}
export const familyOptions=rows=>[...new Set(rows.flatMap(memberships))].sort()
export function compare(data,params){
  const years=[data.year-1,data.year]
  const keys=Object.keys(dimensions)
  const group=keys.includes(params.get('by'))?params.get('by'):'provider'
  const sample=data.rows.filter(r=>keys.every(k=>!params.get(k)||value(r,k)===params.get(k))&&
    (!params.get('family')||memberships(r).includes(params.get('family')))&&
    !(params.get('exclude')==='1'&&r.provider==='SpaceX'))
  const pair=rows=>years.map(y=>rows.filter(r=>+r.net.slice(0,4)===y).length)
  const counts=pair(sample)
  const groups=options(sample,group).map(v=>[v,...pair(sample.filter(r=>value(r,group)===v))])
    .sort((a,b)=>Math.abs(b[2]-b[1])-Math.abs(a[2]-a[1])||b[2]-a[2])
  const months='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')
    .slice(0,Number(data.stop.slice(5,7))-1||12)
    .map((m,i)=>[m,...pair(sample.filter(r=>+r.net.slice(5,7)===i+1))])
  return {years,group,sample,counts,groups,months}
}
export function csv(data,params){
  const {years,group,months,groups,counts,sample}=compare(data,params)
  const rows=[['basis','label',...years,'change','exclusive UTC cutoff','filters','source','checked'],
    ...[['total','Attempts',...counts],...months.map(r=>['month',...r]),...groups.map(r=>[group,...r]),
    ...['Success','Partial Failure','Failure','Unresolved'].map(status=>['outcome',status,...years.map(y=>sample.filter(r=>r.status===status && r.net.startsWith(String(y))).length)])]
    .map(r=>[...r,r[3]-r[2],data.stop,params.toString(),'The Space Devs LL2 2.3',data.observed])]
  return rows.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')
}
export function table(head,rows){
  return '<div class="table-wrap" tabindex="0"><table><thead><tr>'+head.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')+
    '</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((v,i)=>i?'<td>'+v+'</td>':'<th scope="row">'+esc(v)+'</th>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
export function draw(data,params){
  const {years,group,sample,counts:[a,b],groups,months}=compare(data,params)
  const max=Math.max(1,...months.flatMap(r=>r.slice(1)))
  const bar=(n,color)=>'<span class="meter" style="--width:'+100*n/max+'%;--paint:'+color+'">'+n+'</span>'
  return '<div class="score"><strong>'+b+' attempts</strong> against '+a+' in '+years[0]+' · '+signed(b-a)+
    (a?' ('+signed(Number((100*(b-a)/a).toFixed(1)))+'%)':' · no baseline')+'</div><p>'+
    (groups.length?'Largest contributions by '+dimensions[group].toLowerCase()+' · '+groups.slice(0,3).map(([v,x,y])=>esc(v)+' '+signed(y-x)).join(' · '):
      'No matching records. Reset filters to restore both years.')+'</p>'+
    '<div class="compare"><section><h2>Monthly attempts</h2>'+table(['Month',...years,'Change'],
    months.map(([m,x,y])=>[m,bar(x,'#cbd5e1'),bar(y,'#99e3d8'),signed(y-x)]))+
    '</section><section><h2>Contribution to change</h2>'+table([dimensions[group],...years,'Change'],
      groups.map(([v,x,y])=>[v,x,y,signed(y-x)]))+'</section></div>'+results(data,sample,years)
}

export function outcomes(rows){
  const n=status=>rows.filter(r=>r.status===status).length
  const success=n('Success'), partial=n('Partial Failure'), failure=n('Failure')
  const resolved=success+partial+failure
  return [success,partial,failure,rows.length-resolved,resolved?success+'/'+resolved+' ('+(100*success/resolved).toFixed(1)+'%)':'']
}
function evidence(rows,title){
  return '<details><summary>'+title+' · '+rows.length+'</summary>'+table(
    ['UTC date','Configuration','LL2 families','Provider','Site','Outcome','LL2'],
    rows.map(r=>[r.net.slice(0,10),esc(value(r,'vehicle')),esc(memberships(r).join(', ')),esc(value(r,'provider')),esc(value(r,'site')),
      esc(r.status),'<a href="'+esc(r.url)+'">#'+r.ordinal+'</a>']))+'</details>'
}
function results(data,sample,years){
  const included=new Set(sample)
  return '<h2>Full success share</h2><p>Full successes divided by all resolved attempts, including partial failures and failures. Unresolved attempts count toward pace only. Configuration IDs keep variants separate. Source records link to the current LL2 classification, which can change.</p>'+
    table(['Year','Success','Partial failure','Failure','Unresolved','Full share'],years.map(y=>[y,...outcomes(sample.filter(r=>r.net.startsWith(String(y))))]))+
    evidence(sample,'Matching attempts')+evidence(data.rows.filter(r=>!included.has(r)),'Excluded by filters')
}

export function cohortParams(search){
  const supplied=new URLSearchParams(search)
  const clean=new URLSearchParams()
  for(const key of [...Object.keys(dimensions),'family']){
    const v=supplied.get(key)
    if(v)clean.set(key,v)
  }
  const by=supplied.get('by')
  if(by!=='provider' && Object.hasOwn(dimensions,by))clean.set('by',by)
  if(supplied.get('exclude')==='1')clean.set('exclude','1')
  return clean
}
