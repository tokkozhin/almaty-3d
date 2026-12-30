import * as T from 'three'
import {cells as grid,bytes,CELL as S,MASK} from './cells.js'
import {D,clock,ease} from './fade.js'
import {still} from './still.js'
import {SNOW_HEAD,SNOW_PART} from './snow.js'
import {WEAR_VERT,WEAR_FRAG,PAINT_HEAD,PAINT_COLOR} from './wear.js'
import {SMOG_GLSL,smogUni} from './stage/smog.js'
import {FACADE_FRAG,FACADE_COLOR,facadeFrag} from './facade.js'

// Подробный город в слое «Детализировано»: какие клетки 352 м держать готовыми и как показать их незаметно.
// Клетку целиком собирает фоновый поток (cellbuild.js). Здесь её массивы уходят в видеокарту небольшими порциями, и только полностью готовая клетка
// проявляется, а обычная карта под ней уходит теми же точками. Клетки готовятся заранее: вокруг вида, по ходу движения и там, куда летит камера.
const coarse=matchMedia('(pointer:coarse)').matches
const NEAR=1.5,FAR=1.75,FINE=1.1,TRIM=.7   // м/пиксель: показать клетку, спрятать, показать мелочь и проёмы в стенах, показать переплёты и подоконники
const MEMORY=(coarse?160:640)*1e6,LAYERS=coarse?60:240,W=512   // предел памяти на клетки; слоёв и размер вырезов под воду
const PORTION=[1.2e6,5e6]   // сколько байт отдавать видеокарте за кадр: в движении и в покое
const NONE=254              // клетка построена, воды и рамп в ней нет
const IDLE=0,BUSY=1,DATA=2,WARM=3,READY=4
export function cellmap(city,store){
  const mask=new T.DataTexture(new Uint8Array(MASK.w*MASK.h*2),MASK.w,MASK.h,T.RGFormat);mask.unpackAlignment=1;mask.needsUpdate=true;city.uni.uSite.value=mask
  const wet=new T.DataArrayTexture(new Uint8Array(W*W*LAYERS),W,W,LAYERS),free=Array.from({length:LAYERS},(_,i)=>i)
  wet.format=T.RedFormat;wet.minFilter=wet.magFilter=T.LinearFilter;wet.unpackAlignment=1;wet.needsUpdate=true;city.tint.uWet.value=wet
  const root=new T.Group();root.name='Клетки';city.world.add(still(root))
  // ---- материалы общие на все клетки, у каждого пара: обычный и на время растворения
  const on=new Array(9).fill(1),uni={...city.uni,uOn:{value:on},uLeaf:{value:city.leaf},uWr:city.surface.wear,uRoad:{value:city.tint.uPal.value[7]}}
  const pair=(make,o={})=>[0,1].map(soft=>{const m=new T.MeshLambertMaterial(o);if(soft)m.defines={SOFT:1};m.onBeforeCompile=make;return m})
  // uHue — 0 в белой теме: своих цветов у деталей там нет, остаётся яркость
  const PART=`attribute vec4 col;uniform float uOn[9];uniform vec3 uLeaf;uniform float uHue;uniform float uReal;uniform vec4 uIce;varying vec3 vC;varying float vF,vPt;varying vec3 vWp;int part;\n// цвет материала (два старших бита): бетон и камень, металл, дерево, игровой комплекс. Краска остаётся белой, зелень — цвета листвы, щебень и рельсы — своего\nvec3 stuff(){int m=part>>6;return(part&16)!=0||(part&15)==6||(part&15)==5&&m==0?vec3(1.):m==0?vec3(.50,.48,.44):m==1?vec3(.23,.24,.25):m==2?vec3(.30,.17,.085):vec3(.62,.20,.07);}\n`
  const SHOW=`#include <begin_vertex>\npart=int(col.a*255.+.5);vC=col.rgb;if((part&15)==6)vC*=uLeaf;vC=mix(vec3(dot(vC,vec3(.2126,.7152,.0722))),vC,max(uHue,uReal));if(uReal>0.)vC*=mix(vec3(1.),stuff(),uReal);vF=rise()*uOn[part&15];if((part&63)==56&&uIce.x>.5)vF=0.;vPt=(part&16)!=0&&(part&15)==0?1.:0.;`
  // краска чуть ближе к глазу, чем асфальт под ней
  const PLACE=`#include <project_vertex>\nif(vF<.004)gl_Position=vec4(2.,2.,2.,1.);else if((part&16)!=0)gl_Position.z-=6e-7*gl_Position.w;\nvWp=(modelMatrix*vec4(transformed,1.)).xyz;`
  const small=pair(s=>{Object.assign(s.uniforms,uni)
    s.vertexShader=city.GLSL+PART+s.vertexShader.replace('#include <begin_vertex>',SHOW).replace('#include <project_vertex>',PLACE)
    s.fragmentShader=city.DITHER+'varying vec3 vC;varying float vF,vPt;\n'+PAINT_HEAD+s.fragmentShader.replace('#include <common>','#include <common>\n'+SNOW_HEAD).replace('#include <color_fragment>','diffuseColor.rgb*=vC;'+PAINT_COLOR+SNOW_PART+'\n#ifdef SOFT\nif(dither()>=vF)discard;\n#endif')},{side:T.DoubleSide})
  // плёнка износа умножает цвет дороги под собой; пока слой выключен, она не рисуется
  const film=[0,1].map(()=>{const m=new T.ShaderMaterial({uniforms:{...uni,uSunDir:city.tint.uSunDir,...smogUni},transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.DstColorFactor,blendDst:T.ZeroFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,
    vertexShader:city.GLSL+WEAR_VERT+`uniform float uOn[9];varying vec3 vSm;void main(){vA=aa;vB=bb;vec4 q=modelMatrix*vec4(position,1.);vM=vec2(q.x,-q.z);vSm=q.xyz;vF=rise()*uOn[0];gl_Position=vF<.004?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*q;gl_Position.z-=1.2e-6*gl_Position.w;}`,fragmentShader:SMOG_GLSL+'varying vec3 vSm;\n'+WEAR_FRAG.replace(/\}\s*$/,'if(uSmog[0].x>0.){vec3 r=vSm-cameraPosition,t;float l=length(r);smogAt(cameraPosition,r/l,l,t);gl_FragColor.rgb=mix(vec3(1.),gl_FragColor.rgb,t);}}')});city.surface.films.push(m);return m})
  const bars=small.map(m=>{const b=m.clone();b.side=T.FrontSide;b.defines=m.defines;b.onBeforeCompile=m.onBeforeCompile;return b})
  const shadow=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});shadow.onBeforeCompile=s=>{Object.assign(s.uniforms,uni)
    s.vertexShader=city.GLSL+PART+s.vertexShader.replace('#include <begin_vertex>',SHOW).replace('#include <project_vertex>','#include <project_vertex>\nif(vF<.5||(part&32)!=0)gl_Position=vec4(2.,2.,2.,1.);')}
  // проёмы в стенах: четыре угла лежат в атрибутах q0…q2; цвет и видимость берутся у самого дома
  const CORNER=`vec3 qA=q0.xyz,qB=vec3(q0.w,q1.xy),qC=vec3(q1.zw,q2.x),qD=q2.yzw;\n`,WALL=`#include <begin_vertex>\ntransformed=position.x<.5?qA:position.x<1.5?qB:position.x<2.5?qC:qD;vec4 st=look();float mat=mod(floor(fract(fid)*32.+.5),16.);vTint=paint(pow(st.rgb,vec3(2.2)),own,false,mat);vF=st.a*uOn[7];if(mat>3.5&&uReal<=0.)vF=0.;`,HEAD='uniform float uOn[9];attribute vec4 q0,q1,q2;attribute vec4 wal;\n'
  const walls=pair(s=>{Object.assign(s.uniforms,uni)
    s.vertexShader=HEAD+city.look+s.vertexShader.replace('#include <beginnormal_vertex>',CORNER+'vec3 objectNormal=normalize(cross(qC-qA,qD-qB));').replace('#include <begin_vertex>',WALL).replace('#include <project_vertex>',`#include <project_vertex>
vP=(modelMatrix*vec4(transformed,1.)).xyz;{float k=length(modelMatrix[0].xyz);vS=surface(mat,false);vW=vec4(wal.xy*.02-20.,wal.zw*.02);if(wal.w<.5)vW.xy=vec2(0.);vQ=vec2(vW.x+distance(transformed.xy,qA.xy)*k,vW.y+(transformed.z-qA.z)*k);}
if(vF<.004)gl_Position=vec4(2.,2.,2.,1.);`)
    s.fragmentShader=city.DITHER+'varying vec3 vTint;varying float vF;\n'+facadeFrag(s.fragmentShader).replace('#include <common>','#include <common>\nvarying vec3 vNormal;\n'+FACADE_FRAG).replace('#include <normal_pars_fragment>','').replace('#include <color_fragment>','diffuseColor.rgb*=vTint;'+FACADE_COLOR+'\n#ifdef SOFT\nif(dither()>=vF)discard;\n#endif')},{color:0xf6f6f6})
  const wallShadow=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});wallShadow.onBeforeCompile=s=>{Object.assign(s.uniforms,uni)
    s.vertexShader=HEAD+city.look+s.vertexShader.replace('#include <begin_vertex>',CORNER+WALL).replace('#include <project_vertex>','#include <project_vertex>\nif(vF<.5)gl_Position=vec4(2.,2.,2.,1.);')}
  // ---- сетки. Вся мелочь состоит из четырёхугольников, поэтому список вершин у неё общий
  const QUADS=60000,quads=new T.BufferAttribute(indices(QUADS),1),cube=new T.BoxGeometry(),ball=b=>new T.Sphere(new T.Vector3(b[0],b[1],b[2]),b[3])
  function indices(n){const a=new Uint32Array(n*6);for(let i=0;i<n;i++)a.set([i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3],i*6);return a}
  const lose=function(){this.array=null},buf=(a,n,norm=false)=>new T.BufferAttribute(a,n,norm).onUpload(lose)
  function add(c,key,m,skin,depth,cast=true){
    m.name=key;m.castShadow=cast;m.receiveShadow=true;m.matrixAutoUpdate=false;m.updateMatrix();if(depth)m.customDepthMaterial=depth
    root.add(m);m.updateMatrixWorld(true);city.fader.add(m);city.dress(m,skin===walls?'house':'cell',...skin)
    m.visible=true;m.frustumCulled=false   // первый кадр сетка невидима, но уже уходит в видеокарту
    c.parts[key]=m;return m
  }
  function sheet(c,key,o){   // мелочь: вершины в сантиметрах от середины клетки
    const g=new T.BufferGeometry()
    g.setAttribute('position',buf(o.pos,4));g.setAttribute('normal',buf(o.nor,4,true));g.setAttribute('col',buf(o.col,4,true))
    if(o.n>QUADS)g.setIndex(new T.BufferAttribute(indices(o.n),1));else{g.setIndex(quads);g.setDrawRange(0,o.n*6)}
    place(c,key,g,o,small,shadow);return o.n*4*16
  }
  function place(c,key,g,o,skin,depth){
    const [x,y,z]=c.data.o,u=o.u;g.boundingSphere=new T.Sphere(new T.Vector3((o.bs[0]-x)/u,(o.bs[1]-y)/u,(o.bs[2]-z)/u),o.bs[3]/u)
    const m=new T.Mesh(g,skin[0]);m.position.set(x,y,z);m.scale.setScalar(u);add(c,key,m,skin,depth)
  }
  function clothe(c,o){
    const g=new T.BufferGeometry();g.setAttribute('position',buf(o.pos,3));g.setAttribute('aa',buf(o.a,4));g.setAttribute('bb',buf(o.b,4));g.setIndex(buf(o.idx,1))
    const [x,y,z]=c.data.o;g.boundingSphere=new T.Sphere(new T.Vector3(o.bs[0],o.bs[1],o.bs[2]),o.bs[3]);const m=new T.Mesh(g,film[0]);m.position.set(x,y,z);m.renderOrder=2;add(c,'wear',m,film,null,false);return o.pos.byteLength+o.a.byteLength+o.b.byteLength+o.idx.byteLength
  }
  const corner=new T.BufferAttribute(new Float32Array([0,0,0,1,0,0,2,0,0,3,0,0]),3),up=new T.BufferAttribute(new Float32Array(12),3),two=new T.BufferAttribute(new Uint16Array([0,1,2,0,2,3]),1)
  function openings(o){
    const g=new T.InstancedBufferGeometry(),b=new T.InstancedInterleavedBuffer(o.quad,12).onUpload(lose)
    g.setAttribute('position',corner);g.setAttribute('normal',up);g.setIndex(two);g.instanceCount=o.n
    for(let k=0;k<3;k++)g.setAttribute('q'+k,new T.InterleavedBufferAttribute(b,4,k*4));g.setAttribute('fid',new T.InstancedBufferAttribute(o.fid,1).onUpload(lose));g.setAttribute('wal',new T.InstancedBufferAttribute(o.wal,4).onUpload(lose))
    return g
  }
  function rods(c,key,o){
    const g=new T.BufferGeometry();for(const k of ['position','normal'])g.setAttribute(k,cube.attributes[k]);g.setIndex(cube.index);g.setAttribute('col',new T.InstancedBufferAttribute(o.col,4,true).onUpload(lose))
    const m=new T.InstancedMesh(g,bars[0],0);m.instanceMatrix=new T.InstancedBufferAttribute(o.m,16).onUpload(lose);m.count=o.n;m.boundingSphere=ball(o.bs);add(c,key,m,bars,shadow)
    return o.n*68
  }
  // порции одной клетки: каждая возвращает, сколько байт ушло
  const STEPS=[
    (c,o)=>{const e=o.earth,m=new T.Mesh(city.geo(e.pos,3,e.nor,e.idx,{aK:[e.k,1],...(e.flow?{aFlow:[e.flow,4,true]}:{})},e.bs),city.site[0]);m.renderOrder=1;for(const a of [...Object.values(m.geometry.attributes),m.geometry.index])a.onUpload(lose);const n=e.pos.byteLength+e.nor.byteLength+e.k.byteLength+e.idx.byteLength;add(c,'earth',m,city.site,null,false);c.run=e.run;if(o.wet)c.slot=free.pop();return n},
    (c,o)=>o.wet?(wet.image.data.set(o.wet,c.slot*W*W),wet.addLayerUpdate(c.slot),wet.needsUpdate=true,W*W):0,
    (c,o)=>o.near?sheet(c,'near',o.near):0,
    (c,o)=>o.far?sheet(c,'far',o.far):0,
    (c,o)=>o.wear?clothe(c,o.wear):0,
    (c,o)=>o.walls?(place(c,'walls',openings(o.walls),o.walls,walls,wallShadow),o.walls.n*36):0,
    (c,o)=>o.trim?(place(c,'trim',openings(o.trim),o.trim,walls,wallShadow),o.trim.n*36):0,
    (c,o)=>(o.boxes?rods(c,'boxes',o.boxes):0)+(o.props?rods(c,'props',o.props):0)
  ]
  // место под вырез: его уступают клетки, которые нужны меньше. Нет таких — клетка ждёт
  function claim(c){
    const o=c.data,fits=()=>!o.wet||free.length
    if(fits())return true
    for(const q of [...live].filter(q=>q.st===READY&&!q.on&&q.score>c.score&&q.slot!==NONE).sort((a,b)=>b.score-a.score||a.used-b.used)){drop(q);if(fits())return true}
    return false
  }
  // ---- клетки
  const frustum=new T.Frustum(),matrix=new T.Matrix4(),reach=S*.71
  const cells=grid.map(({i,j,x,y})=>{
    const z=city.gz(x,y)
    return{i,j,k:i+'_'+j,at:((j-MASK.j)*MASK.w+i-MASK.i)*2,x,y,z,ball:new T.Sphere(new T.Vector3(x,z+30,-y),reach+70),st:IDLE,ver:0,data:null,parts:{},slot:NONE,swap:[],panes:[],bytes:0,step:0,on:false,see:false,m:1e9,score:1e9,used:0,fail:0}
  })
  const byName=new Map(cells.map(c=>[c.k,c]))
  let own=null,last=null,marks=null,tick=0,mem=0,inwork=0,warm=[],swapped='',queue=[],prev=null,vx=0,vy=0,average=5e6
  const live=new Set()   // клетки, которые есть в памяти или строятся
  // высоты и контуры домов: они могли поменяться после подготовки данных
  function homes(ids){
    const out=[]
    for(const id of ids){
      const f=store.index.get(id),rs=f==null?null:city.outline(f)?.rs
      if(!rs?.[0])continue
      const o=store.get(f);out.push([f,id,rs.map(r=>r.map(({x,y})=>[x,y])),o.height,o.levels,o.kind||'',!own.has(f)&&!store.kids.has(f)])
    }
    return out
  }
  async function make(c){
    const ver=++c.ver,w=city.idle();c.st=BUSY;live.add(c);inwork++
    try{
      const buf=await bytes(`cells/${c.k}.gzbin`),ids=await city.ask({open:{k:c.k,buf}},w,[buf])
      if(c.ver!==ver||c.score>=1e9){city.tell({forget:c.k},w);if(c.ver===ver)drop(c)}
      else{
        const o=await city.ask({build:{k:c.k,i:c.i,j:c.j,x:c.x,y:c.y,W,homes:homes(ids)}},w)
        if(c.ver===ver){c.data=o;city.lamps?.set(c.k,o.lamps);c.st=DATA;c.step=0}
      }
    }catch(e){console.warn('клетка не построилась',c.k,e);if(c.ver===ver){drop(c);c.fail=performance.now()+5000}}
    inwork--;pump()
  }
  function drop(c){
    city.lamps?.set(c.k);city.looks.glass(c.k,null,false,true);c.ver++;for(const m of Object.values(c.parts)){city.undress(m);m.removeFromParent();const g=m.geometry;if(m.isInstancedMesh||g.isInstancedBufferGeometry){for(const k of ['position','normal'])g.deleteAttribute(k);g.index=null;m.dispose?.()}else if(g.index===quads)g.index=null;g.dispose()}
    if(c.slot!==NONE)free.push(c.slot)
    if(c.on||mask.image.data[c.at]){mask.image.data[c.at]=0;mask.needsUpdate=true}
    mem-=c.bytes;fading.delete(c);live.delete(c);Object.assign(c,{st:IDLE,data:null,parts:{},slot:NONE,swap:[],panes:[],bytes:0,step:0,on:false,hold:false})
  }
  function pump(){
    const held=[...live].filter(c=>c.hold).length   // пока есть клетки без места, строятся только те, что в кадре
    while(inwork<city.pool*2&&queue.length){
      const c=queue.shift();if(held>3&&!(c.see&&c.m<NEAR)||c.st!==IDLE||c.score>=1e9||c.fail>performance.now())continue
      make(c)
    }
  }
  // ---- показ
  const fading=new Set(),glazing=new Set()   // glazing — клетки, где проёмы ещё проявляются: потом стена за ними станет стеклом
  function show(c,yes){
    if(c.on===yes)return
    c.on=yes;const now=!c.see
    city.fader.aim(c.parts.earth,yes,0,now);fine(c);fading.add(c);veil();swap()
  }
  function fine(c){for(const k in c.parts)if(k!=='earth'){
      const w=c.parts[k],on=c.on&&(k==='far'||k==='props'||k==='wear'||c.m<(k==='trim'?TRIM:FINE)*(w.userData.f.on?1.06:1));let wait=0
      // стена за проёмами становится стеклом, только когда проёмы показаны полностью, и снова стеной — до того, как они начнут уходить
      if(k==='walls'){if(!on){if(city.looks.paned(c.k)&&w.userData.f.on)wait=city.looks.fade;city.looks.glass(c.k,c.panes,false,!c.see)}else if(city.fader.shown(w)===1)city.looks.glass(c.k,c.panes,true,!c.see);else glazing.add(c)}
      city.fader.aim(w,on,wait,!c.see)}
    // дом под проёмами и так отбрасывает тень: свою они получают, только когда её можно разглядеть
    if(c.parts.walls)c.parts.walls.castShadow=c.m<.45&&last.r<600;if(c.parts.trim)c.parts.trim.castShadow=c.m<.2&&last.r<300}
  // маска для обычной карты: где клетка уже проявилась
  function veil(){
    if(!fading.size)return false
    let any=false
    for(const c of fading){
      const q=city.fader.shown(c.parts.earth),k=c.at,d=mask.image.data
      d[k]=c.on||q>0?c.slot+1:0;d[k+1]=Math.round(ease(q)*255)
      if(q===(c.on?1:0))fading.delete(c);else any=true
    }
    mask.needsUpdate=true;city.uni.uZones.value=[...live].some(c=>mask.image.data[c.at])?1:0
    return any
  }
  // навесы и трибуны, вместо которых клетка рисует свои
  function swap(){
    const list=[...live].filter(c=>c.on&&c.swap.length),key=list.map(c=>c.k).join()
    if(key!==swapped){swapped=key;city.swap=list.flatMap(c=>c.swap);marks.sync()}
  }
  const wants=c=>last.live&&c.m<(c.on?FAR:NEAR)
  // раз в кадр: очередная порция в видеокарту, показ готового. true — картинка меняется
  function frame(moving,all=false){
    let left=all?1e12:PORTION[moving?0:1],busy=false
    for(const c of warm){if(c.st!==WARM)continue;c.st=READY;for(const m of Object.values(c.parts)){m.frustumCulled=true;m.visible=false}if(last&&wants(c)){show(c,true);busy=true}}
    warm=[]
    if(left>0){
      const list=[...live].filter(c=>c.st===DATA||c.st===WARM).sort((a,b)=>a.score-b.score)
      for(const c of list){
        if(left<=0)break
        if(!c.step&&(c.hold=!claim(c)))continue
        c.st=WARM;busy=true
        while(left>0&&c.step<STEPS.length){const n=STEPS[c.step++](c,c.data);c.bytes+=n;mem+=n;left-=n}
        if(c.step===STEPS.length){c.step++;average+=(c.bytes-average)*.05;city.cull?.add(Object.values(c.parts),c.data.hull);c.swap=c.data.swap;c.panes=c.data.panes;c.data=null;warm.push(c)}
      }
    }
    for(const c of glazing)if(!c.on||c.st!==READY)glazing.delete(c);else if(city.fader.shown(c.parts.walls)===1){glazing.delete(c);fine(c)}
    return veil()||busy
  }
  // ---- какие клетки нужны. Место в очереди — расстояние до точки, где камера будет через миг; невидимые и ещё не нужные идут позже
  function update(v,m){
    marks=m;tick++
    const {cam,flat,bias}=v,p=cam.position,k=2*Math.tan(cam.fov*Math.PI/360)/innerHeight*bias,now=performance.now();last={...v,live:v.on.detailed&&v.on.district&&!flat}
    if(!own){own=new Set();for(const l of marks.list)for(const f of marks.covers(l))own.add(f)}
    if(prev&&now-prev.t>30){const dt=(now-prev.t)/1000,a=Math.min(1,dt*6);if(dt<.6){vx+=((v.x-prev.x)/dt-vx)*a;vy+=((v.y-prev.y)/dt-vy)*a}else vx=vy=0;prev={x:v.x,y:v.y,t:now}}else prev??={x:v.x,y:v.y,t:now}
    const far=Math.min(1,1500/(Math.hypot(vx,vy)+1)),px=v.x+vx*far,py=v.y+vy*far,round=Math.min(2600,v.r*1.1+500),g=v.goal
    frustum.setFromProjectionMatrix(matrix.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
    // В экспорте готовим полосу за границей кадра до входа в кадр на повороте.
    if(v.rendering)for(const plane of frustum.planes)plane.constant+=350
    const need=[]
    for(const c of cells){
      const d3=Math.hypot(p.x-c.x,p.y-c.z,p.z+c.y);c.m=Math.max(1,d3-reach)*k;c.see=frustum.intersectsSphere(c.ball);c.score=1e9
      if(last.live){
        const d=Math.hypot(c.x-px,c.y-py)
        if(c.m<NEAR*1.4&&(c.see||d<round||d3<900))c.score=d+(c.see?0:700)+(c.m>NEAR?500:0)
        if(v.mpp<4.5&&d<900)c.score=Math.min(c.score,d+1500)   // до приближения ещё далеко, но середина вида уже готова
        if(g&&g.mpp<NEAR){const e=Math.hypot(c.x-g.x,c.y-g.y);if(e<g.r)c.score=Math.min(c.score,e)}   // камера летит сюда
      }
      if(c.st===READY){const w=wants(c);if(w!==c.on)show(c,w);else if(c.on)fine(c)}
      if(c.score<1e9){
        c.used=tick
        need.push(c)
      }else if(c.st===DATA)drop(c)
    }
    // в память помещаются самые нужные; дальние не строятся и освобождаются первыми
    // На экспорте сначала выделяем память клеткам, готовности которых ждёт кадр.
    const required=c=>v.rendering&&c.see&&c.m<NEAR
    need.sort((a,b)=>Number(required(b))-Number(required(a))||a.score-b.score)
    let sum=0;queue=[]
    for(const c of need){sum+=c.bytes||average;if(sum>MEMORY){c.score=c.on?c.score:1e9;continue}if(c.st===IDLE)queue.push(c)}
    if(mem>MEMORY*.9){
      const old=[...live].filter(c=>c.st===READY&&!c.on&&c.score>=1e9).sort((a,b)=>a.used-b.used)
      while(mem>MEMORY*.9&&old.length)drop(old.shift())
    }
    pump()
  }
  return{
    // доли показа слоёв 0…1
    parts(P){on[0]=Math.max(P.roads,P.streets);['roads','streets','paths','pitches','rail','green','buildings'].forEach((n,i)=>{on[i+1]=P[n]})},
    update,frame,
    // после остановки камеры: достроить то, что ещё не готово; pending — сколько таких клеток в кадре
    get busy(){return inwork>0||queue.length>0||[...live].some(c=>c.st!==READY)||this.pending>0},
    get running(){return [...live].some(c=>c.on&&c.see&&c.run&&c.st===READY&&!city.cull?.hidden(c.parts.earth))},   // в кадре есть движущаяся вода
    get pending(){return cells.filter(c=>c.see&&c.m<NEAR&&c.score<1e9&&c.st!==READY).length},
    // дом изменился: его клетка строится заново
    refresh(f){const o=store.get(f);if(o)for(const c of [...live])if(Math.abs(c.x-o.x)<S&&Math.abs(c.y-o.y)<S)drop(c)},
    // по образцу каждого материала: программы видеокарты собираются на экране загрузки
    samples(){
      const g=new T.Group(),geo=()=>{const q=new T.BufferGeometry();q.setAttribute('position',new T.BufferAttribute(new Int16Array(16),4));q.setAttribute('normal',new T.BufferAttribute(new Int8Array(16),4,true));q.setAttribute('col',new T.BufferAttribute(new Uint8Array(16),4,true));q.setIndex([0,1,2,0,2,3]);return q}
      for(const [list,depth] of [[small,shadow],[walls,wallShadow]])for(const m of list){const q=new T.Mesh(list===walls?openings({n:1,quad:new Int16Array(12),fid:new Float32Array(1),wal:new Uint16Array(4)}):geo(),m);q.customDepthMaterial=depth;g.add(q)}
      for(const m of bars){const q=new T.InstancedMesh(geo(),m,1);q.customDepthMaterial=shadow;g.add(q)}
      for(const m of city.site)g.add(new T.Mesh(city.geo(new Float32Array(9),3,new Int8Array(12),new Uint16Array([0,1,2]),{aK:[new Float32Array(3),1]}),m))
      return g
    },
    stats:()=>({клеток:[...live].filter(c=>c.st===READY).length,показано:[...live].filter(c=>c.on).length,с_водой:LAYERS-free.length,не_готово:cells.filter(c=>c.see&&c.m<NEAR&&c.score<1e9&&c.st!==READY).length,в_работе:inwork+[...live].filter(c=>!c.hold&&(c.st===DATA||c.st===WARM)).length,ждут_места:[...live].filter(c=>c.hold).length,память_МБ:Math.round(mem/1e6)}),
    cells:byName
  }
}
