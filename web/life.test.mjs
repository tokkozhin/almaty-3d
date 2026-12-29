// Сеть, машины и прохожие без карты: node --test web/life.test.mjs
import test from 'node:test';import assert from 'node:assert/strict';import {readFileSync} from 'fs';import {gunzipSync} from 'zlib'
import {parse,Net} from './src/life/net.js';import {makeTraffic} from './src/life/drive.js';import {makeCrowd} from './src/life/walk.js';import {makeRiders} from './src/life/ride.js'
const b=gunzipSync(readFileSync(new URL('./public/life.gzbin',import.meta.url))),net=new Net(parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),()=>0)
const R=700,X=1700,Y=1200
let old=null
function town(){old?.clear();const cars=makeTraffic(net,3000);old=cars;const men=makeCrowd(net,3000,cars),E=net.within(X,Y,R);cars.area(X,Y,R,E,1,true);men.area(X,Y,R,E,1,true);return{cars,men}}
const run=({cars,men},sec,each)=>{for(let i=0;i<sec*30;i++){cars.step(1/30);men.step(1/30);each?.(i)}}
test('сеть цела',()=>{assert.ok(net.m>150000);assert.ok(net.crossings.length>200);for(let i=0;i<net.m;i+=997)assert.ok(net.long[i]>.2&&net.long[i]<9000,'длина '+i)})
test('машины едут, не проезжая друг сквозь друга',()=>{
  const t=town();assert.ok(t.cars.cars.length>150,'машин '+t.cars.cars.length);run(t,40);let near=0,n=0,moving=0,jump=0;const was=new Map()
  run(t,20,i=>{for(const c of t.cars.cars){const w=was.get(c.id);if(w&&Math.hypot(c.x-w[0],c.y-w[1])>2.2)jump++;was.set(c.id,[c.x,c.y])}
    if(i%60)return;const L=t.cars.cars;for(let a=0;a<L.length;a++){n++;if(L[a].v>1)moving++;for(let b=0;b<a;b++)if(Math.hypot(L[a].x-L[b].x,L[a].y-L[b].y)<1.5&&Math.abs(L[a].z-L[b].z)<2)near++}})
  console.log({машин:t.cars.cars.length,едут:(moving/n).toFixed(2),столкновений:(near/n).toFixed(4),скачков:jump});assert.ok(moving/n>.4,'едет мало');assert.ok(near/n<.02,'наезжают');assert.ok(jump<5)
})
test('прохожие идут без скачков',()=>{
  const t=town();assert.ok(t.men.all.length>80);const was=new Map();let jump=0;run(t,30,()=>{for(const p of t.men.all){const w=was.get(p.id);if(w&&Math.hypot(p.x-w[0],p.y-w[1])>.35)jump++;was.set(p.id,[p.x,p.y])}});console.log({прохожих:t.men.all.length,скачков:jump});assert.ok(jump<t.men.all.length*.1)
})
test('велосипеды и самокаты едут без скачков и встают плавно',()=>{
  const t=town(),E=net.within(X,Y,R),go=()=>{const b=makeRiders(net,600,t.cars,t.men);b.seed(4);b.area(X,Y,R,E,[3,3],true);return b},B=go(),was=new Map();let jump=0,back=0,near=0,n=0
  assert.ok(B.all.length>30,'ездоков '+B.all.length);assert.ok(new Set(B.all.map(p=>p.type)).size===2)
  const move=(sec,f)=>{for(let i=0;i<sec*30;i++){t.men.step(1/30);B.step(1/30);f?.(i)}}
  move(30,i=>{for(const p of B.all){const w=was.get(p.id);if(w){const d=Math.hypot(p.x-w[0],p.y-w[1]);if(d>.45)jump++;if(p.v<-1e-6)back++}was.set(p.id,[p.x,p.y])}
    if(i%60)return;const L=B.all;for(let a=0;a<L.length;a++){n++;for(let b=0;b<a;b++)if(Math.hypot(L[a].x-L[b].x,L[a].y-L[b].y)<.5)near++}})
  const v=B.all.reduce((s,p)=>s+p.v,0)/B.all.length;B.speed(0);move(6);const stop=Math.max(...B.all.map(p=>p.v))
  console.log({ездоков:B.all.length,'м/с':+v.toFixed(2),скачков:jump,столкновений:near/n,после_остановки:stop});assert.ok(v>1.5);assert.ok(jump<3);assert.equal(back,0);assert.ok(near/n<.03);assert.ok(stop<.05)
  const pos=()=>{const b=go();for(let i=0;i<60;i++)b.step(1/30);return b.all.map(p=>[p.id,p.x,p.y])};t.cars.seed(1);t.men.seed(1);const a=pos();t.cars.seed(1);t.men.seed(1);assert.deepEqual(pos(),a)
})
test('точные стоянки: места по разметке, без лишних поверх',()=>{
  let n=0;const at=[];for(let i=0;i<net.sx.length;i++)at.push([net.sx[i]/20,net.sy[i]/20,net.sh[i]])
  for(const g of JSON.parse(readFileSync(new URL('../districts/bostandyk/stalls.json',import.meta.url))))for(const [a,b,k,z] of g.rows){n+=k
    const x=a[0]+(b[0]-a[0])*.5/k,y=a[1]+(b[1]-a[1])*.5/k,q=at.filter(p=>Math.hypot(p[0]-x,p[1]-y)<1);assert.equal(q.length,1,g.место+' '+x+' '+y);assert.equal(q[0][2]>-32768,z!=null)}
  assert.ok(n>400,'мест '+n)
})
test('повтор даёт то же движение',()=>{const go=()=>{const t=town();t.cars.seed(5);t.men.seed(5);const E=net.within(X,Y,R);t.cars.area(X,Y,R,E,1,true);t.men.area(X,Y,R,E,1,true);run(t,5);return t.cars.cars.slice(0,40).map(c=>[c.id,c.x,c.y])};assert.deepEqual(go(),go())})
test('шаг дешёвый',()=>{const t=town();run(t,3);const a=performance.now();run(t,5);const ms=(performance.now()-a)/150;console.log({мс_на_шаг:+ms.toFixed(2)});assert.ok(ms<6)})
