import test from 'node:test';import assert from 'node:assert/strict'
import {makeModes,defaults,clean} from './src/modes/registry.js';import {neutral,mix} from './src/stage/env.js';import {makeAir} from './src/stage/scatter.js';import photo from './src/modes/photo/index.js';import shot from './src/modes/shot/index.js';import {offsets} from './src/stage/shot.js'
const box=()=>{const m={};return{getItem:k=>m[k]??null,setItem:(k,v)=>{m[k]=v},m}}
const fog=id=>({id,title:id,params:[{title:'a',on:'use',items:[['d','D',0,10,1,4]]}],presets:{x:{d:9}},make:()=>({apply(e,v,k){if(v.use)e.haze.density+=v.d*k}})})
const run=(m,s)=>{for(let i=0;i<100;i++)m.step(.05)}
test('выключенные режимы не трогают сцену, включённые складываются',async()=>{
  const m=makeModes([fog('a'),fog('b')],{store:box()});assert.equal(m.frame(neutral),null)
  await m.set('a',true);run(m);assert.equal(m.frame(neutral).haze.density,4)
  await m.set('b',true);run(m);assert.equal(m.frame(neutral).haze.density,8)
  m.hide(true);run(m);assert.equal(m.frame(neutral),null);m.hide(false);run(m)
  await m.set('a',false);await m.set('b',false);run(m);assert.equal(m.frame(neutral),null)})
test('настройки: пределы, наборы, хранение',()=>{
  const s=box(),m=makeModes([fog('a')],{store:s});m.tune('a',{d:99,zzz:1});assert.deepEqual(m.get('a').v,{use:true,d:10})
  m.tune('a',{d:NaN,use:'да'});assert.deepEqual(m.get('a').v,{use:true,d:10})
  m.keep('a','мой');m.preset('a','x');assert.equal(m.get('a').v.d,9);m.preset('a','мой');assert.equal(m.get('a').v.d,10)
  const n=makeModes([fog('a')],{store:s});assert.equal(n.get('a').v.d,10);assert.equal(n.get('a').on,false);n.drop('a','мой');assert.equal(n.preset('a','мой'),false)
  s.m['almaty.modes']='{мусор';assert.equal(makeModes([fog('a')],{store:s}).get('a').v.d,4)})
test('две вкладки не стирают наборы друг друга, отказ хранилища виден',()=>{
  const s=box(),a=makeModes([fog('a')],{store:s}),b=makeModes([fog('a')],{store:s});a.tune('a',{d:7});assert.equal(a.keep('a','мой'),true)
  b.tune('a',{d:2});b.keep('a','второй');b.sync();assert.equal(b.get('a').mine['мой'].d,7)
  const n=makeModes([fog('a')],{store:s});assert.deepEqual(Object.keys(n.get('a').mine),['мой','второй'])
  n.drop('a','мой');b.tune('a',{d:3});assert.deepEqual(Object.keys(makeModes([fog('a')],{store:s}).get('a').mine),['второй'])
  const bad=makeModes([fog('a')],{store:{getItem:()=>null,setItem(){throw new Error('нет места')}}});assert.equal(bad.keep('a','мой'),false)})
test('«Фотореализм»: описание и числа в порядке при любом солнце',()=>{
  const d=defaults(photo),keys=Object.keys(d);assert.equal(keys.length,new Set(photo.params.flatMap(g=>[...(g.on?[g.on]:[]),...g.items.map(i=>i[0])])).size)
  for(const g of photo.params)for(const [k,,lo,hi,,x] of g.items)assert.ok(x>=lo&&x<=hi,k)
  for(const [n,p] of Object.entries(photo.presets))for(const k in p)assert.equal(clean(photo,p)[k],p[k],n+': '+k)
  const q=photo.make();for(const alt of[-40,-8,-1,0,2,20,70]){const e=neutral();q.apply(e,d,1,{sun:()=>({alt,az:200})})
    for(const x of[e.sun.i,e.amb.i,e.side.i,e.haze.density,e.sky.gain,...e.sky.sun.toArray(),...e.clouds.c.toArray(),...e.haze.ring.flatMap(c=>c.toArray())])assert.ok(Number.isFinite(x)&&x>=0,alt+': '+x)}
  const e=neutral();q.apply(e,d,0,{sun:()=>({alt:20,az:200})});assert.equal(e.haze.density,0);assert.equal(e.sky.k,0);assert.equal(e.sun.i,0)})
test('«Смог»: выключен по умолчанию, наборы группы меняют только её ползунки, числа в порядке',()=>{
  const g=photo.params.find(g=>g.on==='smog'),own=new Set(g.items.map(i=>i[0])),d=defaults(photo),i=photo.params.indexOf(g);assert.equal(d.smog,false);assert.equal(photo.params[i-1].on,'clouds')
  const at=(v,alt,k=1)=>{const e=neutral();photo.make().apply(e,{...d,...v},k,{sun:()=>({alt,az:200})});return e.smog};assert.equal(at({},20).density,0);assert.equal(at({smog:true},20,0).density,0)
  for(const [n,p] of Object.entries(g.presets)){for(const k in p){assert.ok(own.has(k),n+': '+k);assert.equal(clean(photo,p)[k],p[k],n+': '+k)}
    for(const alt of[-40,-5,0,3,30,70]){const s=at({smog:true,...p},alt);assert.ok(s.density>0);for(const x of[s.soft,...s.amb.toArray(),...s.sun.toArray(),...s.glow.toArray()])assert.ok(Number.isFinite(x)&&x>=0,n+' '+alt)}}
  assert.ok(at({smog:true},-20).glow.r>0);assert.equal(at({smog:true},30).glow.r,0)
  assert.ok(at({smog:true,smsoot:100},30).amb.g<at({smog:true,smsoot:0},30).amb.g/3)})
test('небо: днём голубое, низкое солнце красное, ночь темнее дня',()=>{
  const a=makeAir(1,1),d=a.sky(50),s=a.sky(2),n=a.sky(-10);assert.ok(d.E[2]>d.E[0]);assert.ok(s.sun[0]>s.sun[2]*3);assert.ok(n.E[1]<d.E[1]/500);assert.ok(d.sun[1]>.7)
  console.log('E день',d.E,'закат',s.E,s.sun,'ночь',n.E,'горизонт',s.ring)})
test('«Снимок»: описание в порядке, сдвиги кадров заполняют круг и точку равномерно',()=>{
  const d=defaults(shot);for(const [n,p] of Object.entries(shot.presets))for(const k in p)assert.equal(clean(shot,p)[k],p[k],n+': '+k)
  const e=neutral();shot.make().apply(e,d,1);assert.equal(e.shot.k,1);assert.equal(e.shot.n,64)
  for(const key of['px','sun','lens']){const a=Array.from({length:64},(_,i)=>offsets(i,64)[key]),m=i=>a.reduce((s,p)=>s+p[i],0)/64;assert.ok(Math.abs(m(0))<.06&&Math.abs(m(1))<.06,key);assert.ok(a.every(p=>Math.hypot(...p)<=1))}})
