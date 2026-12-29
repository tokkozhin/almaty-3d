import test from 'node:test';import assert from 'node:assert/strict'
import {fades,SOFT,track,ease,curve,motion,compile,survey,far,fov} from './src/film/path.js'
const flat={find:()=>[0,0,50],gz:()=>0}
const film=(x,o={})=>compile({size:[1920,1080],fps:60,shots:[{sec:10,...x}],...o},{...flat,photo:new Map([['ev',{lo:-3,hi:3}],['wind',{lo:0,hi:100}],['clouds',{bool:true}]]),layers:new Set(['trees'])})
test('ключи: проходят через значения и не перелетают',()=>{
  const f=track([[0,0],[2,10],[3,10],[8,-4]]);for(const [t,v] of [[0,0],[2,10],[3,10],[8,-4],[-1,0],[99,-4]])assert.equal(f(t),v)
  for(let t=0;t<8;t+=.01)assert.ok(f(t)<=10+1e-9&&f(t)>=-4-1e-9)
  assert.equal(track([[0,'18:30'],[10,'19:30']])(5),1140);assert.equal(track([[0,1,'hold'],[5,2]])(4.99),1);assert.equal(track([[0,true],[5,false]])(3),true)
  assert.throws(()=>track([[0,'вечер']]));assert.throws(()=>track([[1,2],[1,3]]))})
test('разгон: от 0 до 1, без рывков',()=>{
  for(const e of ['soft','linear','in','out','gentle',[.1,.6]]){const f=ease(e);assert.ok(Math.abs(f(0))<1e-9&&Math.abs(f(1)-1)<1e-9);let p=0;for(let u=0;u<=1;u+=.001){assert.ok(f(u)>=p-1e-9);p=f(u)}}
  const f=ease('soft'),v=u=>(f(u+1e-4)-f(u))/1e-4;for(let u=0;u<.99;u+=.005)assert.ok(Math.abs(v(u+.005)-v(u))<.05)
  assert.throws(()=>ease([.7,.7]))})
test('кривая: через все точки, метры идут ровно',()=>{
  const P=[[0,0,50],[300,40,60],[500,400,90],[480,900,40]],C=curve(P);P.forEach((p,i)=>assert.ok(far(C.at(C.knots[i]),p)<1e-6))
  for(let s=0;s<C.length-2;s+=7)assert.ok(Math.abs(far(C.point(s),C.point(s+1))-1)<.02)})
test('облёт держит расстояние и смотрит на цель',()=>{
  const m=motion({move:'orbit',target:'x',radius:300,height:120,angle:[0,90],ease:'linear'},10,flat);for(let t=0;t<=10;t++){const o=m(t);assert.ok(Math.abs(Math.hypot(o.pos[0],o.pos[1])-300)<1e-6);assert.deepEqual(o.look,[0,0,50])}
  assert.ok(far(m(0).pos,[0,300,120])<1e-6);assert.ok(far(m(10).pos,[300,0,120])<1e-6)})
test('хорошие планы проходят проверку, рваный — нет',()=>{
  const orbit={move:'orbit',target:'x',radius:[600,300],height:[220,90],angle:[200,290]},path={move:'path',points:[{at:[0,0,80]},{at:[300,60,70]},{at:[700,0,90]},{at:[1000,200,120]}]}
  for(const c of [orbit,path]){const F=film({camera:c,sec:20}),r=survey(F,F.shots[0]);assert.deepEqual(r.замечания,[],JSON.stringify(r))}
  const F=film({camera:{move:'path',target:[500,0,0],points:[{at:[0,0,80],sec:0},{at:[300,0,80],sec:9.8},{at:[900,300,80],sec:10}]}});assert.ok(survey(F,F.shots[0]).замечания.length)
  assert.match(survey(film({camera:orbit}),film({camera:orbit}).shots[0],()=>100).замечания.join(),/сквозь/)})
test('сценарий: параметры, кадры, ошибки',()=>{
  const c={move:'orbit',target:'x'},F=film({camera:c,keys:{'photo.ev':[[0,0],[10,2]],'photo.clouds':true,'layer.trees':false,'photo.wind':20}});assert.equal(F.frames,600);assert.ok(Math.abs(F.shots[0].at(5).v['photo.ev']-1)<1e-9);assert.ok(Math.abs(F.shots[0].drift.wind(5)-100)<1e-6)
  for(const k of [{keys:{'photo.нет':1}},{keys:{'photo.ev':9}},{keys:{lens:[[20,50]]}},{sec:0},{camera:{move:'?'}}])assert.throws(()=>film({camera:c,...k}))
  const d=film({camera:{move:'path',target:'x',zoom:'dolly',points:[{at:[0,-200,50]},{at:[0,-600,50]}]},set:{lens:24}}).shots[0];assert.ok(Math.abs(d.at(10).v.lens-72)<.01)
  assert.ok(Math.abs(fov(18,16/9)-2*Math.atan(9/16)*180/Math.PI)<1e-9)})

test('изометрия: место в середине кадра того же размера, камера отходит плавно; стиль по умолчанию — белый макет',()=>{
  const F=film({camera:{move:'path',points:[{at:[0,900,700],look:[0,0,0]}]},keys:{iso:[[0,1],[10,0]]}}),s=F.shots[0],size=o=>far(o.pos,o.look)*Math.tan(o.fov*Math.PI/360),a=s.at(0),b=s.at(10)
  assert.equal(s.theme,'white');assert.ok(Math.abs(a.fov-2)<1e-6);assert.ok(far(b.pos,[0,900,700])<1e-6);for(let t=0;t<=10;t++)assert.ok(Math.abs(size(s.at(t))/size(b)-1)<1e-6);assert.ok(far(s.at(4).eye,b.pos)<1e-6)
  assert.deepEqual(survey(F,s).замечания,[]);assert.throws(()=>film({camera:{move:'path',points:[{at:[0,900,700],look:[0,0,0]}]},set:{bright:9}}))})

test('память кадров: сдвиги двух проходов взаимно гасятся, иначе ролик дрожит',async()=>{
  const {shift}=await import('./src/stage/shot.js')
  for(let i=0;i<64;i+=2){const a=shift(i,{n:16,pair:true}),b=shift(i+1,{n:16,pair:true});for(const k of ['px','sun','lens'])for(const c of [0,1])assert.ok(Math.abs(a[k][c]+b[k][c])<1e-9)}
})
test('торможение камеры сохраняет конец, направление движения и время точек на шкале',async()=>{
  const {cameraTime,pointTime}=await import('./src/film/path.js')
  const s={sec:30,camera:{brake:6}}
  assert.equal(cameraTime(s,24),24)
  assert.equal(cameraTime(s,30),30)
  for(let i=1;i<=300;i++){
    const t=i/10
    assert.ok(cameraTime(s,t)>cameraTime(s,t-.1))
    assert.ok(Math.abs(pointTime(s,cameraTime(s,t))-t)<1e-7)
  }
  assert.ok(30-cameraTime(s,29.9)<.001)
})
test('слои в ролике проявляются плавно, настройки движения — по ключам',()=>{
  const c={move:'orbit',target:'x'},life=new Map([['speed',{lo:0,hi:200}],['drive',{bool:true}]]),make=x=>compile({size:[1920,1080],fps:60,shots:[{sec:10,camera:c,...x}]},{...flat,layers:new Set(['trees','cars']),life})
  const s=make({keys:{'layer.cars':[[0,false],[4,true],[8,false,0]],'layer.trees':[[0,true],[5,false,2]],'life.speed':[[0,100],[4,0]]}}).shots[0],p=(t,k)=>s.at(t).part[k]
  assert.equal(p(3.9,'cars'),0);assert.ok(p(4+SOFT/2,'cars')>.3&&p(4+SOFT/2,'cars')<.7);assert.equal(p(4+SOFT+.01,'cars'),1);assert.equal(p(8.01,'cars'),0)
  assert.ok(p(6,'trees')>.3&&p(6,'trees')<.7);assert.equal(p(7.01,'trees'),0);let was=1;for(let t=5;t<=7;t+=.05){assert.ok(p(t,'trees')<=was+1e-9);was=p(t,'trees')}
  assert.equal(s.at(0).life.speed,100);assert.equal(s.at(9).life.speed,0);assert.ok(s.at(2).life.speed>0&&s.at(2).life.speed<100)
  for(const keys of [{'life.нет':1},{'life.speed':900},{'layer.trees':[[0,true],[5,false,99]]},{'layer.нет':true}])assert.throws(()=>make({keys}))
})
