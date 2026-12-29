// Вид домов: node --test web/looks.test.mjs. Файл от этой же карты, номера цветов в пределах палитры
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=f=>gunzipSync(readFileSync(new URL('./public/'+f,import.meta.url))),head=b=>{const n=b.readUInt32LE(0);return[JSON.parse(b.subarray(4,4+n)),4+n]}
test('looks.gzbin подходит к map.gzbin',()=>{
  const m=read('map.gzbin'),[H,B]=head(m),l=read('looks.gzbin'),[h,at]=head(l);let sum=0
  ;['ik','i0','i1','i2'].forEach((k,q)=>{const [o,n]=H.o[k];assert.equal(n,h.n);for(let i=0;i<n;i++)sum=sum+Math.imul(Math.imul(i,2654435761)+q*2+1,m[B+o+i]|m[B+o+n+i]<<8)|0})
  assert.equal(sum>>>0,h.sum,'порядок домов другой: запустите looks.py');assert.equal(l.length-at,h.n*3)
  assert.ok(h.roof.length<=40&&h.wall.length<=511);for(const c of [...h.roof,...h.wall])assert.match(c,/^#[0-9a-f]{6}$/)
  for(const [id,c] of Object.entries(h.objects))assert.ok(c.length===2&&c.every(k=>k>0&&k<h.wall.length)&&c[0]<128,id)
  for(let i=0;i<h.n;i++){assert.ok((l[at+i]&127)<h.roof.length&&l[at+h.n+i]+(l[at+i]>>7)*256<h.wall.length);const s=l[at+2*h.n+i];assert.ok((s&15)<=2&&s>>4<=2)}
})
