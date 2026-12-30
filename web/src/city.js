import {CELL,GX,GY,MASK,districts} from './cells.js';
// Карта целиком: одна земля и один набор участков от северной окраины до хребтов.
// Крупные здания, дороги, вода и зелень есть всегда; мелочь строится в фоне там, куда смотрит камера (таблица DETAIL).
// Главная мера — сколько метров приходится на пиксель (м/п). По ней каждый предмет сам решает, виден ли он, и плавно проявляется или растворяется.
import * as THREE from 'three';
import {now as clockMs} from './time.js';import {PAINT} from './looks.js';import {snowUniform,iceUniform,SNOW_HEAD,SNOW_COLOR,SNOW_ROOF} from './snow.js';import {makePistes} from './pistes.js';import {heightRT} from './stage/skylight.js';import {makeWater,WATER_HEAD,WATER_COLOR,WATER_LIGHT,ICE_COLOR} from './water.js';import {Land} from './land.js';import {makeRelief,RELIEF_HEAD,RELIEF_COLOR,RELIEF_NORMAL} from './relief.js';import {makeFacade,FACADE_VERT,FACADE_FRAG,FACADE_COLOR,facadeFrag} from './facade.js';import {makeSurface,SURF_HEAD,SURF_COLOR,SURF_NORMAL,SURF_LIGHT} from './surface.js';import {makePaving,PAVE_HEAD,PAVE_COLOR} from './paving.js';import {U,FADE,PX} from './tile.js';import {makeRopeway} from './ropeway.js';import {makeLed} from './ledtower.js';import {makeLifts} from './lifts.js';import {uSpin,makeFader,GLSL,RISE,DITHER,uNow,tween,beat,WAIT} from './fade.js';import {work} from './worker.js';import TileWorker from './worker.js?worker&inline';
export const THEMES={
  white:{ramp:[[600,'#f3f3f3'],[2500,'#f1f2f2'],[3300,'#fafafa'],[4600,'#ffffff']],green:'#e9ebe9',parking:'#dedede',paths:'#e8e8e8',pitches:'#dfe1df',water:'#c9ced1',streets:'#c3c5c7',roads:'#b2b5b8',trees:'#f7f7f7',snow:'#fbfcfc',rock:'#e6e7e8',rail:'#cfd1d3',air:'#eef0f0',bed:'#dcdddc',ice:'#dde5e9'},
  map:{ramp:[[600,'#f4f1ea'],[1150,'#f1efe5'],[1600,'#dfe5cf'],[2300,'#cfdabd'],[2850,'#d6d8c6'],[3250,'#e3e1da'],[3600,'#f7f7f6'],[4600,'#ffffff']],green:'#cfe3c0',parking:'#e6e3dd',paths:'#fbfaf6',pitches:'#b9dcc4',water:'#a4cbe2',streets:'#ffffff',roads:'#fbd98f',trees:'#c3dbb2',snow:'#ffffff',rock:'#d9d6cf',rail:'#c4bfb6',air:'#8a9698',bed:'#d9d1c2',ice:'#c9dfea'},
  // не тема, а палитра настоящих цветов (режим «Фотореализм»): к ней уходит земля и листва любой темы
  real:{ramp:[[600,'#8d8474'],[1150,'#89816f'],[1600,'#86896c'],[2300,'#747c5d'],[2850,'#86877a'],[3250,'#999690'],[3600,'#e2e4e5'],[4600,'#fbfbfb']],green:'#677a42',parking:'#7f8082',paths:'#a8a296',pitches:'#5f8660',water:'#566d70',streets:'#747576',roads:'#636466',trees:'#47602f',snow:'#f7f8f9',rock:'#918d86',rail:'#817b71',air:'#8a9698',bed:'#8b8578',ice:'#7f99a3'}};
export const KEYS={1:'green',2:'parking',3:'paths',4:'pitches',5:'water',6:'streets',7:'roads',8:'snow',9:'rock',10:'rail'};
// siteAt: x — 0, если здесь обычная карта; иначе подробная клетка построена, число минус один — слой uWet с вырезами под воду и рампы (254 — вырезов нет). y — насколько клетка уже проявилась
export const IN_SITE=`uniform float uZones;uniform highp sampler2D uSite;vec2 siteUv(vec2 p){return(p-vec2(${GX}.,${GY}.))/${CELL}.;}vec2 siteAt(vec2 p){if(uZones<.5)return vec2(0.);ivec2 q=ivec2(floor(siteUv(p)))-ivec2(${MASK.i},${MASK.j});if(q.x<0||q.y<0||q.x>=${MASK.w}||q.y>=${MASK.h})return vec2(0.);vec2 s=texelFetch(uSite,q,0).rg;return vec2(floor(s.x*255.+.5),s.y);}\n`;
const FAR_L=new Set([1,5,7,8,9]),AOH=51;   // слои, которые видны на любом масштабе
export function buildCity({land:LD,pack,store,mobile,looks}){
  const {H,un16}=pack,land=new Land(LD.core),gz=(x,y)=>land.gz(x,y),world=new THREE.Group();world.rotation.x=-Math.PI/2;world.updateMatrixWorld();const HT=H.tile/2,Q=1/H.sc;
  const zone=LD.H.zone,inside=(x,y)=>{let c=false;for(let i=0,j=zone.length-1;i<zone.length;j=i++)if((zone[i][1]>y)!==(zone[j][1]>y)&&x<(zone[j][0]-zone[i][0])*(y-zone[i][1])/(zone[j][1]-zone[i][1])+zone[i][0])c=!c;return c};
  const ZX=zone.map(p=>p[0]),ZY=zone.map(p=>p[1]),box=[Math.min(...ZX),Math.min(...ZY),Math.max(...ZX),Math.max(...ZY)];
  const fader=makeFader();
  // ---- материалы
  const aoT=heightRT;aoT.setSize(mobile?1024:2048,mobile?1024:2048);
  const facade=makeFacade(),uni={uZones:{value:0},uSite:{value:null},uState:{value:store.tex},uPrev:{value:store.texPrev},uMix:store.uMix,uNow,uSpin,uGrow:{value:1},uShade:{value:1},uCam:{value:new THREE.Vector3()},uK:{value:1},uHue:{value:0},...looks.uni,...facade.uni},MP='uniform vec3 uCam;uniform float uK;float mpAt(vec3 w){return max(distance(w,uCam),1.)*uK;}\n',gu={uSpin,uCam:uni.uCam,uK:uni.uK,uPx:{value:1},uFade:{value:Array.from({length:11},(_,i)=>new THREE.Vector2(...(FADE[i]||[1e8,1e9])))},uAO:{value:aoT.texture},uBox:{value:new THREE.Vector4(0,0,1,1)},uShade:uni.uShade,uPal:{value:Array.from({length:11},()=>new THREE.Color())},uVis:{value:new Array(11).fill(1)},uRc:{value:Array.from({length:8},()=>new THREE.Color())},uRh:{value:new Array(8).fill(0)},uLift:{value:.02},uTint:{value:null},uTb:{value:new THREE.Vector3(0,0,1)},uTk:{value:0},uMov:{value:null},uMb:{value:new THREE.Vector4(0,0,1,1)},uMk:{value:0},uZ0:{value:LD.H.z0}};
  // gm — готовая земля, gf — она же, пока слой проявляется или гаснет (полупрозрачная)
  const relief=makeRelief(gu,LD.H.z0,mobile),paving=makePaving(gu,districts);const surface=makeSurface(),water=makeWater();Object.assign(gu,surface.uni,water.uni,facade.uni,{uPal0:{value:gu.uRc.value[1]},uSnow:uni.uSnow=snowUniform(),uIce:uni.uIce=iceUniform(),uBed:{value:new THREE.Color()},uFrost:{value:new THREE.Color()},uNow,uWet:{value:null},uZones:uni.uZones,uSite:uni.uSite});const gm=new THREE.MeshLambertMaterial(),gf=new THREE.MeshLambertMaterial({transparent:true});gf.defines={SOFT:1};
  // gs — земля детального района: те же цвета, затенение и слои, поэтому стык с обычной картой не виден
  const gs=new THREE.MeshLambertMaterial(),gt=new THREE.MeshLambertMaterial();gs.defines={SITE:1};gt.defines={SITE:1,DOTS:1};gm.onBeforeCompile=gf.onBeforeCompile=gs.onBeforeCompile=gt.onBeforeCompile=s=>{Object.assign(s.uniforms,gu);
    s.vertexShader='attribute float aK;attribute vec4 aFlow;varying vec2 vFlow;uniform vec3 uPal[11];uniform float uVis[11];uniform vec3 uRc[8];uniform float uRh[8];uniform float uLift,uZ0;uniform vec2 uFade[11];varying vec2 vG;varying vec3 vC;varying float vA;varying float vLayer;varying vec3 vW3;float hid;\n'+GLSL+MP+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
vLayer=aK;vFlow=aFlow.xy;vG=position.xy;vW3=(modelMatrix*vec4(position,1.)).xyz;hid=0.;
#ifdef SITE
vA=rise();
#else
vA=1.;
#endif
int k=int(aK+.5);float fade=k==0?1.:smoothstep(uFade[k].x,uFade[k].y,mpAt((modelMatrix*vec4(position,1.)).xyz));if(fade>0.){float z=position.z+uZ0-(1.-normal.z)*420.;vC=uRc[0];for(int i=0;i<7;i++)vC=mix(vC,uRc[i+1],clamp((z-uRh[i])/(uRh[i+1]-uRh[i]),0.,1.));}if(k>0){vC=mix(uPal[k],vC,fade);vA=uVis[k]*rise();hid=vA<.004?1.:0.;
#ifndef SITE
transformed.z+=uLift*(k==1||k>7?1.:float(k));
#endif
}`).replace('#include <project_vertex>','#include <project_vertex>\nif(hid>.5)gl_Position=vec4(2.,2.,2.,1.);');
    s.fragmentShader=`${DITHER}varying vec2 vG;varying vec3 vC;varying float vA;varying float vLayer;uniform highp sampler2DArray uWet;${IN_SITE}uniform sampler2D uAO;uniform vec4 uBox;uniform float uShade,uPx,uTk,uMk;uniform sampler2D uTint,uMov;uniform vec4 uMb;uniform vec3 uTb;
float hAt(vec2 p,float r){float l=log2(max(r/uBox.w,1.));vec2 o=vec2(r*.45,r*.19)/uBox.z,q=(p-uBox.xy)/uBox.z+.5;return(textureLod(uAO,q+o,l).r+textureLod(uAO,q-o,l).r+textureLod(uAO,q+vec2(-o.y,o.x),l).r+textureLod(uAO,q+vec2(o.y,-o.x),l).r)*${(AOH/4).toFixed(2)};}\n${RELIEF_HEAD}${SNOW_HEAD}${SURF_HEAD}${WATER_HEAD}${PAVE_HEAD(paving.n)}`+s.fragmentShader.replace('#include <normal_fragment_begin>',RELIEF_NORMAL+SURF_NORMAL).replace('#include <opaque_fragment>',WATER_LIGHT+SURF_LIGHT).replace('#include <color_fragment>',`
#ifndef SITE
vec2 site=siteAt(vG);
if(site.x>.5&&dither()<site.y){
  if(vLayer>.5)discard;
  if(site.x<254.5&&textureLod(uWet,vec3(fract(siteUv(vG)),site.x-1.),0.).r>.5)discard;
}
#endif
#ifdef DOTS
if(dither()>=vA)discard;
#endif
diffuseColor.rgb*=vC;${RELIEF_COLOR}${SURF_COLOR}${WATER_COLOR}${ICE_COLOR}${PAVE_COLOR(paving.n)}${SNOW_COLOR}if(uTk>0.){vec2 q=(vG-uTb.xy)/uTb.z;if(q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.){vec3 t=textureLod(uTint,q,0.).rgb;float k=uTk*mix(.3,.8,smoothstep(1.,5.,uPx)),g=dot(diffuseColor.rgb,vec3(.3,.59,.11));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(mix(g,1.,.35)),k*smoothstep(0.,.12,1.-min(t.r,min(t.g,t.b))))*mix(vec3(1.),t,k);}}if(uMk>0.){vec2 q=(vG-uMb.xy)/uMb.zw;if(q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.){vec4 t=textureLod(uMov,q,0.);diffuseColor.rgb=mix(diffuseColor.rgb,t.rgb*mix(.75,1.,dot(diffuseColor.rgb,vec3(.33))),uMk*t.a*.85);}}{vec2 e=abs(vG-uBox.xy)/uBox.z;float f=uShade*smoothstep(.5,.44,max(e.x,e.y));if(f>0.){float w1=1.-smoothstep(1.,2.,uPx),w2=1.-smoothstep(3.,6.,uPx),w3=1.-smoothstep(9.,18.,uPx),a=0.;if(w1>0.)a+=w1*min(hAt(vG,3.)/7.,1.)*.10;if(w2>0.)a+=w2*min(hAt(vG,9.)/14.,1.)*.13;if(w3>0.)a+=w3*min(hAt(vG,26.)/26.,1.)*.15;diffuseColor.rgb*=1.-a*f;}}
#ifdef SOFT
diffuseColor.a=vA;
#endif
`)};
  // вид здания: цвет и доля показа, с плавным переходом от прежнего вида
  const ST=GLSL+`attribute float fid;attribute float hgt;uniform sampler2D uState,uPrev;uniform float uMix;float own;float tinted(vec3 c){return step(.001,3.-c.r-c.g-c.b);}
vec2 lv(float a){a=floor(a*255.+.5);return vec2(floor(a/16.),mod(a,16.))/15.;}
vec4 look(){int fi=int(fid+.1);ivec2 u=ivec2(fi%${store.W},fi/${store.W});vec4 b=texelFetch(uState,u,0);vec2 l=lv(b.a);own=tinted(b.rgb);if(uMix<1.){vec4 a=texelFetch(uPrev,u,0);own=mix(tinted(a.rgb),own,uMix);l=mix(lv(a.a),l,uMix);b=mix(a,b,uMix);}b.a=(fract(fid)<.2?l.x:l.y)*rise();return b;}\n`;
  const VS=ST+'uniform float uGrow;varying vec3 vTint;varying float vF;float gone;\n'+PAINT.replaceAll('WIDTH',store.W).replace('HOUSES',store.n)+FACADE_VERT+MP,INST=(lo,hi,s)=>`\n#ifdef USE_INSTANCING\n{float sz=max(sqrt(length(instanceMatrix[0].xyz)*length(instanceMatrix[1].xyz)),length(instanceMatrix[2].xyz)),mp=mpAt((modelMatrix*vec4(instanceMatrix[3].xyz,1.)).xyz);${s.replace('Q',`smoothstep(${lo.toFixed(2)},${hi.toFixed(2)},sz/mp)`)}}\n#endif\n`,VB=`#include <begin_vertex>\nvec4 st=look();vTint=paint(pow(st.rgb,vec3(2.2)),own,normal.z>.5,-1.);transformed.z-=hgt*(1.-uGrow);vF=st.a;
#ifdef SOFT
gone=st.a<.002?1.:0.;
#else
gone=st.a<.5?1.:0.;
#endif\n`+INST(...PX.box,'transformed.z*=Q;'),PV=`#include <project_vertex>
{vec4 p=vec4(transformed,1.);float h=hgt;
#ifdef USE_INSTANCING
p=instanceMatrix*p;h=position.z*length(instanceMatrix[2].xyz)-.5;
#endif
vP=(modelMatrix*p).xyz;vS=surface(-1.,normal.z>.5);vW=vec4(0.,0.,0.,2.5+floor(looked.b/8.)*.07);vQ=vec2(0.,h);}
if(gone>.5)gl_Position=vec4(2.,2.,2.,1.);`;
  // bm — обычный вид, bs — пока дом проявляется или меняет вид: отдельный материал, потому что пропуск точек (discard) заметно дороже
  const bm=new THREE.MeshLambertMaterial({color:0xf6f6f6}),bs=new THREE.MeshLambertMaterial({color:0xf6f6f6});bs.defines={SOFT:1};bm.onBeforeCompile=bs.onBeforeCompile=s=>{Object.assign(s.uniforms,uni);s.vertexShader=VS+s.vertexShader.replace('#include <begin_vertex>',VB).replace('#include <project_vertex>',PV);s.fragmentShader=DITHER+'varying vec3 vTint;varying float vF;\n'+facadeFrag(s.fragmentShader).replace('#include <common>','#include <common>\nvarying vec3 vNormal;\n'+SNOW_HEAD+FACADE_FRAG).replace('#include <normal_pars_fragment>','').replace('#include <color_fragment>','diffuseColor.rgb*=vTint;'+FACADE_COLOR+SNOW_ROOF+'\n#ifdef SOFT\nif(dither()>=vF)discard;\n#endif')};
  const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});dm.onBeforeCompile=s=>{Object.assign(s.uniforms,uni);s.vertexShader=VS+s.vertexShader.replace('#include <begin_vertex>',VB).replace('#include <project_vertex>',PV)};
  const am=new THREE.ShaderMaterial({uniforms:uni,vertexShader:ST+`varying float vH,vT;void main(){vec4 st=look();vT=(modelMatrix*vec4(position,1.)).y;vH=st.a*hgt*length(modelMatrix[0].xyz)/${AOH.toFixed(1)};gl_Position=st.a<.002?vec4(2.,2.,2.,1.):projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:'varying float vH,vT;void main(){gl_FragColor=vec4(min(vH,1.),1.,vT,1.);}'});
  const leaf=new THREE.Color(),ma=new THREE.MeshLambertMaterial({transparent:true}),wm=new THREE.MeshLambertMaterial({color:0xe6e6e6,side:THREE.DoubleSide});
  const Gr={};for(const k of['ground','layers','buildings','boxes','air'])world.add(Gr[k]=new THREE.Group());
  const geo=(p,ps,n,i,x={},bs)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,ps));g.setAttribute('normal',new THREE.BufferAttribute(n,4,true));for(const k in x)g.setAttribute(k,new THREE.BufferAttribute(...x[k]));g.setIndex(new THREE.BufferAttribute(i,1));if(bs)g.boundingSphere=ball(bs);else g.computeBoundingSphere();return g},ball=b=>new THREE.Sphere(new THREE.Vector3(b[0],b[1],b[2]),b[3]),mesh=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.receiveShadow=true;q.matrixAutoUpdate=false;p.add(q);return q};
  // ---- участки: указатели в общие потоки
  const cx=un16('cx'),cy=un16('cy'),rn=un16('rn'),AX=new Int16Array(cx.length),AY=new Int16Array(cy.length),n=H.n,bR=new Uint32Array(n+1),bC=new Uint32Array(n+1),b=store.db.b,tiles=H.tiles,at=new Map();
  for(const t of tiles){at.set(t.x+','+t.y,t);let c=t.c,r=t.r,x=0,y=0;t.Lr=[];for(const [k,m] of t.L){const c0=c,r0=r;for(let i=0;i<m;i++){const q=rn[r++];for(let j=0;j<q;j++){const e=c+rn[r++];for(;c<e;c++){x=(x+cx[c])<<16>>16;y=(y+cy[c])<<16>>16;AX[c]=x;AY[c]=y}}}t.Lr.push([k,m,r0,r,c0,c])}
    for(let i=0,f=t.b[0];i<t.b[1];i++,f++){bR[f]=r;bC[f]=c;const q=rn[r++];let A=0,sx=0,sy=0;for(let j=0;j<q;j++){const m=rn[r++],c0=c;for(let v=0;v<m;v++,c++){x=(x+cx[c])<<16>>16;y=(y+cy[c])<<16>>16;AX[c]=x;AY[c]=y}for(let v=0;v<m;v++){const p=c0+v,w=c0+(v+1)%m,k=AX[p]*AY[w]-AX[w]*AY[p];A+=k;if(!j){sx+=(AX[p]+AX[w])*k;sy+=(AY[p]+AY[w])*k}}if(!j&&A){b.x[f]=t.x+sx/(3*A)*Q;b.y[f]=t.y+sy/(3*A)*Q}}b.ar[f]=Math.abs(A)/2*Q*Q;bR[f+1]=r;bC[f+1]=c}t.cz=gz(Math.max(box[0],Math.min(box[2],t.x)),Math.max(box[1],Math.min(box[3],t.y)))}
  for(const [i,x,y,a] of store.db.ex){const f=store.index.get(i);b.x[f]=x;b.y[f]=y;b.ar[f]=a}
  const own=new Uint16Array(n);tiles.forEach((t,i)=>own.fill(i,t.b[0],t.b[0]+t.b[1]));const tileOf=f=>f>=n?null:tiles[own[f]];
  // ---- земля: единая сетка, отбрасывает и принимает тени
  {const {st,tri,vx,vy,vz,nn}=land,by=new Map(),CH=H.tile*4,key=(x,y)=>Math.floor((x-LD.H.x0)/CH)+Math.floor((y-LD.H.y0)/CH)*64,E=new Map();LD.edgeLeaf.forEach((k,i)=>{E.has(k)||E.set(k,[]);E.get(k).push(i)});for(let i=0;i<st.length;i++)if(st[i]>1){const a=tri[i*3],c=tri[i*3+1],d=tri[i*3+2],k=key((vx[a]+vx[c]+vx[d])/3,(vy[a]+vy[c]+vy[d])/3);let l=by.get(k);l||by.set(k,l=[]);l.push(i)}
    const map=new Int32Array(vx.length).fill(-1);for(const l of by.values()){const P=[],N=[],I=[],us=[],v=k=>{if(map[k]<0){map[k]=P.length/3;us.push(k);P.push(vx[k],vy[k],vz[k]);N.push(nn[k*3]*127,nn[k*3+1]*127,nn[k*3+2]*127,0)}return map[k]};
      for(const i of l){if(st[i]===2)I.push(v(tri[i*3]),v(tri[i*3+2]),v(tri[i*3+1]));else for(const e of E.get(i)||[])for(let q=0;q<3;q++){const x=LD.edge[e*6+q*2],y=LD.edge[e*6+q*2+1],[a,c,d,u,w]=land.bary(i,x,y),o=1-u-w;I.push(P.length/3);P.push(x,y,vz[d]*o+vz[a]*u+vz[c]*w);for(let z=0;z<3;z++)N.push((nn[d*3+z]*o+nn[a*3+z]*u+nn[c*3+z]*w)*127);N.push(0)}}
      for(const k of us)map[k]=-1;if(I.length){const m=mesh(geo(new Float32Array(P),3,new Int8Array(N),P.length<196605?new Uint16Array(I):new Uint32Array(I),{aK:[new Float32Array(P.length/3),1]}),gm,Gr.ground);m.castShadow=true}}
    let lo=1e9;for(const z of vz)lo=Math.min(lo,z);lo-=120;const R=LD.rim,P=[],N=[],I=[];for(let i=0;i<R.length/2-1;i++){const x0=R[i*2],y0=R[i*2+1],x1=R[i*2+2],y1=R[i*2+3],l=Math.hypot(x1-x0,y1-y0)||1,s=P.length/3,a=(y1-y0)/l*127,c=-(x1-x0)/l*127;P.push(x0,y0,lo,x1,y1,lo,x1,y1,gz(x1,y1),x0,y0,gz(x0,y0));for(let q=0;q<4;q++)N.push(a,c,0,0);I.push(s,s+1,s+2,s,s+2,s+3)}const w=mesh(geo(new Float32Array(P),3,new Int8Array(N),new Uint32Array(I)),wm,world);w.receiveShadow=false}
  const real=districts.flatMap(d=>d.ropeways||[]),rope=makeRopeway({gz,uni,DITHER},real,ma),led=makeLed({gz,uni}),pistes=makePistes({gz},ma,rope.skin);Gr.air.add(makeLifts(H.air,gz,ma,districts.flatMap(d=>d.stations||[]),real),...rope.still,...pistes.still);world.add(rope.root,led.root,pistes.root);
  // готовая земля рисуется после домов: то, что они закрывают, видеокарта не считает
  const LATE=1,coat=(m,on)=>{m.material=on?gf:gm;m.renderOrder=on?0:LATE};for(const m of Gr.ground.children)m.renderOrder=LATE;
  // ---- фоновые потоки
  // ask — вопрос потоку номер i (по умолчанию самому свободному); если потоков нет, считает сама страница
  const W=[],wait=new Map(),POOL=mobile?2:Math.max(3,Math.min(5,(navigator.hardwareConcurrency||6)-3));let jid=0;
  for(let i=0;i<POOL;i++){try{const w=new TileWorker();w.load=0;w.postMessage({core:LD.core});w.onmessage=e=>{const d=e.data,f=wait.get(d.id);wait.delete(d.id);w.load--;d.error?f[1](new Error(d.error)):f[0](d.o)};w.onerror=()=>{w.dead=true};W.push(w)}catch{break}}
  const idle=()=>{let k=0;for(let i=1;i<W.length;i++)if(!W[i].dead&&(W[k].dead||W[i].load<W[k].load))k=i;return k};
  const ask=(d,i=idle(),move=[])=>new Promise((r,no)=>{const w=W[i];if(!w||w.dead)return setTimeout(async()=>{try{r(await work(land,d))}catch(e){no(e)}});wait.set(++jid,[r,no]);w.load++;w.postMessage({id:jid,...d},move)}),tell=(d,i)=>W[i]?.postMessage(d);
  const job=j=>ask({job:j},undefined,j.M?[j.M.buf]:[]);
  // цвета земли и листвы: тема, поверх неё палитра настоящих цветов
  let named='white';const mixed=new THREE.Color();
  function blend(){const T=THEMES[named],N=THEMES.real,q=uni.uReal.value,to=(c,a,b)=>{c.set(a);if(q>0)c.lerp(mixed.set(b),q)};
    for(const i in KEYS)to(gu.uPal.value[i],T[KEYS[i]],N[KEYS[i]]);
    for(let i=0;i<8;i++){const r=T.ramp[Math.min(i,T.ramp.length-1)],c=gu.uRc.value[i];if(q>0){at8(c,T.ramp,N.ramp[i][0]);c.lerp(mixed.set(N.ramp[i][1]),q);gu.uRh.value[i]=N.ramp[i][0]}else{c.set(r[1]);gu.uRh.value[i]=r[0]+(i>=T.ramp.length?i*10:0)}}
    to(leaf,T.trees,N.trees);to(gu.uBed.value,T.bed,N.bed);to(gu.uFrost.value,T.ice,N.ice);bark.copy(BARK).lerp(mixed.set('#7d6a55'),q);ma.color.set(T.air)}
  const at8=(c,ramp,z)=>{let i=0;while(i<ramp.length-2&&ramp[i+1][0]<z)i++;const [a,b]=[ramp[i],ramp[i+1]];return c.set(a[1]).lerp(mixed.set(b[1]),Math.min(1,Math.max(0,(z-a[0])/(b[0]-a[0]))))},BARK=new THREE.Color(0xf0f0ef),bark=BARK.clone();
  const cat=(T,a)=>{const o=new T(a.reduce((s,v)=>s+v.length,0));let p=0;for(const v of a){o.set(v,p);p+=v.length}return o};
  const lay=(t,far)=>{const l=t.Lr.filter(a=>FAR_L.has(a[0])===far);return l.length&&{x:t.x,y:t.y,half:HT,q:Q,L:l.map(a=>[a[0],a[1]]),rn:cat(Uint16Array,l.map(a=>rn.subarray(a[2],a[3]))),ax:cat(Int16Array,l.map(a=>AX.subarray(a[4],a[5]))),ay:cat(Int16Array,l.map(a=>AY.subarray(a[4],a[5])))}};
  const hou=(t,far)=>{const f0=t.b[0]+(far?0:t.b[2]),m=far?t.b[2]:t.b[1]-t.b[2];return m&&{x:t.x,y:t.y,q:Q,n:m,f0,rn:rn.slice(bR[f0],bR[f0+m]),ax:AX.slice(bC[f0],bC[f0+m]),ay:AY.slice(bC[f0],bC[f0+m]),h:Uint16Array.from(b.h.subarray(f0,f0+m))}};
  const hm=(t,h)=>{if(!h)return null;const m=mesh(geo(h.pos,4,h.nor,h.idx,{hgt:[h.hgt,2],fid:[h.fid,1]},h.bs),bm,Gr.buildings);city.cull?.add([m],h.hull);m.position.set(t.x,t.y,h.oz);m.scale.setScalar(U);m.updateMatrix();m.updateMatrixWorld(true);m.castShadow=true;m.customDepthMaterial=dm;m.layers.enable(1);m.userData={cut:h.cut,end:h.end};fader.add(m);return dress(m,'house',bm,bs)},slim=m=>{const g=m.geometry,f=function(){this.array=null};for(const a of[...Object.values(g.attributes),g.index,m.instanceMatrix])a?.onUpload(f);return m},gr=g=>{if(!g?.idx.length)return null;const m=slim(mesh(geo(g.pos,3,g.nor,g.idx,{aK:[g.k,1],...(g.flow?{aFlow:[g.flow,4,true]}:{})},g.bs),gf,Gr.layers));m.userData={cut:g.cut,end:g.end,run:g.run,solid:false,start:()=>{m.userData.solid=false;coat(m,true)},done:()=>{m.userData.solid=true;if(!soft)coat(m,false)}};city.cull?.add([m],g.hull);fader.add(m);return m},kill=m=>{if(!m)return;undress(m);m.removeFromParent();if(m.isInstancedMesh){m.dispose();m.geometry.dispose()}else m.geometry.dispose()},
    // сколько кусков от начала ещё видно при масштабе mp; остальное видеокарта даже не получает
    range=(m,mp,on,wait=0,now=false)=>{if(!m)return;if(on){const c=m.userData.cut;let a=0,z=c.length;while(a<z){const k=a+z>>1;c[k]>mp?a=k+1:z=k}if(m.isInstancedMesh)m.count=a;else m.geometry.setDrawRange(0,a?m.userData.end[a-1]:0);if(!a){m.visible=false;return}m.visible=true}fader.aim(m,on,wait,now)};
  const inst=(g,mat,dep,o,p)=>{const m=new THREE.InstancedMesh(g,mat,0);m.instanceMatrix=new THREE.InstancedBufferAttribute(o.m,16);m.count=o.n;m.boundingSphere=ball(o.bs);m.receiveShadow=true;m.customDepthMaterial=dep;m.matrixAutoUpdate=false;m.userData={cut:o.cut};m.instanceMatrix.onUpload(function(){this.array=null});p.add(m);return m};
  let changed=()=>{};
  // у сетки два материала: обычный и на время перемены. mix — у домов сейчас меняется вид
  const skins=new Set(),PT={buildings:1,air:0};let mix=false,someSoft=false,homeSoft=false,cellSoft=false;const homes=t=>{for(const m of[t.hA,t.hC,t.d.houses.o])fader.scale(m,PT.buildings)};
  const wear=m=>{const u=m.userData;m.material=u.skin[u.moving||u.kind==='house'&&mix||u.kind==='cell'&&cellSoft?1:0]},dress=(m,kind,a,b)=>{Object.assign(m.userData,{kind,skin:[a,b],moving:false,start:()=>{m.userData.moving=true;wear(m)},done:()=>{m.userData.moving=false;wear(m)}});skins.add(m);wear(m);return m},undress=m=>skins.delete(m);
  const melt=on=>{if(mix===on)return;mix=on;for(const m of skins)if(m.userData.kind==='house')wear(m)};
  // коробка без дна: верх и четыре стены
  const BX=(()=>{const P=[],N=[],D=[],I=[],f=(p,nx,ny,nz)=>{const s=P.length/3;p.forEach(q=>{P.push(...q);N.push(nx*127,ny*127,nz*127,0);D.push(q[2])});I.push(s,s+1,s+2,s,s+2,s+3)};f([[-.5,-.5,1],[.5,-.5,1],[.5,.5,1],[-.5,.5,1]],0,0,1);for(const [a,c,x,y] of[[[-.5,-.5],[.5,-.5],0,-1],[[.5,-.5],[.5,.5],1,0],[[.5,.5],[-.5,.5],0,1],[[-.5,.5],[-.5,-.5],-1,0]])f([[...a,0],[...c,0],[...c,1],[...a,1]],x,y,0);return{P:new Float32Array(P),N:new Int8Array(N),D:new Float32Array(D),I:new Uint16Array(I)}})();
  const boxes=o=>{if(!o)return null;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(BX.P,3));g.setAttribute('normal',new THREE.BufferAttribute(BX.N,4,true));g.setAttribute('hgt',new THREE.BufferAttribute(BX.D,1));g.setIndex(new THREE.BufferAttribute(BX.I,1));g.setAttribute('fid',new THREE.InstancedBufferAttribute(o.fid,1));g.userData.own=true;g.boundingSphere=ball(o.bs);const m=inst(g,bm,dm,o,Gr.boxes);city.cull?.add([m],o.hull);fader.add(m);return dress(m,'house',bm,bs)};
  // ---- основа участка: есть всегда
  async function buildA(t,now){const o=await job({L:lay(t,true),B:hou(t,true),C:hou(t,false)});await turn(now,()=>{t.hC=boxes(o.boxes);t.gA=gr(o.ground);t.hA=hm(t,o.houses);show(t)})}
  // ---- подробности участка: строятся рядом с камерой и выгружаются. Новый вид подробностей — одна запись:
  // at — при каком м/п ещё нужны, job — что посчитать в фоне, make — собрать сетку, vis — когда показывать
  const DETAIL={
    ground:{at:FADE[6][1],job:t=>{const L=lay(t,false);return L&&{L}},make:(t,o)=>gr(o.ground),vis:()=>true},
    houses:{at:2.6,job:t=>{const B=hou(t,false);return B&&{B}},make:(t,o)=>hm(t,o.houses),vis:on=>on.buildings}};
  const DK=Object.keys(DETAIL),NONE=0,BUSY=1,READY=2;for(const t of tiles){t.m=1e9;t.d={};for(const k of DK)t.d[k]={s:NONE,o:null,used:0,ver:0}}
  // готовые сетки попадают на карту порциями, чтобы загрузка в видеокарту не съедала кадр
  const fin=[],turn=(now,f)=>now?f():new Promise(r=>fin.push(()=>{f();r()}));
  function frame(ms){if(!fin.length)return false;const t0=performance.now();do fin.shift()();while(fin.length&&performance.now()-t0<ms);changed();return true}
  async function buildD(t,k){const D=DETAIL[k],d=t.d[k],v=d.ver;d.s=BUSY;const j=D.job(t),o=j?await job(j):null;if(!o){d.s=READY;return}turn(false,()=>{if(d.ver!==v||d.s!==BUSY)return;d.o=D.make(t,o);d.s=READY;show(t)})}
  const drop=d=>{kill(d.o);d.o=null;d.s=NONE;d.ver++};
  async function rebuild(t){const o=await job({B:hou(t,true),C:hou(t,false)});kill(t.hA);kill(t.hC);t.hA=hm(t,o.houses);t.hC=boxes(o.boxes);const d=t.d.houses;if(d.s!==NONE){const p=await job({B:hou(t,false)});drop(d);d.o=hm(t,p.houses);d.s=READY}show(t);changed()}
  // ---- что показывать: решает размер метра на экране для каждого участка
  let V=null,running=0,tick=0,queue=[];const fr=new THREE.Frustum(),M4=new THREE.Matrix4(),sp=new THREE.Sphere(),KEEP=mobile?90:480,HD=HT*1.42;
  function show(t){if(!V)return;const cut=PT.buildings<1;if(cut)homes(t);const h=V.on.buildings,ex=t.d.houses,far=!t.see,w=t.wait||0,near=ex.s===READY&&t.m<DETAIL.houses.at;for(const k of DK){const D=DETAIL[k],o=t.d[k].o;if(!o)continue;range(o,t.m,t.m<D.at&&D.vis(V.on,V),k==='houses'&&h&&!near?WAIT:w,far||cut&&k==='houses')}
    // коробка и точный дом меняются внахлёст: новый проявляется, и только потом старый уходит
    range(t.gA,t.m,true,w,far);range(t.hA,t.m,h,w,far||cut);range(t.hC,t.m,h&&!near,h&&near?WAIT:w,far||cut);if(t.hC)t.hC.castShadow=t.m<5}   // дальше тень частного дома меньше точки карты теней
  // v.bias > 1 — видеокарта не успевает: всё считается чуть более далёким, и мелочь растворяется раньше
  function update(v){V=v;tick++;v.cam.updateMatrixWorld();fr.setFromProjectionMatrix(M4.multiplyMatrices(v.cam.projectionMatrix,v.cam.matrixWorldInverse));const k=2*Math.tan(v.cam.fov*Math.PI/360)/innerHeight*v.bias,c=v.cam.position,need=[],live=[];gu.uLift.value=Math.min(6,v.mpp*.045);gu.uPx.value=v.mpp*v.bias;uni.uCam.value.copy(c);uni.uK.value=k;
    tw.air.to=v.mpp<40?1:0;
    for(const t of tiles){t.m=Math.max(1,Math.hypot(c.x-t.x,c.y-t.cz,c.z+t.y)-HD)*k;sp.center.set(t.x,t.cz,-t.y);sp.radius=HT*1.9+Math.min(600,v.r*.3)+(v.rendering?350:0);const s=t.see=fr.intersectsSphere(sp);let i=0;for(const q of DK){const d=t.d[q];i++;if(s&&t.m<DETAIL[q].at*1.25){d.used=tick;if(d.s===NONE)need.push([Math.hypot(v.x-t.x,v.y-t.y)+i*500,t,q])}if(d.s===READY)live.push(d)}show(t)}
    queue=need.sort((a,b)=>a[0]-b[0]);pump();if(live.length>KEEP)live.sort((a,b)=>a.used-b.used).slice(0,live.length-KEEP).forEach(d=>{if(d.used!==tick)drop(d)})}
  // ---- плавность: один шаг за кадр; 0 — всё стоит, 1 — меняется только цвет домов, 2 — меняется форма, тени надо обновлять
  const cable=()=>{const x=airK*PT.air;ma.opacity=x;Gr.air.visible=x>0;for(const m of Gr.air.children)m.castShadow=x>.5};let airK=0;const tw={air:tween(0,x=>{airK=x;cable()}),real:tween(0,x=>{uni.uReal.value=x;blend()})};Gr.air.visible=false;ma.opacity=0;let soft=false,at0=0,half=1;
  function anim(){beat();const t=clockMs(),dt=Math.min(.05,(t-at0)/1000);at0=t;let l=false,a=false;for(const k in tw){const c=tw[k].step(dt);a=a||c;if(c&&k!=='air'&&k!=='real')l=true}l||=someSoft;if(looks.step())a=true;
    if(l!==soft){soft=l;for(const m of Gr.layers.children)coat(m,l||!m.userData.solid)}
    const s=store.step(),q=store.uMix.value,f=fader.step();melt(s&&store.shape&&q<1||homeSoft);const h=s&&store.shape&&q>=.5&&half<.5;half=q;return f===2||h?2:f||a||s?1:0}
  // доли показа слоёв 0…1 (main.js): дороги, зелень и вода — в шейдере земли, дома — у каждой сетки, потому что точные модели рисует тот же материал
  function parts(P){
    const half=x=>x>0&&x<1,b=PT.buildings;Object.assign(PT,P);for(const i in KEYS)gu.uVis.value[i]=PT[KEYS[i]]??1
    someSoft=Object.values(KEYS).some(k=>half(PT[k]));homeSoft=half(PT.buildings);uni.uShade.value=PT.buildings;cable();if(cellSoft!==someSoft){cellSoft=someSoft;for(const m of skins)if(m.userData.kind==='cell')wear(m)}
    if(b!==PT.buildings)for(const t of tiles)homes(t)
  }
  // программы видеокарты на время перемены собираются на экране загрузки, а не в первом же движении
  const rehearse=on=>{melt(on);for(const m of Gr.layers.children)coat(m,on||!m.userData.solid)};
  // конец экрана загрузки: дальше всё новое проявляется плавно
  const reveal=()=>fader.start();
  // камера в шейдерах следует за каждым кадром, поэтому рост и исчезновение не дробятся на шаги
  const follow=(cam,bias)=>{uni.uCam.value.copy(cam.position);uni.uK.value=2*Math.tan(cam.fov*Math.PI/360)/innerHeight*bias};
  function pump(){while(running<(mobile?2:9)&&fin.length<12&&queue.length){const [,t,k]=queue.shift();if(t.d[k].s!==NONE)continue;running++;buildD(t,k).finally(()=>{running--;pump()})}}
  // ---- мягкое затенение у стен: карта высот домов под текущим видом
  const ac=new THREE.OrthographicCamera(-1,1,1,-1,1,14000);ac.up.set(0,0,-1);ac.layers.set(1);
  function shade(R,scene,x,y,r){gu.uBox.value.set(x,y,2*r,2*r/aoT.width);ac.left=ac.bottom=-r;ac.right=ac.top=r;ac.position.set(x,9000,-y);ac.lookAt(x,0,-y);ac.updateProjectionMatrix();const bg=scene.background,o=scene.overrideMaterial,au=R.shadowMap.needsUpdate,cc=R.getClearColor(new THREE.Color()),ca=R.getClearAlpha();R.shadowMap.needsUpdate=false;scene.background=null;scene.overrideMaterial=am;R.setClearColor(0,0);R.setRenderTarget(aoT);R.clear();R.render(scene,ac);R.setRenderTarget(null);R.setClearColor(cc,ca);scene.background=bg;scene.overrideMaterial=o;R.shadowMap.needsUpdate=au}
  const parse=f=>{const t=tileOf(f);if(!t)return null;let r=bR[f],c=bC[f];const m=rn[r++],rs=[];for(let i=0;i<m;i++){const q=rn[r++],a=[];for(let j=0;j<q;j++,c++)a.push({x:t.x+AX[c]*Q,y:t.y+AY[c]*Q});rs.push(a)}return{f,rs}};
  const city={cull:null,rope,led,pistes,   // cull — visibility check behind houses (cull.js), set by main.js
    // o — env.snow или null
    // обычная карта показывает движущуюся воду; ближе 1,2 м/пиксель отвечают клетки (cellmap.js), дальше 4 движения не видно
    running:mp=>mp>1.2&&mp<4&&tiles.some(t=>t.see&&t.gA?.userData.run&&!city.cull?.hidden(t.gA)),
    winter(o){const u=uni.uSnow.value,k=o?.k||0;u.set(k,(o?.line??9e3)-LD.H.z0,o?.trees??0,o?.roofs??0);uni.uIce.value.set(o?.on||0,o?.cover??0,o?.dry??0,o?.ice??0);this.snowNow=k>0?o:null},snowNow:null,
    sea:LD.H.z0,get airPart(){return airK*PT.air},looks,facade,relief,paving,surface,water,world,land,gz,site:[gs,gt],leaf,bark,RISE,DITHER,GLSL,look:VS,dress,undress,ask,tell,idle,get pool(){return Math.max(1,W.length)},tint:gu,inside,box,tiles,groups:Gr,uni,detail:[bm,bs],depth:dm,fader,anim,parts,rehearse,reveal,update,shade,outline:parse,job,frame,follow,geo,on(f){changed=f},get pending(){return running+queue.length+fin.length},boxy:(x,y)=>{const t=tiles.find(t=>Math.abs(t.x-x)<=HT&&Math.abs(t.y-y)<=HT);return!!(t?.hC?.visible&&t.hC.userData.f.on)},
    solids:()=>Gr.buildings.children.filter(m=>m.visible&&m.userData.f.on),grounds:()=>Gr.ground.children,
    async build(step){const o=[...tiles].sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y));let i=0,d=0;const first=Math.min(60,o.length),go=async lim=>{while(i<lim){const t=o[i++];await buildA(t,i<=first);d++;if(d<=first&&d%6===0)step(d/first)}};await Promise.all(Array.from({length:14},()=>go(first)));const rest=Promise.all(Array.from({length:14},()=>go(o.length))).then(()=>changed());return{rest}},
    // настоящие цвета домов и земли. part — точная доля 0…1 для съёмки ролика, без неё цвета проявляются сами
    real(on,part=null){if(part==null){tw.real.to=on?1:0;return}tw.real.v=tw.real.to=part;if(uni.uReal.value!==part){uni.uReal.value=part;blend()}},
    theme(nm){named=nm;uni.uHue.value=nm==='white'?0:1;blend()},
    setHeight(f,h){const t=tileOf(f);if(!t)return false;b.h[f]=Math.round(h*10);rebuild(t);return true}};
  return city
}
