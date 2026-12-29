// Границы города и районов: линии постоянной толщины на экране лежат на рельефе, заливка районов красит землю в шейдере (city.js: uTint)
import * as THREE from 'three';import {LineSegments2} from 'three/addons/lines/LineSegments2.js';import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';import {LineMaterial} from 'three/addons/lines/LineMaterial.js';
// цвета районов; земля умножается на них, поэтому рельеф и дороги остаются читаемыми
export const DCOL={'Алатауский район':'#d3f5a8','Алмалинский район':'#d9a6fa','Ауэзовский район':'#aedcfb','Бостандыкский район':'#f5bdb5','Жетысуский район':'#b0f5de','Медеуский район':'#c3bdf8','Наурызбайский район':'#fae3b0','Турксибский район':'#f2a8d8'};
export const unpack=a=>{const n=a.length/2,o=[];let x=0,y=0;for(let i=0;i<n;i++){x+=a[i];y+=a[n+i];o.push([x/2,y/2])}return o};
export function makeBorders({adm,gz,world,tint}){
  const uB={value:1},group=new THREE.Group();world.add(group);
  // точки через каждые 13 м, чтобы линия повторяла рельеф
  const geom=ls=>{const P=[];for(const l of ls){const p=unpack(l);let a=[...p[0],gz(...p[0])];for(let i=1;i<p.length;i++){const [x0,y0]=p[i-1],[x1,y1]=p[i],n=Math.max(1,Math.ceil(Math.hypot(x1-x0,y1-y0)/13));for(let k=1;k<=n;k++){const x=x0+(x1-x0)*k/n,y=y0+(y1-y0)*k/n,b=[x,y,gz(x,y)];P.push(...a,...b);a=b}}}return new LineSegmentsGeometry().setPositions(new Float32Array(P))};
  // линия придвинута к камере вдоль луча: место на экране то же, но земля её не перекрывает
  const mat=(color,linewidth,k)=>{const m=new LineMaterial({color,linewidth,depthWrite:false,transparent:true});m.onBeforeCompile=s=>{s.uniforms.uB=uB;s.vertexShader='uniform float uB;\n'+s.vertexShader.replace('vec4 end = modelViewMatrix * vec4( instanceEnd, 1.0 );',`vec4 end = modelViewMatrix * vec4( instanceEnd, 1.0 );
start.xyz-=normalize(start.xyz)*min(uB*${k.toFixed(2)},length(start.xyz)*.3);end.xyz-=normalize(end.xyz)*min(uB*${k.toFixed(2)},length(end.xyz)*.3);`)};m.customProgramCacheKey=()=>'border'+k;return m};
  // порядок рисования задан явно: обводка, линия; граница города поверх районов
  const pair=(ls,color,w,k,ro)=>{const g=geom(ls),o=new THREE.Group();for(const m of[mat('#ffffff',w+2.5,k),mat(color,w,k)]){const q=new LineSegments2(g,m);q.frustumCulled=false;q.renderOrder=ro++;o.add(q)}group.add(o);return o};
  const districts=pair(adm.lines,'#6a5a86',2,1,1),city=pair(adm.city,'#c4302b',3.5,1,3);
  // заливка: карта цветов районов, вне города белая
  const items=adm.items.map(d=>({...d,pts:d.rings.map(unpack)})),all=items.flatMap(d=>d.pts.flat()),ext=(i,f)=>all.reduce((s,p)=>f(s,p[i]),all[0][i]),x0=ext(0,Math.min)-200,y0=ext(1,Math.min)-200,W=Math.max(ext(0,Math.max)-x0,ext(1,Math.max)-y0)+200,N=2048,c=document.createElement('canvas');c.width=c.height=N;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,N,N);g.lineWidth=1.5;
  for(const d of items){g.fillStyle=g.strokeStyle=DCOL[d.name]||'#ddd';g.beginPath();for(const r of d.pts){r.forEach((p,i)=>g[i?'lineTo':'moveTo']((p[0]-x0)/W*N,N-(p[1]-y0)/W*N));g.closePath()}g.fill();g.stroke()}
  const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.SRGBColorSpace;tint.uTint.value=T;tint.uTb.value.set(x0,y0,W);
  const see=(o,x)=>{o.visible=x>0;for(const q of o.children)q.material.opacity=x};
  return{group,items,parts(P){see(city,P.city);see(districts,P.districts);tint.uTk.value=P.districts},update({mpp}){uB.value=3+mpp*5}}
}
