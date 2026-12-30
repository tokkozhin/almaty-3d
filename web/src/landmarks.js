// Слой детализации. Живёт отдельно от обычной карты: список объектов в detail/index.json, геометрия каждого — в своём файле.
// Чтобы добавить новое здание или целый квартал, достаточно положить файл и дописать строку в список.
import {still} from './still.js';import * as THREE from 'three';import {WAIT} from './fade.js';import {districts,file} from './cells.js';
export async function openDetail({store,city}){
  const E=window.__SCENE,g=new THREE.Group(),items=new Map();city.world.add(still(g));
  // общегородские модели лежат в detail/, модели районов — в models/<район>/; area — район модели
  const index=E?E.detail.index:await fetch('detail/index.json').then(r=>r.json()),sets=await Promise.all(districts.map(async d=>(E?E.models[d.id]:await fetch(`models/${d.id}/index.json`).then(r=>r.json())).items.map(l=>({...l,area:d.id}))));
  const list=[...index.items,...sets.flat()].map(l=>({...l,f:store.index.get(l.id),z:city.gz(l.x||20,l.y),on:true,state:'idle'}));let spare=store.n;for(const l of list){items.set(l.id,l);if(l.f==null)city.looks.extra(l.row=spare++,l.id)}   // row — строка вида у модели без своего дома
  const body=async({id,area})=>new Response((area?await file(`models/${area}/${id}.gzbin`):E?new Blob([Uint8Array.from(atob(E.detail[id]),c=>c.charCodeAt(0))]).stream():(await fetch(`detail/${id}.gzbin`)).body).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  // какие обычные дома стоят на месте модели: сам дом, перечисленные рядом (also) и все их части
  const covers=l=>{const s=new Set();for(const f of[l.f,...(l.also||[]).map(i=>store.index.get(i)),...(store.db.lm[l.id]||[])]){if(f==null)continue;const p=store.par.get(f)??f;s.add(f);if(p===l.f){s.add(p);for(const k of store.kids.get(p)||[])s.add(k)}}return s};
  const S={visible:true,base:true},subs=new Set(),SHOW=5,MAX=matchMedia('(pointer:coarse)').matches?40e6:150e6;let last=null,tick=0,busy=0;for(const l of list){l.near=false;l.used=0}
  // обычный дом прячется только там, где детальная модель уже загружена, включена и достаточно крупная на экране
  // замена внахлёст: модель проявляется поверх обычного дома, потом дом уходит; обратно так же
  let later=0;const F=city.fader;
  function sync(){const s=new Set();let wait=false,ch=false;for(const l of list){const show=S.visible&&l.on&&l.near&&!!l.mesh;if(l.mesh){ch||=l.mesh.userData.f.on!==show;F.aim(l.mesh,show,show?0:WAIT*.5)}const full=show&&F.shown(l.mesh)>=.7;if(show&&!full)wait=true;if(full)for(const k of covers(l))s.add(k)}for(const f of city.swap||[])s.add(f);ch=store.setReplaced(s)||ch;if(wait&&!later)later=setTimeout(()=>{later=0;sync()},120);if(ch)subs.forEach(f=>f())}
  // распаковка модели идёт в фоновом потоке, на карту она попадает готовой
  function load(l){return l.p??=(async()=>{l.state='load';const {model:o}=await city.job({M:{buf:await body(l),x:l.x,y:l.y,z:l.z,f:l.f??l.row}});const m=l.mesh=new THREE.Mesh(city.geo(o.pos,3,o.nor,o.idx,{fid:[o.fid,1],hgt:[o.hgt,1]},o.bs));city.dress(m,'house',...city.detail);m.customDepthMaterial=city.depth;m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;m.visible=false;F.add(m);m.layers.enable(1);g.add(m);city.cull?.add([m],o.hull);l.bytes=[o.pos,o.nor,o.idx,o.fid,o.hgt].reduce((s,a)=>s+a.byteLength,0);l.state='ready'})().catch(e=>{l.p=null;l.state='idle';l.wait=performance.now()+5000;console.warn('модель не загрузилась',l.id,e)})}
  const free=l=>{city.undress(l.mesh);g.remove(l.mesh);l.mesh.geometry.dispose();l.mesh=l.p=null;l.state='idle'};
  // какие модели нужны сейчас: в кадре и не мельче SHOW пикселей; лишние выгружаются, самые давние первыми
  const fr=new THREE.Frustum(),M4=new THREE.Matrix4(),sp=new THREE.Sphere();
  function update(v){last=v;tick++;const c=v.cam.position,k=2*Math.tan(v.cam.fov*Math.PI/360)/innerHeight*v.bias;fr.setFromProjectionMatrix(M4.multiplyMatrices(v.cam.projectionMatrix,v.cam.matrixWorldInverse));let ch=false;
    for(const l of list){const r=Math.max(l.h,60),px=r/(Math.max(1,Math.hypot(c.x-l.x,c.y-l.z,c.z+l.y)-r)*k),near=px>(l.near?SHOW*.8:SHOW);sp.center.set(l.x,l.z,-l.y);sp.radius=r*3+(v.rendering?350:0);const see=near&&S.visible&&l.on&&fr.intersectsSphere(sp);if(near!==l.near){l.near=near;ch||=!!l.mesh}if(see){l.used=tick;if(!l.p&&busy<4&&!(l.wait>performance.now())){busy++;load(l).finally(()=>{busy--;sync();if(last)update(last)})}}}
    let sum=0;for(const l of list)if(l.mesh)sum+=l.bytes;if(sum>MAX)for(const l of list.filter(l=>l.mesh&&l.used!==tick).sort((a,b)=>a.used-b.used)){sum-=l.bytes;free(l);ch=true;if(sum<=MAX)break}
    if(ch)sync()}
  return{list,group:g,update,covers,sync,
    // модели в кадре, которые ещё не готовы
    get pending(){return busy+list.filter(l=>l.used===tick&&!l.p&&!l.wait).length},get visible(){return S.visible},on(f){subs.add(f)},
    async set(on){S.visible=on;if(last)update(last);sync()},
    async setItem(id,on){const l=items.get(id);if(!l)return;l.on=on;if(last)update(last);sync()},
    // загрузить одну модель и сразу ею воспользоваться: всех вместе держать нельзя, лишние выгружаются (MAX байт)
    async use(l,fn){await load(l);return l.mesh&&fn(l)},
    // снимок модели для списка мест
    thumb(l,R,w=264,h=176){const S=new THREE.Scene(),W=new THREE.Group();W.rotation.x=-Math.PI/2;S.background=new THREE.Color('#e4eaeb');const M=new THREE.Mesh(l.mesh.geometry,new THREE.MeshLambertMaterial({color:0xffffff}));W.add(M);S.add(W);const s=new THREE.DirectionalLight(0xffffff,2.5);s.position.set(.7,1,.35);S.add(new THREE.HemisphereLight(0xffffff,0xaab4b8,1.15),s);S.updateMatrixWorld(true);
      const b=l.mesh.geometry.boundingSphere,r=b.radius*(l.id==='w292274862'?.62:l.id==='kok-tobe'?.95:.8),a=(l.az??140)*Math.PI/180,e=.42,c=new THREE.OrthographicCamera(-r*w/h,r*w/h,r,-r,1,3000),o=b.center,t=new THREE.Vector3(o.x,o.z,-o.y);c.position.set(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e)).multiplyScalar(1200).add(t);c.lookAt(t);
      const T=new THREE.WebGLRenderTarget(w*2,h*2,{samples:4,colorSpace:THREE.SRGBColorSpace}),px=new Uint8Array(w*h*16);R.setRenderTarget(T);R.render(S,c);R.readRenderTargetPixels(T,0,0,w*2,h*2,px);R.setRenderTarget(null);T.dispose();const k=document.createElement('canvas');k.width=w*2;k.height=h*2;const x=k.getContext('2d'),D=x.createImageData(w*2,h*2);for(let y=0;y<h*2;y++)D.data.set(px.subarray((h*2-1-y)*w*8,(h*2-y)*w*8),y*w*8);x.putImageData(D,0,0);return k}}
}
