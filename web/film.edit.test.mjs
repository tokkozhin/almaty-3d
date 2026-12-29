import test from 'node:test';import assert from 'node:assert/strict';import fs from 'fs'
import * as E from './src/film/edit.js';import {compile,motion,survey,far,fov,mm} from './src/film/path.js'
const P=(x,y,h=80)=>({at:[x,y,h],look:[x+300,y,10]}),flat={find:()=>[0,0,50],gz:()=>0},make=f=>compile({size:[1920,1080],fps:60,...f},{...flat,photo:new Map([['ev',{lo:-3,hi:3}],['wlit',{lo:0,hi:100}],['auto',{lo:0,hi:100}]])})
const film=()=>{const f={shots:[]};E.addShot(f,-1,P(0,0),6);return f}
test('ключи: первый — постоянное значение, дальше анимация, повтор в ту же секунду заменяет',()=>{
  const f=film(),s=f.shots[0];E.setKey(s,'photo.ev',2,1);assert.equal(E.valueAt(f,s,'photo.ev',5),1);E.setKey(s,'photo.ev',4,2);E.setKey(s,'photo.ev',4.01,3);assert.deepEqual(s.keys['photo.ev'],[[2,1],[4,3]])
  E.moveKey(s,'photo.ev',0,9);assert.ok(s.keys['photo.ev'][0][0]<4);E.dropKey(s,'photo.ev',0);E.dropKey(s,'photo.ev',0);assert.equal(E.valueAt(f,s,'photo.ev',0),3);assert.equal(E.valueAt(f,s,'lens',0),35)
  E.setKey(s,'time',1,1170.4);assert.deepEqual(s.keys.time,[[1,'19:30']]);make(f)})
test('точки: порядок, замена, остановка и поворот на месте',()=>{
  const f=film(),s=f.shots[0];make(f);E.setPoint(s,6,P(600,100));E.setPoint(s,3,P(300,0));E.setPoint(s,3,P(310,0));assert.deepEqual(s.camera.points.map(p=>p.sec),[0,3,6]);assert.equal(s.camera.points[1].at[0],310)
  E.setPoint(s,4,{at:[310,0,80],look:[310,300,10]});E.setPoint(s,5,{at:[310,0,80],look:[310,300,10]});const F=make(f),q=F.shots[0];assert.ok(far(q.at(4.5).pos,[310,0,80])<.5);assert.ok(far(q.at(4.5).look,[310,300,10])<1);assert.ok(far(q.at(3.5).pos,[310,0,80])<25)
  E.movePoint(s,1,99);assert.ok(s.camera.points[1].sec<4);E.dropPoint(s,1);while(s.camera.points.length>1)E.dropPoint(s,0);assert.throws(()=>E.dropPoint(s,0));make(f)})
test('точки по времени идут без рывков; linear начинает на ходу',()=>{
  const f=film(),s=f.shots[0];E.setLength(s,12);[[4,250,40],[8,520,30],[12,760,120]].forEach(([t,x,y])=>E.setPoint(s,t,P(x,y)));const F=make(f);assert.deepEqual(survey(F,F.shots[0]).замечания,[])
  const v=q=>far(q.at(.05).pos,q.at(0).pos)/.05;assert.ok(v(F.shots[0])<5);s.camera.ease='linear';assert.ok(v(make(f).shots[0])>20)})
test('облёт превращается в точки и повторяет себя',()=>{
  const s={sec:10,camera:{move:'orbit',target:'x',radius:[600,400],height:[200,120],angle:[20,85],ease:'soft'}},m=motion(s.camera,10,flat);E.toPoints(s,m,()=>0);const n=motion(s.camera,10,flat);for(let t=0;t<=10;t+=.5)assert.ok(far(m(t).pos,n(t).pos)<12,t+' '+far(m(t).pos,n(t).pos))
  const o={sec:5,camera:{move:'orbit',target:'x',radius:300,height:100,angle:[350,350]}};E.orbitFrom(o,1,[100,300,150],[0,0,50],[0,0,50],()=>0);assert.ok(Math.abs(o.camera.angle[1]-378.4)<.1);assert.ok(Math.abs(o.camera.lift[1])<.1);const e=motion(o.camera,5,flat)(5);assert.ok(far(e.pos,[100,300,150])<.5)})
test('записанный пролёт: дрожание уходит, точек мало',()=>{
  const L=[];for(let t=0;t<=8;t+=1/60)L.push({t:t+100,at:[t*50+Math.sin(t*40)*.5,Math.sin(t/3)*200,80],look:[t*50+300,Math.sin(t/3)*200,0]});const q=E.flight(L);assert.ok(q.points.length<=11&&q.points.length>=3);assert.ok(Math.abs(q.sec-8)<.05);assert.throws(()=>E.flight(L.slice(0,20)))
  const f={shots:[{sec:q.sec,camera:{move:'path',ease:'linear',points:q.points}}]},F=make(f);assert.ok(!survey(F,F.shots[0]).замечания.join().includes('рывок'));for(const t of [2,4,6])assert.ok(far(F.shots[0].at(t).pos,[t*50,Math.sin(t/3)*200,80])<8)})
test('замки не пускают правку, планы и длительность',()=>{
  const f=film(),s=f.shots[0];E.setPoint(s,5,P(400,0));E.setKey(s,'lens',2,35);E.setKey(s,'lens',4,50);E.toggleLock(s,'lens');assert.throws(()=>E.setKey(s,'lens',1,20));assert.throws(()=>E.setLength(s,12,true));E.toggleLock(s,'lens');assert.equal(s.lock,undefined)
  assert.equal(E.setLength(s,1),5);E.setLength(s,10,true);assert.deepEqual(s.keys.lens.map(k=>k[0]),[4,8]);assert.equal(s.camera.points[1].sec,10)
  E.toggleLock(s,'*');assert.throws(()=>E.setPoint(s,1,P(1,1)));assert.throws(()=>E.setLength(s,20));const n=E.copyShot(f,0);assert.equal(f.shots[n].lock,undefined);assert.throws(()=>E.dropShot(f,0));E.dropShot(f,1);assert.throws(()=>E.dropShot(f,0))
  E.toggleLock(s,'*');E.copyShot(f,0);assert.deepEqual([E.locate(f,0).i,E.locate(f,10).i,E.locate(f,99).t,E.total(f)],[0,1,10,20])})
test('заготовки и запись в файл',()=>{
  for(const n in E.RECIPES){const f=film();E.recipe(f.shots[0],n);make(f)}
  const f=film();E.setNote(f.shots[0],2,'медленнее');E.setNote(f.shots[0],3,'x');E.setNote(f.shots[0],3,' ');assert.equal(f.shots[0].notes.length,1);assert.deepEqual(JSON.parse(E.format(f)),f)
  const real=JSON.parse(fs.readFileSync(new URL('../films/almaty-утро.json',import.meta.url)));assert.deepEqual(JSON.parse(E.format(real)),real);assert.ok(Math.abs(mm(fov(35,16/9),16/9)-35)<1e-9)})
test('слои текста и белое небо растягиваются вместе с планом',()=>{
  const f=film(),s=f.shots[0]
  s.texts=[{text:'ALMATY',start:1,end:4,fade:.5}]
  E.setKey(s,'whiteSky',0,100);E.setKey(s,'whiteSky',3,0)
  E.setLength(s,12,true)
  const shot=make(f).shots[0]
  assert.deepEqual(shot.texts,[{text:'ALMATY',start:2,end:8,fade:1}])
  assert.equal(shot.at(3).v.whiteSky,50)
  E.setLength(s,5);assert.equal(s.sec,8)
})
test('ключ слоя помнит свою плавность, и ноль тоже',()=>{
  const f=film(),s=f.shots[0];s.keys={...s.keys,'layer.trees':[[0,false],[3,true,0]]};E.setKey(s,'layer.trees',3,false);assert.deepEqual(s.keys['layer.trees'][1],[3,false,0])
})
