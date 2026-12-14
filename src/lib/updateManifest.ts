import data from '../data/launches.json'
import {manifest} from './manifest.mjs'
const root=document.querySelector('[data-manifest]')
const input=root?.querySelector<HTMLInputElement>('[data-search]')
const rows=new Map(Array.from(document.querySelectorAll<HTMLTableRowElement>('[data-manifest] [data-id]'), r=>[r.dataset.id,r]))
function update(){
  const view=manifest(data,Date.now())
  const freshness=(view.stale?'Stale':'Checked')+' · '+data.fetchedAt.slice(0,10)
  document.querySelectorAll('[data-scheduled]').forEach(n=>n.textContent=view.scheduled.length+' scheduled · sample · '+freshness)
  document.querySelectorAll('[data-age]').forEach(n=>n.textContent=view.stale?'Stale (over 24 hours)':'Within 24 hours')
  if(!root)return
  for(const key of ['scheduled','other','recent'] as const){
    const body=root.querySelector('[data-group="'+key+'"]')
    let count=0
    let position=0
    for(const r of view[key]){
      const row=rows.get(r.id)
      if(!row)continue
      if(!body){row.hidden=true;continue}
      row.querySelector('[data-state]')!.textContent=key==='other'?r.state:''
      row.hidden=input ? !row.textContent?.toLowerCase().includes(input.value.trim().toLowerCase()) : count>=6
      if(!input || !row.hidden)count++
      // Avoid detaching unchanged links on each tick, which loses keyboard focus.
      if(body.children[position]!==row)body.insertBefore(row,body.children[position]??null)
      position++
    }
    const label=root.querySelector('[data-count="'+key+'"]')
    if(label)label.textContent=String(count)
  }
}
input?.addEventListener('input',update)
update()
setInterval(update,30000)
