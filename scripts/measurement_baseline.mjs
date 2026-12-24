// Historical coverage inventory. No reader records are accepted or retrieved.
import {readFileSync} from 'node:fs'
import {join} from 'node:path'
import {JSDOM} from 'jsdom'

export function coverage(dist){
  const read=path=>readFileSync(join(dist,path),'utf8')
  const check=(route,selectors)=>{
    const dom=new JSDOM(read(route+'/index.html'))
    for(const selector of selectors){
      if(!dom.window.document.querySelector(selector))throw Error('Missing workflow '+selector)
    }
    dom.window.close()
  }
  check('defense/financials',['#pair-filters','#pair-output','#pair-export[download]'])
  check('defense/companies',['main','link[rel=canonical]'])
  check('privacy',['main'])
  const unavailable={numerator:null,denominator:null,rate:null}
  const missing=Object.fromEntries(['comparisons','sources','exportIntent','exportCompletion','storage',
    'saving','daySeven'].map(key=>[key,{...unavailable}]))
  return {start:'2026-12-14',stopExclusive:'2026-12-21',unit:'UTC day',
    eligibleDaysObserved:0,calendarDays:7,latestPotentialCohort:'2026-12-13',
    evidence:'No approved event source',metrics:missing}
}
