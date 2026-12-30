// Съёмочная установка: ставит карту в состояние кадра сценария и складывает его из нескольких проходов (stage/shot.js).
// Проходы разнесены по времени, пока открыт затвор, поэтому движение смазывается, как в настоящей камере.
// Управляет ею web/film.mjs: load(сценарий) → start() → frame(номер)… → stop(). Язык сценария — films/README.md.
import {makeTitles} from './titles.js'
import {hold,drift,gain} from '../time.js'
import {pace,uSpin,D as MELT} from '../fade.js'
import {MODELS} from '../parts.js'
import {lifeSpec,DEF as LIFE0} from '../life/index.js'
import {spec,defaults,clean} from '../modes/registry.js'
import {compile,survey,sub,len,fov,flatten} from './path.js'
import {view} from '../cells.js'
// с этого числа проходов края гладкие от самого сложения, сглаживать каждый проход отдельно незачем
const LEAN=16
const nap=()=>new Promise(r=>setTimeout(r,4))
export function makeRig(D){
  const titles=makeTitles(D.scene)
  const {R,cam,sun,shot,stage,modes,store,city,LAYERS,life}=D,gz=city.gz,photo=modes.get('photo').m
  let lit=null,litAt=0,F=null,on=false,ms=0,cur=null,last=-2,saved=null,radius=0
  // цель по имени: дом OSM (середина его высоты), ракурс района или координаты
  function find(id){
    const o=store.index.has(id)&&store.get(id);if(o)return[o.x,o.y,gz(o.x,o.y)+o.height/2]
    const v=view(id);if(v)return[v.x,v.y,gz(v.x,v.y)+20];throw new Error('Не нашлось место '+id)
  }
  const load=film=>{titles.clear();F=compile(film,{find,gz,photo:spec(photo),layers:new Set(LAYERS.map(l=>l.id)),life:lifeSpec()});cur=null;last=-2;return{w:F.w,h:F.h,fps:F.fps,samples:F.samples,frames:F.frames,shots:F.shots.map(s=>({name:s.name,sec:s.sec,from:s.from,frames:s.frames}))}}
  // Общие значения для предпросмотра и рендера, если слой не задан в сценарии.
  const stock=id=>!D.hidden.has(id),lives=new Set(['cars','people','riders'])
  const parts=(s,o)=>{const P={};for(const l of LAYERS)P[l.id]=o.part[l.id]??(stock(l.id)?1:0);return P}
  const hired=s=>new Set([...lives].filter(id=>s.layers[id]?s.layers[id].any:stock(id)))
  // подписи попадают в кадр, только если план сам включает их слой
  const tagged=s=>['l:streets','l:houses','l:places','districts','metro'].some(id=>s.layers[id]?.any)
  // смена точных моделей, которая идёт на секунде t: [начало, длительность]
  const melt=(s,t)=>{let r=null;for(const id of MODELS){const q=s.layers[id]?.turn(t);if(q&&(!r||q[0]<r[0]))r=q}return r}
  const speed=(s,t)=>{const q=melt(s,t);pace(q?MELT/q[1]:1)}
  // верх домов и земли под точкой: для проверки траектории
  const cells=new Map();function high(x,y){
    if(!cells.size){const b=store.db.b;for(let i=0;i<store.n;i++){const k=Math.floor(b.x[i]/100)+'_'+Math.floor(b.y[i]/100);(cells.get(k)||cells.set(k,[]).get(k)).push(i)}}
    const g=gz(x,y);let h=g;for(let a=-2;a<3;a++)for(let c=-2;c<3;c++)for(const i of cells.get((Math.floor(x/100)+a)+'_'+(Math.floor(y/100)+c))||[]){
      const o=store.db.b.h[i]/10;if(gz(store.db.b.x[i],store.db.b.y[i])+o<=h||store.hidden.has(i))continue;const P=city.outline(i)?.rs[0];if(!P)continue
      let s=false;for(let i=0,j=P.length-1;i<P.length;j=i++)if(P[i].y>y!==P[j].y>y&&x<(P[j].x-P[i].x)*(y-P[i].y)/(P[j].y-P[i].y)+P[i].x)s=!s
      if(s)h=gz(store.db.b.x[i],store.db.b.y[i])+o}
    return h
  }
  const check=()=>F.shots.map(s=>survey(F,s,high))
  async function start({px=1,samples,browser=false}={}){
    if(D.busy)throw new Error('Карта уже снимает');saved={theme:D.themeName,layers:LAYERS.map(l=>[l.id,l.visible]),photo:modes.get('photo').on}
    await modes.set('photo',true);if(samples)F.samples=samples;D.enter(px,F.detail,browser?[F.w,F.h]:null);ms=performance.now();hold(ms);on=true;last=-2
  }
  function stop(){if(!on)return;on=false;cur=null;titles.clear();hold(null);drift.wind=drift.flow=drift.smog=null;gain.ev=0;modes.unpose();pace(1);life.pose(null);life.hire(null);if(!saved.photo)modes.set('photo',false);for(const [id,v] of saved.layers)if(LAYERS.find(l=>l.id===id).visible!==v)D.setLayer(id,v);D.fade(null);D.theme(saved.theme);city.uni.uGrow.value=1;D.leave()}
  // всё состояние карты в момент t плана s, кроме самой картинки
  // live — показ в панели: over меняет отдельные параметры, still оставляет камеру на месте, солнце двигается не чаще 12 раз в секунду
  function pose(s,t,live=null){
    const o=s.at(t),v=Object.assign(o.v,live?.over),own={};if(live?.over)Object.assign(o,flatten(o.eye,o.look,fov(v.lens,F.w/F.h),v.iso));for(const k in v)if(k.startsWith('photo.'))own[k.slice(6)]=v[k];
    const P=parts(s,o),L={...o.life};for(const k in live?.over||{})if(k.startsWith('layer.'))P[k.slice(6)]=live.over[k]?1:0;else if(k.startsWith('life.'))L[k.slice(5)]=live.over[k]
    for(const l of LAYERS){const x=v['layer.'+l.id]??stock(l.id);if(l.visible!==x)D.setLayer(l.id,x)}
    D.fade(P);speed(s,t);life.pose(L,v.time)
    titles.pose(s.texts,t,v.whiteSky)
    drift.wind=s.drift.wind(t);drift.flow=s.drift.flow(t);drift.smog=s.drift.smog(t);modes.pose('photo',clean(photo,own,defaults(photo)),Math.max(v.photo/100,v.bright?1e-3:0));gain.ev=v.bright;city.uni.uGrow.value=v.grow;D.theme(s.theme)
    if(!live?.still)D.camera(o.pos,o.look,D.fit(o.fov),v.roll);const [y,m,d]=F.date.split('-').map(Number),p={...D.sunPos(y,m,d,v.time)};
    if(v.sunAlt!=null)p.alt=v.sunAlt;if(v.sunAz!=null){const a=v.sunAz*Math.PI/180;p.az=((v.sunAz%360)+360)%360;p.E=Math.sin(a);p.N=Math.cos(a)}
    if(live){const n=performance.now(),far=!lit||Math.abs(lit.alt-p.alt)+Math.abs(lit.az-p.az)>1e-3;if(!far||live.play&&n-litAt<80)return o;litAt=n;lit=p}
    D.sunlight(p);return o
  }
  // показ в панели «Съёмка»: обычный цикл карты рисует сам, здесь только состояние на секунду T ролика
  function live(T,o={}){const s=F.shot(Math.min(F.frames-1,Math.max(0,Math.floor(T*F.fps+1e-6))));if(cur!==s){
      cur=s
      life.hire(hired(s))
    }
    return pose(s,Math.min(s.sec,Math.max(0,T-s.from/F.fps)),o)}
  function refreshTitles(t,white){
    const s=F.shot(Math.min(F.frames-1,Math.max(0,Math.floor(t*F.fps+1e-6))))
    titles.pose(s.texts,t-s.from/F.fps,white)
  }
  function rest(){cur=null;life.hire(null);titles.clear();lit=null;gain.ev=0;drift.wind=drift.flow=drift.smog=null;modes.unpose();pace(1);life.pose(null);D.fade(null);city.uni.uGrow.value=1}
  // куда камера придёт через полторы секунды: клетки там готовятся заранее
  function ahead(s,t){const o=s.at(Math.min(s.sec,t+1.5)),d=len(sub(o.look,o.pos));return{x:o.look[0],y:o.look[1],mpp:2*d*Math.tan(o.fov*Math.PI/360)/D.filmHeight(),r:Math.max(500,Math.min(d*.8,d*Math.tan(o.fov*Math.PI/360)*3))}}
  // дождаться всего, что должно быть в кадре
  async function ready(next,limit=60000){
    const start=performance.now()
    for(;;){
      D.lod(next)
      D.pump()
      if(!D.waits())return true
      if(performance.now()-start>limit)throw new Error('Карта не успела подготовить кадр за минуту')
      await nap()
    }
  }
  // вид для машин и людей на секунду t плана
  const eyeAt=(s,t)=>{const o=s.at(Math.min(s.sec,Math.max(0,t)));return{pos:o.pos,look:o.look,fov:o.fov,life:o.life,time:o.time,aspect:F.w/F.h,uK:2*Math.tan(o.fov*Math.PI/360)/D.filmHeight()/F.detail}}
  const step=dt=>{ms+=dt*1000;hold(ms);D.tick(dt)}
  // кадр i на экран. Кадры подряд идут плавно; после скачка карта сначала догружается и успокаивается
  async function frame(i){
    if(!on)throw new Error('Съёмка не начата');const s=F.shot(i);if(!s)throw new Error('Нет кадра '+i);const cold=s!==cur||i!==last+1,t=(i-s.from)/F.fps,t0=performance.now();let ok=true
    if(cold){
      // точные модели растворяются по своим часам: если кадр попал в середину такой смены, она проходится с начала, иначе отдельный кадр отличался бы от ролика
      const n=i-s.from,q=melt(s,t),j=q?Math.max(0,Math.min(n,Math.ceil(q[0]*F.fps-1e-6)-1)):n;cur=s;life.hire(hired(s));pace(1);pose(s,j/F.fps);pace(1);for(let k=0;k<3;k++){D.scenery(true);ok=await ready(ahead(s,j/F.fps));for(let n=0;n<14;n++){step(.05);D.pump()}}
      for(let k=j+1;k<=n;k++){speed(s,(k-1)/F.fps);step(1/F.fps);pose(s,k/F.fps);ok=await ready(ahead(s,k/F.fps))&&ok}
      life.replay(i-s.from,k=>eyeAt(s,k/F.fps),1/F.fps,s.from+1)}
    else{step(1/F.fps);life.film(eyeAt(s,t),1/F.fps)}
    last=i;const o=pose(s,t);ok=await ready(ahead(s,t))&&ok;D.shade(D.shadowSize());D.before()
    const env=D.scenery(true),q=env.shot,v=o.v,open=F.memory?0:F.shutter/360/F.fps;Object.assign(q,{k:1,n:F.samples,sun:v.shadow,dof:v.dof/100,msaa:F.samples<LEAN})
    // с памятью проходов мало, а сдвиги идут по кругу в 16 кадров. Первый кадр плана складывается целиком: вспоминать ещё нечего
    const N=F.memory&&cold?Math.max(16,F.samples):F.samples;if(F.memory)Object.assign(q,{n:Math.max(16,F.samples),from:cold?0:i*F.samples,pair:F.samples%2===0})
    const wait=performance.now()-t0
    // стекло и вода отражают прошлый кадр: после скачка в нём чужой вид, поэтому сначала несколько пробных проходов
    if(cold){const d=D.camera(o.pos,o.look,o.fov,o.v.roll,false);q.focus=v.focus?v.focus/d:1;city.follow(cam,D.renderBias);for(let n=0;n<3;n++){shot.reset();shot.step(env,d)}}
    shot.reset();for(let n=0;n<N;n++){const a=s.at(Math.min(s.sec,Math.max(0,t+((n+.5)/N-.5)*open))),d=D.camera(a.pos,a.look,a.fov,a.v.roll,false);q.focus=v.focus?v.focus/d:1;city.follow(cam,D.renderBias);uSpin.value=((F.memory?i*F.samples:0)+n)*.618034%1;shot.step(env,d)}
    uSpin.value=0;if(F.memory){D.camera(o.pos,o.look,o.fov,o.v.roll,false);shot.recall(F.samples>1?.2:.12,cold,F.shutter/360)}
    D.over();if(tagged(s)){const n=i-s.from;if(cold){const a=Math.max(0,n-14);for(let k=a;k<n;k++){const e=s.at(k/F.fps);D.camera(e.pos,e.look,e.fov,e.v.roll,false);hold(ms-(n-k)/F.fps*1000);D.labels(k===a,true)}hold(ms);D.camera(o.pos,o.look,o.fov,o.v.roll,false)}else if(!F.memory)D.camera(o.pos,o.look,o.fov,o.v.roll,false);D.labels(cold&&!n)}
    return{ok,wait:Math.round(wait),all:Math.round(performance.now()-t0)}
  }
  // приметы кадров a…b: всё, от чего зависит картинка. Совпали — кусок ролика можно не снимать заново
  function trace(a,b){
    const L=[F.fps,F.shutter,F.date,F.detail,F.memory],w=F.shutter/720/F.fps,D0=defaults(photo),own=v=>Object.entries(v).filter(([k,x])=>!(k.startsWith('photo.')&&x===D0[k.slice(6)]||k.startsWith('life.')&&x===LIFE0[k.slice(5)])).sort((p,q)=>p[0]<q[0]?-1:1)   // настройка со значением по умолчанию — всё равно что её нет
    for(let i=a;i<b;i++){const s=F.shot(i),t=(i-s.from)/F.fps;if(i===a||s.from===i)if(hired(s).size)L.push(s.src,i-s.from);L.push(s.theme,s.texts,s.drift.wind(t),s.drift.flow(t),s.drift.smog(t));for(const d of [-w,0,w]){const {pos,look,fov,v}=s.at(Math.min(s.sec,Math.max(0,t+d)));L.push(pos,look,fov,own(v));}L.push(Object.values(s.at(t).part))}
    return JSON.stringify(L)
  }
  // точки кадра как есть: строки снизу вверх, RGBA. Вызывать сразу после frame
  function pixels(){const g=R.getContext(),w=g.drawingBufferWidth,h=g.drawingBufferHeight,b=new Uint8Array(w*h*4);R.setRenderTarget(null);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,b);return{w,h,b}}
  return{live,refreshTitles,rest,photo,load,check,start,frame,trace,pixels,stop,find,get film(){return F}}
}
