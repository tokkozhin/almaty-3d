// Слои «Машины», «Люди», «Велосипеды и самокаты»: отдельный модуль. Пока все выключены, не грузится и не считается ничего.
// Движение живёт только в круге перед камерой; дальше машина меньше пары точек экрана и не видна. Настройки хранятся в браузере.
import {file,unpack} from '../cells.js'
import {now as clockMs} from '../time.js'
import {parse,Net,hash,ROAD,WALK} from './net.js'
import {makeTraffic,typeOf,colorOf,FLEET} from './drive.js'
import {makeCrowd} from './walk.js'
import {makeRiders} from './ride.js'
import {makeDraw,LIFE} from './draw.js'
import {TALL} from './folk.js'
import {makePlate} from './plate.js'
import {mark} from '../modes/panel.js'
const KEY='almaty.life',CELL=352
// ключ, название, от, до, шаг, по умолчанию, единица, подсказка
export const TUNE={
  cars:[['cars','Плотность движения',0,300,5,100,'%','100 % — обычный день, 200 % и больше — час пик'],['parked','Припаркованные',0,100,5,60,'%','Сколько мест на парковках и у обочин занято'],['speed','Скорость машин',0,200,5,100,'%','0 — плавно останавливаются']],
  people:[['people','Количество людей',0,400,5,100,'%'],['pace','Скорость шага',0,200,5,100,'%','0 — останавливаются']],
  riders:[['bikes','Велосипеды',0,400,5,100,'%','Часть из них — курьеры с коробом'],['kicks','Самокаты',0,400,5,100,'%'],['roll','Скорость езды',0,200,5,100,'%','0 — плавно останавливаются']]}
export const FLAGS={cars:[['drive','В движении',true],['clock','Меньше машин ночью',true],['lights','Фары ночью',true]],people:[['walk','В движении',true],['late','Меньше людей ночью',true]],riders:[['ride','В движении',true],['rlate','Меньше ночью',true],['lamps','Фонари ночью',true]]}
export const KINDS=Object.keys(TUNE)
const LIST=Object.values(TUNE).flat(),SWITCH=Object.values(FLAGS).flat();export const DEF=Object.fromEntries([...LIST.map(t=>[t[0],t[5]]),...SWITCH.map(f=>[f[0],f[2]])])
// для съёмки: ключ → пределы и название
export const lifeSpec=()=>new Map([...LIST.map(([k,title,lo,hi,step])=>[k,{lo,hi,step,title}]),...SWITCH.map(([k,title])=>[k,{bool:true,title}])])
export const ownerOf=k=>KINDS.find(id=>[...TUNE[id],...FLAGS[id]].some(t=>t[0]===k))
export function clean(s={}){const o={...DEF};for(const [k,,lo,hi] of LIST)if(Number.isFinite(s?.[k]))o[k]=Math.min(hi,Math.max(lo,s[k]));for(const k in DEF)if(typeof DEF[k]==='boolean'&&typeof s?.[k]==='boolean')o[k]=s[k];return o}
// доля от дневного потока по часам
const CARS=[.22,.14,.1,.09,.12,.25,.5,.9,1.15,1.05,.95,.95,1,1,1,1,1.05,1.15,1.25,1.15,.9,.7,.5,.34],MEN=[.08,.04,.03,.03,.05,.12,.35,.75,1,.9,.9,1,1.1,1.1,1,1,1.05,1.2,1.25,1.15,.95,.7,.4,.18]
export const byHour=(L,t)=>{const h=((t/60)%24+24)%24,i=Math.floor(h);return L[i]+(L[(i+1)%24]-L[i])*(h-i)}
const smooth=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)}
export function makeLife({city,R,scene,cam,lights,mobile,kick,hour,ready}){
  let own=clean();try{own=clean(JSON.parse(localStorage.getItem(KEY)))}catch{}
  let v=own,posed=false,clockAt=null,run=null;const P={cars:0,people:0,riders:0},time=()=>clockAt??hour()   // P — доля показа слоя; run — какие слои считаются в этом плане ролика
  const on={cars:false,people:false,riders:false},gz=city.gz;let net=null,load=null,draw=null,cars=null,men=null,bikes=null,flat=false,view=null,seen='',spots=null,steps=0,stillKey='',cells=new Map(),failed=false
  city.rope.root.visible=city.pistes.root.visible=false;cam.layers.enable(LIFE);for(const l of lights)l.layers.enable(LIFE);
  const plate=makePlate(R,scene,cam),Rmax=mobile?550:1400,TINY=3.2/Math.min(2,Math.max(1,globalThis.devicePixelRatio||1)),   // меньше стольких точек предмет не рисуется
    live=()=>!!net&&!flat&&(on.cars||on.people||on.riders)
  async function start(){
    if(load)return load
    return load=(async()=>{const D=parse(await(await unpack(await file('life.gzbin'))).arrayBuffer());net=new Net(D,gz);cars=makeTraffic(net,mobile?700:3000);men=makeCrowd(net,mobile?500:3000,cars);bikes=makeRiders(net,mobile?200:1200,cars,men);cars.seed(1);men.seed(2);bikes.seed(3)
      spots=new Map();for(let i=0;i<D.sx.length;i++){const k=Math.floor(D.sx[i]/20/CELL)*4096+Math.floor(D.sy[i]/20/CELL),a=spots.get(k);a?a.push(i):spots.set(k,[i])}
      draw=makeDraw(city);city.world.add(draw.root);rates();changed()
    })().catch(e=>{failed=true;load=null;console.error('Машины и люди не загрузились',e)})
  }
  const changed=()=>{seen=stillKey='';kick()}
  // куда смотрит камера: круг на земле, где предмет размером size ещё не меньше px точек
  function circle(size,px,top){
    const {p,q,fov,aspect,uK}=view,h=Math.max(2,p[2]-gz(q[0],q[1])),dx=q[0]-p[0],dy=q[1]-p[1],f=Math.hypot(dx,dy)||1,D=Math.hypot(dx,dy,q[2]-p[2]),reach=size/px/uK
    if(fov<8){const m=D*Math.tan(fov*Math.PI/360),r=Math.hypot(m*aspect,m/Math.max(.15,h/D));return D>reach?null:[q[0],q[1],Math.min(top,r*1.05+30)]}
    const el=Math.atan2(p[2]-q[2],f),a=fov*Math.PI/360,near=el+a>1.5?-h*Math.tan(el+a-Math.PI/2):h/Math.tan(el+a),far=Math.min(reach,el-a>.02?h/Math.tan(el-a):1e9,near+top*2);if(far<=near||h>reach)return null
    const c=(near+far)/2,w=Math.hypot(far,h)*Math.tan(a)*aspect;return[p[0]+dx/f*c,p[1]+dy/f*c,Math.min(top,Math.hypot((far-near)/2,w*.8)+25)]
  }
  function look(p,q,fov,aspect,uK){view={p,q,fov,aspect,uK}}
  const eye=ctl=>{const p=cam.position;look([p.x,-p.z,p.y],[ctl.x,-ctl.z,ctl.y],cam.fov,cam.aspect,city.uni.uK.value||2*Math.tan(cam.fov*Math.PI/360)/innerHeight)}
  let CA=null,MA=null,BA=null
  // круг сдвинулся заметно — пересчитать дороги в нём; прыжок в новое место заполняет его сразу
  function area(){
    if(!live()||!view)return;const go=(old,c,run,k)=>{if(!c){if(old)run([0,0,0],1);return null}const d=old?Math.hypot(c[0]-old[0],c[1]-old[1]):1e9;if(old&&d<old[2]*.1+4&&Math.abs(c[2]/old[2]-1)<.12&&old[3]===k)return old;run(c,d>(old?.[2]||0)*1.1?1:old[3]!==k?2:0);   // 2 — сменилась плотность: новые проявляются плавно
    return[...c,k]}
    const dc=on.cars?v.cars/100*(v.clock?byHour(CARS,time()):1):0,dm=on.people?v.people/100*(v.late?byHour(MEN,time()):1):0,late=v.rlate?byHour(MEN,time()):1,db=on.riders?[v.bikes/100*late,v.kicks/100*late]:[0,0],kc=dc.toFixed(2),km=dm.toFixed(2)
    CA=go(CA,on.cars?circle(4.8,TINY,Rmax):null,(c,fill)=>{const E=c[2]?net.within(c[0],c[1],c[2]):new Set();cars.area(c[0],c[1],c[2],E,dc,fill);net.prune(E)},kc)
    MA=go(MA,on.people?circle(TALL,TINY*1.2,mobile?260:480):null,(c,fill)=>men.area(c[0],c[1],c[2],c[2]?net.within(c[0],c[1],c[2]):new Set(),dm,fill),km)
    BA=go(BA,on.riders?circle(1.7,TINY*1.2,mobile?260:520):null,(c,fill)=>bikes.area(c[0],c[1],c[2],c[2]?net.within(c[0],c[1],c[2]):new Set(),db,fill),db.map(x=>x.toFixed(2)).join())
  }
  function step(dt){for(let n=Math.max(1,Math.ceil(dt/.05-1e-6)),h=dt/n;n--;){if(on.cars&&v.drive)cars.step(h);if(on.people&&v.walk)men.step(h);if(on.riders&&v.ride)bikes.step(h)}}
  // ---- что попало в кадр → строки чисел для видеокарты
  let E=null,ox=0,oy=0,cx=0,cy=0,cz=0,uK=1
  function sight(){cam.updateMatrixWorld();const a=cam.projectionMatrix.elements,b=cam.matrixWorldInverse.elements;E=new Float64Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++){let s=0;for(let k=0;k<4;k++)s+=a[i+k*4]*b[k+j*4];E[i+j*4]=s}
    cx=cam.position.x;cy=-cam.position.z;cz=cam.position.y;uK=city.uni.uK.value}
  function aim(){const u=Math.round((view?.q[0]||0)/500)*500,w=Math.round((view?.q[1]||0)/500)*500;if(u!==ox||w!==oy){ox=u;oy=w;stillKey=''}draw.root.position.set(ox,oy,0);draw.root.updateMatrixWorld()}
  // размер предмета на экране или 0, если он вне кадра. Поле вокруг кадра оставлено для теней
  function px(x,y,z,size,pad){const X=x,Y=z,Z=-y,w=E[3]*X+E[7]*Y+E[11]*Z+E[15];if(w<=-pad)return 0;const m=pad*2/(innerHeight*uK*Math.max(1,Math.hypot(x-cx,y-cy,z-cz)));const k=Math.max(w,.01),a=Math.abs(E[0]*X+E[4]*Y+E[8]*Z+E[12]),b=Math.abs(E[1]*X+E[5]*Y+E[9]*Z+E[13]);if(a>k*(1+m)||b>k*(1+m))return 0;return size/(Math.max(1,Math.hypot(x-cx,y-cy,z-cz))*uK)}
  const spot=k=>{let L=cells.get(k);if(L)return L;L=[];for(const i of spots.get(k)||[]){const x=net.sx[i]/20,y=net.sy[i]/20,r=hash(i),side=net.sf[i],type=typeOf(hash(i+3e6),false),b=FLEET[type].b/2,yaw=net.sa[i]/256*Math.PI*2+(side||hash(i+9e6)<.45?0:Math.PI),c=Math.cos(yaw)*b,s=Math.sin(yaw)*b,a=gz(x+c,y+s),d=gz(x-c,y-s);if(type===4&&hash(i+5e6)<.5)continue
    // места из разных рядов местами пересекаются: вторую машину туда не ставим
    if(L.some(q=>{const u=q[1]-x,w=q[2]-y;if(u*u+w*w>36)return false;const e=Math.cos(q[4])*1.5,f=Math.sin(q[4])*1.5;for(const m of[-1,0,1])for(const n of[-1,0,1])if(Math.hypot(u+e*m-c/b*1.5*n,w+f*m-s/b*1.5*n)<1.95)return true;return false}))continue
    const deck=net.sh[i]>-32768;L.push([type,x,y,deck?Math.max(net.sh[i]/20+.02,(a+d)/2+ROAD+.02):(a+d)/2+(side?WALK:ROAD+.02),yaw,deck?0:Math.atan2(a-d,b*2),colorOf(type,hash(i+6e6)),hash(i+7e6),r*(side?1.25:1)])}cells.set(k,L);if(cells.size>400)cells.delete(cells.keys().next().value);return L}
  function parked(){
    const key=[...cam.matrixWorld.elements,cam.fov,cam.aspect,uK,on.cars,P.cars,v.parked,ox,oy].join();if(key===stillKey)return false;stillKey=key;const S=draw.still;S.begin();const C=on.cars&&P.cars>0&&v.parked>0?circle(4.6,TINY,Rmax*1.1):null
    if(C){const f=v.parked/100;for(let i=Math.floor((C[0]-C[2])/CELL);i<=(C[0]+C[2])/CELL;i++)for(let j=Math.floor((C[1]-C[2])/CELL);j<=(C[1]+C[2])/CELL;j++)if(spots.has(i*4096+j))for(const [t,x,y,z,yaw,pitch,color,seed,r] of spot(i*4096+j)){if(r>=f)continue;const p=px(x,y,z,FLEET[t].l,9);if(p<TINY)continue;const a=P.cars*smooth(TINY,TINY*1.9,p)*(1-smooth(C[2]*.92,C[2],Math.hypot(x-C[0],y-C[1])));if(a>.01)S.car(t,x-ox,y-oy,z,yaw,pitch,0,0,a,color,0,seed,p,0)}}
    S.end();return true
  }
  // канатка и экран телебашни: свои часы, поэтому работают и без слоёв движения. clock — секунды показа; при съёмке их ведёт ролик
  let clock=0,look0=0;const still=matchMedia('(prefers-reduced-motion:reduce)').matches,shown=()=>!flat&&(city.rope.busy||city.pistes.busy||city.led.busy)
  function shows(alt){sight();const night=1-smooth(-5,1.5,alt),a=flat?0:city.airPart;city.rope.paint(clock,a,night,px);city.pistes.paint(clock,a,night,px,city.snowNow);city.led.paint(clock,alt,time(),px,flat?0:1)}
  // full — рисуется вся карта; иначе только движущееся поверх готовой картинки
  function paint(sun,alt){
    shows(alt);if(!draw)return;draw.root.visible=live()&&!!view;if(!draw.root.visible)return
    aim();draw.sun.value.set(sun.x,-sun.z,sun.y);const night=1-smooth(-5,1.5,alt);draw.night.value=v.lights?night:0;draw.lamps.value=v.lamps?night:0;parked();const S=draw.moving;S.begin()
    if(on.cars&&P.cars>0)for(const c of cars.cars){const p=px(c.x,c.y,c.z,c.l,12);if(p<TINY)continue;S.car(c.type,c.x-ox,c.y-oy,c.z,c.yaw,c.pitch,c.steer,c.spin,P.cars*c.f*smooth(TINY,TINY*1.9,p),c.color,c.a<-.5||c.v<.3?1:0,c.mood%1,p,1)}
    if(on.people&&P.people>0)for(const m of men.all){const p=px(m.x,m.y,m.z,TALL,5);if(p<TINY)continue;S.man(m.kind,m.x-ox,m.y-oy,m.z,m.yaw,m.gait,m.phase,P.people*m.f*smooth(TINY,TINY*1.8,p),m.seed,m.size,p)}
    if(on.riders&&P.riders>0)for(const m of bikes.all){const p=px(m.x,m.y,m.z,1.7,5);if(p<TINY)continue;S.ride(m.kind,m.x-ox,m.y-oy,m.z,m.yaw,m.pitch,m.gait,m.phase,P.riders*m.f*smooth(TINY,TINY*1.8,p),m.spin,m.roll,m.seed,m.size,p)}
    S.end()
  }
  const L=[],note=()=>L.forEach(f=>f())
  const rates=()=>{cars?.speed(v.speed/100);men?.speed(v.pace/100);bikes?.speed(v.roll/100)}
  // пока открыт ролик, ползунки меняют только показ: в браузере ничего не сохраняется
  function tune(d){v=clean({...v,...d});if(!posed){own=v;try{localStorage.setItem(KEY,JSON.stringify(v))}catch{}}rates();changed();note()}
  function pose(x,t){if(!x){if(posed){posed=false;clockAt=null;v=own;rates();changed();note()}return}posed=true;clockAt=t;const n=clean(x);if(LIST.some(q=>n[q[0]]!==v[q[0]])||SWITCH.some(q=>n[q[0]]!==v[q[0]])){v=n;rates();if(!run)kick()}}
  const wipe=id=>{if(!net)return;({cars,people:men,riders:bikes})[id].clear();if(id==='cars')CA=null;else if(id==='people')MA=null;else BA=null}
  const set=(id,x)=>{if(on[id]===x)return;on[id]=x;if(x&&!net){failed=false;start()}if(!x)wipe(id);if(!live()&&!shown())plate.free();changed()}
  let last=0
  return{
    plate,get v(){return v},tune,pose,tell:note,DEF,get on(){return{...on}},get active(){return live()},get pending(){return load&&!net&&!failed?1:0},look,eye,area,paint,
    // доли показа слоёв 0…1; пока слой гаснет, движение продолжается. want — включён ли слой
    part(Q,want){for(const id of KINDS){const x=Q[id]>0||want(id)||!!run?.has(id);if(P[id]!==Q[id]){P[id]=Q[id];stillKey=''}set(id,x)}},
    // план ролика: слои, которые в нём хоть раз видны, считаются с первого кадра
    hire(ids){run=ids;if(ids)for(const id of KINDS)set(id,ids.has(id))},
    hide(x){if(flat!==x){flat=x;changed()}},
    // шаг обычного показа. true — что-то сдвинулось и кадр надо перерисовать
    tick(at,moving){const t=clockMs(),dt=Math.min(.1,Math.max(0,(t-last)/1000));last=t;if(!still)clock+=dt;const show=!still&&shown();if(!live())return show;eye(at);if(moving||!CA&&on.cars||!MA&&on.people||!BA&&on.riders||++steps%20===0)area()
      const run=on.cars&&v.drive&&(cars.cars.length||cars.want>=.5)||on.people&&v.walk&&(men.all.length||men.want>=.5)||on.riders&&v.ride&&(bikes.all.length||bikes.want>=.5);   // пусто, но должны быть — счёт идёт, иначе новые не появятся
      if(run)step(dt);return!!run||show},
    // съёмка: движение считается от начала плана по кадрам, поэтому любой кадр одинаков, с какого бы ни начали
    replay(n,at,dt,seed=1){clock=(seed-1+n)*dt;if(!live())return;cars.seed(seed);men.seed(seed+1);bikes.seed(seed+2);CA=MA=BA=null;const f=k=>{const o=at(k);pose(o.life,o.time);look(o.pos,o.look,o.fov,o.aspect,o.uK);area()};f(0);for(let i=0;i<150;i++)step(.05);for(let k=1;k<=n;k++){if(k%6===0)f(k);else{const o=at(k);pose(o.life,o.time)}step(dt)}steps=n},
    film(o,dt){clock+=dt;if(!live())return;pose(o.life,o.time);steps++;if(steps%6===0){look(o.pos,o.look,o.fov,o.aspect,o.uK);area()}else if(!view)look(o.pos,o.look,o.fov,o.aspect,o.uK);step(dt)},
    listen(f){L.push(f)},
    stats:()=>({машин:cars?.cars.length||0,людей:men?.all.length||0,ездоков:bikes?.all.length||0,...(draw?.stats()||{})}),_:{get net(){return net},get cars(){return cars},get men(){return men},get bikes(){return bikes},get draw(){return draw},get areas(){return[CA,MA,BA]},get clock(){return clock},set clock(x){clock=x}}
  }
}
// ползунки слоя для панели
export function sliders(life,id){
  const E=(t,c,...k)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...k);return e},box=E('div','mrows lifeset'),R=[]
  for(const [k,title,lo,hi,step,d,unit,hint] of TUNE[id]){
    const r=E('input','rng'),n=E('input','mnum0'),back=E('button','mx','↺'),l=E('div','msl',E('span','',mark('life.'+k,title),title,back),E('span','mval',n,unit),r);if(hint)l.title=hint
    Object.assign(r,{type:'range',min:lo,max:hi,step});Object.assign(n,{type:'number',min:lo,max:hi,step});r.setAttribute('aria-label',title);n.setAttribute('aria-label',title+', число');back.type='button';back.title='Вернуть '+d+' '+unit;back.setAttribute('aria-label',title+': вернуть по умолчанию')
    back.onclick=()=>life.tune({[k]:d});r.oninput=()=>life.tune({[k]:+r.value});n.onchange=()=>{if(n.value!=='')life.tune({[k]:+n.value});n.value=life.v[k]}
    R.push(()=>{r.value=life.v[k];if(document.activeElement!==n)n.value=life.v[k];back.style.visibility=life.v[k]===d?'hidden':''});box.append(l)
  }
  const show=()=>R.forEach(f=>f());life.listen(show);show();return box
}
