import assert from 'node:assert/strict'
import {legacyKey,watchKey,read,save,editLists,savedPath,watchlists} from '../src/lib/saved.mjs'

const first={path:'/launches/2026/?exclude=1&month=03',vintage:'2026-12-01',records:{a:'Attempt'},stop:'2026-12-01'}
const second={path:'/defense/financials/#PL',vintage:'2026-12-10',records:{b:0,c:null},scope:'old'}
const original=JSON.stringify([first,second])
const data=new Map([[legacyKey,original]])
const storage={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)}
const migrated=read(storage)
assert.deepEqual(migrated,[{...first,path:'/launches/2026/?month=03&exclude=1'},second])
assert.equal(data.get(legacyKey),original)
assert.equal(JSON.parse(data.get(watchKey)).lists[0].views.length,2)
const edit=(type,list,value,path)=>editLists(storage,{type,list,value,path})
edit('add',null,'Earnings')
edit('rename','Earnings','Reports')
edit('up','Reports')
edit('move','My comparisons','Reports',second.path)
edit('label','Reports','Planet',second.path)
save(storage,{...second,vintage:'2026-12-20'})
assert.equal(read(storage)[0].name,'Planet')
assert.equal(read(storage)[0].vintage,'2026-12-20')
assert.throws(()=>edit('delete','Reports'))
assert.throws(()=>edit('add',null,' reports '))
edit('move','My comparisons','Reports',migrated[0].path)
edit('delete','My comparisons')
edit('down','Reports',null,second.path)
assert.equal(read(storage)[1].path,second.path)
edit('remove','Reports',null,second.path)
assert.deepEqual(read(storage),[migrated[0]])
assert.deepEqual(watchlists(storage).lists.map(l=>l.name),['Reports'])
assert.equal(data.get(legacyKey),original)
for(const raw of ['//example.org/', '/\\example.org/','https://example.org/launches/','/../launches/','/launches/?redirect=https://example.org',
  '/launches/2026/?month=13','/launches/2026/?provider=a&provider=b','/defense/financials/#PLT',
  '/defense/financials/#PL2026-02-31','/launches/#mission-bad','/satellites/#bad','/defense/contracts/?uei=x&agency=y']){
  assert.equal(savedPath(raw),null,raw)
}
assert.equal(savedPath('/launches/?precision=Minute&provider=SpaceX'),'/launches/?provider=SpaceX&precision=Minute')
data.delete(watchKey)
const quota={...storage,setItem(){throw Error('quota')}}
assert.deepEqual(read(quota),migrated)
assert.throws(()=>save(quota,first,true),/quota/)
assert.equal(data.get(legacyKey),original)
assert.throws(()=>read({...storage,setItem(k,v){const value=JSON.parse(v);value.lists[0].views.pop();data.set(k,JSON.stringify(value))}}),/verify/)
assert.equal(data.get(legacyKey),original)
assert.equal(data.has(watchKey),false)
assert.deepEqual(read(storage),migrated)
for(const invalid of ['{','null','{}']){
  data.set(watchKey,invalid)
  assert.throws(()=>save(storage,first))
  assert.equal(data.get(watchKey),invalid)
}
console.log('Verified migration, canonical routes, rejected links, quota failure, malformed data and watchlist edits')
import {portable,restore} from '../src/lib/saved.mjs'
data.clear()
data.set(legacyKey,original)
const file=portable(storage)
const targets=new Set(migrated.map(v=>v.path.split('?')[0]))
data.clear()
restore(storage,file,targets)
assert.equal(portable(storage),file)
for(const text of ['{','null',file, file.replace('Planet','Else'),file.replace('/launches/','//bad/'),
  file.replace('/launches/2026/','/launches/2099/'),file.replace('"a":"Attempt"','"a":{}'),
  file.replace('"a":"Attempt"','"a":"Attempt","b":[]'),file.replace('"version":2','"version":2,"enabled":true')]){
  assert.throws(()=>restore(storage,text,targets))
  assert.equal(portable(storage),file)
}
data.clear()
for(const text of [file.replace('/launches/','//bad/'),file.replace('/launches/2026/','/launches/2099/'),
  file.replace('"a":"Attempt"','"a":{}'),file.replace('"version":2','"version":2,"enabled":true')]){
  assert.throws(()=>restore(storage,text,targets))
  assert(!data.has(watchKey))
}
