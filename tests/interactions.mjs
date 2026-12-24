// Exercise the built client modules in an isolated DOM, without a network or browser profile.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {JSDOM} from 'jsdom'
import schedules from '../src/data/schedules.json' with {type:'json'}

const root=resolve(process.argv[2]||'.runs/phase/dist')
const origin='https://test.invalid'
let count=0,current
const q=selector=>document.querySelector(selector)
const event=name=>new window.Event(name,{bubbles:true})
const change=(key,value)=>{
  const input=q('[name="'+key+'"]')
  if(input.type==='checkbox')input.checked=value
  else input.value=value
  input.dispatchEvent(event('change'))
}

async function open(route){
  current?.close()
  const url=new URL(route,origin)
  const html=readFileSync(join(root,url.pathname,'index.html'),'utf8')
  current=new JSDOM(html,{url}).window
  const w=current
  for(const name of ['window','location','history','document','Event','FormData','Option','HTMLInputElement'])
    Object.defineProperty(globalThis,name,{value:w[name],configurable:true})
  globalThis.addEventListener=w.addEventListener.bind(w)
  globalThis.setInterval=()=>0
  for(const script of document.querySelectorAll('script[type="module"][src]')){
    const name=script.getAttribute('src')
    assert(name.startsWith('/_astro/')&&!name.includes('..'))
    await import(pathToFileURL(join(root,name)).href+'?run='+count++)
  }
  for(const script of document.querySelectorAll('script[type="module"]:not([src])')){
    await import('data:text/javascript;charset=utf-8,'+encodeURIComponent(script.textContent)+'#run='+count++)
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
await open(januaryURL)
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
change('provider','SpaceX')
assert.match(q('#report').textContent,/No matching records/)
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,saved)
assert.match(q('.score').textContent,new RegExp(subset+' attempts'))
q('button[type=reset]').click()
assert.equal(location.search,'')
assert.match(q('.score').textContent,new RegExp(total+' attempts'))
await open(saved)
assert.equal(q('[name=exclude]').checked,true)
await open('/launches/2026/?month=12')
if(!q('[name=month] option[value="12"]:not([data-expired])')){
  assert.match(q('.score').textContent,/outside the published comparison/)
  assert.equal(q('#export').hasAttribute('href'),false)
  q('.score a').click()
  assert.equal(q('#export').href,originalExport)
}
await open('/launches/2026/')
change('family','Falcon 9 #176')
const familyURL=location.href
assert.equal(location.search,'?family=Falcon+9+%23176')
await open(familyURL)
assert.equal(q('[name=family]').value,'Falcon 9 #176')
assert.ok(q('#report').textContent.includes('Falcon 9 #176'))
await open('/launches/2026/?provider=Retired')
assert.equal(q('[name=provider]').value,'Retired')
assert.match(q('#report').textContent,/No matching records/)
await open('/launches/2026/')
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
q('#pair-swap').click()
assert.equal(q('[name=left]').value,'PL')
assert.equal(q('[name=fyA]').value,'2025')
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,selectedPair)
assert.equal(q('#pair-export').href,selectedCSV)
q('#pair-filters button[type=reset]').click()
assert.equal(location.search,'')
await open(selectedPair)
assert.equal(q('#pair-export').href,selectedCSV)
await open('/defense/financials/?left=PL&right=PL')
assert.ok(q('#pair-output [role=alert]'))
assert.equal(q('#pair-export').hasAttribute('href'),false)
await open('/defense/financials/')
change('metric','margin')
assert.match(q('#pair-output').textContent,/Operating margin/)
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
change('basis','agency')
change('entity',agency[0])
assert.ok(q('#spending-output').textContent.includes(agency[0]))
assert.equal(location.search,'?'+new URLSearchParams({agency:agency[0]}))
await new Promise(resolve=>{window.addEventListener('popstate',resolve,{once:true});history.back()})
assert.equal(location.href,recipientURL)
assert.equal(q('#share-csv').href,figures)
q('#spending-filters button[type=reset]').click()
assert.equal(location.search,'')
await open(recipientURL)
assert.equal(q('#share-csv').href,figures)
await open('/defense/contracts/?uei=invalid')
assert.ok(q('#spending-output [role=alert]'))
assert.equal(q('#share-csv').hasAttribute('href'),false)
await open('/defense/contracts/')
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

await open('/launches/?precision=Second&provider=SpaceX')
const visibleMissions=()=>Array.from(document.querySelectorAll('section[id^="mission-"]')).filter(el=>!el.hidden)
assert.equal(visibleMissions().length,Object.values(schedules).filter(m=>m.provider==='SpaceX'&&m.events.some(e=>e.report?.precision==='Second')).length)
q('#schedule-search input').value='Metop'
q('#schedule-search').dispatchEvent(event('submit'))
assert.equal(visibleMissions().length,0)
change('provider','Arianespace')
assert.equal(visibleMissions().length,1)
await open('/launches/?mission=Metop&provider=Arianespace&precision=Second')
q('#schedule-search').dispatchEvent(event('reset'))
assert.equal(visibleMissions().length,Object.keys(schedules).length)
assert.equal(location.search,'')
history.back()
await new Promise(resolve=>window.addEventListener('popstate',resolve,{once:true}))
assert.equal(visibleMissions().length,1)
console.log('Mission search, historical precision, provider, reset, shared URL and Back passed')

await open('/satellites/')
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


import {checkCalculators} from './calculators.mjs'
checkCalculators(process.argv[2])
await open('/defense/companies/')
const matches=()=>Array.from(document.querySelectorAll('.issuers li:not([hidden])'),r=>r.dataset.ticker)
for(const [query,ticker] of [['12927','BA'],['SATS','ECHO'],['PL','PL'],['L3 Harris','LHX'],['Rocket Lab','RKLB']]){
  change('q',query)
  assert.deepEqual(matches(),[ticker])
}
change('coverage','quarterly')
assert.equal(matches().length,0)
q('#company-search button').click()
assert.equal(matches().length,21)
change('coverage','annual')
assert.equal(matches().length,12)
for(const row of document.querySelectorAll('.issuers li')){
  const link=row.querySelector('a[href^="https://www.sec.gov/Archives/"]')
  assert(link.href.includes('/data/'+Number(row.dataset.cik)+'/'))
}
current.close()
