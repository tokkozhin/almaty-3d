// Метро: тоннели, станции и входы в настоящих координатах, глубинах и размерах (metro.json, считает metro.build.mjs).
// Рисуется вторым проходом поверх приглушённого города со своей глубиной, поэтому видно сквозь землю, а положение остаётся точным.
import * as THREE from 'three';import {LineSegments2} from 'three/addons/lines/LineSegments2.js';import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';import {LineMaterial} from 'three/addons/lines/LineMaterial.js';import {uSpin,DITHER} from './fade.js';import M from './metro.json';
const RED='#d3202b',R_OUT=2.8,R_IN=2.55,AXIS=1.65,EDGE=1.45,PH=1.1;               // радиусы тоннеля, его ось и платформа над головкой рельса, м
const C={wall:'#e9e4da',pyl:'#d8d2c6',plat:'#c9c2b4',edge:'#f2c230',bed:'#6d6a66',rail:'#3c3f42',esc:'#8b9297',hall:'#d9dfe2',step:'#b9b2a6',door:'#d3202b'};
export const KIND={vault:'Односводчатая, мелкого заложения',sides:'Односводчатая с боковыми платформами, мелкого заложения',columns:'Колонная, мелкого заложения',deepcol:'Колонная трёхсводчатая, глубокого заложения',pylon:'Пилонная трёхсводчатая, глубокого заложения'};
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),smooth=(a,b,v)=>{const t=clamp((v-a)/(b-a),0,1);return t*t*(3-2*t)};
// сборщик треугольников с цветом
function builder(){const P=[],K=[],c=new THREE.Color();
  const tri=(a,b,d,col)=>{c.set(col);for(const p of[a,b,d]){P.push(p[0],p[1],p[2]);K.push(c.r,c.g,c.b)}},quad=(a,b,d,e,col)=>{tri(a,b,d,col);tri(a,d,e,col)};
  // брус вдоль отрезка a→b (точки на оси низа), ширина w, высота h
  const bar=(a,b,w,h,col)=>{const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,nx=-dy/l*w/2,ny=dx/l*w/2,q=(p,s,z)=>[p[0]+nx*s,p[1]+ny*s,p[2]+z],[A,B,D,E,F,G,H,I]=[q(a,-1,0),q(b,-1,0),q(b,1,0),q(a,1,0),q(a,-1,h),q(b,-1,h),q(b,1,h),q(a,1,h)];quad(F,G,H,I,col);quad(E,D,B,A,col);quad(A,B,G,F,col);quad(D,E,I,H,col);quad(B,D,H,G,col);quad(E,A,F,I,col)};
  return{tri,quad,bar,geo(){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));g.computeVertexNormals();return g}}}
export function makeMetro({gz}){
  const scene=new THREE.Scene(),world=new THREE.Group();world.rotation.x=-Math.PI/2;scene.add(world);
  const sun=new THREE.DirectionalLight(0xffffff,1.7);sun.position.set(.45,1,.7);scene.add(new THREE.HemisphereLight(0xffffff,0xb9b4ac,1.9),sun);
  const A=M.axis,st=M.stations,box=builder(),track=builder(),shell=builder(),tube=builder(),inner=builder(),lines=[],tops=[],drops=[],curtain=[];
  const G={tracks:new THREE.Group(),stations:new THREE.Group(),entrances:new THREE.Group()};for(const k in G)world.add(G[k]);
  // ---- пути: точки обоих путей с шагом 4 м
  const path=sd=>A.map((p,i)=>{const a=A[Math.max(0,i-1)],b=A[Math.min(A.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1]);return[p[0]-(b[1]-a[1])/l*p[3]*sd,p[1]+(b[0]-a[0])/l*p[3]*sd,p[2]]}),T=[path(1),path(-1)];
  const inSt=s=>st.some(t=>Math.abs(s-t.s)<t.L/2+3);
  const ring=(P,i,r)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=[-(b[1]-a[1])/l,(b[0]-a[0])/l],o=[];for(let k=0;k<16;k++){const f=k/16*Math.PI*2;o.push([P[i][0]+n[0]*Math.cos(f)*r,P[i][1]+n[1]*Math.cos(f)*r,P[i][2]+AXIS+Math.sin(f)*r])}return o};
  const skin=(B,P,i,j,r,col)=>{const a=ring(P,i,r),b=ring(P,j,r);for(let k=0;k<16;k++){const m=(k+1)%16;B.quad(b[k],a[k],a[m],b[m],col)}};
  const rails=(a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,n=[-dy/l,dx/l],q=(p,o,z)=>[p[0]+n[0]*o,p[1]+n[1]*o,p[2]+z];track.bar(q(a,0,-.55),q(b,0,-.55),2.7,.37,C.bed);for(const o of[-.76,.76])track.bar(q(a,o,-.18),q(b,o,-.18),.08,.18,C.rail)};
  for(const P of T)for(let i=0;i<P.length-2;i+=2){const s=(i+1)*M.step;rails(P[i],P[i+2]);lines.push(...P[i],...P[i+2]);if(!inSt(s)){skin(tube,P,i,i+2,R_OUT,RED);skin(inner,P,i,i+2,R_IN,C.wall)}}
  for(const P of M.spur)for(let i=0;i<P.length-1;i++){rails(P[i],P[i+1]);lines.push(...P[i],...P[i+1]);skin(tube,P,i,i+1,R_OUT,RED);skin(inner,P,i,i+1,R_IN,C.wall)}
  // съезды за Момышулы
  {const [s0,s1]=M.cross.map(s=>Math.round(s/M.step));for(const [a,b] of[[T[0],T[1]],[T[1],T[0]]]){const n=8,at=k=>{const i=Math.round(s0+(s1-s0)*k/n),t=k/n,q=t*t*(3-2*t);return a[i].map((v,j)=>v+(b[i][j]-v)*q)};for(let k=0;k<n;k++){rails(at(k),at(k+1));lines.push(...at(k),...at(k+1))}}}
  // след линии на поверхности и «занавес» до тоннеля: по нему читается глубина
  for(let i=0;i<A.length-2;i+=2){const a=A[i],b=A[i+2];tops.push(a[0],a[1],a[4]+.3,b[0],b[1],b[4]+.3);curtain.push(a[0],a[1],a[2]+4.4,b[0],b[1],b[2]+4.4,b[0],b[1],b[4],a[0],a[1],a[2]+4.4,b[0],b[1],b[4],a[0],a[1],a[4])}
  // ---- станции: u — вдоль пути, v — поперёк, w — над головкой рельса
  const picks=[],inclined=[];
  // подземный ход: коробка от a до b, оболочка видна только изнутри, пол сплошной
  const hall=(a,b,w,h,floor=C.hall)=>{shell.bar(a,b,w,h,C.hall);box.bar([a[0],a[1],a[2]-.25],[b[0],b[1],b[2]-.25],w-.1,.25,floor)};
  const stairs=(a,b,w)=>{const n=Math.max(2,Math.round(Math.abs(b[2]-a[2])/.32)),lo=a[2]<b[2]?a:b,hi=lo===a?b:a;for(let i=0;i<n;i++){const p=k=>[lo[0]+(hi[0]-lo[0])*k/n,lo[1]+(hi[1]-lo[1])*k/n,lo[2]+(hi[2]-lo[2])*(i+1)/n-.32];box.bar(p(i),p(i+1),w,.32,C.step)}};
  for(const t of st){
    const at=(u,v,w)=>[t.x+t.dx*u-t.dy*v,t.y+t.dy*u+t.dx*v,t.z+w],H=t.L/2,E=H+4,side=t.type==='sides',half=t.gap/2,span=side?17.7:t.W+2*(EDGE+2.4);
    // оболочка по профилю, обход против часовой стрелки
    const extrude=(p,u0,u1,col=C.wall,cap=true)=>{for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length];shell.quad(at(u0,...a),at(u0,...b),at(u1,...b),at(u1,...a),col)}if(cap){const c=p.reduce((s,q)=>[s[0]+q[0]/p.length,s[1]+q[1]/p.length],[0,0]);for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length];shell.tri(at(u0,...c),at(u0,...b),at(u0,...a),col);shell.tri(at(u1,...c),at(u1,...a),at(u1,...b),col)}}};
    const block=(u0,u1,v,w0,w1,wd,col)=>box.bar(at(u0,v,w0),at(u1,v,w0),wd,w1-w0,col);
    let crown=5.5;
    if(t.type==='vault'||side){const p=[[-span/2,-.8],[span/2,-.8]];for(let k=0;k<=18;k++){const f=k/18*Math.PI;p.push([Math.cos(f)*span/2,1.4+Math.sin(f)*4.1])}extrude(p,-E,E)}
    else if(t.type==='columns'){crown=t.balcony?7:6.2;extrude([[-span/2,-.8],[span/2,-.8],[span/2,crown],[-span/2,crown]],-E,E);for(let u=-H+4;u<=H-3;u+=6)for(const v of[-3.4,3.4])block(u-.4,u+.4,v,PH,crown,.8,C.pyl);if(t.balcony)for(const v of[-1,1])block(-H,H,v*(span/2-1.9),4.5,4.8,3.6,C.plat)}
    else{const pyl=t.type==='pylon',rs=4.25,rc=4.5;crown=rc+1.9;const arc=(v,r,c,lo)=>{const p=[],a0=Math.asin(clamp((lo-c)/r,-1,1));for(let k=0;k<=22;k++){const f=a0+(Math.PI-2*a0)*k/22;p.push([v+Math.cos(f)*r,c+Math.sin(f)*r])}return p};
      extrude(arc(half,rs,1.75,-.8),-E,E);extrude(arc(-half,rs,1.75,-.8),-E,E);extrude(arc(0,rc,1.9,.2),-E,E);
      // между сводами стоят пилоны или колонны, между ними проходы
      const m=(half-rs+rc)/2,th=Math.max(.9,half-rs-rc+(pyl?.2:.9)),len=pyl?3.2:.9,stp=pyl?6.4:4.5;for(const v of[-m,m])for(let u=-H+2;u<=H-2;u+=stp)block(u,u+len,v,PH,4.6,th,C.pyl)}
    if(side)for(const v of[-1,1]){block(-H,H,v*(half+EDGE+t.W/2),-.5,PH,t.W,C.plat);block(-H,H,v*(half+EDGE+.45),PH,PH+.04,.2,C.edge)}
    else{block(-H,H,0,-.5,PH,t.W,C.plat);for(const v of[-1,1])block(-H,H,v*(t.W/2-.45),PH,PH+.04,.2,C.edge)}
    t.crown=crown;const c0=at(0,0,crown+.6),g0=t.ground+.3;drops.push(...c0,t.x,t.y,g0);
    {const p=[[-H,-1],[H,-1],[H,1],[-H,1]].map(([u,s])=>{const q=at(u,s*span/2,0);return[q[0],q[1],gz(q[0],q[1])+.4]});p.forEach((a,i)=>drops.push(...a,...p[(i+1)%4]))}   // контур станции на поверхности
    {const g=new THREE.BoxGeometry(2*E,span,crown+1),m=new THREE.Mesh(g);m.position.set(...at(0,0,crown/2-.3));m.rotation.z=Math.atan2(t.dy,t.dx);m.userData.t=t;m.visible=false;G.stations.add(m);picks.push(m)}
    // ---- входы: места из OSM; ходы между ними и платформой проведены схематично
    if(!t.in.length)continue;const plat=t.z+PH,deep=/deepcol|pylon/.test(t.type),ends=new Map(),uOf=e=>(e[0]-t.x)*t.dx+(e[1]-t.y)*t.dy;
    if(deep)ends.set(Math.sign(t.in.reduce((s,e)=>s+uOf(e),0))||1,t.in);else for(const e of t.in){const k=Math.sign(uOf(e))||1;ends.has(k)?ends.get(k).push(e):ends.set(k,[e])}
    for(const [k,L] of ends){const cx=L.reduce((s,e)=>s+e[0],0)/L.length,cy=L.reduce((s,e)=>s+e[1],0)/L.length,cg=Math.min(...L.map(e=>e[2])),p0=at(k*(H-1),0,PH);let dx=cx-p0[0],dy=cy-p0[1],D=Math.hypot(dx,dy)||1;dx/=D;dy/=D;
      const lift=Math.max(1.5,t.lift??(deep?cg-6-plat:Math.max(cg-5.6-plat,3))),lv=plat+lift;let V;
      if(deep){const run=lift*1.732,pre=Math.max(8,D-run-9),a=[p0[0]+dx*pre,p0[1]+dy*pre,plat],b=[a[0]+dx*run,a[1]+dy*run,lv];hall(p0,a,6,3.6);t.liftAt=lift;
        shell.bar(a,b,8.4,4.2,C.hall);box.bar([a[0],a[1],plat-.5],[b[0],b[1],lv-.5],8.3,.4,C.bed);for(const o of[-2.85,-.95,.95,2.85]){const q=p=>[p[0]-dy*o,p[1]+dx*o,p[2]-.1];stairs(q(a),q(b),1);for(const e of[-.72,.72]){const w=p=>[p[0]-dy*(o+e),p[1]+dx*(o+e),p[2]];box.bar(w(a),w(b),.2,.95,C.esc)}}
        const v0=b,v1=[b[0]+dx*16,b[1]+dy*16,lv];hall(v0,v1,14,4);V=[b[0]+dx*8,b[1]+dy*8,lv]}
      else{const run=lift*1.9,ux=t.dx*k,uy=t.dy*k,wide=side?span-2:Math.min(8,t.W-3),a=at(k*(H-1),0,PH),b=[a[0]+ux*(run+3),a[1]+uy*(run+3),lv];
        if(side)for(const v of[-1,1]){const o=v*(half+EDGE+t.W/2),q=p=>[p[0]-t.dy*o,p[1]+t.dx*o,p[2]];stairs(q(a),q(b),3.6)}else stairs(a,b,Math.min(5,wide));
        shell.bar(a,b,wide,3.4,C.hall);const v1=[b[0]+ux*14,b[1]+uy*14,lv];hall(b,v1,side?span:14,3.4);V=[b[0]+ux*7,b[1]+uy*7,lv]}
      for(const e of L){let ex=V[0]-e[0],ey=V[1]-e[1];const d=Math.hypot(ex,ey)||1,rise=e[2]-lv;ex/=d;ey/=d;const run=clamp(Math.abs(rise)*1.9,1,Math.max(2,d-3)),q=[e[0]+ex*run,e[1]+ey*run,lv];hall(V,q,4,2.7);stairs(q,[e[0],e[1],e[2]],3.4);shell.bar(q,[e[0],e[1],e[2]],4,2.7,C.hall);
        const f=[e[0]-ex*1.5,e[1]-ey*1.5,e[2]],h=[e[0]+ex*3.5,e[1]+ey*3.5,e[2]];inclined.push([f,h])}}
  }
  // ---- сетки
  const add=(g,m,p,ro)=>{const o=new THREE.Mesh(g,m);o.renderOrder=ro;o.frustumCulled=false;o.matrixAutoUpdate=false;p.add(o);return o},lam=(o={})=>new THREE.MeshLambertMaterial({vertexColors:true,...o});
  const part={tracks:{value:0},stations:{value:0},entrances:{value:0}},dots=(m,u)=>{const f=m.onBeforeCompile;m.onBeforeCompile=s=>{f?.(s);s.uniforms.uPart=u;s.uniforms.uSpin=uSpin;s.fragmentShader=m.transparent?'uniform float uPart;\n'+s.fragmentShader.replace(/}\s*$/,'gl_FragColor.a*=uPart;\n}'):'uniform float uPart;'+DITHER+s.fragmentShader.replace('void main() {','void main() {\nif(dither()>=uPart)discard;')};m.customProgramCacheKey=()=>'metro'+m.transparent};
  const mTube=lam({transparent:true,depthWrite:false}),mIn=lam({side:THREE.BackSide}),mShell=lam({side:THREE.BackSide}),mSkin=lam({transparent:true,opacity:.1,depthWrite:false}),mBox=lam({side:THREE.DoubleSide}),mTrack=lam({side:THREE.DoubleSide});
  const oIn=add(inner.geo(),mIn,G.tracks,1),oTube=add(tube.geo(),mTube,G.tracks,8),sg=shell.geo();add(track.geo(),mTrack,G.tracks,2);add(box.geo(),mBox,G.stations,2);add(sg,mShell,G.stations,1);add(sg,mSkin,G.stations,9);
  const door=builder();for(const [a,b] of inclined)door.bar(a,b,4.6,3,C.door);const oDoor=add(door.geo(),lam({transparent:true,opacity:.82}),G.entrances,10);
  const cg=new THREE.BufferGeometry();cg.setAttribute('position',new THREE.Float32BufferAttribute(curtain,3));const mCur=new THREE.MeshBasicMaterial({color:RED,transparent:true,opacity:.1,side:THREE.DoubleSide,depthWrite:false});add(cg,mCur,G.tracks,3);
  const line=(P,color,w,ro,p,o={})=>{const m=new LineMaterial({color,linewidth:w,transparent:true,depthWrite:false,...o}),q=new LineSegments2(new LineSegmentsGeometry().setPositions(new Float32Array(P)),m);q.frustumCulled=false;q.renderOrder=ro;p.add(q);return q};
  const far=[line(lines,'#ffffff',7,4,G.tracks),line(lines,RED,4,5,G.tracks)];line(tops,'#7b2a2f',1.6,6,G.tracks,{opacity:.55});line(drops,'#7b2a2f',1.8,7,G.stations,{opacity:.8});
  // ---- завеса: приглушает город перед вторым проходом
  const uK={value:0},uC={value:new THREE.Color('#eef0ef')},veil=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:{uK,uC},transparent:true,depthTest:false,depthWrite:false,vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform float uK;uniform vec3 uC;void main(){gl_FragColor=vec4(uC,uK);\n#include <colorspace_fragment>\n}'}));veil.frustumCulled=false;const vs=new THREE.Scene();vs.add(veil);
  for(const k in G)G[k].traverse(o=>{if(o.material&&!picks.includes(o))dots(o.material,part[k])});
  let all=0;const V=new THREE.Vector3(),ray=new THREE.Raycaster();let on={},mpp=5;
  const seen=()=>all>0;scene.updateMatrixWorld(true);
  return{stations:st,scene,get visible(){return seen()},
    update(v){on=v.on;mpp=v.mpp;const k=smooth(1.6,.5,mpp),f=smooth(.8,1.8,mpp);mTube.opacity=.95-.73*k;oTube.visible=mpp<8;oIn.visible=k>0;for(const o of far){o.visible=f>0;o.material.opacity=f}oDoor.visible=mpp<6},
    parts(P){all=P.metro;uK.value=all*P.metroDim*.68;for(const [k,n] of[['tracks','metroTracks'],['stations','metroStations'],['entrances','metroEntrances']]){part[k].value=all*P[n];G[k].visible=part[k].value>0}},
    render(R,cam){if(!seen()&&uK.value<=0)return;const a=R.autoClear;R.autoClear=false;if(uK.value>0)R.render(vs,cam);if(seen()){R.clearDepth();R.render(scene,cam)}R.autoClear=a},
    // станция под курсором: вблизи по объёму, издалека по расстоянию до метки
    pick(x,y,cam){if(!seen()||!on.metroStations)return null;ray.setFromCamera(new THREE.Vector2(x/innerWidth*2-1,1-y/innerHeight*2),cam);const h=ray.intersectObjects(picks,false)[0];if(h)return h.object.userData.t;let b=null,bd=18;for(const t of st){V.set(t.x,t.z+t.crown/2,-t.y).project(cam);const d=Math.hypot((V.x+1)/2*innerWidth-x,(1-V.y)/2*innerHeight-y);if(d<bd){bd=d;b=t}}return b},
    // подписи для слоя поверх карты
    labels(){return seen()?{far:mpp>9,stations:on.metroStations?st:[],doors:on.metroEntrances&&mpp<.9}:null}}
}
