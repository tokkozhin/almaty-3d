// Серийные пятиэтажки: один шаблон на все хрущёвки и похожие дома города (список и форма крыш — series.py).
// Дом делится на секции около 18 м, у каждой один подъезд. Со двора: лестница посередине секции, её окна сдвинуты на пол-этажа, внизу дверь с козырьком.
// Балконы стоят друг над другом со второго этажа, часть застеклена. Торцы глухие. Крыша пологая скатная или плоская, на ней вентшахты.
import {MAT} from './mesher.js'
const FRONT=.28,PANE=.05,SECTION=18,BASE=.75
const hash=(s,k=0)=>{let h=2166136261^k;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);h^=h>>>13;h=Math.imul(h,1540483477);return((h^h>>>15)>>>0)/4294967296}
// home: {f,id,ring,holes,top,z,series:[этажи, скат, угол двора]}; M — стены и крупное, F — то, что видно только вблизи
export function series({f,id,ring,holes,height,z,series:[floors,pitched,yard]},M,F,segments){
  const top=z+height,z0=z+BASE,p=(height-BASE-.6)/floors,sill=.9,wh=1.5
  const cx=ring.reduce((s,a)=>s+a[0],0)/ring.length,cy=ring.reduce((s,a)=>s+a[1],0)/ring.length
  let long=0,ax=0;ring.forEach((a,i)=>{const b=ring[(i+1)%ring.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(l>long){long=l;ax=Math.atan2(b[1]-a[1],b[0]-a[0])}})
  const box=[1e9,1e9,-1e9,-1e9],C=Math.cos(ax),S=Math.sin(ax)
  for(const [x,y] of ring){const u=x*C+y*S,v=y*C-x*S;box[0]=Math.min(box[0],u);box[1]=Math.min(box[1],v);box[2]=Math.max(box[2],u);box[3]=Math.max(box[3],v)}
  const mid=[(box[0]+box[2])/2*C-(box[1]+box[3])/2*S,(box[0]+box[2])/2*S+(box[1]+box[3])/2*C]
  for(const r of [ring,...holes])segments([...r,r[0]],(at,l,a)=>{
    if(l<.3)return
    const P=(u,h,o)=>{const q=at(u,-o);return[q[0],q[1],h]},rect=(u0,u1,a,b,o=FRONT,to=M)=>{if(u1-u0>.01&&b-a>.01)to.quad(P(u0,a,o),P(u1,a,o),P(u1,b,o),P(u0,b,o),f)}
    const bar=(u0,u1,o0,o1,h0,h1,to=M)=>to.bar(P(u0,0,(o0+o1)/2),P(u1,0,(o0+o1)/2),Math.abs(o1-o0),h0,h1,f)
    {const a=at(0,0),b=at(l,0);M.w={x:a[0],y:a[1],dx:(b[0]-a[0])/l,dy:(b[1]-a[1])/l,z:z0,bay:l/Math.max(1,Math.round(l/SECTION)),floor:p}}
    const m=at(l/2),nx=Math.sin(a),ny=-Math.cos(a)   // наружу
    // двор: у прямого дома — угол из данных, у дома углом — внутренняя сторона
    const court=yard==null?(mid[0]-m[0])*nx+(mid[1]-m[1])*ny>1:Math.cos(yard*Math.PI/180)*nx+Math.sin(yard*Math.PI/180)*ny>.7
    const cols=[],balconies=[],doors=[]   // столбцы проёмов: [середина, полуширина, [[низ, верх]…]]
    const stack=(c,w,from=0)=>cols.push([c,w,Array.from({length:floors-from},(_,k)=>{const b=z0+(k+from)*p+sill;return[b,b+Math.min(wh,p-sill-.3)]})])
    if(l>17.5||l>6&&Math.abs(Math.cos(a-ax))>.7){   // остальное — торцы, они глухие
      const n=Math.max(1,Math.round(l/SECTION)),s=l/n
      for(let i=0;i<n;i++){
        const c=(i+.5)*s
        if(court&&s>11){
          const half=(s-2.6)/2,k=half>7?3:2,b=half/k
          cols.push([c,.6,[[z+.15,z+2.35],...Array.from({length:floors-1},(_,q)=>{const h=z0+(q+1)*p-.1;return[h,h+1]})]]);doors.push(c)
          for(const d of [-1,1])for(let q=0;q<k;q++){const u=c+d*(1.3+(q+.5)*b),loggia=q===1;stack(u,Math.min(loggia?.95:q?.75:.6,b/2-.25));if(loggia)balconies.push([u,Math.min(2.9,b+.35)])}
        }else{
          const k=Math.max(2,Math.round(s/3)),b=s/k
          for(let q=0;q<k;q++){const u=i*s+(q+.5)*b,out=k>3?q===1||q===k-2:false;stack(u,Math.min(out?.95:.75,b/2-.3));if(out)balconies.push([u,Math.min(2.9,b)])}
        }
      }
    }
    // стена: простенки во всю высоту, между ними куски над и под проёмами
    cols.sort((a,b)=>a[0]-b[0]);let u=0
    for(const [c,w,holes] of cols){
      const u0=c-w,u1=c+w;rect(u,u0,z-3,top);u=u1;let h=z-3
      for(const [a,b] of holes){
        rect(u0,u1,h,a);h=b
        M.quad(P(u0,a,PANE),P(u0,b,PANE),P(u0,b,FRONT),P(u0,a,FRONT),f);M.quad(P(u1,a,FRONT),P(u1,b,FRONT),P(u1,b,PANE),P(u1,a,PANE),f)
        M.quad(P(u0,a,FRONT),P(u1,a,FRONT),P(u1,a,PANE),P(u0,a,PANE),f);F.quad(P(u0,b,PANE),P(u1,b,PANE),P(u1,b,FRONT),P(u0,b,FRONT),f)
        M.of(MAT.pane,()=>rect(u0,u1,a,b,PANE+.012))
        const v=w>.7?c+w*.3:c;rect(v-.035,v+.035,a,b,PANE+.07,F)
        if(a>z+.5){const o=FRONT+.1;rect(u0-.06,u1+.06,a-.06,a,o,F);F.quad(P(u0-.06,a,o),P(u1+.06,a,o),P(u1+.06,a,PANE),P(u0-.06,a,PANE),f)}   // отлив: верх и кромка
      }
      rect(u0,u1,h,top)
    }
    rect(u,l,z-3,top)
    bar(0,l,FRONT,FRONT+.07,z-3,z0-.12)   // цоколь; у двери его закрывает крыльцо
    if(l>5)F.of(MAT.wall,()=>{for(let k=1;k<=floors;k++)bar(0,l,FRONT-.02,FRONT+.03,z0+k*p-.04,z0+k*p+.03,F)})   // швы панелей
    for(const c of doors){bar(c-1.3,c+1.3,FRONT,FRONT+1.5,z-1,z+.15);bar(c-1.3,c+1.3,FRONT,FRONT+1.5,z+2.5,z+2.68);for(const s of [-1.2,1.2])bar(c+s-.07,c+s+.07,FRONT+1.3,FRONT+1.44,z+.15,z+2.5,F)}
    balconies.forEach(([c,w],n)=>{for(let k=1;k<floors;k++){
      const h=z0+k*p,u0=c-w/2,u1=c+w/2,o=FRONT+.95,r=hash(id,n*31+k*7+Math.round(a*10)*997)
      bar(u0,u1,FRONT,o,h-.14,h)
      bar(u0,u1,o-.07,o,h,h+1.02);for(const u of [u0,u1-.07])bar(u,u+.07,FRONT,o-.07,h,h+1.02)
      if(r<.55){   // застеклён: стойки, стекло и крышка
        const e=h+p-.42;M.of(MAT.glass,()=>{rect(u0+.05,u1-.05,h+1.02,e,o-.09)
        M.quad(P(u0+.05,h+1,FRONT),P(u0+.05,h+1,o-.09),P(u0+.05,e,o-.09),P(u0+.05,e,FRONT),f);M.quad(P(u1-.05,h+1,o-.09),P(u1-.05,h+1,FRONT),P(u1-.05,e,FRONT),P(u1-.05,e,o-.09),f)})
        bar(u0,u1,FRONT,o+.03,e,e+.09);for(let q=0;q<4;q++){const u=u0+(w-.07)*q/3;bar(u,u+.07,o-.09,o,h+1.02,e,F)}
      }
    }})
    if(!pitched)bar(-.1,l+.1,-.1,FRONT+.1,top-.12,top+.35)
  })
  // ---- крыша
  const [u0,v0,u1,v1]=box,L=u1-u0,W=v1-v0,q=(u,v,h)=>{const x=u0+u,y=v0+v;return[x*C-y*S,x*S+y*C,top+h]}
  const inside=(x,y)=>{let c=false;for(let i=0,j=ring.length-1;i<ring.length;j=i++)if((ring[i][1]>y)!==(ring[j][1]>y)&&x<(ring[j][0]-ring[i][0])*(y-ring[i][1])/(ring[j][1]-ring[i][1])+ring[i][0])c=!c;return c}
  const rise=pitched?W*.12:0,o=.75,s=rise/(W/2),e=-o*s
  if(pitched){
    M.m=MAT.roof;M.quad(q(-o,-o,e+.14),q(L+o,-o,e+.14),q(L+o,W/2,rise+.14),q(-o,W/2,rise+.14),f);M.quad(q(-o,W/2,rise+.14),q(L+o,W/2,rise+.14),q(L+o,W+o,e+.14),q(-o,W+o,e+.14),f);M.m=MAT.wall
    M.quad(q(0,W/2,rise),q(0,W/2,rise),q(0,-FRONT,0),q(0,W+FRONT,0),f);M.quad(q(L,W/2,rise),q(L,W/2,rise),q(L,W+FRONT,0),q(L,-FRONT,0),f)
    for(const v of [-o,W+o])M.bar(q(-o,v,e),q(L+o,v,e),.08,-.05,.14,f)   // подшивка карниза
    M.quad(q(-o,-o,e),q(-o,W/2,rise),q(L+o,W/2,rise),q(L+o,-o,e),f);M.quad(q(-o,W/2,rise),q(-o,W+o,e),q(L+o,W+o,e),q(L+o,W/2,rise),f)
  }
  const n=Math.max(1,Math.round(L/SECTION))
  for(let i=0;i<n;i++)for(const [du,dv] of [[-3.4,.27],[3.4,.27],[-3.4,.73],[3.4,.73]]){   // вентшахты по обе стороны конька
    const u=(i+.5)*L/n+du,v=W*dv,[x,y]=q(u,v,0);if(!inside(x,y))continue
    const h=pitched?rise-Math.abs(v-W/2)*s:0;M.bar(q(u-.55,v,h),q(u+.55,v,h),.6,-.1,.95,f);F.bar(q(u-.7,v,h),q(u+.7,v,h),.8,1.1,1.16,f)
  }
}
