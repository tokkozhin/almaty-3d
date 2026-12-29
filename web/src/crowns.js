// Кроны «Фотореализма»: пучки листьев и хвои карточками с прозрачностью. Рисунок пучков рисуется здесь же, чужих текстур нет.
// Формы заменяют near, mid и far из forest.js, только пока включена «Листва вблизи»; темы карты о них не знают.
import * as T from 'three'
// ---- рисунок: четыре пучка 2×2 — ветка с листьями, хвоя сосны, лапа ели, свисающие пряди. R — яркость (почти ноль — древесина), G и B — наклон листа вправо и вниз, A — непрозрачность
const SMALL=matchMedia('(pointer:coarse)').matches,TILE=SMALL?512:1024,ATLAS=TILE*2
const rng=s=>()=>{s=s+0x6d2b79f5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
function paint(){
  const c=document.createElement('canvas');c.width=c.height=ATLAS;const x=c.getContext('2d',{willReadFrequently:true}),r=rng(7),R=(a,b)=>a+(b-a)*r()
  const byte=v=>Math.round(Math.min(1,Math.max(0,v))*255),ink=(v,nx=0,ny=0)=>`rgb(${byte(v)},${byte(.5+nx*.5)},${byte(.5+ny*.5)})`,WOODY=ink(.1)
  const line=(a,b,p,q,w,s)=>{x.strokeStyle=s;x.lineWidth=w;x.beginPath();x.moveTo(a,b);x.lineTo(p,q);x.stroke()}
  // лист, сложенный по жилке: половины смотрят в разные стороны, поэтому на свету одна ярче другой
  function leaf(px,py,a,l,w,v){
    const tx=R(-.45,.45),ty=R(-.45,.45),nx=-Math.sin(a)*.42,ny=Math.cos(a)*.42;x.save();x.translate(px,py);x.rotate(a)
    for(const q of[-1,1]){x.fillStyle=ink(v*(q<0?1.05:.95),tx+nx*q,ty+ny*q);x.beginPath();x.moveTo(0,0);x.bezierCurveTo(l*.12,w*1.05*q,l*.55,w*1.05*q,l,0);x.lineTo(0,0);x.fill()}
    line(0,0,l*.92,0,.7,ink(Math.min(1,v*1.25),tx,ty));x.restore()
  }
  const needle=(px,py,a,l,w,v)=>line(px,py,px+Math.cos(a)*l,py+Math.sin(a)*l,w,ink(v,-Math.sin(a)*R(-.7,.7),Math.cos(a)*R(-.7,.7)))
  const at=(i,f)=>{x.save();x.beginPath();x.rect(i%2*TILE,(i>>1)*TILE,TILE,TILE);x.clip();x.translate((i%2+.5)*TILE,((i>>1)+.5)*TILE);x.scale(TILE/512,TILE/512);x.lineCap='round';f();x.restore()}
  // ветка снизу вверх: боковые побеги, на них листья по очереди слева и справа; сначала тёмные нижние, сверху светлые
  at(0,()=>{
    const L=[],twig=(px,py,a,len,w)=>{const n=Math.ceil(len/14);let X=px,Y=py;for(let i=0;i<n;i++){const t=i/n,b=a+Math.sin(t*3+px)*.18,q=i%2?1:-1;const X1=X+Math.cos(b)*len/n,Y1=Y+Math.sin(b)*len/n;line(X,Y,X1,Y1,w*(1-t*.6),WOODY);X=X1;Y=Y1;for(const z of r()<.75?[q,-q]:[q])L.push([X+R(-13,13),Y+R(-13,13),b+z*R(.2,2.2),R(22,36)*(1-.15*t)])}L.push([X,Y,a,32])}
    twig(0,238,-1.57+R(-.05,.05),370,5);for(let i=0;i<11;i++){const q=(i%2?1:-1)*(r()<.85?1:-1),t=i/11;twig(R(-8,8),190-t*330,-1.57+q*R(.45,1.35)*(1-.2*t),R(95,215)*(1-Math.abs(t-.35)*.8),2.6)}
    L.map(l=>[R(0,1),l]).sort((a,b)=>a[0]-b[0]).forEach(([k,[px,py,a,l]])=>{const e=Math.hypot(px,py);if(e<228)leaf(px,py,a,Math.min(l,250-e+10),l*R(.40,.52),.44+.50*k)})})
  // сосна: кисти длинных иголок на концах веточек
  at(1,()=>{for(let i=0;i<34;i++){const a=i*2.4+R(-.2,.2),L=Math.sqrt((i+.6)/34)*R(160,192),px=Math.cos(a)*L,py=Math.sin(a)*L;line(px*.35,py*.35,px,py,2.6,WOODY);for(let j=0;j<64;j++){const s=a+R(-1.9,1.9),o=R(-34,6);needle(px+Math.cos(a)*o,py+Math.sin(a)*o,s,R(34,58)*(1-.25*Math.abs(s-a)/2),1.35,R(.42,1)*(.7+.3*j/64))}}})
  // лапа ели: ось слева направо, от неё побеги, сплошь одетые короткой хвоей
  at(2,()=>{
    const fur=(px,py,a,len,v)=>{line(px,py,px+Math.cos(a)*len,py+Math.sin(a)*len,2,WOODY);for(let j=0,n=len/1.5;j<n;j++){const t=j/n,q=j%2?1:-1;needle(px+Math.cos(a)*len*t,py+Math.sin(a)*len*t,a+q*R(.35,1.05),R(10,17)*(1-.3*t),1.5,v*R(.6,1.05)*(.72+.3*t))}}
    line(-245,0,215,0,5,WOODY);const S=[];for(let i=0;i<25;i++)for(const q of[-1,1]){const t=i/25,px=-228+i*17.6+R(-5,5),L=Math.max(26,Math.min(1,t*4+.35)*(1-t*.86)*200*R(.78,1.1));S.push([px,q*R(.78,1.02),L])}
    S.sort(()=>r()-.5);S.forEach(([px,a,L],i)=>{const v=R(.6,.95);fur(px,0,a,L,v);for(let j=1;j<L/42;j++)fur(px+Math.cos(a)*j*36,Math.sin(a)*j*36,a+(j%2?.6:-.6),R(24,40),v*1.05)});fur(-120,0,0,350,1)})
  // пряди: тонкие ветки сверху вниз с узкими листьями
  at(3,()=>{for(let i=0;i<27;i++){const px=(i-13)*16.5+R(-7,7),y0=-244+Math.abs(i-13)*6+R(0,34),y1=R(95,238)-Math.abs(i-13)*6,b=R(-22,22),v=R(.6,1);line(px,y0,px+b,y1,1.6,WOODY);for(let y=y0;y<y1;y+=5){const t=(y-y0)/(y1-y0);leaf(px+b*t,y,1.57+R(-.85,.85),R(13,21),R(1.9,3),v*R(.62,1))}}})
  return x.getImageData(0,0,ATLAS,ATLAS).data
}
// уменьшенные копии сохраняют долю листвы: издалека крона не редеет. Множитель находится по гистограмме прозрачности
function texture(){
  const d0=paint(),mips=[{data:new Uint8Array(d0.buffer),width:ATLAS,height:ATLAS}]
  const hist=(d,n,i)=>{const h=n/2,x0=i%2*h,y0=(i>>1)*h,H=new Uint32Array(256);for(let y=0;y<h;y++)for(let x=0,q=((y0+y)*n+x0)*4+3;x<h;x++,q+=4)H[d[q]]++;return H}
  const base=[0,1,2,3].map(i=>{const H=hist(d0,ATLAS,i);let s=0;for(let a=128;a<256;a++)s+=H[a];return s/(TILE*TILE)});for(let i=0;i<d0.length;i+=4)if(!d0[i+3]){d0[i]=180;d0[i+1]=d0[i+2]=128}
  for(let n=ATLAS/2;n>=1;n/=2){
    const a=mips.at(-1).data,m=n*2,d=new Uint8Array(n*n*4)
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){const p=(y*2*m+x*2)*4,q=p+4,u=p+m*4,v=u+4,A=a[p+3]+.5,B=a[q+3]+.5,C=a[u+3]+.5,D=a[v+3]+.5,w=A+B+C+D,i=(y*n+x)*4;for(let c=0;c<3;c++)d[i+c]=(a[p+c]*A+a[q+c]*B+a[u+c]*C+a[v+c]*D)/w;d[i+3]=(w-2)/4}
    if(n>=8)for(let i=0;i<4;i++){const h=n/2,x0=i%2*h,y0=(i>>1)*h,H=hist(d,n,i);let need=base[i]*h*h,t=255;while(t>30&&(need-=H[t])>0)t--;const k=Math.min(4,128/t);for(let y=0;y<h;y++)for(let x=0,q=((y0+y)*n+x0)*4+3;x<h;x++,q+=4)d[q]=Math.min(255,d[q]*k)}
    mips.push({data:d,width:n,height:n})
  }
  const t=new T.DataTexture(mips[0].data,ATLAS,ATLAS);t.mipmaps=mips;t.generateMipmaps=false;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.anisotropy=2;t.needsUpdate=true;return t
}
let tex=null;export const leafTexture=()=>tex??=texture()

// ---- формы. Строятся в настоящих пропорциях: радиус кроны 1, высота A; в конце высота приводится к 1
// aP: место в рисунке (u, v; u<0 — без рисунка), свет внутри кроны (+2 — видна и с дальней стороны), порода + сторона кроны, куда смотрит карточка (азимут .02….98)
const V=(x,y,z)=>new T.Vector3(x,y,z),UP=V(0,0,1)
class Build{
  constructor(k,A){this.k=k;this.A=A;this.P=[];this.N=[];this.U=[];this.I=[];this.Q=[];this.r=rng(k*97+13)}
  R(a,b){return a+(b-a)*this.r()}
  point(p,n,u,v,ao,q){this.P.push(p.x,p.y,p.z/this.A);this.N.push(n.x,n.y,n.z*this.A);this.U.push(u,v,ao,this.k+q)}
  // карточка: середина, полуоси, нормаль кроны; рисунок tile, верх рисунка — по v
  card(p,u,v,n,ao,tile){
    const q=.02+.96*((Math.atan2(n.y,n.x)/6.28319+1)%1),x0=tile%2*.5,y0=(tile>>1)*.5,C=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>[p.clone().addScaledVector(u,a).addScaledVector(v,b),x0+.25+a*.247,y0+.25-b*.247,a,b])
    const f=this.P.length/3;this.Q.push([0,1,2,0,2,3].map(i=>f+i))
    for(const [c,s,t,a,b] of C){const m=n.clone().addScaledVector(u,a*.35/u.length()).addScaledVector(v,b*.35/v.length()).normalize();this.point(c,m,s,t,ao,q)}
  }
  // ветка с листьями из точки p в сторону d, лицом к w; сложена вдоль, поэтому с любой стороны не плоская
  spray(p,d,w,n,size,ao,tile,wide=1,fold=.28){
    const v=d.clone().normalize(),u=v.clone().cross(w).normalize(),f=u.clone().cross(v),q=.02+.96*((Math.atan2(n.y,n.x)/6.28319+1)%1),x0=tile%2*.5+.25,y0=(tile>>1)*.5+.25,side=this.r()<.5?-1:1,a0=this.P.length/3
    for(const b of[-1,1])for(const a of fold?[-1,0,1]:[-1,1]){
      const c=p.clone().addScaledVector(v,(b+.9)*size).addScaledVector(u,a*size*wide).addScaledVector(f,(a?-fold:fold)*size*.5+(b>0?-.12*size:0)),m=n.clone().addScaledVector(u,a*.5).addScaledVector(v,b*.25).addScaledVector(f,.35).normalize()
      const s=a*side*.247,t=b*.247;this.point(c,m,x0+(tile===2?t:s),y0+(tile===2?s:tile===3?t:-t),ao,q)}
    this.Q.push((fold?[0,1,4,0,4,3,1,2,5,1,5,4]:[0,1,3,0,3,2]).map(i=>a0+i))
  }
  // ствол по точкам [x, y, z, радиус]: у земли расходится в корни
  bole(path,sides){
    const L=path.flatMap(([x,y,z,w])=>Array.from({length:sides},(_,i)=>{const a=i/sides*6.2832,e=Math.exp(-Math.max(0,z)/(this.A*.028)),r=w*(1+e*(.55+.45*Math.sin(a*4+this.k)));return[V(x+Math.cos(a)*r,y+Math.sin(a)*r,z),V(Math.cos(a),Math.sin(a),.12*e),z/this.A]}))
    this.net(L,sides,([p,n,h])=>this.point(p,n,-1,h,1,.5))
  }
  // пучок, смотрящий в сторону d; turn — насколько плоскость карточки случайна
  tuft(p,d,n,size,ao,tile,turn=.9){
    const w=d.clone().add(V(this.R(-turn,turn),this.R(-turn,turn),this.R(-turn,turn))).normalize(),a=this.R(0,6.28),u=V(Math.cos(a),Math.sin(a),this.R(-.6,.6)).cross(w).normalize(),v=w.clone().cross(u);this.card(p,u.multiplyScalar(size),v.multiplyScalar(size),n,ao,tile)
  }
  // тёмная сердцевина: тело вращения по профилю [радиус, высота]
  core(prof,sides,ao){
    const ring=([r,z],j)=>Array.from({length:sides},(_,i)=>{const a=(i+j*.5)/sides*6.2832,k=r*this.R(.82,1.1);return V(Math.cos(a)*k,Math.sin(a)*k,z)}),L=prof.map(ring)
    this.net(L.flat(),sides,(p,i)=>this.point(p,V(p.x,p.y,.25).normalize(),-1-Math.abs(i%sides/sides*2-1)*2,p.z*.7,ao,.5))   // u от −3 до −1: свой рисунок листвы, без просветов
  }
  // кольца по sides точек → поверхность
  net(L,sides,put){const f=this.P.length/3;L.forEach(put);for(let j=0;j<L.length/sides-1;j++)for(let i=0;i<sides;i++){const k=(i+1)%sides,a=f+j*sides,b=a+sides;this.I.push(a+i,a+k,b+k,a+i,b+k,b+i)}}
  // ветка или ствол от a к b
  stem(a,b,w,w1=w*.55,sides=6){
    const d=b.clone().sub(a).normalize(),u=V(d.y+.01,-d.x,.02).cross(d).normalize(),v=d.clone().cross(u),L=[[a,w],[b,w1]].map(([c,r])=>Array.from({length:sides},(_,i)=>{const q=i/sides*6.2832,n=u.clone().multiplyScalar(Math.cos(q)).addScaledVector(v,Math.sin(q));return[c.clone().addScaledVector(n,r),n,c.z/this.A]}))
    this.net(L.flat(),sides,([p,n,h])=>this.point(p,n,-1,h,1,.5))
  }
  done(){const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.P,3));g.setAttribute('normal',new T.Float32BufferAttribute(this.N,3));g.setAttribute('aP',new T.Float32BufferAttribute(this.U,4));
    // порядок: сердцевина (закрывает то, что за ней), чётные карточки, нечётные. В карту теней идёт только начало: вблизи — сердцевина и половина карточек, дальше — одна сердцевина
    const Q=this.Q,even=Q.filter((q,i)=>!(i%2)).flat(),odd=Q.filter((q,i)=>i%2).flat(),n=this.I.length;g.setIndex([...this.I,...even,...odd]);if(Q.length)g.userData={core:n,half:n+even.length};return g}
}
const FINE={hero:1.9,near:1,mid:.24,far:.08,dot:.05}   // доля карточек; размер растёт так, чтобы закрытая площадь почти не менялась
const grow=f=>Math.pow(f,-.42),GOLD=2.399963
// лиственная крона: ветви-облачка на оболочке prof(t), t — от низа кроны до верха. flat — сплюснутость облачков
function broad(k,{A,z0,prof,n,m,size,puff,tile=0,hang=0,core=.54}){
  const crown=lod=>()=>{
    const b=new Build(k,A),f=FINE[lod],per=Math.max(1,Math.round(m*f)),N0=lod==='dot'?7:n,s=size*(tile?1:1.14)*grow(per*N0/n/m),H=A*(1-z0)
    for(let i=0;i<N0;i++){
      const t=Math.min(.98,Math.pow((i+.5)/N0,.82)),a=i*GOLD+b.R(-.3,.3),R=prof(t)*b.R(.62,.98),c=puff*b.R(.72,1.25)*(1-.35*t),o=V(Math.cos(a)*Math.max(0,R-c*.6),Math.sin(a)*Math.max(0,R-c*.6),A*z0+H*t),out=V(Math.cos(a)*(1-t*.8),Math.sin(a)*(1-t*.8),.15+t).normalize()
      for(let j=0;j<per;j++){
        const y=1-(j+.5)/per*1.75,h=Math.sqrt(1-y*y),q=j*GOLD+i,e=V(Math.cos(q)*h,Math.sin(q)*h,y),d=e.clone().addScaledVector(out,.75).normalize(),p=o.clone().addScaledVector(d,c*b.R(.7,1.12))
        const deep=Math.min(1,Math.hypot(p.x,p.y)/Math.max(.2,prof(t))),ao=Math.min(1,.34+.30*deep+.36*Math.max(0,d.z*.6+.4)),N=d.clone().multiplyScalar(.7).addScaledVector(out,.7).normalize()
        if(hang){const l=s*hang*b.R(.8,1.25),z=b.R(0,3.14),u=V(Math.cos(z),Math.sin(z),0).multiplyScalar(s);p.z-=l*.45;b.card(p,u,V(b.R(-.12,.12),b.R(-.12,.12),1).multiplyScalar(l),N,ao,tile)}
        else b.tuft(p,d,N,s*b.R(.82,1.2),ao,tile)
      }
    }
    if(core)b.core((lod==='far'||lod==='dot'?[.04,.45,.95]:[.04,.25,.55,.8,.95]).map((t,i,q)=>[i===q.length-1?.03:prof(t)*core,A*z0+H*t]),lod==='dot'?3:lod==='far'?4:8,.5)
    return b.done()
  }
  return{hero:crown('hero'),near:crown('near'),mid:crown('mid'),far:crown('far'),dot:crown('dot')}
}
// ---- дерево вблизи: сначала ветви, потом листва на их концах. Точки веток лежат внутри контура prof, каждая тянется к ближайшей готовой ветви, толщина — по числу того, что на ней держится
const bones=new Map()
function skeleton(k,{A,z0,prof,limbs=150,girth=.08,top=.8,inner=.3}){
  if(bones.has(k))return bones.get(k)
  const r=rng(k*131+5),R=(a,b)=>a+(b-a)*r(),ph=R(0,6),H=A*(1-z0),axis=z=>[Math.sin(z*1.7/A+ph)*.05-Math.sin(ph)*.05,Math.cos(z*2.3/A+ph)*.05-Math.cos(ph)*.05],N=[]
  for(let i=0;i<=10;i++){const z=A*top*i/10;N.push({p:V(...axis(z),z),up:i-1,len:0,sum:0,at:z>A*z0*.8})}
  const tips=Array.from({length:limbs},(_,i)=>{
    const t=Math.min(.985,Math.pow((i+.5)/limbs,.85)),a=i*GOLD+R(-.35,.35),lobe=1+.15*Math.sin(a*3+t*7+ph)+.10*Math.sin(a*5-t*9+ph),q=(r()<inner?R(.35,.7):R(.74,.98))*lobe,e=prof(t)*q
    return{p:V(Math.cos(a)*e,Math.sin(a)*e,A*z0+H*t*R(.95,1)),o:V(Math.cos(a)*(1-t*.7),Math.sin(a)*(1-t*.7),.1+t).normalize(),deep:Math.min(1,q),t}
  }).sort((a,b)=>Math.hypot(a.p.x,a.p.y)-Math.hypot(b.p.x,b.p.y))
  for(const c of tips){
    let best=-1,cost=1e9;N.forEach((n,i)=>{if(!n.at)return;const d=n.p.distanceTo(c.p),s=d*(1+Math.max(0,(n.p.z+d*.25-c.p.z)/Math.max(d,.01))*1.6)+n.len*.35;if(s<cost){cost=s;best=i}})
    const n=N[best],d=n.p.distanceTo(c.p),m=n.p.clone().lerp(c.p,.5).add(V(R(-.07,.07)*d,R(-.07,.07)*d,-.10*d));N.push({p:m,up:best,len:n.len+d*.5,sum:0,at:true},{p:c.p,up:N.length,len:n.len+d,sum:1,at:true})
  }
  for(let i=N.length-1;i>0;i--)N[N[i].up].sum+=N[i].sum
  const w=n=>girth*Math.max(.045,Math.pow(n.sum/limbs,.55)),o={A,N,tips,w,trunk:N.slice(0,11).map((n,i)=>[n.p.x,n.p.y,i?n.p.z:-.1,Math.max(w(n),girth*.12)*(1-.02*i)])};bones.set(k,o);return o
}
// thin — тоньше какой ветки не строить
const limbwood=(k,o,sides,thin)=>()=>{const S=skeleton(k,o),b=new Build(k,o.A),[x,y,,w]=S.trunk[0],foot=[.012,.03,.06].map(z=>[x,y,z*o.A,w]);b.bole([S.trunk[0],...foot,...S.trunk.slice(1)],sides)
  S.N.forEach((n,i)=>{if(i<11)return;const w=S.w(n);if(w<thin)return;b.stem(S.N[n.up].p,n.p,Math.min(w*1.15,S.w(S.N[n.up])),w,w>o.girth*.22?Math.max(4,sides-3):3)});return b.done()}
// листва на концах ветвей: per веток на пучок, size — половина длины ветки с листьями
function canopy(k,o,{per,size,fold,core}){return()=>{
  const S=skeleton(k,o),b=new Build(k,o.A),{puff=.2,tile=0,hang=0,prof,z0,A}=o,hero=core?0:2
  for(const [i,c] of S.tips.entries())for(let j=0;j<per;j++){
    const y=1-(j+.5)/per*1.8,h=Math.sqrt(Math.max(0,1-y*y)),q=j*GOLD+i*1.7,e=V(Math.cos(q)*h,Math.sin(q)*h,y).addScaledVector(c.o,.55).normalize(),p=c.p.clone().addScaledVector(e,puff*b.R(.05,.75)),s=size*b.R(.78,1.2)
    const ao=hero+(hang?b.R(.74,1):1)*Math.min(1,(.22+.50*Math.pow(c.deep,1.6)+.16*(e.dot(c.o)*.5+.5)+.14*e.z)*(.80+.24*c.t)),n=e.clone().multiplyScalar(.55).addScaledVector(c.o,.75).normalize()
    if(hang){const z=b.R(0,3.14),l=s*hang*b.R(.8,1.2);b.spray(p.add(V(0,0,-s*.2)),V(b.R(-.14,.14)+c.o.x*.22*(1-c.t),b.R(-.14,.14)+c.o.y*.22*(1-c.t),-1),V(Math.cos(z),Math.sin(z),.1),n,l,ao,tile,.6,fold)}
    else{const w=V(b.R(-.8,.8),b.R(-.8,.8),.55).addScaledVector(c.o,.5).normalize();e.z-=.18;b.spray(p,e,w,n,s,ao,tile,.92,fold)}
  }
  if(core)b.core([.06,.25,.55,.8,.93].map((t,i)=>[i===4?.03:prof(t)*core,A*z0+A*(1-z0)*t]),7,.32)
  return b.done()
}}
// лиственное дерево: вблизи — скелет, дальше — прежние облачка пучков
const deciduous=(k,o)=>({...broad(k,o),hero:canopy(k,o,{per:o.hero??8,size:o.size*.98,fold:.3,core:o.hang?.3:.34}),near:canopy(k,o,{per:o.near??5,size:o.size*1.2,fold:0,core:o.hang?.34:.48}),hwood:limbwood(k,o,9,o.girth*(o.hang?.12:.07)),wood:limbwood(k,o,6,o.girth*(o.hang?.36:.18)),mwood:limbwood(k,o,4,o.girth*.42),stick:stick(k,o.A,.5,o.girth)})
const boughs=(k,A,z0,w,top,list)=>()=>{const b=new Build(k,A);b.stem(V(0,0,-.1),V(0,0,A*top),w,w*.35,7);for(const [a,r,h0,h1] of list)b.stem(V(0,0,A*h0),V(Math.cos(a)*r,Math.sin(a)*r,A*h1),w*.45,w*.15,4);return b.done()}
// сосна: ярусы веток с кистями хвои, между ними небо и ствол
const PINE={A:3.3,z0:.27,n:46};
function limbs(b,f,n=PINE.n){for(let i=0;i<n;i++){
  const t=(i+.5)/n,a=i*GOLD+b.R(-.35,.35),R=Math.pow(1-t,.72)*(.62+.38*Math.min(1,t*5))*b.R(.62,1.08)+.10,z=PINE.A*(PINE.z0+(1-PINE.z0)*t*.95),rise=b.R(.02,.30)+t*.35;f(a,R,z,rise,t,i)}}
const pine=lod=>()=>{const b=new Build(1,PINE.A),f=FINE[lod];limbs(b,(a,R,z,rise,t)=>{
  const n=Math.max(1,Math.round(16*(.45+R*.7)*f)),s=.140*Math.pow(f,lod==='dot'?-.42:-.38);for(let j=0;j<n;j++){const q=n===1?.68:.36+.66*(j+.5)/n,w=(b.r()-.5)*.62*R,p=V(Math.cos(a)*R*q-Math.sin(a)*w,Math.sin(a)*R*q+Math.cos(a)*w,z+rise*R*q+b.R(-.02,.09)),d=V(Math.cos(a)*.55,Math.sin(a)*.55,1).normalize();b.tuft(p,d,V(Math.cos(a)+b.R(-.5,.5),Math.sin(a)+b.R(-.5,.5),.45).normalize(),s*b.R(.8,1.25),.50+.36*q+.14*t,1,1.25)}},lod==='dot'?15:PINE.n);return b.done()}
const pineWood=()=>{const b=new Build(1,PINE.A);b.stem(V(0,0,-.1),V(.03,.02,PINE.A*.55),.066,.044,7);b.stem(V(.03,.02,PINE.A*.55),V(0,0,PINE.A*.97),.044,.010,5);limbs(b,(a,R,z,rise,t,i)=>{if(i%2===0)b.stem(V(0,0,z),V(Math.cos(a)*R*.66,Math.sin(a)*R*.66,z+rise*R*.66),.020,.006,4)});return b.done()}
// ель: лапы ярусами, концы чуть опущены, внутри тёмный конус
const spruce=(k,A,n)=>lod=>()=>{const b=new Build(k,A),f=FINE[lod],close=lod==='near'||lod==='hero',rows=close?n:lod==='mid'?Math.round(n*.62):lod==='far'?Math.round(n*.36):3
  if(close){   // мутовки: вдоль каждой ветви лапы веером, концы опущены; ветви разной длины, поэтому край рваный
    const hero=lod==='hero',N=hero?25:19;for(let i=0;i<N;i++){const t=(i+.3)/N,R=(Math.pow(1-t,.86)*.97+.03),m=Math.max(5,Math.round((hero?13:11)*(.45+.55*R)));for(let j=0;j<m;j++){
      const a=(j+i*.41)/m*6.2832+b.R(-.16,.16),L=R*b.R(.74,1.08),o=V(Math.cos(a),Math.sin(a),0),s=V(-o.y,o.x,0),z=A*(.05+.93*t)+b.R(-.4,.4)*A/N,drop=.42-.62*t,size=hero?.20:.26,c=Math.max(2,Math.round(L*(hero?6.5:4.2)))
      for(let q=0;q<c;q++){const e=c===1?.35:.18+.72*q/(c-1),side=q===c-1?0:(q%2?1:-1)*b.R(.45,.95),p=o.clone().multiplyScalar(L*e).add(V(0,0,z-drop*L*e*e*.6)),d=o.clone().addScaledVector(s,side).add(V(0,0,-.30-drop*.6-(q%3===1?.5:0))).normalize(),l=size*(.55+.6*R)*b.R(.85,1.2)
        b.spray(p.addScaledVector(d,-.3*l),d,V(b.R(-.6,.6),b.R(-.6,.6),.6).addScaledVector(o,.55).normalize(),V(o.x*.8,o.y*.8,.65).normalize(),l,Math.min(1,.24+.70*Math.pow(e,1.3)+.12*t),2,.95,hero?.3:0)}
    }}
    b.spray(V(0,0,A*.93),V(0,0,1),V(1,0,0),V(0,0,1),A*.035,1,2,.8,0);b.core([[.36,.08*A],[.19,.5*A],[.02,.86*A]],8,.42);return b.done()}
  for(let i=0;i<rows;i++){
  const t=i/rows,R=Math.pow(1-t,.88)*.98+.05,m=Math.max(4,Math.round((lod==='mid'?9:lod==='far'?6:5)*(.4+.6*R))),z=A*(.05+.93*t);for(let j=0;j<m;j++){const a=(j+i*.41)/m*6.2832+b.R(-.12,.12),L=R*b.R(.82,1.06),o=V(Math.cos(a),Math.sin(a),0),d=V(o.x,o.y,(lod==='mid'?-.85:-.45)+.40*t).normalize(),s=V(-o.y,o.x,b.R(-.45,.45)).normalize();b.card(o.clone().multiplyScalar(L*.54).add(V(0,0,z+.10*A/rows)),d.clone().multiplyScalar(L*.52),s.multiplyScalar(Math.max(.10,L*.46)),V(o.x*.85,o.y*.85,.6).normalize(),.55+.45*b.r()*(.6+.4*t),2)}}
  b.core([[lod==='mid'?.46:.56,.055*A],[lod==='mid'?.24:.28,.5*A],[.02,.93*A]],lod==='dot'?3:lod==='far'?4:8,.5);return b.done()}
const tree=(f)=>({hero:f('hero'),near:f('near'),mid:f('mid'),far:f('far'),dot:f('dot')}),egg=(p,q)=>t=>Math.pow(Math.max(0,1-Math.pow(Math.abs(t-p)/(t<p?p*1.25:1-p),2)),q)
// ствол издалека: три грани без веток
const stick=(k,A,top,w)=>()=>{const b=new Build(k,A);b.stem(V(0,0,-.1),V(0,0,A*top),w,w*.5,3);return b.done()}
// порядок — KINDS из forest.js
export const CROWNS=[
  {...tree(spruce(0,3.4,19)),wood:boughs(0,3.4,0,.06,.9,[]),stick:null},
  {...tree(pine),wood:pineWood,stick:stick(1,PINE.A,.9,.066)},
  {...broad(2,{A:4.2,z0:.02,prof:egg(.28,.55),n:60,m:9,size:.22,puff:.20,core:.66,tile:2}),wood:null},
  deciduous(3,{A:2.3,z0:.22,prof:egg(.42,.5),n:46,m:15,size:.18,puff:.24,girth:.085,limbs:165,top:.72}),
  deciduous(4,{A:2.7,z0:.20,prof:egg(.30,.62),n:46,m:15,size:.17,puff:.22,girth:.07,limbs:155,top:.8}),
  deciduous(5,{A:4.6,z0:.10,prof:egg(.38,.42),n:56,m:12,size:.20,puff:.24,core:.6,girth:.11,limbs:190,top:.9}),
  deciduous(6,{A:3.6,z0:.24,prof:egg(.36,.6),n:38,m:7,size:.21,puff:.22,tile:3,hang:1.5,core:.34,girth:.05,limbs:120,top:.92,hero:6,near:3}),
  deciduous(7,{A:2.3,z0:.24,prof:egg(.62,.42),n:42,m:8,size:.21,puff:.24,tile:3,hang:2.0,core:.5,girth:.10,limbs:120,top:.7,hero:6,near:3}),
  deciduous(8,{A:2.0,z0:.18,prof:egg(.45,.5),n:36,m:15,size:.18,puff:.25,girth:.07,limbs:130,top:.7})
]
// простая форма издалека и сердцевина: та же геометрия, но с породой
export function named(g,k,ao=.62){const n=g.attributes.position.count,U=new Float32Array(n*4);for(let i=0;i<n;i++)U.set([-1,0,ao,k+.5],i*4);const o=new T.BufferGeometry();o.setAttribute('position',g.attributes.position);o.setAttribute('normal',g.attributes.normal);o.setAttribute('aP',new T.Float32BufferAttribute(U,4));if(g.index)o.setIndex(g.index);return o}

// ---- цвет пород и коры, sRGB. У ели половина деревьев голубые: второй цвет
const C=a=>a.map(c=>new T.Color(c))
export const uniforms=()=>({uLeafMap:{value:null},uKind:{value:C(['#4b5f45','#5c6a42','#50633f','#5c7340','#647a41','#6a7e49','#728849','#6c824c','#5b703d'])},uBarkC:{value:C(['#5d4c40','#8c7564','#645648','#686058','#6b655c','#77705f','#d6d1c6','#6a5d4c','#66544a'])},uBlue:{value:new T.Color('#6c8078')},
  uLeaf:{value:new T.Vector4(1,1,1,1)},uCut:{value:.5},uCrown:{value:0}})   // uLeaf: разнобой, просвет, глубина, сочность
export const CROWN_VERT=`uniform vec3 uKind[9],uBarkC[9],uBlue;uniform vec4 uLeaf;uniform float uCrown,uReal;varying vec4 vMix;
#ifdef CARD
attribute vec4 aP;varying vec4 vP;
#ifdef WOOD
varying vec4 vT;
#endif
#endif
float hs(float n){return fract(sin(n)*43758.5453);}
// цвет дерева: порода, свой оттенок, верх светлее низа. d — случайное число дерева
void tint(float tone,float d,vec2 at){
  vMix=vec4(0.,0.,0.,tone);if(uCrown<=0.)return;
  float a=hs(d*91.7+dot(at,vec2(.137,.311))),b=hs(d*37.3+dot(at,vec2(.271,.173)));
#ifdef CARD
  int k=int(aP.w);vP=vec4(aP.xy,aP.z>1.5?aP.z-2.:aP.z,fract(fract(aP.w)*61.7));
#ifdef WOOD
  vec3 c=k==1?mix(vec3(.135,.115,.098),uBarkC[1],smoothstep(.10,.45,aP.y)):uBarkC[k];c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,.6)*(.85+.3*a);
#else
  vec3 c=uKind[k];if(k==0&&b>.45)c=uBlue;
#endif
#else
  int k=tone<.78?1:4;vec3 c=k==1?mix(uKind[0],uKind[1],b):mix(uKind[3],uKind[6],b*b);c*=.70;
#endif
#ifndef WOOD
  c*=mix(vec3(1.),vec3(.84+.30*a+.06*b,.87+.10*a+.18*b,.86+.10*a+.20*b),uLeaf.x);float l=dot(c,vec3(.2126,.7152,.0722));c=max(mix(vec3(l),c,uLeaf.w),0.);
#endif
  vMix=mix(vMix,vec4(c,0.),uReal*uCrown);
}
`
// карточки на дальней стороне кроны не видны за сердцевиной: их не рисуем. У сосны сердцевины нет, она просвечивает
export const CROWN_CULL=`
#if defined(CARD)&&!defined(WOOD)
if(aP.x>=0.&&aP.z<1.5&&int(aP.w)!=1){float a=(fract(aP.w)-.02)*6.54498;vec2 e=tR*vec2(cos(a),sin(a));vec3 c=uCam-(modelMatrix*vec4(tA+vec3(0.,0.,tS.z*.5),1.)).xyz;if(dot(e,vec2(c.x,-c.z))<-.30*length(c))gl_Position=vec4(2.,2.,2.,1.);}
#endif
`
export const CROWN_FRAG=`uniform sampler2D uLeafMap;uniform vec4 uLeaf;uniform float uCut;varying vec4 vP;vec4 leafAt;
void leafCut(inout vec4 c){
  bool core=vP.x<0.;leafAt=texture2D(uLeafMap,core?.07+.36*abs(fract(vP.xy*vec2(1.3,3.))*2.-1.):vP.xy);
  if(core){leafAt=vec4(mix(.2,leafAt.r*.8,smoothstep(.2,.7,leafAt.a)),.5,.5,1.);return;}
  vec3 e=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition)));   // карточка, видимая с ребра, растворяется
  float a=(leafAt.a-uCut-.6*(1.-smoothstep(.14,.46,abs(dot(e,normalize(vViewPosition))))))/max(fwidth(leafAt.a),.02)+.5;if(a<=.02)discard;c.a=min(a,1.);
}
void leafColor(inout vec3 c){
  float deep=mix(1.,vP.z,uLeaf.z);c*=deep*(.52+.72*leafAt.r)*(1.+(vP.w-.5)*.42*uLeaf.x);c=mix(c,vec3(.10,.075,.05)*deep,.8*step(0.,vP.x)*smoothstep(.34,.14,leafAt.r));
}
// наклон каждого листа из рисунка: крона дробится на свету, а не светится ровным шаром
void leafTilt(inout vec3 n){
  if(vP.x<0.||fwidth(vP.x)+fwidth(vP.y)>.022)return;vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition);vec2 u=dFdx(vP.xy),v=dFdy(vP.xy);float s=u.x*v.y-u.y*v.x;if(abs(s)<1e-14)return;s=sign(s);
  vec3 p=(a*v.y-b*u.y)*s,q=(b*u.x-a*v.x)*s;vec2 t=leafAt.gb*2.-1.;n=normalize(n+1.1*(t.x*p/max(length(p),1e-9)+t.y*q/max(length(q),1e-9)));
}
`
// лист светится насквозь: против солнца крона ярче и желтее, край света мягкий
export const LEAF_LIGHT=`
void RE_Direct_Leaf(const in IncidentLight l,const in vec3 p,const in vec3 n,const in vec3 v,const in vec3 cn,const in LambertMaterial m,inout ReflectedLight o){
  float d=dot(n,l.direction),thru=saturate(.45-d*.55)*(.30+1.5*pow(saturate(-dot(v,l.direction)),3.))*step(0.,vP.x)*vP.z;
  o.directDiffuse+=l.color*BRDF_Lambert(m.diffuseColor)*(saturate((d+.25)/1.25)+vec3(1.25,1.1,.35)*thru*uLeaf.y);
  if(vP.x>=0.)o.directDiffuse+=l.color*vP.z*.022*pow(saturate(dot(n,normalize(l.direction+v))),14.);   // восковой блеск листа
}
#undef RE_Direct
#define RE_Direct RE_Direct_Leaf
`

// кора: вытянутые вверх гребни и трещины, у берёзы — тёмные чёрточки поперёк. Издалека рисунок гаснет
export const BARK_FRAG=`varying vec4 vP;varying vec4 vT;
float bh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float bn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(bh(i),bh(i+vec3(1,0,0)),f.x),mix(bh(i+vec3(0,1,0)),bh(i+vec3(1,1,0)),f.x),f.y),mix(mix(bh(i+vec3(0,0,1)),bh(i+vec3(1,0,1)),f.x),mix(bh(i+vec3(0,1,1)),bh(i+vec3(1,1,1)),f.x),f.y),f.z);}
void bark(inout vec3 c){
  float near=1.-smoothstep(.012,.05,max(fwidth(vT.x),max(fwidth(vT.y),fwidth(vT.z))));if(near<=0.)return;vec3 p=vT.xyz+20.;float k;
  if(vT.w>5.5&&vT.w<6.5)k=1.-.78*smoothstep(.62,.74,bn(p*vec3(5.,5.,26.)))-.45*smoothstep(.55,.8,bn(p*vec3(3.,3.,2.)))*smoothstep(2.5,.3,vT.z);
  else{float a=1.-abs(bn(p*vec3(19.,19.,3.2)+2.*bn(p*4.))*2.-1.),b=bn(p*vec3(52.,52.,13.));k=mix(1.22,.36,pow(a,2.4))*(.80+.4*b);}
  c*=mix(1.,k,near);
}
`
