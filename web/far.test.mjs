// Far copies of the models: node --test web/far.test.mjs
import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync,readdirSync} from 'node:fs';import {FAR,LIMIT,differ,mark,plan,point,read,sources} from './far.mjs'
const at=p=>new URL('./public/'+p,import.meta.url),ix=JSON.parse(readFileSync(at('far/index.json'),'utf8')),L=sources()
test('every model has a fresh copy or is marked as drawn whole',()=>{
  assert.equal(Object.keys(ix).length,L.length);for(const l of L)assert.equal(ix[l.id]?.[0],mark(readFileSync(at(l.file))),`${l.id}: run node web/far.mjs`)
  assert.deepEqual(readdirSync(at('far')).filter(f=>f.endsWith('.gzbin')).map(f=>f.slice(0,-6)).sort(),Object.keys(ix).filter(i=>ix[i][1]).sort())
  assert.equal(+readFileSync(new URL('./src/landmarks.js',import.meta.url),'utf8').match(/export const FAR=(\d+)/)[1],FAR)})
test('a copy is lighter than its model and looks like it',()=>{
  const some=L.filter(l=>ix[l.id][1]);some.forEach(l=>assert.ok(ix[l.id][1]<l.tris*.61,l.id))
  for(const l of some.filter((_,i)=>i%60===0)){const g=read(readFileSync(at(l.file))),c=read(readFileSync(at(`far/${l.id}.gzbin`))),s=point(l.h),d=differ(plan(g,s),c,s);assert.equal(c.I.length/3,ix[l.id][1]);assert.ok(d.tone<=LIMIT.tone+.004&&d.point<=LIMIT.point+.01,`${l.name}: ${JSON.stringify(d)}`)}})
