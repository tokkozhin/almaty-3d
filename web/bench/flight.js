// Замер пролёта на 20 м над гектаром у Esentai: только для разработки, в сборку не входит.
// Открыть карту на dev-сервере и в консоли: const b=await import('/bench/flight.js'); await b.prepare(); await b.fly(); await b.idle()
const C=window.city,_=C._,sleep=ms=>new Promise(r=>setTimeout(r,ms))
export const SITE=[2965,1942],DIR=[-.669,.743],UP=20
// время, занятое колбэками кадра в главном потоке
if(!window.__raf){window.__raf=requestAnimationFrame;window.requestAnimationFrame=f=>window.__raf.call(window,t=>{const a=performance.now();try{f(t)}finally{window.__spent=(window.__spent||0)+performance.now()-a}})}
const pick=(a,q)=>a[Math.min(a.length-1,Math.floor(a.length*q))],r2=v=>+v.toFixed(2)
export const ready=async(ms=60000)=>{const t=performance.now();let ok=0;while(performance.now()-t<ms&&ok<8){const d=C.detailStats(),s=C.stats();ok=d.не_готово||d.в_работе||s.в_очереди?0:ok+1;await sleep(150)}return ok>=8}
export function sun(d='2026-06-21',t=780){const D=document.getElementById('date'),T=document.getElementById('time');D.value=d;T.value=t;T.oninput?.()}
export async function prepare({theme='map',photo=true}={}){
  C.setBare(true);C.setTheme(theme);await C.mode('photo',photo);sun();C.fly({x:SITE[0],y:SITE[1],zoom:86,lens:50,az:138,el:13,grow:1});await sleep(1600)
  if(!await ready())console.warn('карта не успела собраться');return state()
}
export const state=()=>({...C.stats(),...C.detailStats()})
// камера в UP метрах над своей землёй; s — метры вдоль площади от середины гектара
export function place(s){
  const gz=_.city.gz,cx=SITE[0]+DIR[0]*s,cy=SITE[1]+DIR[1]*s,az=(Math.atan2(-DIR[0],-DIR[1])*180/Math.PI+360)%360,D=_.cam.position.distanceTo(_.ctl.target),h=gz(cx,cy)+UP
  let k=D*.97,tx,ty;for(let i=0;i<4;i++){tx=cx+DIR[0]*k;ty=cy+DIR[1]*k;k=Math.sqrt(Math.max(1,D*D-(h-gz(tx,ty))**2))}
  _.ctl.target.set(tx,gz(tx,ty),-ty);_.setView(az,Math.asin((h-gz(tx,ty))/D)*180/Math.PI);return _.cam.position.y-gz(_.cam.position.x,-_.cam.position.z)
}
const nextFrame=()=>new Promise(r=>window.__raf.call(window,r))
export async function fly({from=-120,to=30,sec=15}={}){
  place(from);await sleep(700);await ready();const dt=[],up=[];const I=_.R.info;I.autoReset=false;I.reset();let calls=0,tris=0,low=1e9,bias=0,t0=await nextFrame(),last=t0;window.__spent=0;const began=Date.now()
  for(;;){const t=await nextFrame(),q=(t-t0)/1000/sec;if(q>=1)break;up.push(place(from+(to-from)*q));dt.push(t-last);last=t;const s=C.stats();calls=Math.max(calls,I.render.calls);tris=Math.max(tris,I.render.triangles);I.reset();low=Math.min(low,s.чёткость);bias=Math.max(bias,s.запас)}
  I.autoReset=true;const spent=window.__spent,S=[...dt].sort((a,b)=>a-b);return{began,ended:Date.now(),кадров:dt.length,медиана:r2(pick(S,.5)),p95:r2(pick(S,.95)),p99:r2(pick(S,.99)),пропущено_проц:r2(100*(1-dt.length/(sec*60))),кадр_JS_мс_с:r2(spent/sec),JS_на_кадр:r2(spent/dt.length),вызовов_макс:calls,треугольников_макс:tris,чёткость_мин:low,запас_макс:bias,высота:[r2(Math.min(...up)),r2(Math.max(...up))]}
}
export async function idle(sec=10){place(0);await sleep(3000);await ready();window.__spent=0;let n=0;const t0=performance.now(),began=Date.now(),f=C._.R.info.render.frame;await sleep(sec*1000);return{began,ended:Date.now(),кадр_JS_мс_с:r2(window.__spent/(performance.now()-t0)*1000),отрисовок:C._.R.info.render.frame-f}}
// контрольные ракурсы: сверху и два наклонных с 20 м
export const VIEWS={top:{x:2965,y:1942,az:180,el:89.9,zoom:36,lens:2},se:{s:-62},nw:{s:62,back:true}}
export async function shot(name,to='http://localhost:5299/'){
  const v=VIEWS[name.split('-').pop()];if(v.x){C.fly({...v,grow:1})}else{C.fly({zoom:86,lens:50,el:13});await sleep(1500);if(v.back){DIR[0]*=-1;DIR[1]*=-1;place(-v.s);DIR[0]*=-1;DIR[1]*=-1}else place(v.s)}
  await sleep(1800);await ready();await sleep(900);_.draw();const b=await new Promise(r=>_.R.domElement.toBlob(r,'image/png'));await fetch(to+name+'.png',{method:'POST',mode:'no-cors',body:b});return[b.size,state()]
}
// сравнение способов отрисовки: бруски из extra/esentai.js этого гектара одним InstancedMesh и отдельными сетками с общей геометрией
let kinds=null
export async function furniture(root){
  const T=_.THREE,make=(await import('/@fs'+root+'/districts/bostandyk/extra/esentai.js')).default,L=[],put=(k,x,y,z,w,d,h,a)=>{if(k==='paths'&&Math.abs(x-SITE[0])<60&&Math.abs(y-SITE[1])<60)L.push([x,y,z,w,d,h,a])}
  make({solid:put,put,gz:(x,y)=>_.city.gz(x,y)+.46,roads:[],onRoad:()=>false,segments:()=>{},along:()=>{},WHITE:0,SOFT:0,GREY:0,METAL:64,WOOD:128})
  const g=new T.BoxGeometry(),m=new T.MeshLambertMaterial({color:0x888888}),one=new T.InstancedMesh(g,m,L.length),many=new T.Group(),o=new T.Object3D()
  L.forEach(([x,y,z,w,d,h,a],i)=>{o.position.set(x,y,z);o.rotation.set(0,0,a);o.scale.set(w,d,h);o.updateMatrix();one.setMatrixAt(i,o.matrix);const q=new T.Mesh(g,m);q.matrixAutoUpdate=false;q.matrix.copy(o.matrix);many.add(q)})
  for(const q of [one,...many.children])q.castShadow=q.receiveShadow=true;one.computeBoundingSphere();kinds={общая:one,поштучно:many};return{предметов:L.length,байт_матриц:L.length*64}
}
export async function show(k){for(const q of Object.values(kinds))q.removeFromParent();if(kinds[k]){_.city.world.add(kinds[k]);kinds[k].updateMatrixWorld(true)}_.fitShadow();await sleep(400);return{}}
// вид с точки панорамы: eye — метры карты и высота над землёй, курс и наклон в градусах, угол обзора по вертикали
export async function eye(name,x,y,h,head,pitch,fov=60,to='http://localhost:5299/'){
  C.fly({x,y,zoom:90,lens:50,el:13,az:(head+180)%360,grow:1});await sleep(1600);await ready()
  const c=_.cam,q=c.quaternion.clone(),p=c.position.clone(),keep=[c.fov,c.near],a=head*Math.PI/180,b=pitch*Math.PI/180;c.position.set(x,_.city.gz(x,y)+h,-y);c.lookAt(c.position.x+Math.sin(a)*Math.cos(b),c.position.y+Math.sin(b),c.position.z-Math.cos(a)*Math.cos(b))
  c.fov=fov;c.near=.2;c.updateProjectionMatrix();c.updateMatrixWorld(true);_.draw();const f=await new Promise(r=>_.R.domElement.toBlob(r,'image/png'));await fetch(to+name+'.png',{method:'POST',mode:'no-cors',body:f})
  c.position.copy(p);c.quaternion.copy(q);[c.fov,c.near]=keep;c.updateProjectionMatrix();c.updateMatrixWorld(true);return f.size
}
