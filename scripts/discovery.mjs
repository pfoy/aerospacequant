// Run after a build. Output is a reviewable inventory of every headline and its destinations.
import {readFileSync,existsSync} from 'node:fs'
import assert from 'node:assert/strict'
import {issuerNames,articleIssuers} from '../src/lib/storyIssuers.mjs'
import news from '../src/data/news.json' with {type:'json'}
import issuers from '../src/data/issuers.json' with {type:'json'}
import paths from '../src/data/issuer-paths.json' with {type:'json'}

const read=file=>readFileSync((process.argv[2]||'dist')+'/'+file,'utf8')
const search=JSON.parse(read('search-index.json'))
const index=new Map(search.map(d=>[d.url,d]))
const site='https://aerospacequant.com'
const routes=[...read('sitemap-index.xml').matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1])
assert.equal(new Set(routes).size,routes.length)
assert.equal(index.size,search.length)
for(const path of index.keys()){
  assert(routes.includes(site+path),path)
  const html=read(path.slice(1)+'index.html')
  assert(html.includes('href="'+site+path+'"')&&!html.includes('noindex, follow'),path)
}
for(const url of routes){
  const path=url.slice(site.length)
  if(/^\/(vehicles|news|guides|calculators|defense|launches)\/.+/.test(path))assert(index.has(path),path)
}
console.log('# Discovery inventory\n\n'+routes.length+' sitemap routes, '+index.size+' search entries and '+news.length+' headlines.\n\n## Search terms and destinations\n')
const profile=t=>'/defense/'+paths[issuers.companies[t].cik]+'/'
for(const [ticker,names] of Object.entries(issuerNames)){
  const path=existsSync('src/data/deep/defense/'+ticker.toLowerCase()+'.json')?profile(ticker):'/defense/companies/'
  const terms=[ticker,...names.split('|')]
  if(ticker==='ECHO')terms.push('SATS')
  for(const name of terms)assert(index.get(path).keywords.includes(name),name)
  console.log('- '+terms.join(', ')+' → '+path)
}
assert.equal(search.filter(d=>d.type==='News').length,news.length)
console.log('\n## Stories in publication order\n')
for(const article of news){
  const path='/news/'+article.slug+'/'
  const item=index.get(path)
  assert.equal(item.title,article.title)
  const html=read(path.slice(1)+'index.html')
  const companies=articleIssuers(article)
  const links=[...html.matchAll(/href="\/defense\/financials\/#([A-Z]+)"/g)].map(m=>m[1])
  assert.deepEqual(links,companies,path)
  for(const ticker of companies){
    assert(html.includes('href="'+profile(ticker)+'"')&&item.keywords.includes(ticker),path)
  }
  if(article.category==='Defense Primes & Earnings'&&!companies.length)
    assert(html.includes('href="/defense/financials/"'),path)
  const cards=[...html.matchAll(/<article class="news-card"[^>]*>(.*?)<\/article>/gs)]
  assert.equal(cards.length,Math.min(news.length-1,3),path)
  const related=cards.map(m=>{
    const urls=[...m[1].matchAll(/href="(\/news\/[^"]+)"/g)]
    assert.equal(urls.length,1,path)
    assert(index.has(urls[0][1])&&urls[0][1]!==path)
    return urls[0][1]
  })
  assert.equal(new Set(related).size,related.length)
  console.log('- ['+article.title+']('+site+path+') · '+(companies.join(', ')||'No named issuer')+(article.category==='Defense Primes & Earnings'?' (earnings desk)':''))
}
