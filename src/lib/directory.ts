import issuers from '../data/issuers.json'
import primes from '../data/defense_primes.json'
import ledger from '../data/quarters.json'
import {buildDirectory} from './issuerDirectory.mjs'

type Entry = {
  ticker:keyof typeof issuers.companies
  cik:string
  name:string
  slug:string
  path:string
  company?:typeof primes.companies[number]
  quarters:typeof ledger
  latest:typeof ledger[number]
}
export const directory:Entry[]=buildDirectory(issuers.companies,primes.companies,ledger)
export const profilePaths=Object.fromEntries(directory.map(e=>[e.ticker,e.path]))
