// Материалы моделей и место на фасаде: node --test web/facade.test.mjs
import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync,readdirSync} from 'node:fs';import {gunzipSync} from 'node:zlib'
import {Mesher,MAT} from './src/mesher.js'
const at=f=>new URL('./public/'+f,import.meta.url)
test('у каждой модели есть материалы, у башни Esentai — стекло',()=>{
  const dirs=['detail',...readdirSync(at('models')).map(d=>'models/'+d)];let n=0
  for(const d of dirs)for(const f of readdirSync(at(d))){if(!f.endsWith('.gzbin'))continue;const b=gunzipSync(readFileSync(at(d+'/'+f)));assert.ok(b.readFloatLE(0)<0,d+'/'+f+': нет материалов, пересоберите модели');const nv=b.readUInt32LE(4),m=b.subarray(12+nv*9,12+nv*10);assert.ok(m.every(v=>v<24),f);if(f==='w1458250144.gzbin')assert.ok(m.includes(12)&&m.includes(3)&&m.includes(21));n++}
  assert.ok(n>600)})
test('четырёхугольник стены помнит место на фасаде',()=>{
  const M=new Mesher([0,0,0],true);M.w={x:0,y:0,dx:1,dy:0,z:1,bay:3.2,floor:3};M.quad([2,0,4],[5,0,4],[5,0,6],[2,0,6],7.5);M.of(MAT.pane,()=>M.quad([2,0,4],[2,1,4],[2,1,6],[2,0,6],7.5))
  const o=M.take(),v=i=>[...o.wal.slice(i*4,i*4+4)].map(x=>+(x/50).toFixed(2));assert.deepEqual(v(0),[22,23,3.2,3]);assert.equal(v(1)[2],0,'у откоса шага осей нет');assert.equal(o.fid[1]%1,.5+5/32)})
