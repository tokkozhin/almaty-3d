// Канатная дорога по настоящим опорам: линия, опоры, канат и движущиеся кабины. Данные — ropeways в districts/<район>/district.json:
// a, b — обводные шкивы станций [x, y, высота каната над морем карты], pylons — [x, y, высота каната над землёй, tube|lattice], cabins, speed, colors.
// Без полей ниже по канату едут кабины. every: n — кабина каждая n-я, между ними кресла; chair: мест в кресле; tow: бугели, канат на этой высоте над склоном;
// carpet — лента для новичков; fixed — зажим не отцепляется, скорость всюду одна. Лыжи, бугели с людьми и пассажиры лент видны только в режиме «Снег».
// Опоры и канат стоят в общей картинке карты, кабины едут в слое LIFE поверх неё (life/plate.js). Место кабины зависит только от времени.
import * as T from 'three'
import {LIFE} from './life/draw.js'
const G=9.8,CAT=17000   // провис пролёта l: l² / CAT, на 500 м около 15 м
// ---- линия: где канат на расстоянии s от станции a
export function line(R,gz){
  const {a,b,gauge:w=2.8}=R,L=Math.hypot(b[0]-a[0],b[1]-a[1]),d=[(b[0]-a[0])/L,(b[1]-a[1])/L],n=[-d[1],d[0]],at=(s,o=0)=>[a[0]+d[0]*s+n[0]*o,a[1]+d[1]*s+n[1]*o]
  // бугель и лента идут вдоль склона, опоры бугеля — простые столбы через 60 м
  const hug=R.tow||R.carpet?s=>gz(...at(s))+(R.tow||.32):null,posts=R.tow?Array.from({length:Math.round(L/60)-1},(_,i)=>[...at(L*(i+1)/Math.round(L/60)),R.tow,'post']):R.pylons;if(hug){a[2]=hug(0);b[2]=hug(L)}
  const P=posts.map(([x,y,h,kind])=>{const s=(x-a[0])*d[0]+(y-a[1])*d[1],q=at(s),g=gz(...q);return{s,g,z:g+h,h,kind}}),S=[{s:0,z:a[2]},...P,{s:L,z:b[2]}]
  const z=hug?s=>hug(Math.min(L,Math.max(0,s))):s=>{let i=1;while(i<S.length-1&&S[i].s<s)i++;const p=S[i-1],q=S[i],l=q.s-p.s,t=Math.min(1,Math.max(0,(s-p.s)/l));return p.z+(q.z-p.z)*t-4*t*(1-t)*l*l/CAT}
  // круг кабины: вверх по одной ветви, вокруг шкива, вниз по другой. У станций кабина отцепляется и идёт шагом
  const arc=Math.PI*w,all=2*(L+arc),v=R.speed,slow=.55,near=u=>{if(R.fixed)return v;const k=u<L?Math.min(u,L-u):u<L+arc?0:u<2*L+arc?Math.min(u-L-arc,2*L+arc-u):0;return Math.min(v,Math.sqrt(slow*slow+2*.5*Math.max(0,k-4)))}
  const N=4096,time=new Float64Array(N+1);for(let i=0;i<N;i++)time[i+1]=time[i]+all/N/near((i+.5)*all/N);const lap=time[N]
  function cabin(t){   // → [x, y, z каната, направление, скорость]
    t=((t%lap)+lap)%lap;let lo=0,hi=N;while(hi-lo>1){const m=lo+hi>>1;time[m]<=t?lo=m:hi=m}const u=(lo+(t-time[lo])/(time[hi]-time[lo]))*all/N,yaw=Math.atan2(d[1],d[0])
    if(u<L)return[...at(u,-w),z(u),yaw,near(u),true,hug?Math.atan2(hug(Math.min(L,u+2))-hug(Math.max(0,u-2)),4):0];if(u<L+arc){const f=(u-L)/w-Math.PI/2;return[...at(L+Math.cos(f)*w,Math.sin(f)*w),b[2],yaw+f+Math.PI/2,near(u),false,0]}
    if(u<2*L+arc){const s=2*L+arc-u;return[...at(s,w),z(s),yaw+Math.PI,near(u),false,hug?-Math.atan2(hug(Math.min(L,s+2))-hug(Math.max(0,s-2)),4):0]}const f=(u-2*L-arc)/w+Math.PI/2;return[...at(Math.cos(f)*w,Math.sin(f)*w),a[2],yaw+f+Math.PI/2,near(u),false,0]
  }
  return{L,d,n,at,z,P,w,lap,cabin,yaw:Math.atan2(d[1],d[0])}
}
// ---- сборка неподвижного: балки, трубы и ролики между точками пространства
function kit(){
  const P=[],Q=[],sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],add=(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>{const l=Math.hypot(...a)||1;return a.map(v=>v/l)}
  const tri=(a,b,c,n)=>{P.push(...a,...b,...c);for(let i=0;i<3;i++)Q.push(...n)},quad=(a,b,c,d)=>{const n=unit(cross(sub(b,a),sub(c,a)));tri(a,b,c,n);tri(a,c,d,n)}
  const axes=(p,q)=>{const t=unit(sub(q,p)),u=unit(cross(Math.abs(t[2])>.95?[1,0,0]:[0,0,1],t));return[t,u,cross(t,u)]}
  const beam=(p,q,w=.2,h=w)=>{const [,u,v]=axes(p,q),R=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>add(u.map(x=>x*a*w/2),v,b*h/2)),A=R.map(r=>add(p,r)),B=R.map(r=>add(q,r));for(let i=0;i<4;i++){const j=(i+1)%4;quad(A[i],A[j],B[j],B[i])}quad(A[3],A[2],A[1],A[0]);quad(...B)}
  const tube=(p,q,r0,r1=r0,n=14)=>{const [,u,v]=axes(p,q),c=k=>Math.cos(k*2*Math.PI/n),s=k=>Math.sin(k*2*Math.PI/n),o=k=>add(u.map(x=>x*c(k)),v,s(k));for(let k=0;k<n;k++){const a=o(k),b=o(k+1),A=add(p,a,r0),B=add(p,b,r0),C=add(q,b,r1),D=add(q,a,r1);P.push(...A,...B,...C,...A,...C,...D);Q.push(...a,...b,...b,...a,...b,...a);tri(q,D,C,axes(p,q)[0]);tri(p,B,A,axes(q,p)[0])}}
  return{P,Q,beam,tube,quad}
}
function pylon(K,R,p,slope){
  const {beam,tube}=K,o=(u,v,z)=>[...R.at(p.s+u,v),z],top=p.z
  if(p.kind==='post'){tube(o(0,0,p.g-1),o(0,0,top+.35),.17,.13,10);beam(o(0,-R.w-.2,top+.2),o(0,R.w+.2,top+.2),.14,.18);for(const v of[-R.w,R.w])tube(o(0,v-.06,top-.16),o(0,v+.06,top-.16),.2,.2,12);return}
  const arm=top-1.15,c=(u,v,z)=>o(u,v,arm+(z-arm)+u*slope)   // балансиры наклонены вдоль каната
  if(p.kind==='lattice'){
    const b0=4.3,b1=.85,z0=p.g-2,zt=arm,h=zt-z0,half=z=>b0+(b1-b0)*Math.min(1,(z-z0)/h)**.8,Z=[0];for(let q=.17;Z.at(-1)<1&&Z.length<12;q*=.9)Z.push(Math.min(1,Z.at(-1)+Math.max(.07,q)));if(Z.at(-1)<1)Z.push(1)
    const S=[[-1,-1],[1,-1],[1,1],[-1,1]];for(let i=0;i<Z.length-1;i++){const a=z0+Z[i]*h,b=z0+Z[i+1]*h,ha=half(a),hb=half(b);for(let k=0;k<4;k++){const [x,y]=S[k],[X,Y]=S[(k+1)%4];beam(o(x*ha,y*ha,a),o(x*hb,y*hb,b),.26);beam(o(x*ha,y*ha,a),o(X*hb,Y*hb,b),.13);beam(o(X*ha,Y*ha,a),o(x*hb,y*hb,b),.13);beam(o(x*hb,y*hb,b),o(X*hb,Y*hb,b),.13)}}
    for(const [x,y] of S)beam(o(x*b0,y*b0,p.g-2.5),o(x*b0,y*b0,p.g+.5),1.3)
  }else{
    tube(o(0,0,p.g-2.5),o(0,0,p.g+.45),1.15,1.15,12);tube(o(0,0,p.g),o(0,0,arm+.25),.58,.44,20);for(let z=p.g+7;z<arm-2;z+=8)tube(o(0,0,z-.08),o(0,0,z+.08),.66,.66,20)
    for(const v of[-.2,.2])beam(o(-.78,v,p.g+2.2),o(-.62,v,arm+.9),.05);for(let z=p.g+2.4;z<arm+.8;z+=.42){const u=-.78+.16*(z-p.g)/p.h;beam(o(u,-.2,z),o(u,.2,z),.035)}
  }
  beam(o(0,-R.w-.75,arm),o(0,R.w+.75,arm),.42,.5)                                           // траверса
  for(const v of[-1,1]){beam(o(0,v*.5,arm+.2),o(0,v*1.15,top+1.7),.16);beam(o(0,v*1.15,top+1.7),o(0,v*(R.w+.5),top+1.95),.2,.26)}   // рама для подъёма каната при осмотре
  beam(o(0,-1.15,top+1.7),o(0,1.15,top+1.7),.18)
  const n=p.h>15&&p.kind!=='lattice'?8:10,half=n*.31
  for(const s of[-1,1]){const v=s*R.w,w=v+s*.34
    beam(c(-half,w,top-.52),c(half,w,top-.52),.12,.34);beam(c(-half*.55,w,top-.8),c(half*.55,w,top-.8),.16,.3);beam(o(0,w,arm),c(0,w,top-.6),.3)
    for(let i=0;i<n;i++){const u=(i-(n-1)/2)*.62,q=c(u,v,top-.33);tube([...R.at(p.s+u,v-.06),q[2]],[...R.at(p.s+u,v+.06),q[2]],.27,.27,16);beam([...R.at(p.s+u,v),q[2]],[...R.at(p.s+u,w),q[2]],.08)}
    const f=v-s*.72;beam(c(-half,f,arm-.1),c(half,f,arm-.1),.55,.05)                           // мостик с перилами
    for(const z of[.55,1.05])beam(c(-half,f-s*.27,arm+z),c(half,f-s*.27,arm+z),.045);for(let i=0;i<=5;i++){const u=-half+2*half*i/5;beam(c(u,f-s*.27,arm-.1),c(u,f-s*.27,arm+1.05),.045)}
  }
}
// лента: полотно, борта и перила вдоль стороны
function carpet(K,R){
  const {beam}=K,k=Math.ceil(R.L/6),o=(s,v,h)=>[...R.at(s,v),R.z(s)-.32+h]
  for(let i=0;i<k;i++){const a=R.L*i/k,b=R.L*(i+1)/k;beam(o(a,0,.17),o(b,0,.17),.75,.24);for(const v of[-.62,.62])beam(o(a,v,.14),o(b,v,.14),.42,.36);beam(o(a,.95,.95),o(b,.95,.95),.05);beam(o(a,.95,-.3),o(a,.95,.95),.06)}
  for(const s of[-1.2,R.L+1.2])beam([...R.at(s-1.1),R.z(s)-.1],[...R.at(s+1.1),R.z(s)-.1],1.9,.7)
}
export function structure(R){
  const K=kit(),{L,P,z,at,w}=R,S=[0,...P.map(p=>p.s),L];if(R.carpet)carpet(K,R);else{for(const p of P)pylon(K,R,p,Math.max(-.45,Math.min(.45,(z(p.s+4)-z(p.s-4))/8)))
  for(let i=0;i<S.length-1;i++){const l=S[i+1]-S[i],k=Math.max(3,Math.ceil(l/16));for(let j=0;j<k;j++){const s0=S[i]+l*j/k,s1=S[i]+l*(j+1)/k;for(const v of[-w,w])K.beam([...at(s0,v),z(s0)],[...at(s1,v),z(s1)],.065)
    if(!R.tow&&i&&i<S.length-2){const h=s=>z(s)+1.75;K.beam([...at(s0),h(s0)],[...at(s1),h(s1)],.05)}}}}   // кабель связи по верху опор
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(K.P),3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(K.Q),3));g.computeBoundingSphere();return g
}
// ---- кабина: x — по ходу, y — вбок, z = 0 на канате. Вид: краска, 1 стекло… (KIND). Размеры 8-местной кабины, пропорции по фотографиям
const Z0=-4.55,ZW=-3.55,ZR=-2.28,KIND={paint:0,dark:1,steel:2,solar:3,seat:4,lamp:5,man:6,floor:7,ski:8}
function cabinGeometry(){
  const P=[],N=[],K=[],W={P:[],N:[],K:[]},A=z=>z<ZW?.86+.2*(z-Z0)/(ZW-Z0):1.06-.26*((z-ZW)/(ZR-ZW))**1.25,B=z=>A(z)*.93   // полудлина и полуширина на высоте z: шире всего у пояса
  const face=(k,a,b,c,d,out=[P,N,K])=>{const u=b.map((v,i)=>v-a[i]),w=c.map((v,i)=>v-a[i]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],l=Math.hypot(...n)||1;for(const p of[a,b,c,a,c,d]){out[0].push(...p);out[1].push(n[0]/l,n[1]/l,n[2]/l);out[2].push(k)}}
  const box=(k,x0,x1,y0,y1,z0,z1)=>{const v=(i,j,l)=>[i?x1:x0,j?y1:y0,l?z1:z0];face(k,v(0,0,1),v(1,0,1),v(1,1,1),v(0,1,1));face(k,v(0,1,0),v(1,1,0),v(1,0,0),v(0,0,0));face(k,v(0,0,0),v(1,0,0),v(1,0,1),v(0,0,1));face(k,v(1,1,0),v(0,1,0),v(0,1,1),v(1,1,1));face(k,v(1,0,0),v(1,1,0),v(1,1,1),v(1,0,1));face(k,v(0,1,0),v(0,0,0),v(0,0,1),v(0,1,1))}
  // точка на стенке s (0 перед, 1 левая, 2 зад, 3 правая): u — −1…1 поперёк, o — наружу
  const at=(s,u,z,o=0)=>{const a=A(z)+o,b=B(z)+o,e=u*(1-.09);return s===0?[a,b*e,z]:s===1?[-a*e,b,z]:s===2?[-a,-b*e,z]:[a*e,-b,z]}
  const plate=(k,s,u0,u1,z0,z1,o=0,out)=>face(k,at(s,u0,z0,o),at(s,u1,z0,o),at(s,u1,z1,o),at(s,u0,z1,o),out),glass=[W.P,W.N,W.K]
  // накладка с толщиной: рамы, жалюзи, створки
  const strip=(k,s,u0,u1,z0,z1,o)=>{plate(k,s,u0,u1,z0,z1,o);const p=(u,z,q)=>at(s,u,z,q);face(k,p(u0,z1,o),p(u1,z1,o),p(u1,z1,0),p(u0,z1,0));face(k,p(u0,z0,0),p(u1,z0,0),p(u1,z0,o),p(u0,z0,o));face(k,p(u0,z0,0),p(u0,z0,o),p(u0,z1,o),p(u0,z1,0));face(k,p(u1,z0,o),p(u1,z0,0),p(u1,z1,0),p(u1,z1,o))}
  const {paint,dark,steel,solar,seat,lamp,man,floor}=KIND,LV=[Z0,-4.2,-3.88,ZW,-3.1,-2.7,ZR]
  for(let s=0;s<4;s++){
    const t=(s+1)%4;for(let i=0;i<LV.length-1;i++){const a=LV[i],b=LV[i+1];face(paint,at(s,1,a),at(t,-1,a),at(t,-1,b),at(s,1,b));for(const q of[-1,1])strip(paint,s,q<0?-1:.86,q<0?-.86:1,a,b,.035)}   // скошенный угол и стойки рамы
    strip(paint,s,-.86,.86,ZR-.13,ZR,.035);const door=s===1
    if(!door){for(let i=0;i<4;i++){const z=Z0+.05+i*.155;plate(paint,s,-.86,.86,i?z:Z0,i<3?z+.155:Z0+.75);strip(paint,s,-.82,.82,z+.035,z+.12,.045)}strip(paint,s,-.86,.86,Z0+.67,Z0+.74,.03)   // низ с жалюзи
      strip(dark,s,-.86,.86,-3.17,-3.13,.02);for(const [a,b] of[[Z0+.74,ZW],[ZW,-3.1],[-3.1,-2.7],[-2.7,ZR-.13]])plate(1,s,-.86,.86,a,b,-.02,glass);strip(dark,s,-.7,.7,-2.62,-2.45,.012)}
    else{for(const q of[-1,1]){const u=v=>q<0?-.86+.86*v:.86*v;for(let i=0;i<LV.length-1;i++){const a=Math.max(LV[i],Z0+.05),b=Math.min(LV[i+1],ZR-.13);for(const [m,n] of[[0,.1],[.46,.56],[.9,1]])strip(paint,s,u(m),u(n),a,b,.055);if(a>-4.3)for(const [m,n] of[[.1,.46],[.56,.9]])plate(1,s,u(m),u(n),a,b,.01,glass);else plate(paint,s,u(.1),u(.9),a,b,.03)}}}
    face(dark,at(s,1,ZW-.13,.05),at(t,-1,ZW-.13,.05),at(t,-1,ZW+.13,.05),at(s,1,ZW+.13,.05))   // резиновый отбойник на углу
    for(const q of[-1,1])strip(dark,s,q<0?-1.06:.9,q<0?-.9:1.06,ZW-.12,ZW+.12,.1)
  }
  const r=A(ZR),q=B(ZR);box(paint,-r,r,-q,q,ZR,ZR+.07);box(dark,-r*.86,r*.86,-q*.86,q*.86,ZR+.07,ZR+.14);box(dark,-A(Z0)-.05,A(Z0)+.05,-B(Z0)-.05,B(Z0)+.05,Z0-.07,Z0);box(floor,-.84,.84,-.78,.78,Z0,Z0+.06)
  for(const s of[-1,1]){box(steel,-.7,.7,s*.62-.03,s*.62+.03,ZR+.14,ZR+.24);box(steel,s*.6-.03,s*.6+.03,-.62,.62,ZR+.16,ZR+.22)}
  {const x0=.16,x1=.78,y=.5,a=ZR+.2,b=ZR+.42;face(solar,[x1,-y,a],[x1,y,a],[x0,y,b],[x0,-y,b]);face(dark,[x0,-y,b-.03],[x0,y,b-.03],[x1,y,a-.03],[x1,-y,a-.03]);box(steel,x0-.03,x0+.02,-y,y,ZR+.14,b)}   // солнечная панель
  // скамьи вдоль хода не ставят: два ряда лицом друг к другу, над ними — светильник по периметру потолка
  for(const s of[-1,1]){box(seat,s*.64-.2,s*.64+.2,-.74,.7,-4.1,-4.03);box(seat,s*.86-.03,s*.86+.03,-.74,.7,-4,-3.5);box(steel,s*.62-.12,s*.62+.12,-.6,.55,Z0+.05,-4.1);box(lamp,-.66,.66,s*.6-.03,s*.6+.03,ZR-.05,ZR-.02)}
  box(lamp,-A(Z0)*.8,A(Z0)*.8,-.025,.025,Z0-.09,Z0-.07)
  // пассажиры: голова, волосы, торс, руки и ноги из гладких овалов; второе число вида — кто это
  const blob=(k,x,y,z,a,b,c,n=10,m=7)=>{const q=(i,j)=>{const u=i/n*Math.PI*2,v=j/m*Math.PI-Math.PI/2,e=[Math.cos(u)*Math.cos(v),Math.sin(u)*Math.cos(v),Math.sin(v)],w=[e[0]/a,e[1]/b,e[2]/c],l=Math.hypot(...w);return[[x+e[0]*a,y+e[1]*b,z+e[2]*c],w.map(t=>t/l)]};for(let i=0;i<n;i++)for(let j=0;j<m;j++)for(const [g,h] of[[i,j],[i+1,j],[i+1,j+1],[i,j],[i+1,j+1],[i,j+1]]){const [p,o]=q(g,h);P.push(...p);N.push(...o);K.push(k)}}
  ;[[-1,-.42],[-1,.2],[1,-.1],[1,.45]].forEach(([s,y],i)=>{const x=s*.68,t=man+.1*i+.01,skin=man+.45,hair=man+.55+.1*(i%2);blob(t,x,y,-3.72,.13,.2,.34);blob(skin,x-s*.02,y,-3.27,.095,.08,.115);blob(hair,x+s*.015,y,-3.235,.105,.09,.105)
    for(const q of[-1,1]){blob(t,x-s*.1,y+q*.19,-3.78,.16,.055,.075);blob(man+.75,x-s*.2,y+q*.085,-3.96,.25,.075,.075);blob(man+.75,x-s*.42,y+q*.085,-4.2,.06,.06,.26)}})
  // подвес: изогнутая труба от крыши к зажиму, пружины и ролики зажима
  const arm=[[0,0,ZR+.14],[0,0,ZR+.5],[-.12,.0,ZR+.6],[-.36,0,ZR+.74],[-.48,0,ZR+1.0],[-.47,0,ZR+1.35],[-.3,0,ZR+1.75],[-.12,0,ZR+2.],[-.03,0,-.12]],ring=(p,h)=>[[-h,-h],[h,-h],[h,h],[-h,h]].map(([a,b])=>[p[0]+a,p[1]+b,p[2]])
  for(let i=0;i<arm.length-1;i++){const a=ring(arm[i],i?.075:.13),b=ring(arm[i+1],.07);for(let j=0;j<4;j++){const k=(j+1)%4;face(steel,a[j],a[k],b[k],b[j])}}
  box(dark,-.34,.34,-.07,.07,ZR+.14,ZR+.36);box(steel,-.36,.36,-.06,.06,-.16,-.05);box(dark,-.42,-.18,-.12,.12,-.02,.14);box(dark,.18,.42,-.12,.12,-.02,.14);box(steel,-.2,.2,-.05,.05,.03,.12)
  const geo=(p,n,k)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('aK',new T.Float32BufferAttribute(k,1));return g}
  return[geo(P,N,K),geo(W.P,W.N,W.K)]
}
// ---- кресло, бугель и стоящий лыжник: собираются из тех же брусков и овалов
export function shapes(){
  const P=[],N=[],K=[],put=(k,p,n)=>{P.push(...p);N.push(...n);K.push(k)}
  const box=(k,x0,x1,y0,y1,z0,z1,tilt=0)=>{const X=(x0+x1)/2,Z=(z0+z1)/2,c=Math.cos(tilt),s=Math.sin(tilt),r=(x,z)=>[x*c-z*s,x*s+z*c]
    for(const [a,n] of[[[[0,0,1],[1,0,1],[1,1,1],[0,1,1]],[0,0,1]],[[[0,1,0],[1,1,0],[1,0,0],[0,0,0]],[0,0,-1]],[[[0,0,0],[1,0,0],[1,0,1],[0,0,1]],[0,-1,0]],[[[1,1,0],[0,1,0],[0,1,1],[1,1,1]],[0,1,0]],[[[1,0,0],[1,1,0],[1,1,1],[1,0,1]],[1,0,0]],[[[0,1,0],[0,0,0],[0,0,1],[0,1,1]],[-1,0,0]]]){
      const q=a.map(([i,j,l])=>{const [x,z]=r((i?x1:x0)-X,(l?z1:z0)-Z);return[X+x,j?y1:y0,Z+z]}),[nx,nz]=r(n[0],n[2]);for(const i of[0,1,2,0,2,3])put(k,q[i],[nx,n[1],nz])}}
  const blob=(k,x,y,z,a,b,c,tilt=0,n=8,m=6)=>{const ct=Math.cos(tilt),st=Math.sin(tilt),q=(i,j)=>{const u=i/n*Math.PI*2,v=j/m*Math.PI-Math.PI/2,e=[Math.cos(u)*Math.cos(v),Math.sin(u)*Math.cos(v),Math.sin(v)],w=[e[0]/a,e[1]/b,e[2]/c],l=Math.hypot(...w),X=e[0]*a,Z=e[2]*c,NX=w[0]/l,NZ=w[2]/l;return[[x+X*ct-Z*st,y+e[1]*b,z+X*st+Z*ct],[NX*ct-NZ*st,w[1]/l,NX*st+NZ*ct]]}
    for(let i=0;i<n;i++)for(let j=0;j<m;j++)for(const [g,h] of[[i,j],[i+1,j],[i+1,j+1],[i,j],[i+1,j+1],[i,j+1]])put(k,...q(g,h))}
  const geo=()=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('aK',new T.Float32BufferAttribute(K,1));return g}
  return{P,N,K,box,blob,geo}
}
const DRESS=[[.01,.75],[.21,.75],[.31,.1],[.11,.75],[.75,.31]].map(([a,b])=>[6+a,6+b])   // куртка и брюки
// стоящий лыжник: подошвы в точке (x, y, z), смотрит вдоль +x. crouch — присед на спуске, paint — куртка цвета экземпляра
export function skier(o,x,y,z,i=0,crouch=0,paint=false){
  const {box,blob}=o,[jac,pan]=DRESS[i%DRESS.length],J=paint?0:jac,d=crouch
  for(const s of[-1,1]){box(8,x-.75,x+.85,y+s*.13-.045,y+s*.13+.045,z,z+.03);box(8,x+.84,x+1.,y+s*.13-.045,y+s*.13+.045,z+.02,z+.05,.35);box(1,x-.16,x+.16,y+s*.13-.055,y+s*.13+.055,z+.03,z+.3)
    blob(pan,x+.03+d*.16,y+s*.12,z+.42-d*.02,.085,.08,.24,-.15-d*.5);blob(pan,x+.02+d*.05,y+s*.11,z+.78-d*.2,.11,.1,.26,.1+d*.75)
    blob(J,x+.02+d*.18,y+s*.27,z+1.2-d*.3,.065,.065,.24,d*.5);blob(1,x+.22+d*.22,y+s*.29,z+1.02-d*.28,.13,.06,.06,-.2);box(8,x+.3+d*.1-.55,x+.3+d*.1+.55,y+s*.31-.012,y+s*.31+.012,z+.52-d*.02,z+.545-d*.02,1.25-d*.55)}
  blob(J,x+.0+d*.18,y,z+1.2-d*.27,.16,.22,.36,-d*.7);blob(6.45,x+.06+d*.42,y,z+1.62-d*.42,.095,.08,.11);blob(i%2?1:6.31,x+.03+d*.41,y,z+1.68-d*.42,.125,.11,.115);box(1,x+.12+d*.42,x+.165+d*.42,y-.07,y+.07,z+1.6-d*.42,z+1.68-d*.42)
}
function chairGeometry(seats,full){
  const o=shapes(),{box,blob}=o,w=seats*.25+.06,Z=-3.35   // высота сиденья от каната
  box(2,-.2,.2,-.06,.06,-.12,.12);box(2,-.045,.045,-.045,.045,-1.55,-.05);box(2,-.26,-.17,-.045,.045,-2.3,-1.5,0);box(2,-.25,.03,-.04,.04,-1.58,-1.49);box(0,-.27,-.17,-w,w,-2.36,-2.26)
  for(const s of[-1,1]){box(0,-.26,-.19,s*w-.035,s*w+.035,Z-.02,-2.3);box(0,-.26,.42,s*w-.03,s*w+.03,Z+.24,Z+.3);box(0,-.24,.44,s*w-.03,s*w+.03,Z-.1,Z-.04)}
  for(let i=0;i<seats;i++){const y=(i-(seats-1)/2)*.5;box(1,-.2,.3,y-.23,y+.23,Z-.04,Z+.05,.06);box(1,-.3,-.22,y-.23,y+.23,Z+.05,Z+.62,.12)}
  box(2,.42,.47,-w,w,Z+.3,Z+.35);box(2,.5,.56,-w,w,Z-.62,Z-.57);for(const y of seats>2?[-.5,.5]:[0])box(2,.42,.55,y-.02,y+.02,Z-.6,Z+.33)   // скоба и подножка
  if(full)for(let i=0;i<seats;i++){if(seats>2&&i===full%4)continue;const y=(i-(seats-1)/2)*.5,[a,b]=DRESS[(i+full)%5]
    blob(a,-.04,y,Z+.36,.14,.2,.33,-.08);blob(6.45,.02,y,Z+.76,.095,.08,.11);blob(i%2?1:6.31,-.01,y,Z+.82,.125,.11,.115)
    for(const s of[-1,1]){blob(b,.2,y+s*.1,Z+.12,.26,.08,.085);blob(b,.44,y+s*.1,Z-.15,.075,.07,.26);blob(a,.12,y+s*.2,Z+.35,.19,.055,.06,-.3);box(1,.33,.6,y+s*.1-.05,y+s*.1+.05,Z-.52,Z-.36);box(8,-.25,1.25,y+s*.1-.045,y+s*.1+.045,Z-.55,Z-.52,.06)}}
  return o.geo()
}
function towGeometry(h,full){
  const o=shapes(),{box}=o;box(2,-.12,.12,-.04,.04,-.1,.1);box(1,-.1,.1,-.1,.1,-.5,-.1)
  if(full){box(1,-.02,.02,-.02,.02,-h+.9,-.4);box(0,-.05,.03,-.42,.42,-h+.86,-h+.92);skier(o,.18,-.28,-h,full);if(full>1)skier(o,.18,.28,-h,full+2)}
  else{box(1,-.02,.02,-.02,.02,-2.1,-.4);box(0,-.05,.03,-.42,.42,-2.14,-2.08)}
  return o.geo()
}
const riderGeometry=i=>{const o=shapes();skier(o,0,0,0,i);return o.geo()}
export function makeRopeway(city,list,mat){
  const {gz,uni,DITHER}=city,root=new T.Group(),own={uA:{value:0},uNight:{value:0}},lines=list.map(R=>{R={...R,a:[...R.a],b:[...R.b]};return{...R,...line(R,gz)}});root.name='ropeway'
  const still=lines.map(R=>{const m=new T.Mesh(structure(R),mat);m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;return m})
  const shade=glass=>{const m=new T.MeshLambertMaterial(glass?{transparent:true,depthWrite:false}:{});m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uReal:uni.uReal,uHue:uni.uHue,uSnow:uni.uSnow,...own})
    s.vertexShader='attribute float aK;varying float vK;varying vec3 vD,vN3,vL;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvK=aK;vL=position;vD=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;vN3=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*normal);')
    s.fragmentShader=DITHER+'uniform float uReal,uHue,uA,uNight;uniform vec4 uSnow;varying float vK;varying vec3 vD,vN3,vL;\n'+s.fragmentShader.replace('#include <color_fragment>',`if(uA<.999&&dither()>=uA)discard;
vec3 body=vColor.rgb;int k=vK>5.9&&vK<6.95?6:int(vK+.5);if(k==8&&uSnow.x<.5)discard;float who=fract(vK);vec3 c=${glass?'vec3(.018,.022,.026)':`k==0?body:k==1?vec3(.022,.023,.025):k==2?vec3(.23,.24,.25):k==3?vec3(.016,.026,.075):k==4?vec3(.26,.13,.055):k==5?vec3(.8):k==6?(who<.09?vec3(.05,.10,.22):who<.19?vec3(.42,.40,.36):who<.29?vec3(.30,.05,.06):who<.39?vec3(.04,.12,.09):who<.5?vec3(.55,.33,.22):who<.6?vec3(.02,.015,.012):who<.7?vec3(.07,.035,.018):vec3(.03,.04,.07)):k==8?vec3(.42,.05,.04):vec3(.09)`};
${glass?'':'if(k==3){vec2 q=abs(fract(vL.xy*vec2(6.4,6.))-.5);c=mix(c,vec3(.3),step(.46,max(q.x,q.y))*.5);}'}
float lum=dot(c,vec3(.2126,.7152,.0722));diffuseColor.rgb=mix(mix(vec3(.34+.5*sqrt(lum)),mix(vec3(lum),c,.8)*.72+.14,uHue),c,uReal);`)
      .replace('#include <opaque_fragment>',`{vec3 v=normalize(cameraPosition-vD),n=normalize(vN3);float f=pow(1.-clamp(abs(dot(n,v)),0.,1.),5.);vec3 r=reflect(-v,n);
#if NUM_HEMI_LIGHTS>0
vec3 sky=mix(hemisphereLights[0].groundColor*.08,hemisphereLights[0].skyColor*.3183,smoothstep(-.1,.35,r.y));
#else
vec3 sky=vec3(.4);
#endif
${glass?'float w=.10+.75*f;outgoingLight=outgoingLight*.6+sky*w;diffuseColor.a=mix(.70,.96,f)*mix(1.,.55,uNight*uReal);outgoingLight+=uNight*uReal*vec3(1.,.70,.38)*.10*smoothstep(-4.5,-2.4,vL.z);'
      :'outgoingLight+=sky*(k==0?.05+.45*f:k==3?.12+.6*f:.02+.2*f);bool in1=k==4||k==6||k==7;outgoingLight+=uNight*uReal*(k==5?vec3(2.6,2.05,1.35):in1?diffuseColor.rgb*vec3(1.,.80,.56)*.62*smoothstep(-5.2,-2.6,vL.z):k==0?diffuseColor.rgb*.09:vec3(0.));'}
#if NUM_DIR_LIGHTS>0
{vec3 L=inverseTransformDirection(directionalLights[0].direction,viewMatrix),h=normalize(L+v);outgoingLight+=directionalLights[0].color*pow(max(dot(n,h),0.),${glass?'700.)*1.6':'160.)*.35'}*step(0.,dot(n,L))*mix(.4,1.,uReal);}
#endif
}
#include <opaque_fragment>`)};m.customProgramCacheKey=()=>'cabin'+glass;return m}
  // виды подвижного: cabin — кузов и стёкла; остальное — одна сетка. у кресел и бугелей есть гружёные и пустые
  const [body,panes]=cabinGeometry(),SH=new Map([['cabin',[body,panes]]]),form=id=>{if(!SH.has(id)){const [k,n,f]=id.split(' ');SH.set(id,[k==='chair'?chairGeometry(+n,+f):k==='tow'?towGeometry(+n,+f):riderGeometry(+n)])}return SH.get(id)}
  const kinds=R=>R.carpet?['rider 0','rider 1','rider 3']:R.tow?[0,1,2].map(f=>`tow ${R.tow} ${f}`):R.chair||R.every?[0,1,2,3].map(f=>`chair ${R.chair||4} ${f}`):[]
  const pick=(R,j,up,snow)=>{if(R.carpet)return up&&snow&&j*7%5<3?`rider ${[0,1,3][j%3]}`:null;if(R.tow)return`tow ${R.tow} ${up&&snow&&j%4?1+j%2:0}`;if(R.every&&j%R.every===0||!R.every&&!R.chair)return'cabin';return`chair ${R.chair||4} ${up&&j*5%7<4?1+j%3:0}`}
  const mats=[shade(false),shade(true)],M=new T.Matrix4(),E=new T.Euler(0,0,0,'ZYX'),Qn=new T.Quaternion(),V=new T.Vector3(),one=new T.Vector3(1,1,1),col=new T.Color()
  const sets=lines.map(R=>new Map([...(R.chair||R.tow||R.carpet?[]:['cabin']),...kinds(R)].map(id=>[id,form(id).map((g,i)=>{const m=new T.InstancedMesh(g,mats[i],R.cabins);m.frustumCulled=false;m.renderOrder=i?4:3;m.receiveShadow=!i;m.layers.set(LIFE);const c=R.colors;for(let j=0;j<R.cabins;j++)m.setColorAt(j,col.set(c[j%c.length]));root.add(m);return m})])))
  // огонёк кабины издали: сама кабина уже меньше точки, а свет виден
  let busy=false
  return{root,still,lines,skin:mats[0],geometry:[body,panes],
    // part — доля показа слоя, px(x,y,z,размер) — размер на экране или 0. Возвращает true, если кабины видны и едут
    paint(t,part,night,px){own.uA.value=part;own.uNight.value=night;busy=false;root.visible=part>0;if(!root.visible)return false
      const snow=uni.uSnow.value.x>.5;lines.forEach((R,i)=>{const N=new Map([...sets[i].keys()].map(k=>[k,0]));let any=false;for(let j=0;j<R.cabins;j++){const c=R.cabin((R.tow&&!snow?0:t)+R.lap*j/R.cabins),id=pick(R,j,c[5],snow);if(!id)continue;const p=px(c[0],c[1],c[2]-3,4.5,9);if(p<(id==='cabin'?2.2:3.4))continue
        const sway=.018*Math.sin(t*1.7+j*2.1)*Math.min(1,c[4]/2),roll=.012*Math.sin(t*1.3+j*3.7);E.set(R.tow||R.carpet?0:roll,R.tow||R.carpet?-c[6]:sway,c[3]);Qn.setFromEuler(E);M.compose(V.set(c[0],c[1],c[2]),Qn,one);const k=R.colors[(R.every?j/R.every|0:j)%R.colors.length],n=N.get(id);for(const m of sets[i].get(id)){m.setMatrixAt(n,M);m.setColorAt(n,col.set(k))}N.set(id,n+1);any=true}
        for(const [id,L] of sets[i]){const n=N.get(id);for(const m of L){m.count=n;m.visible=n>0;if(n)m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true}}if(any&&!(R.tow&&!snow))busy=true});return busy},
    get busy(){return busy}
  }
}
