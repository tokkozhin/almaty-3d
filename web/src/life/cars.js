// Формы машин. Кузов — одна гладкая поверхность: вдоль машины идут поперечные сечения, их высоту и ширину задают линии крыши, плеча и порога.
// Стёкла, фары, решётка, щели дверей нарисованы в общей текстуре-маске по тем же линиям, поэтому края ровные, а лишних треугольников нет.
// Маска: красный — стекло, зелёный — чёрный пластик и щели, синий — фары. Остальное — краска, её цвет у каждой машины свой.
import * as T from 'three'
import {FLEET} from './drive.js'
import {curve,builder} from './shape.js'
// roof, belt — высота крыши и плеча: [от носа, высота]; g — стекло: низ и верх лобового, верх и низ заднего; side — окна от и до; posts — стойки
const TYPES=[
  {W:1.85,R:.335,c:.17,tuck:.21,bow:.2,roof:[[0,.69],[.25,.79],[.9,.89],[1.35,.95],[2.12,1.35],[2.6,1.45],[3.1,1.455],[3.6,1.37],[4.25,1.09],[4.7,1.05],[4.85,.98]],belt:[[0,.62],[.4,.76],[1.4,.88],[3,.94],[4.3,.98],[4.85,.9]],g:[1.38,2.2,3.42,4.2],side:[1.62,4.02],posts:[2.78,3.62]},
  {W:1.75,R:.31,c:.17,tuck:.18,bow:.18,roof:[[0,.71],[.2,.82],[.75,.94],[1.02,.99],[1.75,1.39],[2.25,1.49],[3,1.49],[3.5,1.42],[3.86,1.13],[4.05,.97]],belt:[[0,.64],[.35,.79],[1.1,.92],[3,.97],[4.05,.92]],g:[1.06,1.82,3.5,3.86],side:[1.28,3.62],posts:[2.36,3.12]},
  {W:1.9,R:.36,c:.22,tuck:.18,bow:.18,clad:1,roof:[[0,.86],[.2,.97],[.9,1.07],[1.22,1.11],[1.98,1.54],[2.5,1.665],[3.5,1.66],[4.05,1.58],[4.42,1.25],[4.6,1.08]],belt:[[0,.77],[.35,.93],[1.25,1.04],[3.5,1.1],[4.6,1]],g:[1.26,2.05,4.08,4.42],side:[1.5,4.2],posts:[2.62,3.5]},
  {W:1.96,R:.39,c:.26,tuck:.13,bow:.13,clad:1,roof:[[0,.98],[.15,1.1],[1,1.17],[1.35,1.2],[1.95,1.72],[2.4,1.86],[4.3,1.86],[4.68,1.79],[4.84,1.35],[4.9,1.15]],belt:[[0,.9],[.3,1.06],[1.35,1.14],[4.9,1.16]],g:[1.38,1.98,4.7,4.83],side:[1.58,4.6],posts:[2.65,3.55]},
  {W:2,R:.34,c:.2,tuck:.1,bow:.14,roof:[[0,.95],[.2,1.08],[.75,1.25],[1.02,1.4],[1.75,2.2],[2.2,2.45],[5.4,2.48],[5.6,2.4]],belt:[[0,.84],[.3,1.02],[1,1.2],[5.6,1.25]],g:[1.06,1.78,0,0],side:[1.3,2.5],posts:[],back:[1.35,2.05]},
  {W:2.5,R:.48,c:.28,tuck:.05,bow:.1,roof:[[0,2.86],[.15,2.98],[.6,3.05],[11.6,3.05],[12,2.95]],belt:[[0,1.02],[12,1.05]],g:[0,0,0,0],side:[.25,11.6],posts:[1.6,3.1,4.6,6.1,7.6,9.1,10.4],front:[1.02,2.62],back:[1.7,2.5]}]
const AT=2048,ROW=292,SIDE=[0,1024],TOP=[1024,640],FRONT=[1664,192],REAR=[1856,192],PAD=5
const HI=T_=>Math.max(...T_.roof.map(p=>p[1]))+.06
export const MODELS=TYPES.map((t,i)=>{const L=FLEET[i].l,b=FLEET[i].b,roof=curve(t.roof),belt=curve(t.belt);return{...t,i,L,b,roof,belt,H:HI(t),nose:b/2+.18*L}})
const cell=(i,[x,w],u,v)=>[(x+PAD+u*(w-2*PAD))/AT,(i*ROW+PAD+v*(ROW-2*PAD))/AT]
const smooth=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)}
const ROWS=14   // точек половины сечения: 0…6 — борт, 6…9 — боковое стекло, 9…13 — крыша
function section(m,d){   // d — от носа
  const e=Math.min(d,m.L-d),front=d<m.L/2,W=m.W/2,r=Math.min(1,e/.11),q=1-Math.sqrt(Math.max(0,1-(1-r)**2)),h=m.H>2.4?.1:.055
  const w=W*(1-.075*Math.max(0,1-e/.7)**2)-q*.03;let z0=m.c+q*.06+(front?0:.04)*Math.max(0,1-e/.6);for(const a of[m.nose-m.b/2,m.nose+m.b/2]){const R=m.R*1.17,x=Math.abs(d-a);if(x<R)z0=Math.max(z0,m.R+Math.sqrt(R*R-x*x))}
  const zr=m.roof(d)-q*h,zs=Math.min(m.belt(d)-q*h*.7,zr-.015),g=Math.min(1,Math.max(0,(zr-zs)/.45)),z9=Math.max(zs+.01,zr-Math.min(.075,.45*(zr-zs))),y6=w-.075,y9=y6-m.tuck*g-(m.H>2.4?0:.02),b=t=>z0+(zs-z0)*t
  const a=[[w-.05,z0],[w-.012,b(.1)],[w,b(.34)],[w-.004,b(.62)],[w-.02,b(.88)],[w-.045,b(.97)],[y6,zs+.004]]
  for(const t of[.36,.7])a.push([y6+(y9-y6)*(t-.06*Math.sin(t*3.14)),zs+(z9-zs)*t]);a.push([y9,z9],[y9-.05,zr-.36*(zr-z9)],[y9-.17,zr-.1*(zr-z9)],[y9*.5,zr],[0,zr+.006]);return a
}
const xAt=(m,d,y)=>{const f=Math.max(0,1-d/1.3),k=Math.max(0,1-(m.L-d)/1.1),r=Math.pow(Math.min(1,Math.abs(y)/(m.W/2)),2.6);return m.nose-d-m.bow*r*f*f+m.bow*.8*r*k*k}
function body(m,lod){
  const S=new Set([0,.012,.04,.1,.2,.33]);for(const s of[...S])S.add(+(m.L-s).toFixed(4));const N=m.L>8?46:34;for(let i=1;i<N;i++)S.add(+(m.L*i/N).toFixed(4))
  const arch=[];for(const a of[m.nose-m.b/2,m.nose+m.b/2])for(let i=0;i<=12;i++){const s=+(a-m.R*1.17*Math.cos(i/12*Math.PI)*(i%12?1:1.004)).toFixed(4);arch.push(s)}
  let D=[...S].filter(s=>!arch.some(a=>Math.abs(a-s)<.05)).concat(arch).sort((a,b)=>a-b)
  const G=D.map(d=>section(m,d)),J=2*ROWS-1,p=(i,j)=>{const q=j<ROWS?G[i][j]:G[i][J-1-j],y=j<ROWS?-q[0]:q[0];return[xAt(m,D[i],y),y,q[1]]}   // j растёт от правого борта через крышу к левому
  const X=D.map((_,i)=>Array.from({length:J},(_,j)=>p(i,j))),n=(i,j)=>{const a=X[Math.max(0,i-1)][j],b=X[Math.min(D.length-1,i+1)][j],c=X[i][Math.max(0,j-1)],d=X[i][Math.min(J-1,j+1)],u=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],v=[d[0]-c[0],d[1]-c[1],d[2]-c[2]]
    let r=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];const l=Math.hypot(...r)||1,s=r[2]*1+(X[i][j][1])*r[1]<0?-1:1;return r.map(q=>q/l*s)}
  // нижняя кромка арки тянет нормаль на себя: у трёх нижних рядов она берётся вбок
  const NN=D.map((_,i)=>Array.from({length:J},(_,j)=>{const k=Math.min(j,J-1-j),s=j<ROWS?-1:1;if(k<4){const e=Math.min(D[i],m.L-D[i]),f=smooth(.6,0,e)*(D[i]<m.L/2?1:-1)*.75;return[f,s,[-.35,-.12,.02,.1][k]]}return n(i,j)}))
  const I0=D.map((_,i)=>i),want=lod===0?I0:lod===1?I0.filter(i=>{const d=D[i];return i===0||i===D.length-1||Math.abs(d-.1)<.01||Math.abs(d-m.L+.1)<.01||arch.includes(d)&&arch.indexOf(d)%13%4===0||!arch.includes(d)&&i%3===0}):[...new Set([0,.1,.55,m.g[0]||.6,m.g[1]||3,m.L*.5,m.g[2]||m.L*.75,m.g[3]||m.L*.92,m.L-.1,m.L].map(d=>{let b=0;D.forEach((s,i)=>{if(Math.abs(s-d)<Math.abs(D[b]-d))b=i});return b}))].sort((a,b)=>a-b)
  const half=lod===0?[...Array(ROWS).keys()]:lod===1?[0,2,4,6,9,11,13]:[0,4,9,13],o=builder(),k=[0,0,0,0]
  const low=lod===2?.02:0,zz=(i,j)=>{const q=X[i][j];return lod===2&&j%(J-1)===0?[q[0],q[1],m.c+low]:q}
  for(const s of[0,1]){
    const cols=half.filter(j=>j<=9).map(j=>s?J-1-j:j);o.sheet(want.length,cols.length,(a,b)=>{const i=want[a],j=cols[b],q=zz(i,j);return[q,NN[i][j],cell(m.i,SIDE,D[i]/m.L,q[2]/m.H),k]},!!s)}
  const cols=[...half.filter(j=>j>=9),...half.filter(j=>j>=9&&j<13).map(j=>J-1-j).reverse()];o.sheet(want.length,cols.length,(a,b)=>{const i=want[a],j=cols[b],q=X[i][j];return[q,NN[i][j],cell(m.i,TOP,D[i]/m.L,q[1]/m.W+.5),k]},false)
  // торцы
  for(const e of[0,D.length-1]){const f=e===0,Y=lod===2?[-1,1]:lod===1?[-1,0,1]:[-1,-.75,-.35,0,.35,.75,1],R=half.filter(j=>j<13);R.push(13)
    o.sheet(R.length,Y.length,(a,b)=>{const q=G[e][R[a]],y=q[0]*Y[b],x=xAt(m,D[e],y),t=a/(R.length-1);return[[x,y,q[1]],[f?1:-1,Y[b]*(Math.abs(Y[b])===1?.8:.3),t>.9?.8:t<.1?-.4:.12],cell(m.i,f?FRONT:REAR,y/m.W+.5,q[1]/m.H),k]},!f)}
  // дно и ниши колёс: чёрная коробка внутри
  {const a=m.nose-.35,b=m.nose-m.L+.35,y=m.W/2-(lod?.12:.27),z0=m.c+.03,z1=Math.min(m.R*2+.12,m.belt(m.L/2)-.05),K=[3,0,0,0],Q=(p,n)=>{const i=p.map(q=>o.v(q,n,[0,0],K));o.quad(...i)};Q([[a,-y,z0],[a,-y,z1],[b,-y,z1],[b,-y,z0]].reverse(),[0,-1,0]);Q([[a,y,z0],[a,y,z1],[b,y,z1],[b,y,z0]],[0,1,0]);if(lod<2)Q([[a,-y,z0],[a,y,z0],[b,y,z0],[b,-y,z0]].reverse(),[0,0,1])}
  // колёса: шина со скруглёнными краями и диск из текстуры
  const seg=[22,10,6][lod],rim=m.i>3?1:0;for(const x of[m.b/2,-m.b/2])for(const s of[-1,1]){
    const wy=s*(m.W/2-.02),R=m.R,w=m.i===5?.3:.21,K=[x>0?1:2,x,wy-s*w/2,R],pr=lod===0?[[R*.64,.012],[R*.7,0],[R*.93,.004],[R*.99,.035],[R,.07],[R,w-.05]]:lod===1?[[R*.64,.01],[R*.94,0],[R,.05],[R,w-.05]]:[[R*.97,0],[R,w]],U=(r,a)=>cell(6,[rim*292,292],.5+Math.cos(a)*r/R*.5,.5+Math.sin(a)*r/R*.5)
    o.sheet(pr.length,seg+1,(i,j)=>{const a=j/seg*Math.PI*2,[r,d]=pr[i],q=Math.min(1,Math.max(0,(r/R-.93)/.07))*(d>.02||lod===2&&i?1:.4);return[[x+Math.cos(a)*r,wy-s*d,R+Math.sin(a)*r],[Math.cos(a)*q,s*(1-q)+.001*s,Math.sin(a)*q],U(Math.min(r,R*.98)*(i===pr.length-1?.96:1),a),K]},s<0)
    const c=o.v([x,wy-s*(lod===0?.035:.015),R],[0,s,0],U(0,0),K),e=Array.from({length:seg+1},(_,j)=>{const a=j/seg*Math.PI*2,r=pr[0][0];return o.v([x+Math.cos(a)*r,wy-s*pr[0][1],R+Math.sin(a)*r],[Math.cos(a)*-.25,s,Math.sin(a)*-.25],U(r,a),K)});for(let j=0;j<seg;j++)s<0?o.tri(c,e[j],e[j+1]):o.tri(c,e[j+1],e[j])
  }
  // зеркала
  if(lod<2&&m.i<5){const d=m.g[0]+.42,z=m.belt(d)+.1,q=section(m,d)[6][0];for(const s of[-1,1])o.sheet(lod?4:6,lod?6:9,(i,j)=>{const N=lod?3:5,M=lod?5:8,a=i/N*Math.PI,b=j/M*Math.PI*2,n=[Math.sin(a)*Math.cos(b),Math.sin(a)*Math.sin(b),Math.cos(a)];return[[m.nose-d+n[0]*.07,s*(q+.1)+n[1]*.12,z+n[2]*.075],n,cell(m.i,TOP,.02,.5),k]},false)}
  const g=o.done();g.userData.tris=o.tris;return g
}
export const carGeometry=()=>MODELS.map(m=>[0,1,2].map(l=>body(m,l)))
// ---- маска
export function carMask(){
  const c=document.createElement('canvas');c.width=c.height=AT;const x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,AT,AT);x.lineJoin='round';x.lineCap='round'
  const GL='#f00',lamp='#00f',tr=a=>`rgba(0,255,0,${a})`
  for(const m of MODELS){
    const F=([x0,w],a,b)=>{x.save();x.beginPath();x.rect(x0,m.i*ROW,w,ROW);x.clip();return(u,v)=>[x0+PAD+u*(w-2*PAD),m.i*ROW+PAD+v*(ROW-2*PAD)]}
    const poly=(P,f,r=0)=>{x.beginPath();P.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fillStyle=f;x.fill();if(r){x.strokeStyle=f;x.lineWidth=r;x.stroke()}},line=(P,f,w)=>{x.beginPath();P.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.strokeStyle=f;x.lineWidth=w;x.stroke()}
    const sx=(SIDE[1]-2*PAD)/m.L
    {// борт
      const q=F(SIDE),P=(d,z)=>q(d/m.L,z/m.H),[a,b]=m.side,up=d=>m.roof(d)-(m.i===5?.42:.115),lo=d=>m.belt(d)+(m.i===5?.13:.035)
      if(m.clad)poly([P(0,0),P(m.L,0),P(m.L,m.c+.16),P(0,m.c+.16)],tr(.85))
      poly([P(0,0),P(m.L,0),P(m.L,m.c+.05),P(0,m.c+.05)],tr(.8))
      for(const w of[m.nose-m.b/2,m.nose+m.b/2]){x.beginPath();x.ellipse(...P(w,m.R),(m.R*1.17+(m.clad?.07:.015))*sx,(m.R*1.17+(m.clad?.07:.015))*(ROW-2*PAD)/m.H,0,0,7);x.fillStyle=tr(m.clad?.85:.5);x.fill()}
      const ed=[a,...m.posts,b];for(let i=0;i<ed.length-1;i++){
        const u=ed[i]+(i?.035:0),v=ed[i+1]-(i<ed.length-2?.035:0),T_=[],B=[];for(let k=0;k<=12;k++){const d=u+(v-u)*k/12;if(up(d)-lo(d)>.03)T_.push(P(d,up(d)));B.push(P(d,lo(d)))}
        const Q=[...B,...T_.reverse()];poly(Q,tr(.9),9);poly(Q,GL,2)}
      if(m.i<4){const dl=d=>line([P(d,lo(d)),P(d,m.c+.12)],tr(.55),1.6),f=m.posts[0],r=m.nose+m.b/2-m.R*1.3;dl(m.side[0]-.02);dl(f);line([P(m.posts[1]+.12,lo(3)),P(r+.06,.72),P(r,.5)],tr(.55),1.6);line([P(m.side[0],m.c+.12),P(r,m.c+.12)],tr(.5),1.6)
        for(const d of[f-.2,m.posts[1]-.02])line([P(d,m.belt(d)-.1),P(d-.15,m.belt(d)-.1)],tr(.45),4)
        line([P(.5,m.belt(.5)-.13),P(m.L-.4,m.belt(m.L-.4)-.15)],tr(.13),3)}
      if(m.i===4){line([P(2.75,1.25),P(2.75,.3)],tr(.5),2);line([P(1.2,1.2),P(1.2,.35)],tr(.5),2);line([P(2.8,1.35),P(5.5,1.4)],tr(.4),3);line([P(3.95,2.3),P(3.95,.3)],tr(.4),2)}
      if(m.i===5){for(const d of[.95,5.4,9.4]){poly([P(d,.38),P(d+1.15,.38),P(d+1.15,2.55),P(d,2.55)],tr(.9));poly([P(d+.07,.5),P(d+.55,.5),P(d+.55,2.5),P(d+.07,2.5)],GL);poly([P(d+.6,.5),P(d+1.08,.5),P(d+1.08,2.5),P(d+.6,2.5)],GL)}}
      const h=m.belt(.1),k=m.i===5?.7:h-.12;poly([P(0,k-.02),P(.34,k+.07),P(.4,k+.05),P(.14,k-.09),P(0,k-.11)],lamp,3)
      const t=m.i===5?1.2:m.i===4?1.15:m.belt(m.L)-.07;m.i>=4?poly([P(m.L,t),P(m.L-.07,t),P(m.L-.07,t-.35),P(m.L,t-.35)],lamp,2):poly([P(m.L,t+.02),P(m.L-.32,t+.02),P(m.L-.26,t-.08),P(m.L,t-.13)],lamp,3);x.restore()}
    {// сверху
      const q=F(TOP),P=(d,y)=>q(d/m.L,y/m.W+.5),[a,b,e,f]=m.g,W=m.W/2;if(b){const lo=W-.15,hi=W-.2-m.tuck*.8;const pane=(s,t,A,B)=>{const R=[],bend=s<t?-.1:.06;for(let i=0;i<=8;i++){const y=-1+i/4;R.push(P(s+bend*(1-y*y),y*A))}for(let i=8;i>=0;i--){const y=-1+i/4;R.push(P(t+bend*.7*(1-y*y),y*B))}poly(R,tr(.9),8);poly(R,GL,1)};pane(a,b,lo,hi);if(e)pane(f,e,lo-.05,hi)}
      if(m.i<4){for(const s of[-1,1])line([P(.12,s*(W-.42)),P(a-.12,s*(W-.2))],tr(.4),1.5);if(m.i===2||m.i===3)poly([P(b+.35,-.4),P(b+.35,.4),P(e-.55,.4),P(e-.55,-.4)],GL,6);if(m.i===2||m.i===3)for(const s of[-1,1])line([P(b+.15,s*(W-.31)),P(e-.1,s*(W-.31))],tr(.9),5);if(m.i===0)line([P(f+.02,-W+.2),P(f+.02,W-.2)],tr(.5),2)}
      if(m.i===5){poly([P(2.5,-.8),P(5,-.8),P(5,.8),P(2.5,.8)],tr(.18));poly([P(7,-.6),P(8.4,-.6),P(8.4,.6),P(7,.6)],tr(.3))}x.restore()}
    for(const f of[true,false]){const q=F(f?FRONT:REAR),P=(y,z)=>q(y/m.W+.5,z/m.H),W=m.W/2,h=f?m.belt(.05):m.belt(m.L),both=(L,c,r)=>{for(const s of[-1,1])poly(L.map(([y,z])=>P(s*y,z)),c,r)}
      poly([P(-W,0),P(W,0),P(W,m.c+.1),P(-W,m.c+.1)],tr(m.clad?.9:.6))
      const G=f?m.front:m.back;if(G){poly([P(-W+.16,G[0]),P(W-.16,G[0]),P(W-.2,G[1]),P(-W+.2,G[1])],tr(.9),10);poly([P(-W+.17,G[0]),P(W-.17,G[0]),P(W-.21,G[1]),P(-W+.21,G[1])],GL,1);if(m.i===4)line([P(0,.3),P(0,2.3)],tr(.7),2)}
      if(m.i===5){both([[W-.12,.62],[W-.5,.62],[W-.5,.8],[W-.12,.82]],lamp,3);if(f){poly([P(-.8,2.68),P(.8,2.68),P(.8,2.84),P(-.8,2.84)],tr(.95),2)}else poly([P(-.9,.9),P(.9,.9),P(.9,1.45),P(-.9,1.45)],tr(.4),2)}
      else if(f){both([[W-.04,h-.06],[W-.5,h-.13],[W-.46,h-.21],[W-.05,h-.17]],lamp,3);poly([P(-W+.56,h-.1),P(W-.56,h-.1),P(W-.64,h-.26),P(-W+.64,h-.26)],tr(.95),4);poly([P(-W+.35,m.c+.12),P(W-.35,m.c+.12),P(W-.45,m.c+.24),P(-W+.45,m.c+.24)],tr(.9),5)}
      else if(m.i===4)both([[W-.04,1.18],[W-.16,1.18],[W-.16,.8],[W-.04,.8]],lamp,2);else{both([[W-.03,h-.04],[W-.52,h-.07],[W-.46,h-.17],[W-.04,h-.19]],lamp,3);poly([P(-.27,h-.13),P(.27,h-.13),P(.27,h-.24),P(-.27,h-.24)],tr(.35),2);line([P(-W+.1,m.c+.32),P(W-.1,m.c+.32)],tr(.4),2)}
      x.restore()}
  }
  // колёса: зелёный — резина и просветы, чёрное — металл
  for(const k of[0,1]){const cx=k*292+146,cy=6*ROW+146,R=141;x.save();x.beginPath();x.rect(k*292,6*ROW,292,ROW);x.clip();x.fillStyle=tr(1);x.fillRect(k*292,6*ROW,292,ROW);x.fillStyle='#000';x.beginPath();x.arc(cx,cy,R*.63,0,7);x.fill();x.fillStyle=tr(.9);x.beginPath();x.arc(cx,cy,R*.57,0,7);x.fill();x.fillStyle='#000'
    if(k){x.beginPath();x.arc(cx,cy,R*.5,0,7);x.fill();x.fillStyle=tr(.9);for(let i=0;i<8;i++){const a=i*.785;x.beginPath();x.arc(cx+Math.cos(a)*R*.38,cy+Math.sin(a)*R*.38,R*.06,0,7);x.fill()}}
    else for(let i=0;i<5;i++){const a=i*1.2566;for(const s of[-.13,.13]){x.beginPath();x.moveTo(cx+Math.cos(a+s*2)*R*.1,cy+Math.sin(a+s*2)*R*.1);x.lineTo(cx+Math.cos(a+s*1.5)*R*.6,cy+Math.sin(a+s*1.5)*R*.6);x.strokeStyle='#000';x.lineWidth=11;x.stroke()}}
    x.beginPath();x.arc(cx,cy,R*.13,0,7);x.fill();x.restore()}
  const t=new T.CanvasTexture(c);t.flipY=false;t.anisotropy=8;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;return t
}
