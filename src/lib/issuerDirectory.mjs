import paths from '../data/issuer-paths.json' with {type:'json'}

export const echoChange={
  cik:'0001415404', former:'SATS', current:'ECHO', start:'2008-01-02', effective:'2026-06-24',
  listing:'https://www.sec.gov/Archives/edgar/data/1001082/000114036108004989/form10k.htm',
  notice:'https://ir.echostar.com/news-releases/news-release-details/echostar-changing-stocker-ticker-sats-echo-marking-companys-next'
}

function validDate(date){
  return typeof date==='string' && /^\d{4}-\d{2}-\d{2}$/.test(date) &&
    Number.isFinite(Date.parse(date)) && new Date(date).toISOString().slice(0,10)===date
}

// A legacy URL is permanent. A symbol in a dated record has a narrower meaning.
export function resolveIssuer(entries,symbol,date){
  const ticker=String(symbol).trim().toUpperCase()
  if(date!==undefined&&!validDate(date))return null
  const {former,current,start,effective,cik}=echoChange
  if(ticker===former||ticker===current){
    if(ticker===former ? !date||date<start||date>=effective : date&&date<effective)return null
    return entries.find(e=>e.cik===cik)??null
  }
  return entries.find(e=>e.ticker===ticker)??null
}

export function buildDirectory(companies,annual,ledger){
  const entries=Object.entries(companies).map(([ticker,item])=>{
    const slug=paths[item.cik]
    if(!slug||!/^\d{10}$/.test(item.cik)||!/^[a-z0-9]+$/.test(slug))throw Error('Missing issuer path '+ticker)
    return {...item,ticker,slug,path:'/defense/'+slug+'/'}
  }).sort((a,b)=>a.ticker.localeCompare(b.ticker))
  if(new Set(entries.map(e=>e.path)).size!==entries.length)throw Error('Duplicate issuer path')
  const known=new Set(entries.map(e=>e.cik))
  const periods=new Set()
  for(const row of [...annual,...ledger]){
    const end=row.end??row.fiscalYearEnd
    const key=[row.cik,row.end?'quarter':'annual',end].join('/')
    // CompanyFacts snapshots use the current symbol even for earlier quarters.
    const issuer=resolveIssuer(entries,row.ticker,row.ticker===echoChange.former?end:undefined)
    if(!known.has(row.cik)||issuer?.cik!==row.cik||!validDate(end)||periods.has(key))
      throw Error('Invalid issuer or duplicate period '+key)
    periods.add(key)
  }
  return entries.map(e=>{
    const company=annual.find(r=>r.cik===e.cik)
    const quarters=ledger.filter(r=>r.cik===e.cik).sort((a,b)=>b.end.localeCompare(a.end))
    if(Boolean(company)!==e.existing||!quarters.length)throw Error('Incomplete issuer coverage '+e.ticker)
    return {...e,company,quarters,latest:quarters[0]}
  })
}
