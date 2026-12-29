// Подробная земля: node --test web/relief.test.mjs. Высоты сходятся с рельефом карты, картинки на месте
import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync,statSync} from 'node:fs';import {gunzipSync} from 'node:zlib'
import {parseLand,Land} from './src/land.js';import {shape} from './src/relief.js'
const at=f=>new URL('./public/'+f,import.meta.url),buf=f=>{const b=gunzipSync(readFileSync(at(f)));return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}
test('z.gzbin совпадает с land.gzbin',()=>{
  const L=parseLand(buf('land.gzbin')),land=new Land(L.core),{h,D}=shape(buf('relief/z.gzbin'),L.H.z0);assert.equal(D.length,h.w*h.h*4);let e=0,n=0,d=0
  for(let j=20;j<h.h-20;j+=23)for(let i=20;i<h.w-20;i+=29){const x=h.x0+(i+.5)*(h.x1-h.x0)/h.w,y=h.y1-(j+.5)*(h.y1-h.y0)/h.h,o=(j*h.w+i)*4;e+=Math.abs(D[o+3]/255*5000-land.gz(x,y)-L.H.z0);n++
    const [a,b,c]=land.bary(land.leaf(x,y),x,y),N=L.core.nn;d+=(D[o]-127.5)/127.5*N[a*3]+(D[o+1]-127.5)/127.5*N[a*3+1]}
  assert.ok(e/n<14,'средняя разница высот '+e/n);assert.ok(d/n>.01,'наклоны смотрят в разные стороны')})
test('картинки на месте',()=>{for(const f of['color','kind']){const s=statSync(at(`relief/${f}.webp`)).size;assert.ok(s>1e5&&s<6e6,f)}})
