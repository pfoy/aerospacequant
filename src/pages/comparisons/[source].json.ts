import {releases} from '../../lib/releases'
import {financialView,contractView} from '../../lib/comparisonSources'
import {fiscalRows} from '../../lib/fiscal.mjs'
import {orbitView} from '../../lib/orbits.mjs'
import {scheduleView} from '../../lib/schedule.mjs'
import schedules from '../../data/schedules.json'
import orbit from '../../data/orbit-history.json'
import ledger from '../../data/quarters.json'
import report from '../../data/prime-months.json'

export function getStaticPaths(){
  const sources:Record<string,unknown>={
    financials:{snapshot:financialView,rows:fiscalRows(ledger)},
    contracts:{snapshot:contractView},
    spending:{primes:report.primes,services:report.services,total:report.total,sources:report.sources},
    satellites:{snapshot:orbitView(orbit)},
    launches:{snapshot:scheduleView(schedules)}
  }
  for(const book of releases){
    const {year,observed,stop,failedAt}=book
    const rows=book.rows.map(({id,net,provider,country,vehicle,vehicleId,families,site,status,url}:any)=>
      ({id,net,provider,country,vehicle,vehicleId,families,site,status,url}))
    sources[year]={year,observed,stop,failedAt,rows}
  }
  return Object.entries(sources).map(([source,data])=>({params:{source},props:{data}}))
}
export function GET({props}:{props:{data:unknown}}){
  return Response.json(props.data)
}
