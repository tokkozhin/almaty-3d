import {makeLooks} from './looks.js';import {cellmap} from './cellmap.js';import {makeForest} from './forest.js';
import {districts,view as place} from './cells.js';
import {makeAtmosphere} from './atmosphere.js';import {makeStage} from './stage/stage.js';import {makeShot} from './stage/shot.js';import {neutral} from './stage/env.js';import {makeModes} from './modes/registry.js';import {makePanel} from './modes/panel.js';
import {makeLife,sliders,FLAGS} from './life/index.js';
import {makeParts} from './parts.js';import {makeRig} from './film/rig.js';import {makeStudio} from './film/studio.js';
import {makeCull} from './cull.js';import {still} from './still.js';
import {t,en} from './i18n.js';
import './style.css';
import * as THREE from 'three';
import {MapControls} from 'three/addons/controls/MapControls.js';
import {load,FeatureStore} from './store.js';import {buildCity} from './city.js';import {Router} from './router.js';import {makeOverlay} from './overlay.js';import {openDetail} from './landmarks.js';import {makeBorders} from './borders.js';import {makeMotion,SCALE} from './motion.js';import {makeRoute3D} from './route3d.js';import {makeSearch} from './search.js';import {makeLayers} from './layers.js';import {ico} from './icons.js';import {makeMetro,KIND} from './metro.js';import {sun as sunPos,dayInfo} from './sun.js';
const $=s=>document.getElementById(s),mobile=matchMedia('(pointer:coarse)').matches,all=(q,f)=>document.querySelectorAll(q).forEach(f);
const {land,pack,db,overrides,motion:motionData,looks:looksData}=await load();
const cum=a=>{for(let i=1;i<a.length;i++)a[i]+=a[i-1];return a};for(const k of['x','y','a','b','px','py'])cum(db.graph[k]);{const s=new Uint8Array(db.graph.x.length);db.graph.sg.forEach(i=>s[i]=1);db.graph.sg=s}
const store=new FeatureStore(db,overrides);
// ---- сцена
const R=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.shadowMap.autoUpdate=false;document.body.prepend(R.domElement);
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(2,1,1,1e6),city=buildCity({land,pack,store,mobile,looks:makeLooks(looksData,pack.H,pack.un16,store)}),{gz}=city;scene.add(city.world);still(scene);still(city.world);for(const g of Object.values(city.groups))still(g);const FB=city.box,onMap=city.inside;
const borders=makeBorders({adm:db.adm,gz,world:city.world,tint:city.tint});const motion=makeMotion({data:motionData,tint:city.tint});const nearTop=(x,y)=>{let h=0;const b=db.b;for(let i=0;i<store.n;i++)if(Math.abs(b.x[i]-x)<110&&Math.abs(b.y[i]-y)<110&&b.h[i]>h&&!store.hidden.has(i))h=b.h[i];return h/10};const r3=makeRoute3D({world:city.world,gz,nearTop});const metro=makeMetro({gz});
const hemi=new THREE.HemisphereLight(0xffffff,0xc4c6c9,1.1),sun=new THREE.DirectionalLight(0xffffff,2.2);scene.add(hemi,sun,sun.target);const fill=new THREE.DirectionalLight(0xffffff,0);scene.add(fill,fill.target);const cull=city.cull=makeCull({R,scene,cam,world:city.world,gz});const air=makeAtmosphere(scene);sun.castShadow=true;sun.shadow.mapSize.setScalar(mobile?2048:4096);
const el=R.domElement,ctl=new MapControls(cam,el);Object.assign(ctl,{enableDamping:true,dampingFactor:.12,zoomToCursor:true,maxPolarAngle:1.54,minPolarAngle:0,screenSpacePanning:false});
let dirty=2,busy=0,shT=0,theme='white',flat=false;const kick=(n=2)=>{dirty=Math.max(dirty,n)};store.on(()=>kick());
// ---- камера и жесты
// Одна перспективная камера: при угле объектива 2° картинка неотличима от изометрии, при 30–40° появляется горизонт и горы
const Z0=.11,Z1=90,ISO=2;let S=3750,zm=7,lens=ISO;const dist=()=>S/(zm*Math.tan(lens*Math.PI/360)),clampZ=z=>THREE.MathUtils.clamp(z,Z0,Z1);
function optics(){const d=dist();cam.fov=lens;cam.near=Math.max(d*(lens>8?.02:.05),d-Math.max(6500,S/zm*1.5/Math.max(.2,Math.sin(view.el*Math.PI/180))),.5);cam.far=d+80000;ctl.minDistance=S/(Z1*Math.tan(lens*Math.PI/360));ctl.maxDistance=S/(Z0*Math.tan(lens*Math.PI/360));cam.updateProjectionMatrix()}
const V=new THREE.Vector3(),ground=(x,y)=>{const d=new THREE.Vector3(x/innerWidth*2-1,1-y/innerHeight*2,.5).unproject(cam).sub(cam.position).normalize();return cam.position.clone().addScaledVector(d,(cam.position.y-ctl.target.y)/Math.max(-d.y,.035))};
const lim=(v,k=0)=>THREE.MathUtils.clamp(v,FB[k],FB[k+2]);
function shift(v){const t=ctl.target.clone();ctl.target.add(v);ctl.target.x=lim(ctl.target.x,0);ctl.target.z=-lim(-ctl.target.z,1);cam.position.add(ctl.target.clone().sub(t));ctl.update();touch()}
function zoomAt(x,y,f){const a=ground(x,y);zm=clampZ(zm*f);setView(view.az,view.el);const v=a.sub(ground(x,y));if(v.length()<dist())shift(v)}
el.addEventListener('wheel',e=>{e.preventDefault();e.stopImmediatePropagation();const u=e.deltaMode===1?18:e.deltaMode===2?innerHeight:1,cx=innerWidth/2,cy=innerHeight/2;if(e.ctrlKey||e.metaKey)zoomAt(e.clientX,e.clientY,Math.exp(-THREE.MathUtils.clamp(e.deltaY*u,-60,60)*.011));else if(notched(e)){goal=null;zoomAt(e.clientX,e.clientY,1.2**THREE.MathUtils.clamp(e.wheelDeltaY?e.wheelDeltaY/120:-Math.sign(e.deltaY),-3,3))}else if((pad2==='turn')!==e.altKey){let x=e.deltaX*u,y=e.deltaY*u;if(Math.abs(x)>2*Math.abs(y))y=0;else if(Math.abs(y)>2*Math.abs(x))x=0;orbit(-x*.2,-y*.14,e.clientX,e.clientY)}else shift(ground(cx+e.deltaX*u,cy+e.deltaY*u).sub(ground(cx,cy)))},{passive:false,capture:true});
// Тачпад: тянуть — двигать, два пальца — крутить и наклонять, щипок — приближать. pad2 меняет местами «крутить» и «двигать», Alt — то же на время жеста
let pad2='turn';try{if(localStorage.getItem('almaty.pad')==='move')pad2='move'}catch{}
// колесо мыши приближает. Его шаг кратен 120, а у тачпада wheelDelta всегда втрое больше сдвига; ответ держится до конца жеста
let wheelAt=0,wheelM=false;function notched(e){const n=performance.now(),w=e.wheelDeltaY;if(n-wheelAt>250)wheelM=e.deltaMode===1||!!w&&!e.deltaX&&w%120===0&&Math.abs(w+3*e.deltaY)>1;wheelAt=n;return wheelM}
// Поворот и наклон вокруг того, что под курсором: точка берётся в начале жеста и остаётся на своём месте экрана.
// Небо и слишком далёкие точки не годятся (камера описала бы огромную дугу) — тогда крутим вокруг центра вида
let piv=null,pivAt=0,pivX=0,pivY=0;
function pivot(x,y){const n=performance.now();if(!piv||n-pivAt>250||Math.hypot(x-pivX,y-pivY)>8){const p=ready&&hit(x,y)?.p;piv=p&&p.distanceTo(ctl.target)<6*S/zm?p.clone():ctl.target.clone();pivX=x;pivY=y}pivAt=n;return piv}
const axes=(az,e)=>{const a=az*Math.PI/180,b=e*Math.PI/180,s=Math.sin(a),c=Math.cos(a),k=Math.cos(b),h=Math.sin(b);return[new THREE.Vector3(-c,0,-s),new THREE.Vector3(-s*h,k,c*h),new THREE.Vector3(s*k,h,-c*k)]};
function orbit(dx,dy,x,y){goal=null;const P=pivot(x,y),t=ctl.target,az=view.az+dx,e=flat?view.el:THREE.MathUtils.clamp(view.el+dy,6,89.5),w=t.clone().sub(P),A=axes(view.az,view.el),B=axes(az,e);
  t.copy(P);A.forEach((v,i)=>t.addScaledVector(B[i],w.dot(v)));t.x=lim(t.x,0);t.z=-lim(-t.z,1);setView(az,e);anchor();setX=t.x;setZ=t.z}
let gs=1,gr=0;for(const n of['gesturestart','gesturechange','gestureend'])el.addEventListener(n,e=>{e.preventDefault();if(n==='gesturestart'){gs=1;gr=0}else if(n==='gesturechange'){zoomAt(e.clientX,e.clientY,e.scale/gs);gs=e.scale;orbit(gr-e.rotation,0,e.clientX,e.clientY);gr=e.rotation}},{passive:false});document.addEventListener('wheel',e=>{if(e.ctrlKey)e.preventDefault()},{passive:false});
function touch(){kick();busy=performance.now();clearTimeout(shT);shT=setTimeout(()=>fitShadow(),140)}   // после остановки тень подгоняется точно под вид; в движении — follow()
// центр карты смещается в свободную от панели часть экрана; карточка объекта карту не двигает
// gate — рамка кадра, пока открыт ролик (film/studio.js); director ведёт камеру вместо жестов
let gate=null,director=null;
let ix=0,iy=0,seen='';function inset(){if(shooting&&back?.browser)return;const w=innerWidth,h=innerHeight,p=!$('panel').hidden;ix=iy=0;if(gate){const g=gate();ix=Math.round(w/2-g.x-g.w/2);iy=Math.round(h/2-g.y-g.h/2)}else if(p){if(w<=760)iy=Math.round($('panel').offsetHeight/2-20);else ix=-164}const k=[w,h,ix,iy].join();if(k===seen)return;seen=k;ix||iy?cam.setViewOffset(w,h,ix,iy,w,h):cam.clearViewOffset();touch()}
// если карточка закрыла выбранный объект, карта плавно сдвигается ровно настолько, чтобы он вышел из-под неё. look — точки объекта [x, y, высота]
let look=null;function uncover(){if(!look||goal)return;const P=look,w=innerWidth,h=innerHeight,c=$('card').getBoundingClientRect(),M=16;look=null;if($('card').hidden)return;cam.updateMatrixWorld();
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const [x,y,z] of P){V.set(x,z,-y).project(cam);const u=(V.x+1)/2*w,v=(1-V.y)/2*h;x0=Math.min(x0,u);x1=Math.max(x1,u);y0=Math.min(y0,v);y1=Math.max(y1,v)}
  if(x1<=c.left||x0>=c.right||y1<=c.top||y0>=c.bottom)return;const low=w<=760,dx=low?0:Math.max(0,Math.min(x1-c.left+M,Math.max(x0-M,(x0+x1)/2-c.left/2))),dy=low?Math.max(0,Math.min(y1-c.top+M,Math.max(y0-M,(y0+y1)/2-c.top/2))):0,u=(x0+x1)/2,v=(y0+y1)/2,d=ground(u,v).sub(ground(u-dx,v-dy)),t=ctl.target;
  if(dx||dy)fly({x:lim(t.x+d.x,0),y:lim(-t.z-d.z,1),z:t.y})}
const DEF={az:135,el:35.264};let view={...DEF},goal=null;const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const readView=()=>{V.copy(cam.position).sub(ctl.target).normalize();const e=Math.asin(THREE.MathUtils.clamp(V.y,-1,1))*180/Math.PI;return{az:e>89.5?view.az:(Math.atan2(V.x,-V.z)*180/Math.PI+360)%360,el:e}};
function setView(az,e){e=THREE.MathUtils.clamp(e,3,89.9);optics();const a=az*Math.PI/180,put=()=>{const b=e*Math.PI/180;cam.position.set(Math.sin(a)*Math.cos(b),Math.sin(b),-Math.cos(a)*Math.cos(b)).multiplyScalar(dist()).add(ctl.target)};put();
  // камера с перспективой не уходит под склон: наклон поднимается, пока она не окажется над землёй
  if(lens>8)for(const p=cam.position;e<60&&onMap(p.x,-p.z)&&p.y<gz(p.x,-p.z)+12;put())e+=1;
  ctl.update();view={az:(az+360)%360,el:e};showView();touch()}
// точка обзора переезжает вдоль взгляда на рельеф, камера стоит на месте: картинка та же, а ось поворота — на земле в центре вида
const LV=city.land,TOP=LV.vz.reduce((a,b)=>Math.max(a,b),0),LX=[1/0,1/0,-1/0,-1/0];for(let i=0;i<LV.vx.length;i++){const x=LV.vx[i],y=LV.vy[i];if(x<LX[0])LX[0]=x;if(y<LX[1])LX[1]=y;if(x>LX[2])LX[2]=x;if(y>LX[3])LX[3]=y}
function anchor(){const c=cam.position,t=ctl.target,D=c.distanceTo(t),f=t.clone().sub(c).divideScalar(D);if(f.y>-.05)return;const k=-f.y+1.2*Math.hypot(f.x,f.z);let s=Math.max(0,(c.y-TOP)/-f.y);
  for(let i=0;i<300;i++){const x=c.x+f.x*s,y=-(c.z+f.z*s),h=c.y+f.y*s;if(h<-3000)return;if(x<LX[0]||y<LX[1]||x>LX[2]||y>LX[3]){s+=200;continue}const g=h-gz(x,y);if(g<.05){const q=s/D;if(!onMap(x,y)||q<.25||q>4)return;const z=zm/q;if(z<Z0||z>Z1)return;t.copy(c).addScaledVector(f,s);zm=z;optics();return}s+=Math.max(.04,g/k)}}
// с перспективой камера стоит близко: при движении точка обзора плавно следует за рельефом, иначе карта уходит в гору или повисает
let setX=0,setZ=0;function settle(){const t=ctl.target;if(!goal&&Math.hypot(t.x-setX,t.z-setZ)>.01){if(lens<=8)anchor();else{const d=(gz(t.x,-t.z)-t.y)*.15;t.y+=d;cam.position.y+=d;kick()}}setX=t.x;setZ=t.z}
// плавный перелёт: место, масштаб, ракурс и «рост» зданий для перехода 2D/3D
function fly({x,y,z,zoom,az,el:e,grow,lens:l}={}){const t0=ctl.target.clone(),t1=x==null?t0.clone():new THREE.Vector3(x,z??gz(x,y),-y),d=az==null?0:((az-view.az+540)%360)-180;goal={t:performance.now(),T:calm?1:l&&l!==lens?1300:620,t0,t1,z0:zm,z1:clampZ(zoom??zm),l0:lens,l1:l??lens,a0:view.az,d,e0:view.el,e1:e??view.el,g0:city.uni.uGrow.value,g1:grow??city.uni.uGrow.value};kick()}
function step(){if(!goal)return;const G=goal,k=Math.min(1,(performance.now()-G.t)/G.T),q=k<.5?4*k*k*k:1-(2-2*k)**3/2;ctl.target.lerpVectors(G.t0,G.t1,q);zm=G.z0*(G.z1/G.z0)**q;lens=G.l0*(G.l1/G.l0)**q;city.uni.uGrow.value=G.g0+(G.g1-G.g0)*q;setView(G.a0+G.d*q,G.e0+(G.e1-G.e0)*q);if(k>=1){goal=null;uncover()}}
const SIDE=['юг','юго-запад','запад','северо-запад','север','северо-восток','восток','юго-восток'],LENS=60;   // куда смотрит камера, если стоит с севера, северо-востока…; угол объектива при полной перспективе
function showView(){$('needle').style.transform=`rotate(${180-view.az}deg)`;$('tilt').value=Math.round(view.el);$('spin').value=Math.round(180-view.az+540)%360-180;$('sv').value='на '+SIDE[Math.round(view.az/45)%8];$('tv').value=view.el>88?'сверху':Math.round(view.el)+'°';const p=Math.round((lens-ISO)/(LENS-ISO)*100);$('persp').value=p;$('pv').value=p?p+' %':'нет'}
// ---- сенсорный экран: два пальца одновременно двигают, приближают, поворачивают; оба пальца вверх-вниз меняют наклон
let dn=null;ctl.touches={ONE:THREE.TOUCH.PAN,TWO:null};const F2=new Map();let g2=null;const mid=()=>{const [a,b]=[...F2.values()];return{x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y),r:Math.atan2(b.y-a.y,b.x-a.x)*180/Math.PI,ay:a.y,by:b.y}};
el.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch')return;F2.set(e.pointerId,{x:e.clientX,y:e.clientY});if(F2.size===2){goal=null;ctl.enabled=false;g2={...mid(),mode:null,s:mid()}}},{capture:true});
el.addEventListener('pointermove',e=>{if(!F2.has(e.pointerId))return;F2.set(e.pointerId,{x:e.clientX,y:e.clientY});if(!g2||F2.size!==2)return;const n=mid(),s=g2.s;let tw=((n.r-g2.r+540)%360)-180;
  if(!g2.mode){const za=Math.abs(n.d-s.d),ra=Math.abs(((n.r-s.r+540)%360)-180),da=n.ay-s.ay,db2=n.by-s.by;if(Math.abs(da)>9&&Math.abs(db2)>9&&da*db2>0&&za<16&&ra<7&&Math.abs(n.y-s.y)>Math.abs(n.x-s.x)*1.6)g2.mode='tilt';else if(za>12||ra>6||Math.abs(n.x-s.x)>12)g2.mode='free';else return}
  if(g2.mode==='tilt'){if(!flat)orbit(0,(n.y-g2.y)*.32,s.x,s.y)}else{const a=ground(g2.x,g2.y);zm=clampZ(zm*n.d/Math.max(1,g2.d));setView(view.az+tw,view.el);const v=a.sub(ground(n.x,n.y));if(v.length()<dist())shift(v)}Object.assign(g2,n)},{capture:true});
for(const t of['pointerup','pointercancel'])el.addEventListener(t,e=>{if(!F2.delete(e.pointerId))return;if(g2){g2=null;dn=null}if(!F2.size)ctl.enabled=true},{capture:true});
// ---- солнце
const SD=new THREE.Vector3(0,1,0),pad=n=>String(n).padStart(2,'0'),hm=t=>t==null?'—':`${pad(Math.floor(Math.round(t)/60)%24)}:${pad(Math.round(t)%60)}`,almatyNow=()=>{const n=new Date(Date.now()+5*36e5);return{d:n.toISOString().slice(0,10),t:n.getUTCHours()*60+n.getUTCMinutes()}};
function applySun(){const [y,m,d]=($('date').value||almatyNow().d).split('-').map(Number),t=+$('time').value,p=sunPos(y,m,d,t),i=dayInfo(y,m,d);air.sun(sunNow=p);$('clock').value=hm(t);$('info').textContent=p.alt>-.27?`Солнце ${p.alt.toFixed(1).replace('.',',')}° над горизонтом, азимут ${p.az.toFixed(0)}°`:p.alt>-6?'Сумерки, солнце под горизонтом':'Ночь';$('day').textContent=`День длится ${Math.floor((i.set-i.rise)/60)} ч ${Math.round((i.set-i.rise)%60)} мин, полдень в ${hm(i.noon)}`;arc(i);all('[data-md]',b=>b.setAttribute('aria-pressed',$('date').value.slice(5)===b.dataset.md));
  shine(p)}
// свет от солнца, стоящего в точке p
function shine(p){const up=p.alt>0,al=Math.max(p.alt,1.2)*Math.PI/180,h=Math.hypot(p.E,p.N)||1;SD.set(p.E/h*Math.cos(al),Math.sin(al),-p.N/h*Math.cos(al));const dir=up?1-Math.exp(-(p.alt+.6)/7):0,sky=THREE.MathUtils.smoothstep(p.alt,-9,12);let si=2.2*dir,he=.2+.92*sky;const ex=THREE.MathUtils.lerp(1,3.05/(he+si*Math.sin(al)),THREE.MathUtils.smoothstep(p.alt,-7,7));sun.userData.i=si*ex;const fs=.75*(1-THREE.MathUtils.smoothstep(p.alt,8,34))*sky;hemi.userData.i=(he-fs*.42)*ex;fill.userData.i=fs*ex;fill.position.set(p.E/h*.8,.6,-p.N/h*.8);light();fitShadow()}
// дуга солнца: высота над горизонтом в течение выбранного дня
function arc(i){const sv=document.querySelector('#arc svg');if(!sv||$('p-sun').hidden)return;const [y,m,d]=($('date').value||almatyNow().d).split('-').map(Number),W=368,B=112,X=t=>18+t/1439*(W-36),Y=a=>B-a*1.32;let up='',lo='',P=[];for(let t=0;t<=1440;t+=10)P.push([X(Math.min(t,1439)),Y(sunPos(y,m,d,Math.min(t,1439)).alt)]);const D=P.map((p,k)=>(k?'L':'M')+p[0].toFixed(1)+' '+Math.max(-4,Math.min(170,p[1])).toFixed(1)).join('');i??=dayInfo(y,m,d);const t=+$('time').value,a=sunPos(y,m,d,t).alt,x=X(t),yy=Math.min(143,Y(a));
  sv.innerHTML=`<defs><clipPath id="cu"><rect width="${W}" height="${B}"/></clipPath><clipPath id="cl"><rect y="${B}" width="${W}" height="60"/></clipPath></defs><path d="${D}L${W-18} ${B}L18 ${B}Z" clip-path="url(#cu)" fill="var(--fill)"/><path d="${D}" clip-path="url(#cl)" fill="none" stroke="var(--line)" stroke-width="2"/><path d="${D}" clip-path="url(#cu)" fill="none" stroke="var(--ink)" stroke-width="2"/><path d="M0 ${B}H${W}" stroke="var(--line)"/><path d="M${x} ${yy}V${B}" stroke="var(--aport)" stroke-width="1.5" stroke-dasharray="3 4"/><circle cx="${x}" cy="${yy}" r="9" fill="${a>0?'var(--aport)':'var(--plate)'}" stroke="var(--aport)" stroke-width="2"/><g font-size="12" fill="var(--mute)" text-anchor="middle"><text x="${X(i.rise)}" y="${B+18}">${hm(i.rise)}</text><text x="${X(i.set)}" y="${B+18}">${hm(i.set)}</text></g>`}
// ---- режимы: каждая папка modes/<имя>/ — отдельный модуль. Они меняют только состояние сцены (stage/env.js), итог рисует stage.js
let flooded=null;const floods=k=>{if(k!==flooded&&city.lamps){flooded=k;city.lamps.set('pistes',city.pistes.lamps(k))}};   // свет горнолыжных трасс
const stage=makeStage(R,scene),faceSun=()=>{if(flat)setFlat(false);if(innerWidth<=760)open(null);fly({az:(sunNow.az+180)%360,el:3,lens:36,zoom:Math.max(zm,9),grow:1})};let sunNow={alt:45,az:180},staged=false;
// sunTo — поставить время, когда солнце на этой высоте: 'rise' — утром, 'set' — вечером, 'noon' — полдень
const modeCtx={shoot:()=>saveShot(),sun:()=>sunNow,faceSun,sunTo(alt,when){const [y,m,d]=($('date').value||almatyNow().d).split('-').map(Number),n=Math.round(dayInfo(y,m,d).noon),at=t=>sunPos(y,m,d,t).alt;let t=n;if(when==='rise')while(t>0&&at(t-1)>=alt)t--;else if(when==='set')while(t<1439&&at(t+1)>=alt)t++;$('time').value=t;applySun()}};
const modes=makeModes(Object.values(import.meta.glob('./modes/*/index.js',{eager:true,import:'default'})),{ctx:modeCtx,changed:()=>kick(),warm:async()=>{const g=forest.cards();scene.add(g);const p=Promise.all([stage.warm(cam),city.relief.load(R)]);g.removeFromParent();await p}});
// ---- снимок (stage/shot.js): вид стоит — кадры складываются; любая перерисовка начинает заново
const shot=makeShot(R,cam,sun,stage);let shotEnv=null,shooting=false;
const waits=()=>city.pending+marks3.pending+pilot.pending+forest.pending+life.pending,shotOn=()=>ready&&shotEnv?.shot.k>.999&&!goal&&performance.now()-busy>250;
const develop=()=>{shot.step(shotEnv,dist());metro.render(R,cam)};
// картинка большего размера, чем экран: возвращает Blob. Пока она считается, карта закрыта и не двигается; Esc — отмена
async function takeShot(){
  if(shooting||!modes.get('shot').on||flat)return null;const tick=()=>new Promise(r=>requestAnimationFrame(r)),t0=performance.now();
  while(!(shotOn()&&!waits()&&dirty<=0&&shot.n>0)){if(performance.now()-t0>20000)return null;await tick()}
  shooting=true;let stop=false;const env=shotEnv,W=innerWidth,H=innerHeight,q=document.createElement('div'),key=e=>{e.stopImmediatePropagation();e.preventDefault();if(e.key==='Escape')stop=true},gl=R.getContext();q.id='shooting';q.setAttribute('role','status');document.body.append(q);addEventListener('keydown',key,true);
  try{
    const top=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),gl.getParameter(gl.MAX_RENDERBUFFER_SIZE),mobile?2560:1e9);shot.reset();R.setPixelRatio(Math.min(env.shot.size,top)/Math.max(W,H));
    if(gl.drawingBufferWidth!==R.domElement.width||gl.drawingBufferHeight!==R.domElement.height)throw new Error('Видеокарта не даёт такой размер, выберите меньше');
    for(let i=0;i<env.shot.n;i++){q.textContent='Снимок: '+Math.round(i/env.shot.n*100)+'% · Esc — отмена';await tick();if(stop||innerWidth!==W||innerHeight!==H)return null;develop()}
    const b=await new Promise(r=>R.domElement.toBlob(r,'image/png'));if(!b)throw new Error('Не хватило памяти, выберите размер меньше');return b
  }finally{removeEventListener('keydown',key,true);q.remove();shot.drop();crisp();shooting=false;renew()}
}
async function saveShot(){
  let b;try{b=await takeShot()}catch(e){alert(t(e.message));return}if(!b)return
  const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=`almaty-${$('date').value||almatyNow().d}-${hm(+$('time').value).replace(':','')}.png`;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
function baseEnv(){const e=neutral();e.sun.i=sun.intensity;e.amb.i=hemi.intensity;e.side.i=fill.intensity;return e}
// состояние сцены на этот кадр: свет, небо, вода, фасады. null — режимов нет. force — нужно и без режимов (съёмка)
function scenery(force=false){
  light();const env=modes.frame(baseEnv)??(force?baseEnv():null);shotEnv=env;if(shot.reset())R.shadowMap.needsUpdate=true;if(!(env?.shot.k>0)&&!shooting)shot.drop();
  if(!env){if(staged){staged=false;stage.rest();city.real(false);city.relief.set(null);city.paving.set(null);city.surface.set(null);city.water.set(null);forest.foliage(null);city.facade.set(null);city.winter(null);for(const l of[sun,hemi,fill])l.color.set(0xffffff);sun.shadow.radius=1.6}return null}
  staged=true;city.winter(env.snow);floods(env.snow.flood);city.real(env.real>.5,shooting||director?env.real:null);city.relief.set(env.relief.k>0?env.relief:null);city.paving.set(env.ground.k>0?env.ground:null);city.surface.set(env.surface);city.water.set(env.water);forest.foliage(env.foliage,!!(shooting||director));sun.color.copy(env.sun.c);sun.intensity=env.sun.i;hemi.color.copy(env.amb.c);hemi.intensity=env.amb.i;hemi.groundColor.copy(env.bounce);fill.color.copy(env.side.c);fill.intensity=env.side.i;sun.shadow.radius=env.soft;
  // в почти параллельной проекции камера в десятках километров: воздух считается от места, на которое смотрят
  const k=env.sky.k;scene.fog=air.fog;air.fog.far/=Math.max(1-k,1e-6);const a=Math.max(sunNow.alt,-12)*Math.PI/180,z=sunNow.az*Math.PI/180;
  const o={solar:V.set(Math.sin(z)*Math.cos(a),Math.sin(a),-Math.cos(z)*Math.cos(a)),start:dist()*(1-THREE.MathUtils.smoothstep(lens,4,16)),base:0,at:ctl.target,box:city.tint.uBox.value,far:dist(),sea:city.sea,floor:gz(ctl.target.x,-ctl.target.z)};stage.put(env,o);city.facade.set(env,stage.sky,o.solar);return env}
let streams=false,crawl=false,drawn=0;   // в кадре течёт вода: карта рисуется дальше, но не чаще 30 раз в секунду
function draw(){life.plate.drop();const env=scenery();cull.on=!shooting&&!flat&&!director&&!(env?.shot.k>0);   // stills and films wait for every detail anyway: they are drawn whole
  life.paint(SD,sunNow.alt);streams=crawl=false;if(!env)return R.render(scene,cam);stage.render(cam,env);if(env.alive&&!(env.shot.k>0))kick();crawl=env.crawl&&!(env.shot.k>0);streams=env.water.run&&!(env.shot.k>0)&&env.snow.on*Math.min(env.snow.dry,env.snow.ice)<.99&&(pilot.running||city.running(mpp()));drawn=performance.now()}   // для снимка облака и вода замирают
// камера стоит, а машины и люди едут: город — готовая картинка, рисуются только они (life/plate.js)
function drawLife(){life.paint(SD,sunNow.alt);const env=shotEnv;if(env)stage.render(cam,env,null,0,()=>life.plate.show(true));else{R.setRenderTarget(null);life.plate.show(false)}}
function light(){sun.intensity=flat?0:sun.userData.i;sun.castShadow=!flat&&sun.userData.i>0;fill.intensity=flat?0:fill.userData.i;hemi.intensity=flat?3.1:hemi.userData.i;hemi.groundColor.set(flat?0xffffff:0xc4c6c9)}
const SHM=Math.ceil(Math.hypot(FB[2]-FB[0],FB[3]-FB[1])/2+500),shR=()=>Math.min(SHM,Math.max(110,Math.hypot(S*cam.aspect,S/Math.max(.3,Math.sin(view.el*Math.PI/180)))/zm*(lens>8?2.2:ix||iy?1.35:1.04)));
function fitShadow(mv=false,wide=0){ // одна карта теней на город и горы: вдоль луча солнца она тянется до хребтов, поэтому они затеняют город
  const r=wide||Math.min(SHM,shR()*(mv===true?1.3:1)),c=sun.shadow.camera,full=r>=SHM*.96,t=full?new THREE.Vector3((FB[0]+FB[2])/2,0,-(FB[1]+FB[3])/2):ctl.target.clone();if(!full)t.y=gz(t.x,-t.z);
  const tx=2*r/sun.shadow.mapSize.x;{const u=new THREE.Vector3(0,1,0).cross(SD).normalize(),w=SD.clone().cross(u);if(u.lengthSq()>.5)for(const a of[u,w]){const d=t.dot(a);t.addScaledVector(a,Math.round(d/tx)*tx-d)}}   // шаг ровно в точку карты теней: края не дрожат при движении
  const D=r*1.5+Math.min(34000,4300/Math.max(.05,SD.y));sun.target.position.copy(t);sun.position.copy(t).addScaledVector(SD,D);c.left=c.bottom=-r;c.right=c.top=r;c.near=1;c.far=D+r*1.5+3000;c.updateProjectionMatrix();sun.shadow.bias=-Math.min(.6,.012+tx*.12)/c.far;sun.shadow.normalBias=Math.min(3,tx*.35);sun.shadow.radius=1.6;sun.target.updateMatrixWorld();sun.updateMatrixWorld();aoBox=[t.x,-t.z,r];shAt=performance.now();lod();renew()}
let aoBox=null,aoDirty=false,shAt=0,lodAt=0,bias0=mobile?2:1,bias=bias0,hard=bias0,ema=16;
// тени и затенение у стен: сразу — когда сдвинулся свет или карта теней, остальное копится и выполняется не чаще раза в 160 мс
const renew=()=>{fading=false;fadeAt=performance.now();aoDirty=true;R.shadowMap.needsUpdate=true;kick()},refresh=()=>{fading=true;kick()};let fadeAt=0,fading=false;
const mpp=()=>2*S/zm/innerHeight;
// ---- слои: единый реестр, новый слой добавляется одной записью
city.redrawDetail=refresh;city.lamps=stage.lamps;stage.lamps.town(city.uni,()=>{const {x,y,a,b,px,py,c,f,v}=db.graph;return city.ask({lights:{x,y,a,b,px,py,c,f,v}})},kick);const pilot=cellmap(city,store),forest=makeForest(city,mobile);
const life=makeLife({city,R,scene,cam,lights:[hemi,sun,fill],mobile,kick:()=>kick(),hour:()=>+$('time').value});
const OFF0=new Set(['city','districts','motion','metro','l:streets','l:houses','l:places']);const LAYERS=[['detailed','Детализировано'],['district','Детальные районы'],['cars','Машины'],['people','Люди'],['riders','Велосипеды и самокаты'],['city','Граница города'],['districts','Районы города'],...(motion?[['motion','Движение грунта']]:[]),['roads','Магистрали'],['streets','Улицы и проезды'],['paths','Тротуары'],['parking','Парковки'],['green','Зелень'],['water','Вода'],['pitches','Спортплощадки'],['rail','Железная дорога'],['trees','Деревья'],['buildings','Здания'],['air','Канатные дороги'],['metro','Метро'],['metroTracks','Тоннели и пути'],['metroStations','Станции'],['metroEntrances','Входы'],['metroDim','Приглушить город'],['l:streets','Названия улиц'],['l:houses','Номера домов'],['l:places','Места и вершины']].map(([id,title,maxMpp])=>({id,title,maxMpp,visible:!OFF0.has(id)}));
const layer=id=>LAYERS.find(l=>l.id===id);
let ov=null;const parts=makeParts(LAYERS,P=>{city.parts(P);pilot.parts(P);forest.part(P.trees);borders.parts(P);motion?.part(P.motion);metro.parts(P);life.part(P,id=>layer(id).visible);if(ov){for(const k of['streets','houses','places']){ov.part[k]=P['l:'+k];ov.on[k]=parts?.shown('l:'+k)}ov.part.districts=P.districts;ov.on.districts=parts?.shown('districts');ov.part.metro=P.metro}});
function lod(next=null){lodAt=performance.now();const on={},v={cam,on,mpp:mpp(),flat,rendering:shooting,whole:shooting||shotEnv?.shot.k>0,bias,x:ctl.target.x,y:-ctl.target.z,r:aoBox?aoBox[2]:3000,shade:aoBox,goal:next||goal&&{x:goal.t1.x,y:-goal.t1.z,mpp:2*S/goal.z1/innerHeight,r:Math.max(400,shR()*zm/goal.z1)}};for(const l of LAYERS)on[l.id]=parts.shown(l.id);city.update(v);forest.look(v);borders.update(v);metro.update(v);$('mlg').hidden=!on.motion;marks3?.update(v);if(marks3)pilot.update(pilotView=v,marks3)}
// в движении: детали пересчитываются 10 раз в секунду, тень — когда вид выходит за её край или сильно приблизился
function follow(now){if(now-lodAt>100)lod();if(aoBox&&now-shAt>180){const r=shR(),q=aoBox[2],d=Math.hypot(ctl.target.x-aoBox[0],-ctl.target.z-aoBox[1]);if(q<SHM*.96&&d+r>q*1.12||r<q*.5||r>q*1.12)fitShadow(true)}}
// «Детализировано» — один слой: знаковые места и детальные районы. Прежние названия частей остаются псевдонимами
const ALIAS={esentai:'detailed',landmarks:'detailed',detailColor:'detailed',esentaiColor:'detailed'};
function setLayer(id,on){id=ALIAS[id]||id;const l=layer(id);if(!l)return;l.visible=on;parts.free(id);
  if(id==='detailed')marks3?.set(on);
  if(id==='district'){for(const q of marks3?.list||[])if(q.area)marks3.setItem(q.id,on)}
  parts.push();layersTouch();lod();refresh()}
let pilotView,marks3=null;const airBox=air.panel(()=>kick(),faceSun);$('p-sun').append(airBox);function setTheme(n){theme=n;airBox.hidden=n!=='map';city.theme(n);all('[data-theme]',b=>b.setAttribute('aria-pressed',b.dataset.theme===n));kick()}
scene.background=new THREE.Color(0xffffff);
// ---- подписи
const LO=Math.min(FB[0],FB[1]),HI=Math.max(FB[2],FB[3]),m4=new THREE.Matrix4(),olay=makeOverlay({canvas:$('ov'),db,districts:borders.items,gz,store,view:(vw=innerWidth,vh=innerHeight)=>{cam.updateMatrixWorld();m4.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);const e=m4.elements,W=vw/2,Q=vh/2,P=(x,y,z)=>{const w=e[3]*x+e[7]*z-e[11]*y+e[15];return w<=0?[-9999,-9999]:[((e[0]*x+e[4]*z-e[8]*y+e[12])/w+1)*W,(1-(e[1]*x+e[5]*z-e[9]*y+e[13])/w)*Q]},c=[[0,0],[innerWidth,0],[0,innerHeight],[innerWidth,innerHeight]].map(p=>ground(...p)),X=c.map(p=>p.x),Y=c.map(p=>-p.z),q=lens>8?mpp()*1500:1e9,t=ctl.target,a=(v,o)=>Math.max(LO,o-q,v-60),b=(v,o)=>Math.min(HI,o+q,v+60);return{P,mp:mpp(),flat,theme,metro:metro.labels(),houses:layer('buildings').visible&&!(layer('metro').visible&&layer('metroDim').visible),box:[a(Math.min(...X),t.x),a(Math.min(...Y),-t.z),b(Math.max(...X),t.x),b(Math.max(...Y),-t.z)]}}});
ov=olay;parts.push();
let pr=Math.min(devicePixelRatio,2),cur=pr;
// sharpness of the picture. With modes on the city is drawn into a texture anyway: only that shrinks, the canvas keeps its size
function crisp(){const k=staged?pr:cur;stage.scale=staged?cur/pr:1;if(R.getPixelRatio()!==k)R.setPixelRatio(k)}
function size(){const w=innerWidth,h=innerHeight;cam.aspect=w/h;S=Math.max(3750,5200/cam.aspect);crisp();R.setSize(w,h);ov.size();setView(view.az,view.el);inset();kick()}
$('panel').hidden=true;size();if(!mobile&&mpp()>1.3){zm=clampZ(zm*mpp()/1.3);optics()}setTheme('white');   // карта открывается там, где город уже подробный
ctl.target.set(20,gz(20,0),0);setView(DEF.az,DEF.el);{const n=almatyNow();$('date').value=n.d;$('time').value=780}applySun();addEventListener('resize',()=>{if(shooting)return;size();fitShadow()});
ctl.addEventListener('change',()=>{const v=readView(),z=S/(cam.position.distanceTo(ctl.target)*Math.tan(lens*Math.PI/360));if(Math.abs(z/zm-1)>.002){zm=clampZ(z);optics()}if(Math.abs(v.az-view.az)>.05||Math.abs(v.el-view.el)>.05){view=v;showView()}touch()});ctl.addEventListener('start',()=>{goal=look=null});
// Quality under load, while the camera moves. With modes on, sharpness drops by a quarter first (hard to see in motion), then small things dissolve earlier (bias);
// without modes it is the other way round: there sharpness means resizing the canvas, and that is a jolt. The last resort is a coarser picture still. At rest everything returns
const soft=()=>Math.max(1,pr*.75);
let last=0,resAt=0,inkMv=false,lifeAt=0;R.setAnimationLoop(t=>{if(shooting){last=t;return}if(director&&goal)studio.release();if(director)director();else{step();ctl.update();settle()}const now=performance.now(),idle=now-busy,mv=idle<140,dt=t-last,b0=bias;last=t;
  if(mv){if(dt<200)ema+=(dt-ema)*.12;if(ema>21&&staged&&cur>soft()){cur=soft();crisp();resAt=now;ema=19}else if(ema>21)hard=Math.min(bias0*3,hard*1.02);else if(ema<17.8)hard=Math.max(bias0,hard*.997);bias+=(hard-bias)*.08;if(ema>21&&hard>bias0*1.8&&cur>1&&now-resAt>700){cur=Math.max(1,staged?1:cur*.8);crisp();resAt=now}follow(now)}
  else{if(bias>bias0){bias+=(bias0-bias)*.06;if(bias<bias0*1.01)bias=bias0;if(bias===bias0||now-lodAt>100)lod()}if(ready&&(pilot.busy||forest.pending)&&now-lodAt>150)lod();if(cur!==pr&&idle>300){cur=pr;crisp();kick()}}
  if(bias!==b0)kick();
  // тени обновляются, когда предмет перешёл половину показа: не каждый кадр растворения
  {const a=city.anim(),p=parts.step(Math.min(.05,dt/1000)),s=modes.step(Math.min(.05,dt/1000));if(a||p||s)kick();if(p>1)lod();fading||=a>1||p>1;if(fading&&now-fadeAt>160)renew()}
  if(city.frame(mv?2:10))kick();if(pilot.frame(mv,!ready))kick();if((dirty>0||forest.alive)&&(forest.frame()||forest.alive))kick();
  // машины и люди: стоящая камера — рисуются только они, иначе вся карта вместе с ними. Для снимка движение замирает
  const go=ready&&!(shotEnv?.shot.k>0)&&now-lifeAt>(mobile?30:13)&&life.tick(ctl.target,mv);if(go)lifeAt=now;if(go&&layer('metro').visible)kick();if(streams&&now-drawn>31||crawl&&now-drawn>95)kick();
  if(cull.poll())kick();if(dirty>0){dirty--;if(aoDirty&&aoBox){aoDirty=false;city.shade(R,scene,...aoBox)}city.follow(cam,bias);r3.update(mpp(),cam,flat);air.update({on:theme==='map',flat,lens,el:view.el,dist:dist()});draw();metro.render(R,cam);inkMv=ready&&ov.draw()}else{if(inkMv)inkMv=ov.draw();if(go)drawLife();else if(shotOn()&&shot.n<shotEnv.shot.n)develop()}});
let ready=false;lod();const paint=()=>new Promise(r=>{requestAnimationFrame(()=>requestAnimationFrame(r));setTimeout(r,150)});await paint();document.body.classList.add('lit');const {rest}=await city.build(k=>{refresh();$('load').firstChild.textContent='Строю город';$('load').style.setProperty('--p',Math.round(k*100)+'%')});marks3=await openDetail({store,city});{const tower=marks3.list.find(l=>l.id==='kok-tobe');city.led.ready=()=>!!(tower?.mesh?.visible||tower?.far?.mesh?.visible)}
// карта открывается сразу подробной: экран загрузки ждёт всё, что попадёт в кадр
{const t0=performance.now(),left=()=>city.pending+marks3.pending+pilot.pending+forest.pending;let all=1,n=0;const rig=pilot.samples();for(const m of forest.samples())rig.add(m);city.world.add(rig);city.rehearse(true);rig.traverse(m=>{m.frustumCulled=false;m.castShadow=true});
  do{lod();refresh();await paint();n=left();all=Math.max(all,n);$('load').firstChild.textContent='Готовлю вид';$('load').style.setProperty('--p',Math.round(100-n/all*100)+'%')}while((n||performance.now()-t0<200)&&performance.now()-t0<15000);
  rig.removeFromParent();city.rehearse(false);await paint()}
ready=true;city.reveal();forest.reveal();document.body.classList.add('ready');performance.mark('готово');lod();let rq=0;city.on(()=>{if(!rq)rq=setTimeout(()=>{rq=0;refresh()},performance.now()-busy<140?260:120)});marks3.on(refresh);fitShadow();rest.then(refresh);
const find=makeSearch(db,store),router=new Router(db.graph);$('load').classList.add('out');setTimeout(()=>$('load').remove(),500);
// ---- выбор объекта
const ray=new THREE.Raycaster(),div=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
function hit(x,y){ray.setFromCamera(new THREE.Vector2(x/innerWidth*2-1,1-y/innerHeight*2),cam);let top=null;if(!flat)for(const h of ray.intersectObjects([...city.solids(),...marks3.group.children.filter(o=>o.visible)],false)){const v=h.object.geometry.attributes.fid.getX(h.face.a),f=Math.floor(v+.1);if(!store.hidden.has(f)&&!store.mask[f]&&(v>f+.1||!store.repl.has(f))){top=f<store.n?{f:store.par.get(f)??f,p:h.point}:{own:marks3.list.find(l=>l.row===f),p:h.point};break}}
  const g=ray.intersectObjects(city.grounds(),false)[0];if(!flat&&layer('buildings').visible){const q=box3(top?.p||g?.point);if(q)return q}if(top)return top;if(!g)return null;const x1=g.point.x,y1=-g.point.z;if(flat&&layer('buildings').visible)for(let i=0;i<store.n;i++)if(Math.abs(db.b.x[i]-x1)<150&&Math.abs(db.b.y[i]-y1)<150&&!store.hidden.has(i)&&!store.mask[i]){const o=city.outline(i);if(o&&inside(o.rs[0],x1,y1))return{f:store.par.get(i)??i,p:g.point}}return{p:g.point}}
// частные дома издалека нарисованы коробками без номеров вершин: идём по лучу от земли к камере и смотрим, в чей объём попали
function box3(e){if(!e||!city.boxy(e.x,-e.z))return null;const d=ray.ray.direction,st=Math.min(2,.7/Math.max(.05,-d.y)),R1=30/Math.max(.08,-d.y)+40,x0=e.x,y0=-e.z,c=[];if(d.y>=0)return null;for(let i=0;i<store.n;i++)if(Math.abs(db.b.x[i]-x0)<R1&&Math.abs(db.b.y[i]-y0)<R1&&!store.hidden.has(i)&&!store.mask[i]&&!store.repl.has(i)){const o=city.outline(i);if(o)c.push([i,o.rs[0]])}
  let best=null;for(let q=0;q<400;q++){const x=e.x-d.x*st*q,h=e.y-d.y*st*q,y=-(e.z-d.z*st*q),z=h-gz(x,y);if(z>12)break;for(const [i,o] of c)if(z<db.b.h[i]/10+.5&&inside(o,x,y)){best={f:store.par.get(i)??i,p:new THREE.Vector3(x,h,-y)};break}}return best}
const inside=(r,x,y)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++)if((r[i].y>y)!==(r[j].y>y)&&x<(r[j].x-r[i].x)*(y-r[i].y)/(r[j].y-r[i].y)+r[i].x)c=!c;return c};
const SEG=new Map(),ROADS=[],ck=(i,j)=>(i+1000)*4096+j+1000;function indexRoads(){const {H,un16}=pack,rd=un16('rd'),X=un16('rx',true),Y=un16('ry',true);let p=0;for(let i=0;i<rd.length;i+=4){const nx=rd[i+3],id=ROADS.push([H.names[rd[i]],rd[i+1],rd[i+2]&7,rd[i+2]>>4,rd[i+2]>>3&1])-1;for(let k=0;k<nx-1;k++){const a=p+k,x0=X[a],y0=Y[a],x1=X[a+1],y1=Y[a+1],n=Math.ceil(Math.hypot(x1-x0,y1-y0)/40)||1;let l=-1;for(let q=0;q<=n;q++){const c=ck(Math.floor((x0+(x1-x0)*q/n)/50),Math.floor((y0+(y1-y0)*q/n)/50));if(c!==l){l=c;const s=SEG.get(c);s?s.push([id,x0,y0,x1,y1]):SEG.set(c,[[id,x0,y0,x1,y1]])}}}p+=nx}}
function roadAt(x,y){if(!ROADS.length)indexRoads();const cx=Math.floor(x/50),cy=Math.floor(y/50);let b=null,bd=5*mpp();for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const s of SEG.get(ck(cx+i,cy+j))||[]){const dx=s[3]-s[1],dy=s[4]-s[2],t=Math.max(0,Math.min(1,((x-s[1])*dx+(y-s[2])*dy)/(dx*dx+dy*dy||1))),d=Math.hypot(x-s[1]-dx*t,y-s[2]-dy*t)-ROADS[s[0]][1]/20;if(d<bd){bd=d;b=s[0]}}return b}
let sel=null;const SRC=['замер по снимку на этом участке','замер по снимку, среднее по улице','число полос × норма 3,5 м','типовая ширина для такого класса','OpenStreetMap'],ru=(v,n=1)=>en?v.toFixed(n):v.toFixed(n).replace('.',',');
function closeCard(){look=null;if(sel!=null)store.setState(sel,{highlight:null});sel=null;if(!$('card').hidden){$('card').hidden=true}}
const movRow=pt=>{const v=motion&&layer('motion').visible?motion.at(pt.x,pt.y):null;return['Движение грунта',v==null?'':(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1).replace('.',',')+' мм в год']};
// карточка объекта: main — главное крупными плитками, more — подробности мелкими строками. Строка: [иконка, подпись, значение, можно ли копировать]
function card(title,{icon='pin',sub='',main=[],more=[],extra,pts},pt){const c=$('cbody'),x=div('button'),head=div('header'),tx=div('div'),act=div('div','row act');main=main.filter(r=>r[2]);more=[...more,['move',...movRow(pt)]].filter(r=>r[2]);
  const mark=div('span','cico');mark.append(ico(icon));tx.append(div('h2','',title));if(sub)tx.append(div('div','dim',sub));x.append(ico('close'));x.id='x';x.setAttribute('aria-label','Закрыть');x.onclick=closeCard;head.append(mark,tx,x);
  for(const [i,t,k,cls] of[['from','Отсюда',0,'b'],['flag','Сюда',1,'b go']]){const b=div('button',cls,t);b.prepend(ico(i));b.onclick=()=>setPoint(k,pt);act.append(b)}
  c.replaceChildren(head);if(main.length){const g=div('dl','cmain');for(const [i,k,v] of main){const d=div('div'),t=div('dt','',k);t.prepend(ico(i));d.append(t,div('dd','',v));g.append(d)}c.append(g)}
  c.append(act);if(extra)c.append(extra);if(more.length){const g=div('dl','cmore');for(const [i,k,v,cp] of more){const t=div('dt','',k),d=div('dd','',cp?null:v);t.prepend(ico(i));if(cp)d.append(copyBtn(k,v));g.append(t,d)}c.append(g)}
  $('card').hidden=false;c.scrollTop=0;if(innerWidth<=760&&!$('panel').hidden)open(null);look=pts||[[pt.x,pt.y,gz(pt.x,pt.y)]];uncover()}
function copyBtn(k,v){const b=div('button','cp',v);let t=0;b.type='button';b.title='Скопировать';b.setAttribute('aria-label',`${k}: ${v}. Скопировать`);b.append(ico('copy'));b.onclick=async()=>{let ok=true;try{await navigator.clipboard.writeText(v)}catch{ok=false}if(!ok){getSelection().selectAllChildren(b);return}b.lastChild.replaceWith(ico('check'));clearTimeout(t);t=setTimeout(()=>b.lastChild.replaceWith(ico('copy')),1400)};return b}
const KICO={'Частный дом':'home','Мечеть':'mosque','Транспорт':'rail','Спорт':'ball'},kindIcon=k=>KICO[k]||KG.find(g=>g[2].includes(k))?.[1]||'other',up1=s=>s&&s[0].toUpperCase()+s.slice(1);
function select(f){closeCard();const o=store.get(f);sel=f;const L=marks3.list.find(l=>l.f===f&&l.on&&marks3.visible);store.setState(f,{highlight:'#f0a49c'});
  const label=o.name||o.address||o.kind;
  card(label,{icon:kindIcon(o.kind),sub:[label!==o.kind&&o.kind,o.name&&o.address].filter(Boolean).join(' · '),
    main:[['height','Высота',L?`≈ ${Math.round(L.h)} м`:ru(o.height)+' м'],['floors','Этажей',o.levels&&String(o.levels)],['size','Площадь',Math.round(o.area).toLocaleString(en?'en':'ru')+' м²']],
    more:[['shield','Точность',L?'Примерно, до верхней точки':up1(o.confidence)],['ruler','Измерено',L?'Модель по съёмкам и фото':o.sources.replace(/\./g,',')],['pin','Координаты',o.lat.toFixed(6)+', '+o.lon.toFixed(6),true],['hash','ID',o.id,true]],
    pts:(city.outline(f)?.rs[0]||[o]).flatMap(({x,y})=>[0,L?L.h:o.height].map(h=>[x,y,gz(x,y)+h]))},{x:o.x,y:o.y,label})}
function metroCard(t){closeCard();const b=div('button','b wide','Рассмотреть станцию');b.prepend(ico('camera'));b.onclick=()=>showStation(t);
  card('Станция «'+t.name+'»',{icon:'metro',sub:t.kk!==t.name?t.kk:'',extra:b,
    main:[['depth','Глубина',ru(t.depth,t.depth%1?1:0)+' м'],['escal','Эскалатор',t.lift?ru(t.lift,t.lift%1?1:0)+' м':''],['door','Входов',String(t.in.length)]],
    more:[['ruler','О глубине',t.note],['model','Конструкция',KIND[t.type]],['mount','Высота рельсов',Math.round(t.z+land.H.z0)+' м над уровнем моря'],['size','Платформа',(t.type==='sides'?'две, ':'')+`${t.L} × ${ru(t.W,t.W%1?1:0)} м`],['cal','Открыта',t.open]]},{x:t.x,y:t.y,label:'Метро «'+t.name+'»'})}
function showStation(t){if(!layer('metro').visible)setLayer('metro',true);if(!layer('metroStations').visible)setLayer('metroStations',true);if(flat)setFlat(false);if(innerWidth<=760)open(null);const a=Math.atan2(t.dx,t.dy)*180/Math.PI;fly({x:t.x,y:t.y,z:t.z+2,zoom:Math.min(48,S*cam.aspect*2/190),az:(a+62+360)%360,el:27,grow:1});metroCard(t)}
el.addEventListener('pointerdown',e=>{dn=[e.clientX,e.clientY,e.button]});el.addEventListener('pointerup',e=>{if(bare||!dn||dn[2]||Math.hypot(e.clientX-dn[0],e.clientY-dn[1])>5)return;const ms=metro.pick(e.clientX,e.clientY,cam);if(ms)return metroCard(ms);const h=hit(e.clientX,e.clientY);if(!h)return closeCard();if(h.f!=null)return select(h.f);if(h.own){const {name,x,y,h:H}=h.own;return card(name,{icon:'pin',sub:'Сооружение',main:[['height','Высота',`≈ ${Math.round(H)} м`]]},{x,y,label:name})}const x=h.p.x,y=-h.p.z,r=roadAt(x,y);closeCard();if(r==null){const ll=[db.o[1]+y/db.o[3],db.o[0]+x/db.o[2]];return card('Точка на карте',{more:[['pin','Координаты',ll.map(v=>v.toFixed(6)).join(', '),true]]},{x,y,label:'Точка на карте'})}const [n,w,s,L,ow]=ROADS[r],nm=n||'Проезд без названия';card(nm,{icon:'road',sub:ow?'Одностороннее движение':'',main:[['oneway','Ширина',ru(w/10)+' м'],['lanes','Полос',L&&String(L)]],more:[['ruler','Измерено',up1(SRC[s])]]},{x,y,label:nm})});
// ---- маршрут
const HINT='Введите адрес или нажмите на здание на карте.';$('hint').textContent=HINT;const pts=[null,null];let mode='car',cr=null,field=null,watch=null;const inp=[$('qa'),$('qb')],km=d=>d<950?Math.max(10,Math.round(d/10)*10)+' м':ru(d/1000)+' км',tm=s=>{const m=Math.max(1,Math.round(s/60));return m<60?m+' мин':`${Math.floor(m/60)} ч ${m%60} мин`};
const ic=n=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg'),u=document.createElementNS('http://www.w3.org/2000/svg','use');s.setAttribute('class','i');u.setAttribute('href','#'+n);s.append(u);return s},TX={start:'Начало',finish:'Вы на месте',left:'Налево',right:'Направо',sleft:'Плавно налево',sright:'Плавно направо',back:'Разворот',cont:'Прямо',ring:'Въезд на кольцо',exit:'Съезд с кольца'};
function setPoint(i,p){pts[i]=p;inp[i].value=p?t(p.label):'';closeCard();open('route');if(p&&!pts[1-i])inp[1-i].focus({preventScroll:true});go()}
function go(fit=true){ov.marks=pts.map((p,i)=>p&&{x:p.x,y:p.y,head:()=>r3.head(i)}).filter(Boolean);r3.setPins(pts);cr=pts[0]&&pts[1]?router.route([pts[0].x,pts[0].y],[pts[1].x,pts[1].y],mode):null;r3.setRoute(cr);$('res').hidden=!cr;$('hint').hidden=!!cr;$('hint').textContent=pts[0]&&pts[1]&&!cr?'До одной из точек нет дороги. Выберите место ближе к улице.':HINT;if(cr){$('sum').textContent=`${tm(cr.time)}, ${km(cr.dist)}`;$('sub').textContent=mode==='car'?'Без учёта пробок и перекрытий':'По тротуарам, дорожкам и улицам';$('steps').replaceChildren(...cr.steps.map(s=>{const li=div('li'),b=div('button');b.append(ic('m-'+s.type),div('span','',TX[s.type]+(s.name?', '+s.name:'')),div('i','',s.dist?km(s.dist):''));b.onclick=()=>fly({x:s.at[0],y:s.at[1],zoom:Math.max(zm,22)});li.append(b);return li}));if(fit)fitRoute()}kick()}
function fitRoute(){const X=cr.points.map(p=>p[0]),Y=cr.points.map(p=>p[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y),r=Math.max(200,Math.hypot(x1-x0,y1-y0));fly({x:(x0+x1)/2,y:(y0+y1)/2,zoom:Math.min(26,Math.min(S*cam.aspect,S)*2/r*.62)})}
let list=[],act=-1;
function box(input,ul,pick){const show=()=>{list=find(input.value);act=list.length?0:-1;ul.hidden=!list.length;ul.replaceChildren(...list.map((it,k)=>{const li=div('li'),b=div('button',k===act?'a':'',it.t);b.append(div('span','',it.sub));b.prepend(ico(it.r===3?'road':it.r===2?'pin':'home'));b.onpointerdown=e=>{e.preventDefault();go1(k)};li.append(b);return li}))},go1=k=>{const it=list[k];if(!it)return;ul.hidden=true;input.blur();pick(it)};
  input.oninput=show;input.onfocus=()=>input.select();input.onblur=()=>setTimeout(()=>{ul.hidden=true},150);input.onkeydown=v=>{if(v.key==='Enter')go1(act);else if(v.key==='Escape')ul.hidden=true;else if((v.key==='ArrowDown'||v.key==='ArrowUp')&&list.length){v.preventDefault();act=(act+(v.key==='ArrowDown'?1:-1)+list.length)%list.length;[...ul.querySelectorAll('button')].forEach((b,k)=>b.classList.toggle('a',k===act))}}}
inp.forEach((e,i)=>box(e,$('sug2'),it=>setPoint(i,{x:it.x,y:it.y,label:it.t})));
box($('q'),$('sug'),it=>{$('q').value=t(it.t);if(innerWidth<=760)open(null);fly({x:it.x,y:it.y,zoom:22});if(it.f!=null)select(it.f);else card(it.t,{icon:it.sub==='Улица'?'road':'pin',sub:it.sub},{x:it.x,y:it.y,label:it.t})});
all('[data-mode]',b=>b.onclick=()=>{mode=b.dataset.mode;all('[data-mode]',q=>q.setAttribute('aria-pressed',q===b));go()});$('swap').onclick=()=>{pts.reverse();inp.forEach((e,i)=>e.value=t(pts[i]?.label||''));go()};$('clear').onclick=()=>{stopFollow();pts[0]=pts[1]=null;inp.forEach(e=>e.value='');go()};
const geoErr=e=>{$('hint').hidden=false;$('hint').textContent=e.code===1?'Доступ к местоположению запрещён в браузере.':'Не удалось определить местоположение.'},toXY=p=>({x:(p.coords.longitude-db.o[0])*db.o[2],y:(p.coords.latitude-db.o[1])*db.o[3],acc:p.coords.accuracy||20});
$('locate').onclick=()=>navigator.geolocation?navigator.geolocation.getCurrentPosition(p=>{const q=toXY(p);if(!onMap(q.x,q.y)){$('hint').hidden=false;$('hint').textContent='Вы сейчас за пределами карты.';return}r3.setMe(q),kick();setPoint(0,{...q,label:t('Моё местоположение')})},geoErr,{enableHighAccuracy:true,timeout:9000}):geoErr({});
// ведение: положение на маршруте, ближайший манёвр, перестроение при уходе дальше 45 м
let off=0;function onPos(q){r3.setMe(q),kick();if(!cr)return;let b=1e9,done=0,s=0;const p=cr.points;for(let i=1;i<p.length;i++){const dx=p[i][0]-p[i-1][0],dy=p[i][1]-p[i-1][1],l=Math.hypot(dx,dy),t=l?Math.max(0,Math.min(1,((q.x-p[i-1][0])*dx+(q.y-p[i-1][1])*dy)/(l*l))):0,d=Math.hypot(q.x-p[i-1][0]-dx*t,q.y-p[i-1][1]-dy*t);if(d<b){b=d;done=s+l*t}s+=l}
  if(b>45+Math.min(40,q.acc)){if(++off>=3){off=0;pts[0]={x:q.x,y:q.y,label:t('Моё местоположение')};inp[0].value=pts[0].label;go(false)}}else{off=0;let a=0,k=0;for(;k<cr.steps.length-1&&a+cr.steps[k].dist<=done;k++)a+=cr.steps[k].dist;const n=cr.steps[Math.min(k+1,cr.steps.length-1)],left=a+cr.steps[k].dist-done,rest=cr.dist-done;$('sum').textContent=rest<25?'Вы на месте':`${TX[n.type]} через ${km(left)}`;$('sub').textContent=`Осталось ${km(rest)}, ${tm(cr.time*rest/cr.dist)}`;[...$('steps').children].forEach((li,i)=>li.firstChild.classList.toggle('a',i===k))}fly({x:q.x,y:q.y,zoom:Math.max(zm,30)})}
function stopFollow(){if(watch!=null)navigator.geolocation.clearWatch(watch);watch=null;$('follow').setAttribute('aria-pressed',false);$('follow').lastChild.data='Вести по маршруту'}
$('follow').onclick=()=>{if(watch!=null){stopFollow();go(false);return}if(!navigator.geolocation)return geoErr({});watch=navigator.geolocation.watchPosition(p=>onPos(toXY(p)),e=>{stopFollow();geoErr(e)},{enableHighAccuracy:true,maximumAge:1000});$('follow').setAttribute('aria-pressed',true);$('follow').lastChild.data='Остановить'};
// ---- панель слоёв
// ---- панель слоёв: состав групп здесь, отрисовка и общие тоглы в layers.js
const LI={cars:'car',people:'walk',riders:'bike',detailed:'model',district:'area',motion:'move',city:'border',districts:'area',roads:'road',streets:'street',paths:'walk',parking:'parking',green:'green',water:'water',pitches:'ball',rail:'rail',trees:'tree',air:'cable',metro:'metro',metroTracks:'rail',metroStations:'public',metroEntrances:'pin',metroDim:'area','l:streets':'text','l:houses':'num','l:places':'pin','real:color':'home'};
const lay=(...ids)=>ids.map(id=>({title:layer(id).title,icon:LI[id],get:()=>layer(id).visible,set:v=>setLayer(id,v)}));
const kc=(()=>{const c=db.kinds.map(()=>0);for(const v of db.b.k)c[v]++;return c})(),offK=new Set(),KG=[['Жильё','flat',['Частный дом','Жилой дом','Общежитие']],['Торговля и бизнес','shop',['Торговля','Коммерция','Офисы','Гостиница']],['Учёба и медицина','school',['Школа','Детский сад','Колледж','Вуз','Медицина']],['Общественные','public',['Общественное','Мечеть','Храм','Спорт','Транспорт','Достопримечательность']],['Промышленные и служебные','factory',['Производство','Склад','Гаражи','Навес','Служебное','Стройка']]];
// слой выключен = выключены все его пункты; включение одного пункта в выключенном слое показывает только его
const some=(id,n,off,only,clear)=>(k,v)=>{const l=layer(id);if(!l.visible){if(!v)return;only();setLayer(id,true)}off(k,v);if(n()===0){setLayer(id,false);clear()}layersTouch()};
const setKind=some('buildings',()=>db.kinds.length-offK.size,(k,v)=>v?offK.delete(k):offK.add(k),()=>db.kinds.forEach((_,k)=>offK.add(k)),()=>offK.clear());
const setModel=some('detailed',()=>marks3.list.filter(l=>l.on).length+layer('district').visible,(l,v)=>l?marks3.setItem(l.id,v):setLayer('district',v),()=>{marks3.list.forEach(l=>marks3.setItem(l.id,false));layer('district').visible=false},()=>{marks3.list.forEach(l=>marks3.setItem(l.id,true));layer('district').visible=true});
const setPart=v=>setModel(null,v);
const kind=(k,title=db.kinds[k])=>({title,count:kc[k],get:()=>layer('buildings').visible&&!offK.has(k),set:v=>setKind(k,v)}),byN=(a,b)=>kc[b]-kc[a];
const known=new Set(KG.flatMap(g=>g[2])),rest1=db.kinds.map((_,k)=>k).filter(k=>!known.has(db.kinds[k])).sort(byN);
const KT=KG.map(([title,icon,n])=>({title,icon,ks:n.map(x=>db.kinds.indexOf(x)).filter(k=>k>=0).sort(byN)})).filter(g=>g.ks.length).map(({ks,...g})=>({...g,sub:'Зданий: '+ks.reduce((s,k)=>s+kc[k],0).toLocaleString(en?'en':'ru'),kids:ks.map(k=>kind(k))}));
KT.push(...rest1.map(k=>({...kind(k,db.kinds[k]==='Здание'?'Тип не указан':db.kinds[k]),icon:'other'})));
const MI={w51826333:'mosque',r19914587:'flat',w42650899:'public',w292274862:'public',w207798752:'shop','kok-tobe':'mast',w171504550:'skate'};
const hLim=()=>[parseFloat($('hmin').value)||0,parseFloat($('hmax').value)||1e9];
// ракурсы и подписи раздела «Места»
const PLACE={'kok-tobe':[205,13,8,'371,5 м, на горе Кок-Тобе'],w171504550:[330,30,26,'Высокогорный каток, 1691 м'],w207798752:[140,33,14,'Торговый центр, 2006 и 2013'],w51826333:[205,24,56,'Купол 19 м, четыре минарета'],r19914587:[215,28,34,'Бизнес-центр'],w50648292:[222,22,44,'Деревянный собор, 1907'],w42650899:[205,24,46,'Театр драмы'],w292274862:[28,24,36,'Вход в парк и фонтан']};
for(const d of districts)for(const [id,[az,el,zoom,text,icon]] of Object.entries(d.places)){PLACE[id]=[az,el,zoom,text];MI[id]=icon}
function showPlace(id){
  const v=place(id)
  if(!v)return
  if(flat)setFlat(false)
  setLayer('detailed',true);setLayer('district',true)
  if(cur1)open(null)
  fly({x:v.x,y:v.y,zoom:Math.min(v.max||30,2*S/v.span),az:v.az,el:v.el,grow:1,lens:20})
}
const visit=div('div','visit-zones');visit.append(...districts.flatMap(d=>d.views).map(v=>{const b=div('button','visit-site',v.title);b.title='Показать на карте';b.prepend(ico('pin'));b.onclick=()=>showPlace(v.id);return b}))
const metroList=div('div','mst');metro.stations.forEach(t=>{const b=div('button','',t.name);b.append(div('span','',ru(t.depth,t.depth%1?1:0)+' м'));b.onclick=()=>showStation(t);metroList.append(b)});
const metroAll=div('button','b','Вся линия');metroAll.prepend(ico('metro'));metroAll.onclick=()=>{if(!layer('metro').visible)setLayer('metro',true);if(innerWidth<=760)open(null);const X=metro.stations.map(t=>t.x),Y=metro.stations.map(t=>t.y),a=Math.min(...X),b=Math.max(...X),c=Math.min(...Y),d=Math.max(...Y);fly({x:(a+b)/2,y:(c+d)/2,zoom:Math.min(S*cam.aspect,S*1.6)*2/Math.hypot(b-a,d-c)*(innerWidth>760&&cur1?.86*(1-344/innerWidth):.8),...(flat?{}:{az:180,el:42,grow:1})})};metroList.prepend(metroAll);
const tree=makeLayers($('tree'),[
  {title:'Под землёй',kids:[
    {title:'Метро',icon:'metro',master:lay('metro')[0],sub:`Линия 1, станций: ${metro.stations.length}`,kids:lay('metroTracks','metroStations','metroEntrances','metroDim'),extra:metroList}]},
  {title:'Детализация',kids:[
    {title:'Детализировано',icon:'model',sub:'Точная белая геометрия',kids:[
      {title:'Места',icon:'pin',sub:'Знаковые здания города',kids:marks3.list.filter(l=>PLACE[l.id]).map(l=>({title:l.name,icon:MI[l.id]||'model',get:()=>layer('detailed').visible&&l.on,set:v=>setModel(l,v)}))},
      {title:'Детальные районы',icon:'area',sub:districts.filter(d=>d.id!=='outside').map(d=>d.title.split(' ')[0]).join(', ')+' и окрестности',get:()=>layer('detailed').visible&&layer('district').visible,set:v=>setPart(v)}],extra:visit},
    ...[['cars','Машины','Едут по полосам, стоят на парковках'],['people','Люди','Прохожие, видны при приближении'],['riders','Велосипеды и самокаты','Едут по дорожкам и тротуарам']].map(([id,title,sub])=>({title,icon:LI[id],sub,master:lay(id)[0],extra:sliders(life,id),kids:FLAGS[id].map(([k,title])=>({title,get:()=>life.v[k],set:v=>life.tune({[k]:v})}))}))]},

  {title:'Здания',kids:[
    {title:'Обычные дома',icon:'home',sub:'Простые объёмы',note:()=>{const [a,b]=hLim();return[a&&'от '+a,b<1e9&&'до '+b].filter(Boolean).join(' ')+(a||b<1e9?' м':'')},kids:KT,extra:$('bflt')}]},
  {title:'Карта',kids:[
    {title:'Дороги и транспорт',icon:'road',sub:'Улицы, парковки, рельсы',kids:lay('roads','streets','paths','parking','rail','air')},
    {title:'Природа и отдых',icon:'tree',sub:'Парки, деревья, вода',kids:lay('green','trees','water','pitches')}]},
  {title:'Подписи и границы',kids:[
    {title:'Подписи',icon:'text',sub:'Улицы, дома, места',kids:lay('l:streets','l:houses','l:places')},
    {title:'Границы',icon:'border',sub:'Город и районы',kids:lay('city','districts')}]},
  ...(motion?[{title:'Измерения со спутника',kids:[{title:'Движение грунта',icon:'move',sub:'Sentinel-1, мм в год',kids:lay('motion'),extra:$('mlg')}]}]:[])]);
if(motion){$('mlg').append(div('div','mbar'),...[SCALE.map(([v])=>div('span','',(v>0?'+':v<0?'−':'')+String(Math.abs(v)).replace('.',',')))].map(a=>{const r=div('div','mnum');r.append(...a);return r}),div('p','dim',`Красный оседает, синий поднимается. Относительно середины города, ${motion.info.per}. Различия меньше ${String(motion.info.err).replace('.',',')} мм в год недостоверны.`));$('mlg').firstChild.style.background=`linear-gradient(90deg,${SCALE.map(a=>a[1])})`}
// фильтр домов; детальные модели от него не зависят: у них своя группа. Изменения собираются и применяются один раз
let fkey='',mkey=null,tq=false;const modelKey=()=>layer('detailed').visible?marks3.list.filter(l=>l.on).map(l=>l.id).join():'';
function filter(){const [lo,hi]=hLim(),on=offK.size||lo||hi<1e9,m=modelKey(),key=on?[[...offK].sort(),lo,hi,m].join('|'):'';if(key===fkey||!on&&!layer('buildings').visible&&m===mkey)return;fkey=key;mkey=m;if(!on)return store.setFilter(null);
  const free=new Set();if(m)for(const l of marks3.list)if(l.on)for(const f of marks3.covers(l))free.add(f);
  store.setFilter(i=>free.has(i)||!offK.has(db.b.k[i])&&db.b.h[i]/10>=lo&&db.b.h[i]/10<=hi)}
function layersTouch(){if(tq)return;tq=true;queueMicrotask(()=>{tq=false;filter();tree.sync()})}
{let k0=modelKey();marks3.on(()=>{const k=modelKey();if(k!==k0){k0=k;layersTouch()}})}
const allHouses=()=>{offK.clear();$('hmin').value=$('hmax').value='';store.clear('hidden');setLayer('buildings',true)};
$('hmin').oninput=$('hmax').oninput=layersTouch;$('showall').onclick=allHouses;
$('lreset').onclick=()=>{allHouses();marks3.list.forEach(l=>l.on||marks3.setItem(l.id,true));for(const l of LAYERS){const v=!OFF0.has(l.id);if(l.visible!==v)setLayer(l.id,v)}};
const PAL={k:['#eceae4','#8fb8e8','#f0c27a','#e88f8f','#a9d18e','#c7a6e0','#7fd0c7','#f2a65a','#d9d97a','#b3b9c0','#e6a8cc','#9fb58f','#c9b08a','#7f9fd1','#d6c3a3','#a8a8a8','#8ed1a5','#e0b0b0','#b0c8e0','#cccccc']};
const HC=[[0,'до 6 м','#f3efe2'],[6,'6–12 м','#f7dc9c'],[12,'12–20 м','#f3b562'],[20,'20–35 м','#e67f4a'],[35,'35–60 м','#c5463f'],[60,'выше 60 м','#7a2348']],QC=[['Оценка по похожим домам','#e3e3e3'],['Один источник','#f4d589'],['Подтверждена двумя и более','#7cc08a'],['Задана вручную','#6ea8ff'],['Источники расходятся','#e0705f']],hx=c=>{const n=parseInt(c.slice(1),16);return[n>>16,n>>8&255,n&255]};
function colorBy(v){$('colorby').value=v;const lg=[];if(v==='h'){const c=HC.map(a=>hx(a[2]));store.setBase(i=>{let k=HC.length-1;while(k&&db.b.h[i]/10<HC[k][0])k--;return c[k]});HC.forEach(a=>lg.push([a[1],a[2]]))}else if(v==='k'){const o=db.kinds.map((_,k)=>k).sort((a,b)=>kc[b]-kc[a]),c=[];o.forEach((k,r)=>c[k]=PAL.k[r%PAL.k.length]);const C=c.map(hx);store.setBase(i=>C[db.b.k[i]]);o.slice(0,14).forEach(k=>lg.push([db.kinds[k],c[k]]))}else if(v==='q'){const c=QC.map(a=>hx(a[1]));store.setBase(i=>c[db.b.q[i]]);QC.forEach(a=>lg.push(a))}else store.setBase(null);$('lg').replaceChildren(...lg.map(([t,c])=>{const d=div('div'),i=div('i');i.style.background=c;d.append(i,t);return d}))}
$('colorby').onchange=e=>colorBy(e.target.value);
// ---- остальные кнопки
all('[data-i]',b=>b.prepend(ico(b.dataset.i)));
let cur1=null;function open(p){cur1=p===cur1&&p!=='route'?null:p;$('panel').hidden=!cur1;if(cur1)all('#pbody>section',s=>s.hidden=s.id!=='p-'+cur1);all('[data-p]',b=>b.setAttribute('aria-expanded',b.dataset.p===cur1));if(cur1){$('pbody').scrollTop=0;if(innerWidth<=760)$('card').hidden=true}if(cur1==='places')thumbs();if(cur1==='sun')arc();inset()}
all('[data-p]',b=>b.onclick=()=>{if(b.dataset.p===cur1)cur1=null,open(null);else open(b.dataset.p)});open(null);makePanel($('modes'),modes,modeCtx);
marks3.list.forEach(l=>l.az=PLACE[l.id]?.[0]);let made=false;async function thumbs(){if(made)return;made=true;const L=marks3.list.filter(l=>PLACE[l.id]).sort((a,b)=>Object.keys(PLACE).indexOf(a.id)-Object.keys(PLACE).indexOf(b.id));for(const l of L){const pic=await marks3.use(l,l=>marks3.thumb(l,R));if(!pic)continue;const b=div('button');b.append(pic,l.name,div('span','',PLACE[l.id]?.[3]||''));b.onclick=()=>{const [az,e,z]=PLACE[l.id];if(!layer('detailed').visible)setLayer('detailed',true);if(!l.on)marks3.setItem(l.id,true);if(flat)setFlat(false);if(innerWidth<=760)open(null);fly({x:l.x||20,y:l.y,zoom:z,az,el:e,grow:1});l.f!=null&&select(l.f)};$('places').append(b)}kick()}
function setFlat(on){flat=on;modes.hide(on);life.hide(on);$('flat').setAttribute('aria-pressed',on);$('flat').textContent=on?'3D':'2D';light();lod();if(on){lens3=goal?goal.l1:lens;fly({az:180,el:89.9,grow:0,lens:ISO})}else fly({az:DEF.az,el:DEF.el,grow:1,lens:lens3});fitShadow()}
let lens3=ISO;   // перспектива, к которой вернуться из 2D
$('flat').onclick=()=>setFlat(!flat);
// компас: потянуть — повернуть и наклонить, нажать — север сверху
{const N=$('north');let c0=null;N.onpointerdown=e=>{N.setPointerCapture(e.pointerId);c0={x:e.clientX,y:e.clientY,az:view.az,el:view.el,m:false}};N.onpointermove=e=>{if(!c0)return;const x=e.clientX-c0.x,y=e.clientY-c0.y;if(!c0.m&&Math.hypot(x,y)<4)return;c0.m=true;goal=null;setView(c0.az+x*.6,flat?view.el:THREE.MathUtils.clamp(c0.el+y*.4,6,89.5))};N.onpointerup=()=>{const q=c0;c0=null;if(q&&!q.m)fly({az:180})};N.onpointercancel=()=>{c0=null};N.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();fly({az:180})}}}
const turn=k=>fly({az:Math.round((goal?goal.a0+goal.d:view.az)/45+k)*45});const zb=f=>zoomAt(innerWidth/2,innerHeight/2,f);$('zin').onclick=()=>zb(1.5);$('zout').onclick=()=>zb(1/1.5);
all('[data-theme]',b=>b.onclick=()=>setTheme(b.dataset.theme));
// ---- вкладка «Вид»
const unflat=()=>{if(!flat)return;flat=false;modes.hide(false);life.hide(false);$('flat').textContent='2D';$('flat').setAttribute('aria-pressed',false);city.uni.uGrow.value=1;light();lod()};
$('persp').oninput=()=>{goal=null;unflat();lens=ISO+(LENS-ISO)*$('persp').value/100;setView(view.az,view.el)};
$('tilt').oninput=()=>{goal=null;unflat();setView(view.az,+$('tilt').value)};
$('spin').oninput=()=>{goal=null;setView(180-(+$('spin').value),view.el)};
$('vreset').onclick=()=>{unflat();fly({...DEF,lens:ISO,grow:1})};
$('home').onclick=()=>fly({x:5000,y:600,zoom:.185,...(flat?{}:{az:342,el:40})});
const toPeaks=()=>{if(flat)setFlat(false);const c=onMap(ctl.target.x,-ctl.target.z)&&-ctl.target.z>-4000?[ctl.target.x,-ctl.target.z]:[20,0];fly({x:c[0],y:c[1],zoom:9,az:2,el:11,lens:36,grow:1})};$('alatau').onclick=toPeaks;
$('dark').onclick=()=>{
  const button=$('dark'),dark=document.documentElement.classList.toggle('dark');
  const label=dark?'Включить светлую тему':'Включить тёмную тему';
  button.replaceChildren(ico(dark?'sun':'moon'));
  button.title=label;
  button.setAttribute('aria-label',label);
  kick()
};
const setPad=v=>{pad2=v;all('[data-pad]',b=>b.setAttribute('aria-pressed',b.dataset.pad===v));$('pad-move').textContent=v==='turn'?'Зажмите и тяните':'Два пальца';$('pad-turn').textContent=v==='turn'?'Два пальца':'Shift и тяните'};
all('[data-pad]',b=>b.onclick=()=>{setPad(b.dataset.pad);try{localStorage.setItem('almaty.pad',pad2)}catch{}});setPad(pad2);$(mobile?'how-pad':'how-touch').remove();
// ---- просмотр без интерфейса: панель, открытая до него, возвращается на место
let bare=false,bare1=null;function setBare(on,key=false){if(on===bare)return;bare=on;if(on){bare1=cur1;closeCard();$('src').open=false}document.body.classList.toggle('bare',on);$('unbare').hidden=!on;open(on?null:bare1);if(key)(on?$('unbare'):$('eye')).focus({preventScroll:true})}   // фокус переносим только при работе с клавиатуры, иначе после клика видна рамка
$('eye').onclick=e=>setBare(true,!e.detail);$('unbare').onclick=e=>setBare(false,!e.detail);
addEventListener('pointerdown',e=>{if(!$('src').contains(e.target))$('src').open=false},true);
$('time').oninput=$('date').oninput=applySun;$('clock').onchange=()=>{const [h,m]=$('clock').value.split(':').map(Number);if(!isNaN(h)){$('time').value=h*60+m;applySun()}};$('now').onclick=()=>{const n=almatyNow();$('date').value=n.d;$('time').value=n.t;applySun()};all('[data-md]',b=>b.onclick=()=>{$('date').value=($('date').value||almatyNow().d).slice(0,5)+b.dataset.md;applySun()});
addEventListener('keydown',e=>{if(/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;const k=e.code,b=[innerWidth/2,innerHeight/2],mv=(x,y)=>shift(ground(b[0]+x,b[1]+y).sub(ground(...b)));if(k==='KeyQ')turn(1);else if(k==='KeyE')turn(-1);else if(k==='Equal')zb(1.25);else if(k==='Minus')zb(.8);else if(k==='Escape'){if(bare)setBare(false);else if($('src').open)$('src').open=false;else closeCard()}else if(k==='KeyH'&&!e.metaKey&&!e.ctrlKey)setBare(!bare);else if(e.shiftKey&&k.startsWith('Arrow'))orbit(...{ArrowLeft:[-8,0],ArrowRight:[8,0],ArrowUp:[0,-4],ArrowDown:[0,4]}[k]);else if(k.startsWith('Arrow'))mv(...{ArrowLeft:[-60,0],ArrowRight:[60,0],ArrowUp:[0,-60],ArrowDown:[0,60]}[k]);else return;e.preventDefault()});
// ---- края всего, что прокручивается: more — ниже есть ещё, up — выше есть ещё. Содержимое там растворяется (style.css, .scr)
for(const e of[$('pbody'),$('sug'),$('sug2'),$('cbody')]){let q=0;const see=()=>{q||=requestAnimationFrame(()=>{q=0;e.classList.toggle('more',e.scrollHeight-e.clientHeight-e.scrollTop>4);e.classList.toggle('up',e.scrollTop>4)})};e.classList.add('scr');e.addEventListener('scroll',see,{passive:true});new ResizeObserver(see).observe(e);new MutationObserver(see).observe(e,{childList:true,subtree:true,attributes:true,attributeFilter:['hidden']})}
document.fonts.ready.then(()=>kick());
// Программный доступ для будущих функций
// ---- съёмка роликов (film/): камера и время идут по кадрам сценария, обычный цикл отрисовки в это время стоит
const tag=new THREE.CanvasTexture(document.createElement('canvas')),tagS=new THREE.Scene();tag.colorSpace=THREE.SRGBColorSpace;tag.generateMipmaps=false;tag.minFilter=THREE.LinearFilter;tag.premultiplyAlpha=true;
{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:{t:{value:tag}},transparent:true,premultipliedAlpha:true,depthTest:false,depthWrite:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t;varying vec2 u;void main(){vec4 c=texture2D(t,u);gl_FragColor=vec4(c.rgb/max(c.a,1e-4),1.);\n#include <colorspace_fragment>\ngl_FragColor=vec4(gl_FragColor.rgb*c.a,c.a);}'}));m.frustumCulled=false;tagS.add(m)}
// Высота для выбора детализации совпадает с рендером CLI независимо от размера окна.
const filmHeight=()=>back?.browser?1080*back.browser[1]/Math.min(...back.browser):innerHeight
let back=null;const film=makeRig({life,scene,R,cam,sun,shot,stage,modes,store,city,place,LAYERS,sunPos,scenery,waits,lod,
  get busy(){return shooting},
  filmHeight,get renderBias(){return bias},
  // начать и закончить. px — точек кадра на точку страницы, detail — во сколько раз раньше появляются подробности
  enter(px,detail,browser){shooting=true;goal=look=null;clearTimeout(shT);back={bare,browser,t:ctl.target.clone(),zm,lens,view:{...view}};if(!browser)setBare(true);if(flat)setFlat(false);cam.clearViewOffset();seen='';bias=innerHeight/filmHeight()/detail;R.setPixelRatio(px)
    if(browser){const [w,h]=browser;R.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}},
  leave(){shot.drop();bias=bias0;crisp();cam.up.set(0,1,0);shooting=false;if(back.browser)size();inset();applySun();const o=back;ctl.target.copy(o.t);zm=o.zm;lens=o.lens;setView(o.view.az,o.view.el);setBare(o.bare);fitShadow();refresh()},
  // свободная камера: стоит в точке p, смотрит в q (метры карты), fov — вертикальный угол, roll — крен. aim=false — только сдвиг внутри кадра
  camera(p,q,fov,roll,aim=true){
    cam.position.set(p[0],p[2],-p[1]);V.set(q[0],q[2],-q[1]);if(aim){ctl.target.copy(V);lens=fov;zm=S/(cam.position.distanceTo(V)*Math.tan(fov*Math.PI/360));view=readView()}
    cam.up.set(0,1,0);cam.lookAt(q[0],q[2],-q[1]);cam.rotateZ(roll*Math.PI/180);cam.fov=fov;const d=cam.position.distanceTo(V);cam.near=THREE.MathUtils.clamp(Math.min(d*.02,(p[2]-gz(p[0],p[1]))*.25),.5,20);if(d>9000)cam.near=Math.max(cam.near,d-Math.max(6500,d*Math.tan(fov*Math.PI/360)*3/Math.max(.2,(p[2]-q[2])/d)));cam.far=d+80000;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);return d},
  shadowSize:()=>shR(),shade(r){fitShadow(false,Math.min(SHM,r));aoDirty=false;city.shade(R,scene,...aoBox)},
  sunlight(p){air.sun(sunNow=p);shine(p)},theme:n=>{if(n!==theme)setTheme(n)},get themeName(){return theme},setLayer,
  // один шаг анимаций карты: растворение, слои, режимы
  tick(dt){city.anim();modes.step(dt);forest.frame();marks3.sync()},
  // разложить по видеокарте всё, что уже посчитано
  pump(){city.frame(50);pilot.frame(false,true);forest.frame()},
  before(){city.follow(cam,bias);r3.update(mpp(),cam,flat);air.update({on:theme==='map',flat,lens,el:view.el,dist:dist()});life.paint(SD,sunNow.alt)},
  // доли показа слоёв на этот кадр; без значений — обычный ход
  fade(P){if(P?parts.pose(P):parts.rest())lod()},hidden:OFF0,
  over(){metro.render(R,cam)},
  // подписи карты поверх кадра ролика. still — сразу, dry — только продвинуть их проявление
  labels(still,dry){const h=R.domElement.height,k=h/innerHeight,w=Math.round(R.domElement.width);if(tag.image.width!==w||tag.image.height!==h){tag.dispose();tag.image.width=w;tag.image.height=h}ov.onto(tag.image,w/k,innerHeight,k,still);if(dry)return;tag.needsUpdate=true;const a=R.autoClear;R.autoClear=false;R.setRenderTarget(null);R.render(tagS,cam);R.autoClear=a},
  // угол объектива окна, при котором в рамку попадает ровно кадр ролика; без рамки — как есть
  fit:f=>gate&&!shooting?2*Math.atan(Math.tan(f*Math.PI/360)*innerHeight/gate().h)*180/Math.PI:f
});
const studio=makeStudio({canvas:R.domElement,film,modes,city,LAYERS,life,hidden:OFF0,layersSync:()=>tree.sync(),store,mobile,panel:$('p-film'),open:p=>{if(cur1!==p)open(p)},touch,ready:()=>ready,
  get picked(){return sel==null?null:store.get(sel)?.id??null},get theme(){return theme},setTheme,setLayer,
  // камера сейчас: точка, взгляд и вертикальный угол окна
  eye(){const p=cam.position,t=ctl.target;return{pos:[p.x,-p.z,p.y],look:[t.x,-t.z,t.y],fov:lens}},
  // взять камеру у жестов и отдать обратно
  drive(f){director=f;goal=null},get driven(){return!!director},
  release(){if(!director)return;director=null;cam.up.set(0,1,0);const t=ctl.target;setX=t.x;setZ=t.z;setView(view.az,view.el)},
  // вид до съёмки: запомнить и вернуть
  view:{keep:()=>({t:ctl.target.clone(),zm,lens,az:view.az,el:view.el,flat}),back(o){goal=null;if(!o.flat)unflat();ctl.target.copy(o.t);setX=o.t.x;setZ=o.t.z;zm=o.zm;lens=o.lens;setView(o.az,o.el);fitShadow()}},
  gate(f){gate=f;inset()},inset,
  // от чертежа к объективу: масштаб места тот же, камера подходит ближе
  wide(f){goal=null;unflat();lens=f;setView(view.az,Math.min(view.el,40))},
  lens(f){if(Math.abs(f-lens)<.01)return;zm*=Math.tan(lens*Math.PI/360)/Math.tan(f*Math.PI/360);lens=f;setView(view.az,view.el)},
  day:{get date(){return $('date').value},get time(){return+$('time').value},show(d,t){$('date').value=d;$('time').value=Math.round(t);$('clock').value=hm(Math.min(1439,t))},set(d,t){$('date').value=d;$('time').value=t;applySun()}}
});
window.city={cull,film,life,studio,modes,mode:(id,on=true,v)=>{if(v)modes.tune(id,v);return modes.set(id,on)},metro,showStation:n=>{const t=metro.stations.find(t=>t.name===n);if(t)showStation(t);return t||null},showPlace,showZone:showPlace,districts,detailStats:()=>({...pilot.stats(),...forest.stats()}),detail:marks3,setBare,store,layers:LAYERS,setLayer,setTheme,colorBy,find,select,fly,setFlat,router,route:(a,b,m='car')=>{mode=m;all('[data-mode]',q=>q.setAttribute('aria-pressed',q.dataset.mode===m));pts[0]=a;pts[1]=b;inp.forEach((e,i)=>e.value=t(pts[i]?.label||''));go();return cr},shoot:takeShot,setHeight:(id,h)=>{const i=store.index.get(id)??id,r=city.setHeight(i,h);pilot.refresh(i);refresh();return r},landmarks:marks3,open,toPeaks,stats:()=>({кадр_мс:+ema.toFixed(1),запас:+(bias/bias0).toFixed(2),чёткость:+cur.toFixed(2),вызовов:R.info.render.calls,треугольников:R.info.render.triangles,в_памяти:R.info.memory.geometries,в_очереди:city.pending}),_:{r3,draw,drawLife,shot,get bias(){return bias},onMap,ROADS,get view(){return view},get zm(){return zm},get lens(){return lens},mpp,R,scene,cam,ctl,sun,city,pilot,ov,onPos,hit,THREE,get cr(){return cr},setView,fitShadow}};

// ссылка #<место> открывает его ракурс
{const v=place(decodeURIComponent(location.hash.slice(1)));if(v)showPlace(v.id)}
