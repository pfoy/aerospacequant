import {comparison} from './comparison.mjs'
export const dimensions={provider:'Provider',country:'Launch geography',vehicle:'Vehicle configuration',site:'Launch site'}
const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
export const value=(r,k)=>(r[k]||'Unknown')+(k==='vehicle'&&r.vehicleId?' #'+r.vehicleId:'')
export const options=(rows,k)=>[...new Set(rows.map(r=>value(r,k)))].sort()
const signed=x=>x>0?'+'+x:String(x)
export function memberships(row){
  return row.families?.length?row.families.map(([id,name])=>name+' #'+id):['Unmapped']
}
export const familyOptions=rows=>[...new Set(rows.flatMap(memberships))].sort()
const calendar='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ')
export function closedMonths(data){
  return calendar.slice(0,Number(data.stop.slice(5,7))-1||12)
}
export function compare(data,params){
  const years=[data.year-1,data.year]
  const keys=Object.keys(dimensions)
  const group=keys.includes(params.get('by'))?params.get('by'):'provider'
  const month=params.get('month')||''
  const available=closedMonths(data)
  const excluded=params.get('exclude')==='1'
  const eligible=data.rows.filter(r=>(!month||r.net.slice(5,7)===month)&&
    keys.every(k=>!params.get(k)||value(r,k)===params.get(k))&&
    (!params.get('family')||memberships(r).includes(params.get('family'))))
  const sample=excluded?eligible.filter(r=>r.provider!=='SpaceX'):eligible
  const pair=rows=>years.map(y=>rows.filter(r=>+r.net.slice(0,4)===y).length)
  const counts=pair(sample)
  const spaceX=pair(eligible.filter(r=>r.provider==='SpaceX'))
  const others=pair(eligible.filter(r=>r.provider!=='SpaceX'))
  const breakdown=rows=>options(rows,group).map(v=>[v,...pair(rows.filter(r=>value(r,group)===v))])
    .sort((a,b)=>Math.abs(b[2]-b[1])-Math.abs(a[2]-a[1])||b[2]-a[2])
  const groups=breakdown(sample)
  const byMonth=available.map((label,i)=>{
    const code=String(i+1).padStart(2,'0')
    const rows=sample.filter(r=>r.net.slice(5,7)===code)
    return {code,label,counts:pair(rows),groups:breakdown(rows)}
  }).filter(m=>!month||month===m.code)
  const months=byMonth.map(m=>[m.label,...m.counts])
  return {years,group,sample,counts,groups,months,byMonth,month,spaceX,others,excluded}
}
export function csv(data,params){
  const {years,group,months,groups,counts,sample,byMonth}=compare(data,params)
  if(!months.length)return ''
  const rows=[['basis','label',...years,'change','exclusive UTC cutoff','filters','source','checked','UTC month'],
    ...[['total','Attempts',...counts],...months.map(r=>['month',...r]),...groups.map(r=>[group,...r]),
    ...['Success','Partial Failure','Failure','Unresolved'].map(status=>['outcome',status,...years.map(y=>sample.filter(r=>r.status===status && r.net.startsWith(String(y))).length)]),
    ...byMonth.flatMap(m=>m.groups.map(r=>['monthly '+group,...r,m.code]))]
    .map(([basis,label,a,b,month])=>[basis,label,a,b,b-a,data.stop,params.toString(),'The Space Devs LL2 2.3',data.observed,month||''])]
  return rows.map(row=>row.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')
}
export function table(head,rows){
  return '<div class="table-wrap" role="region" aria-label="'+esc(head.join(' · '))+'" tabindex="0"><table><thead><tr>'+head.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')+
    '</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map((v,i)=>i?'<td>'+v+'</td>':'<th scope="row">'+esc(v)+'</th>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
function drivers({groups,group,spaceX,others,excluded}){
  if(!groups.length)return '<p>No matching records. Reset filters to restore both years.</p>'
  const changes=groups.map(([label,x,y])=>({label,delta:y-x}))
  const side=sign=>changes.filter(r=>sign*r.delta>0)
  const tile=(title,rows)=>{
    const total=rows.reduce((n,r)=>n+r.delta,0)
    return '<div><dt>'+title+'</dt><dd><strong>'+signed(total)+'</strong>'+
      (rows.length?'<span>Largest · '+esc(rows[0].label)+' '+signed(rows[0].delta)+'</span>':'')+'</dd></div>'
  }
  const split=spaceX.some(Boolean)&&others.some(Boolean)
    ?'<p class="split">SpaceX '+signed(spaceX[1]-spaceX[0])+(excluded?' (excluded)':'')+
      ' · Other providers '+signed(others[1]-others[0])+'</p>':''
  return split+'<dl class="drivers" aria-label="Change by '+esc(dimensions[group])+'">'+
    tile('Increases',side(1))+tile('Decreases',side(-1))+'</dl>'
}

export function draw(data,params,interactive=true){
  const view=compare(data,params)
  const {years,group,sample,counts:[a,b],groups,months,month,byMonth}=view
  const route=code=>{
    const next=new URLSearchParams(params)
    if(code)next.set('month',code)
    else next.delete('month')
    const query=cohortParams(next).toString()
    return '/launches/'+data.year+'/'+(query?'?'+query:'')+'#report'
  }
  const resetMonth='<a data-period href="'+esc(route(''))+'">All closed months</a>'
  if(month&&!months.length)return '<p class="score">Month outside the published comparison. '+resetMonth+'</p>'
  const period=month?months[0][0]:'Jan–'+months.at(-1)[0]
  return '<div class="score"><strong>'+b+' attempts</strong> against '+a+' in '+years[0]+' · '+signed(b-a)+
    (a?' ('+signed(Number((100*(b-a)/a).toFixed(1)))+'%)':' · no baseline')+
    '<div>'+period+' UTC · '+years[0]+' vs '+years[1]+(month?' · '+resetMonth:'')+'</div></div>'+
    drivers(view)+'<div class="compare">'+
    comparison({id:'monthly',title:'Monthly attempts',category:'Month',periods:years,rows:months,unit:'Attempts',
      rowHref:month||!interactive?null:i=>route(byMonth[i].code)})+
    comparison({id:'contributions',title:'Contribution to change',category:dimensions[group],periods:years,
      rows:groups,unit:'Attempts',mode:'delta'})+'</div>'+results(data,sample,years)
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
      esc(r.status)+(r.revision?'<br>Previously '+esc(Object.entries(r.revision).map(([field,v])=>field+' '+JSON.stringify(v)).join(', ')):''),'<a href="'+esc(r.url)+'">#'+r.ordinal+'</a>']))+'</details>'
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
  const month=supplied.get('month')
  if(/^(0[1-9]|1[0-2])$/.test(month))clean.set('month',month)
  const by=supplied.get('by')
  if(by!=='provider' && Object.hasOwn(dimensions,by))clean.set('by',by)
  if(supplied.get('exclude')==='1')clean.set('exclude','1')
  return clean
}
