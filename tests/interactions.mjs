// Exercise the built client modules in an isolated DOM, without a network or browser profile.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {JSDOM} from 'jsdom'
import source from '../src/data/orbit-history.json' with {type:'json'}
import schedules from '../src/data/schedules.json' with {type:'json'}
import {scheduleView} from '../src/lib/schedule.mjs'
import {orbitView} from '../src/lib/orbits.mjs'

const root=resolve(process.argv[2]||'.runs/phase/dist')
const origin='https://test.invalid'
const stored=new Map()
let count=0,current
const q=selector=>document.querySelector(selector)
const event=name=>new window.Event(name,{bubbles:true})
const change=(key,value)=>{
  const input=q('[name="'+key+'"]')
  if(input.type==='checkbox')input.checked=value
  else input.value=value
  input.dispatchEvent(event('change'))
}

async function open(route,{disabled=false,baseline}={}){
  current?.close()
  const url=new URL(route,origin)
  const html=readFileSync(join(root,url.pathname,'index.html'),'utf8')
  current=new JSDOM(html,{url}).window
  const w=current
  for(const name of ['window','location','history','document','Event','FormData','Option','HTMLInputElement'])
    Object.defineProperty(globalThis,name,{value:w[name],configurable:true})
  globalThis.addEventListener=w.addEventListener.bind(w)
  globalThis.setInterval=()=>0
  Object.defineProperty(globalThis,'localStorage',{configurable:true,get(){
    if(disabled)throw new Error('Storage disabled')
    return {getItem:k=>stored.get(k)??null,setItem:(k,v)=>stored.set(k,v)}
  }})
  if(baseline)q('#snapshot').textContent=JSON.stringify(baseline)
  for(const script of document.querySelectorAll('script[type="module"][src]')){
    const name=script.getAttribute('src')
    assert(name.startsWith('/_astro/')&&!name.includes('..'))
    await import(pathToFileURL(join(root,name)).href+'?run='+count++)
  }
  w.dispatchEvent(event('pageshow'))
}

const attempts=JSON.parse(readFileSync('src/data/annual/2026.json')).rows
const totals=exclude=>[2025,2026].map(y=>attempts.filter(r=>r.net.startsWith(String(y)) && (!exclude||r.provider!=='SpaceX')).length)
const [base,total]=totals(false),[prev,subset]=totals(true)
await open('/launches/2026/')
assert.equal(q('#filters').hidden,false)
assert.match(q('.score').textContent,new RegExp(total+' attempts against '+base))
const monthlyMode=()=>q('input[name=monthly-view]:checked').value
assert.equal(monthlyMode(),'values')
const originalExport=q('#export').href
const monthLink=q('#monthly').parentElement.querySelector('tbody a')
assert.equal(monthLink.textContent,'Jan')
monthLink.click()
assert.equal(location.search,'?month=01')
assert.equal(document.activeElement,q('#report'))
assert.equal(q('[name=month]').value,'01')
assert.equal(q('#monthly').parentElement.querySelectorAll('tbody tr').length,1)
assert.ok(decodeURIComponent(q('#export').href).includes('month=01'))
const januaryURL=location.href
q('#keep').click()
await open('/changes/')
assert.equal(q('#saved a').href,januaryURL)
await open(januaryURL)
assert.match(q('#difference').textContent,/No changes/)
q('#forget').click()
q('.score a').click()
assert.equal(location.search,'')
change('month','05')
assert.equal(location.search,'?month=05')
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(q('[name=month]').value,'')
assert.equal(q('#export').href,originalExport)

q('[name=monthly-view][value=delta]').click()
assert.equal(monthlyMode(),'delta')
assert.equal(q('#export').href,originalExport)
change('exclude',true)
assert.equal(monthlyMode(),'delta')
change('by','vehicle')
assert.match(q('.score').textContent,new RegExp(subset+' attempts against '+prev))
const saved=location.href
assert.equal(location.search,'?by=vehicle&exclude=1')
const csv=decodeURIComponent(q('#export').href.split(',')[1])
assert.ok(csv.includes(['Attempts',prev,subset,subset-prev].map(v=>'"'+v+'"').join(',')))
q('#keep').click()
assert.match(q('#difference').textContent,/No changes/)
change('provider','SpaceX')
assert.match(q('#report').textContent,/No matching records/)
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,saved)
assert.match(q('.score').textContent,new RegExp(subset+' attempts'))
q('button[type=reset]').click()
assert.equal(location.search,'')
assert.match(q('.score').textContent,new RegExp(total+' attempts'))
await open('/changes/')
const checks=[...document.querySelectorAll('[data-check]')]
assert.equal(checks.length,6)
for(const el of checks){
  assert.equal(el.previousElementSibling.dateTime,el.dataset.check)
  assert.equal(el.textContent,Date.now()-Date.parse(el.dataset.check)>=86400000?'Review due':'Within 24 hours')
}
checks[0].dataset.check='2000-01-01T00:00:00Z'
window.dispatchEvent(event('pageshow'))
assert.equal(checks[0].textContent,'Review due')
assert.equal(q('#saved a').href,saved)
await open(saved)
assert.equal(q('[name=exclude]').checked,true)
assert.match(q('#difference').textContent,/No changes/)
q('#forget').click()
await open('/changes/')
assert.equal(q('#saved a'),null)
await open('/launches/2026/?month=12')
if(!q('[name=month] option[value="12"]:not([data-expired])')){
  assert.match(q('.score').textContent,/outside the published comparison/)
  assert.equal(q('#follow').hidden,true)
  assert.equal(q('#export').hasAttribute('href'),false)
  q('.score a').click()
  assert.equal(q('#follow').hidden,false)
  assert.equal(q('#export').href,originalExport)
}
await open('/launches/2026/')
change('family','Falcon 9 #176')
const familyURL=location.href
assert.equal(location.search,'?family=Falcon+9+%23176')
q('#keep').click()
await open('/changes/')
assert.equal(q('#saved a').href,familyURL)
await open(familyURL)
assert.equal(q('[name=family]').value,'Falcon 9 #176')
assert.match(q('#difference').textContent,/No changes/)
assert.ok(q('#report').textContent.includes('Falcon 9 #176'))
q('#forget').click()
await open('/launches/2026/?provider=Retired')
assert.equal(q('[name=provider]').value,'Retired')
assert.match(q('#report').textContent,/No matching records/)
await open('/launches/2026/',{disabled:true})
assert.match(q('#difference').textContent,/Bookmark/)
change('exclude',true)
assert.match(q('.score').textContent,new RegExp(subset+' attempts'))
await open('/defense/financials/')
assert.equal(q('[name=left]').value,'RKLB')
assert.equal(q('[name=right]').value,'PL')
assert.ok(q('#pair-output .offset'))
change('metric','operatingCash')
change('left','GD')
change('fyB','2025')
assert.match(q('#pair-output').textContent,/No data/)
const selectedPair=location.href
assert.equal(selectedPair,q('#pair-link').href)
const selectedCSV=q('#pair-export').href
assert.match(decodeURIComponent(selectedCSV),/operatingCash/)
q('#keep').click()
q('#pair-swap').click()
assert.equal(q('[name=left]').value,'PL')
assert.equal(q('[name=fyA]').value,'2025')
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,selectedPair)
assert.equal(q('#pair-export').href,selectedCSV)
q('#pair-filters button[type=reset]').click()
assert.equal(location.search,'')
await open('/changes/')
assert.equal(q('#saved a').href,selectedPair)
await open(selectedPair)
assert.equal(q('#pair-export').href,selectedCSV)
assert.match(q('#difference').textContent,/No changes/)
q('#forget').click()
await open('/defense/financials/?left=PL&right=PL')
assert.ok(q('#pair-output [role=alert]'))
assert.equal(q('#pair-export').hasAttribute('href'),false)
assert.equal(q('#follow').hidden,true)
await open('/defense/financials/',{disabled:true})
change('metric','margin')
assert.match(q('#pair-output').textContent,/Operating margin/)
assert.match(q('#difference').textContent,/Bookmark/)
await open('/defense/financials/#PL')
assert(q('#PL #keep'))
q('#keep').click()
await open('/defense/financials/#PLTR')
assert.equal(q('#forget').hidden,true)
await open('/launches/')
const mission=q('[id^="mission-"]').id
function snapshotThrough(stamp){
const historical=structuredClone(schedules)
for(const m of Object.values(historical)){
  m.events=m.events.filter(e=>e.first<=stamp)
  for(const e of m.events)e.checked=e.checks.filter(t=>t<=stamp).at(-1)
}
return scheduleView(Object.fromEntries(Object.entries(historical).filter(([,m])=>m.events.length)))
}
await open('/launches/#'+mission,{baseline:snapshotThrough('2026-12-14T17:07:10+00:00')})
assert(q('#'+mission+' #keep'))
q('#keep').click()
await open('/launches/#'+mission,{baseline:snapshotThrough('2026-12-14T19:06:59+00:00')})
assert.match(q('#difference').textContent,/Saved release 2026-12-14T17:07:10/)
assert.match(q('#difference').textContent,/Current 2026-12-14T19:06:59.*No changes/)
q('#forget').click()
for(const [term,expected,excluded] of [
  ['Starlink Group 15-19',/Outside sample.*return after gap/i,/Status changed/],
  ['Starship Flight 16',/Status changed.*Go/,/return after gap/i]
]){
  const id=Object.keys(schedules).find(k=>schedules[k].name.includes(term))
  const stamp=term.includes('15-19')?'2026-12-14T19:06:59+00:00':'2026-12-15T18:37:15+00:00'
  const route='/launches/#mission-'+id
  const old=snapshotThrough(stamp)
  delete old.transitions // Previously saved views have only the last known report.
  await open(route,{baseline:old})
  q('#keep').click()
  await open(route)
  assert.match(q('#changes li').textContent,expected)
  assert.doesNotMatch(q('#changes li').textContent,excluded)
  assert.equal(q('#changes li a').hash,'#mission-'+id)
  q('#keep').click()
  assert.match(q('#difference').textContent,/No changes/)
  q('#forget').click()
}
const prior=structuredClone(source)
for(const [k,v] of Object.entries(prior.groups))if(v.checked>'2026-12-14T18:00')delete prior.groups[k]
for(const stamp of Object.keys(prior.stations))if(stamp>'2026-12-14T18:00')delete prior.stations[stamp]
await open('/satellites/',{baseline:orbitView(prior)})
q('#keep').click()
await open('/satellites/')
const starlinkChange=[...document.querySelectorAll('#changes li')].find(row=>row.textContent.includes('Starlink'))
assert.match(starlinkChange.textContent,/Starlink.*58 over/)
assert.ok(starlinkChange.textContent.includes(orbitView(source).records.Starlink))
assert.equal(starlinkChange.querySelector('a').hash,'#operator-groups')
q('#keep').click()
assert.match(q('#difference').textContent,/No changes/)
current.close()
console.log('Compiled DOM checks passed for URL, Back, reset, filters, CSV, storage, issuer, mission and two real operator checks')
await open('/defense/contracts/')
const full=JSON.parse(readFileSync('src/data/prime-months.json'))
const recipient=full.primes.find(r=>r[2][1]<0)
const agency=full.services.find(r=>r[1][1]<0)
const finder=q('[name=find]')
finder.value=recipient[0]
finder.dispatchEvent(event('input'))
assert.equal(q('[name=entity]').options.length,2)
change('entity',recipient[0])
assert.ok(q('#spending-output').textContent.includes(recipient[0]))
assert.match(q('#spending-output').textContent,/-\$/)
const recipientURL=location.href
assert.equal(q('#share-url').href,recipientURL)
const figures=q('#share-csv').href
const exported=readFileSync(join(root,'obligations.csv'),'utf8').split('\r\n').find(r=>r.startsWith('recipient,"'+recipient[0]+'"'))
assert.ok(decodeURIComponent(figures).includes(exported.split(',').slice(0,5).join(',')))
q('#keep').click()
change('basis','agency')
change('entity',agency[0])
assert.ok(q('#spending-output').textContent.includes(agency[0]))
assert.equal(location.search,'?'+new URLSearchParams({agency:agency[0]}))
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,recipientURL)
assert.equal(q('#share-csv').href,figures)
q('#spending-filters button[type=reset]').click()
assert.equal(location.search,'')
await open('/changes/')
assert.equal(q('#saved a').href,recipientURL)
await open(recipientURL)
assert.match(q('#difference').textContent,/No changes/)
assert.equal(q('#share-csv').href,figures)
q('#forget').click()
await open('/defense/contracts/?uei=invalid')
assert.ok(q('#spending-output [role=alert]'))
assert.equal(q('#share-csv').hasAttribute('href'),false)
assert.equal(q('#follow').hidden,true)
await open('/defense/contracts/')
q('#keep').click()
await open('/defense/contracts/')
assert.match(q('#difference').textContent,/No changes/)
assert.ok(q('main').textContent.includes(JSON.parse(readFileSync('src/data/prime-months.json')).count.toLocaleString('en-US')))
current.close()
await open('/launches/')
const field=q('[data-search]')
const report=q('[data-manifest] [data-id] td a')
field.value=report.textContent
field.dispatchEvent(event('input'))
assert.equal(report.closest('tr').hidden,false)
for(const key of ['scheduled','other','recent']){
  const visible=[...document.querySelectorAll('[data-group='+key+'] tr:not([hidden])')]
  assert.equal(q('[data-count='+key+']').textContent,String(visible.length))
  assert.ok(visible.every(row=>row.textContent.includes(field.value)))
}
assert(q('.skip-main').hash==='#main-content'&&q('#main-content').tabIndex===-1)
await open('/launches/2026/')
change('exclude',true)
assert.match(q('[role=status].report-status').textContent,new RegExp(subset+' attempts'))
assert([...document.querySelectorAll('#report .table-wrap')].every(node=>node.tabIndex===0))
current.close()
await open('/defense/financials/#outlook-AVAV')
assert(q('#outlook-AVAV #keep'))
const older=JSON.parse(q('#snapshot').textContent)
delete older.records['AVAV outlook 2026-12-08']
await open('/defense/financials/#outlook-AVAV',{baseline:older})
q('#keep').click()
await open('/defense/financials/#outlook-AVAV')
assert.match(q('#difference').textContent,/2026-09-09.*2026-12-08.*1 difference/)
assert.equal(document.querySelectorAll('#changes li').length,1)
assert.match(q('#changes li').textContent,/New disclosure.*AVAV.*2175 to 2275/)
assert.equal(q('#changes li a').hash,'#outlook-AVAV')
q('#forget').click()
current.close()

await open('/launches/?precision=Second&provider=SpaceX')
const visibleMissions=()=>Array.from(document.querySelectorAll('section[id^="mission-"]')).filter(el=>!el.hidden)
assert.equal(visibleMissions().length,Object.values(schedules).filter(m=>m.provider==='SpaceX'&&m.events.some(e=>e.report?.precision==='Second')).length)
q('#schedule-search input').value='Metop'
q('#schedule-search').dispatchEvent(event('submit'))
assert.equal(visibleMissions().length,0)
change('provider','Arianespace')
assert.equal(visibleMissions().length,1)
q('#keep').click()
assert(!q('#forget').hidden)
await open('/launches/?mission=Metop&provider=Arianespace&precision=Second')
assert(!q('#forget').hidden)
q('#forget').click()
q('#schedule-search').dispatchEvent(event('reset'))
assert.equal(visibleMissions().length,Object.keys(schedules).length)
assert.equal(location.search,'')
history.back()
await new Promise(resolve=>window.addEventListener('popstate',resolve,{once:true}))
assert.equal(visibleMissions().length,1)
console.log('Mission search, historical precision, provider, reset, saved URL and Back passed')

await open('/satellites/',{disabled:true})
for(const span of [7,30,90]){
  const radio=q('input[name=orbit-window][value="'+span+'"]')
  radio.click()
  assert(radio.checked)
  const panel=q('[data-span="'+span+'"]')
  assert.equal(panel.querySelectorAll('figure').length,5)
  assert.equal(panel.querySelectorAll('tbody tr[data-day]').length,span)
  for(const [index,figure] of Array.from(panel.querySelectorAll('figure')).entries()){
    const points=figure.querySelectorAll('g[data-day]')
    assert.equal(points.length,span)
    for(const point of points){
      const cell=panel.querySelector('tr[data-day="'+point.dataset.day+'"]').cells[index+1]
      if(!point.dataset.low)assert.equal(cell.textContent.trim(),'No sample')
      else for(const n of [point.dataset.low,point.dataset.high])assert(cell.textContent.includes(n))
    }
  }
}
console.log('All 635 daily chart slots match their table cells across three windows')
