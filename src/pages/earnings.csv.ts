import {directory} from '../lib/directory'
import {calendar,earningsCSV} from '../lib/earnings.mjs'
import notices from '../data/earnings.json'

export function GET(){
  return new Response(earningsCSV(calendar(directory,notices)),{headers:{'Content-Type':'text/csv;charset=utf-8'}})
}
