import {readFileSync} from 'node:fs'
import {JSDOM} from 'jsdom'
import assert from 'node:assert/strict'

export function checkCalculators(dist){
 const cases=[
   ['hohmann-transfer','dv-total','3,932 m/s',{h2:200},'0 m/s'],
   ['launch-cost-per-kg','perkg','$6,500 / kg',{massKg:10},'$32,500 / kg'],
   ['mach-speed','kt','918 kt',{altFt:0,mach:1},'661 kt'],
   ['orbital-mechanics','vel','7.66 km/s',{alt:35786},'3.07 km/s'],
   ['radar-horizon','rf-km','36.6 km',{hr:0,ht:0},'0.0 km'],
   ['rocket-delta-v','dv','6,474 m/s',{mf:120},'0 m/s'],
   ['satellite-link-budget','fspl','168.8 dB',{distKm:1100},'174.9 dB'],
   ['thrust-to-weight','twr','1.41',{thrust:9.80665,mass:1},'1.00']
 ]
 for(const [slug,result,initial,edge,expected] of cases){
   const {window}=new JSDOM(readFileSync(dist+'/calculators/'+slug+'/index.html','utf8'),{runScripts:'outside-only'})
   const doc=window.document
   const field=id=>doc.getElementById(id)
   const output=id=>field('out-'+id).textContent
   const change=(id,value)=>{
     const el=field(id)
     el.value=String(value)
     el.dispatchEvent(new window.Event(el.tagName==='SELECT'?'change':'input'))
   }
   const snapshot=()=>[...doc.querySelectorAll('.result-panel [id^="out-"]')].map(e=>e.textContent)
   const staticResults=snapshot()
   for(const script of doc.scripts)if(script.textContent.includes('validExample'))window.eval(script.textContent)
   assert.deepEqual(snapshot(),staticResults,slug+' static values')
   assert.equal(output(result),initial,slug)
   for(const [id,value] of Object.entries(edge))change(id,value)
   assert.equal(output(result),expected,slug)
   if(slug==='hohmann-transfer')assert.match(output('tof'),/^0 min/)
   if(slug==='rocket-delta-v'){
     change('mf',125)
     assert.match(field('calculation-status').textContent,/Final mass/)
   }
   if(slug==='launch-cost-per-kg'){
     change('vehicle','custom')
     change('massKg',30000)
     assert.equal(output('perkg'),'$3,233 / kg')
     change('capacity',29999)
     assert.match(field('calculation-status').textContent,/exceeds/)
     change('vehicle','electron')
     change('massKg',300)
     assert.equal(output('perkg'),'$28,000 / kg')
   }
   const first=Object.keys(edge)[0]
   for(const invalid of ['',-1,Number(field(first).max)+1]){
     change(first,invalid)
     assert.ok(snapshot().every(v=>v==='Unavailable'),slug)
     assert.ok(field('calculation-status').textContent)
   }
   window.close()
 }
 console.log('Eight built calculators passed default, static, edge and invalid-input checks')
}
