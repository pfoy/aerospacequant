import assert from 'node:assert/strict'
import {JSDOM} from 'jsdom'
import {comparison,comparisonModel} from '../src/lib/comparison.mjs'
import {compare,draw,csv} from '../src/lib/annual.mjs'
import data from '../src/data/annual/2026.json' with {type:'json'}

const rows=[['Loss',2,-3],['Missing',null,0],['Flat',0,0],['<script>',-3,2]]
const [down,missing,flat,up]=comparisonModel(rows)
assert.equal(down.delta,-5)
assert.equal(up.delta,5)
assert.equal(down.marks[1].origin,60)
assert.equal(down.marks[1].start,0)
assert.deepEqual(down.marks[2],{origin:50,start:0,width:50})
assert.deepEqual(up.marks[2],{origin:50,start:50,width:50})
assert.equal(missing.delta,null)
assert.equal(missing.marks[0],null)
assert.equal(flat.marks[2].width,0)
assert.equal(comparisonModel([['Zero',0,0]])[0].marks[2].origin,50)
assert.throws(()=>comparisonModel([['Bad','0',2]]),TypeError)
const html=comparison({id:'trial',category:'Fiscal period',periods:['A','B'],rows,title:'<i> & B',unit:'USD'})
const chart=JSDOM.fragment(html)
assert.equal(chart.querySelector('script,i:not(.track i)'),null)
assert.equal(chart.querySelector('h2').textContent,'<i> & B')
assert.equal(chart.querySelectorAll('.missing').length,2)
assert.equal(chart.querySelectorAll('input[type=radio]').length,3)
const values=row=>[...row.querySelectorAll('td:not(.plot)')].map(cell=>cell.textContent)
assert.deepEqual(values(chart.querySelectorAll('tbody tr')[1]),['No data','0','No data'])
assert.deepEqual(values(chart.querySelectorAll('tbody tr')[2]),['0','0','0'])
assert.ok(!html.includes('NaN'))

for(const query of ['','exclude=1&by=vehicle','provider=SpaceX&exclude=1']){
  const params=new URLSearchParams(query)
  const report=JSDOM.fragment(draw(data,params))
  const {months,groups}=compare(data,params)
  const exported=csv(data,params).split('\r\n').slice(2)
  for(const [id,series] of [['monthly',months],['contributions',groups]]){
    const section=report.querySelector('#'+id).parentElement
    const entries=[...section.querySelectorAll('tbody tr')]
    assert.equal(entries.length,series.length)
    if(!entries.length)continue
    assert.equal(section.querySelector('[role=region][tabindex="0"]').getAttribute('aria-labelledby'),id)
    assert.equal(section.querySelectorAll('th[scope=col]').length,4)
    for(const [index,row] of entries.entries()){
      const [name,a,b]=series[index]
      assert.equal(row.querySelector('th[scope=row]').textContent,name)
      assert.deepEqual(values(row).map(Number),[a,b,b-a])
      assert.ok(exported.shift().includes([name,a,b,b-a].map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')))
    }
  }
}
console.log('Chart geometry, missing values, exact tables and export parity passed')
