
// Соседние дома: настоящие проёмы с откосами и рамами, балконы, карнизы, скатные крыши.
// Обычный объём дома остаётся внутри: его стена служит стеклом, а новая стена стоит на 28 см впереди.
import {series} from './series.js'
import {MAT} from './mesher.js'
const FRONT=.28,PANE=.05
export const TENT=new Set(['w425335791','w425335792','w196091613'])   // шатры на столбах: стен и проёмов нет
// M — стены, откосы, балконы, крыши; F — переплёты, подоконники и верхние откосы: их видно только вблизи
// стены отодвинуты от дома, и на внешнем углу между ними щель, в которой видна прежняя стена, то есть стекло. Обе стены продлеваются до встречи
function corners(rings,z0,z1,M,f){
  for(const r of rings)r.forEach((b,i)=>{
    const n=r.length,a=r[(i+n-1)%n],c=r[(i+1)%n],l=Math.hypot(b[0]-a[0],b[1]-a[1]),m=Math.hypot(c[0]-b[0],c[1]-b[1]);if(l<.01||m<.01)return
    const u=[(b[0]-a[0])/l,(b[1]-a[1])/l],v=[(c[0]-b[0])/m,(c[1]-b[1])/m],s=u[0]*v[1]-u[1]*v[0],k=u[0]*v[0]+u[1]*v[1];if(s<.05)return
    const e=Math.min(.7,FRONT*s/(1+k+1e-6)),A=[b[0]+u[1]*FRONT,b[1]-u[0]*FRONT],C=[b[0]+v[1]*FRONT,b[1]-v[0]*FRONT],P=[A[0]+u[0]*e,A[1]+u[1]*e],Q=[C[0]-v[0]*e,C[1]-v[1]*e]
    M.quad([...A,z0],[...P,z0],[...P,z1],[...A,z1],f);M.quad([...Q,z0],[...C,z0],[...C,z1],[...Q,z1],f)
  })
}
export function frontage(records,gables,M,F,segments){
  const roofs=new Map();F.m=MAT.frame
  for(const [id,c,rise] of gables)(roofs.get(id)||roofs.set(id,[]).get(id)).push([c,rise])
  for(const {f,id,p:outer,holes,height,z,kind,levels,series:row} of records){
    const turn=(p,k)=>(p.reduce((s,a,i)=>{const b=p[(i+1)%p.length];return s+a[0]*b[1]-b[0]*a[1]},0)>0)===k?p:[...p].reverse(),ring=turn(outer,true)
    M.w={x:0,y:0,dx:1,dy:0,z:z+.15,bay:0,floor:3.1}
    if(!TENT.has(id)&&!/Навес/.test(kind)&&id!=='w1084733660')M.of(MAT.corner,()=>corners([ring,...holes.map(h=>turn(h,false))],z-3,z+height,M,f))
    if(row){series({f,id,ring,holes:holes.map(h=>turn(h,false)),height,z,series:row},M,F,segments);continue}   // пятиэтажка по общему шаблону
    const top=z+height,tent=TENT.has(id),shed=/Навес/.test(kind),stand=id==='w1084733660'
    const low=/Гараж|Склад|Стройка/.test(kind)||height<3.4
    const floors=tent||shed||stand?0:low?1:Math.max(1,Math.min(levels||Math.round(height/3.3),Math.ceil(height/2.7))),pitch=(height-(height>9?1:.35))/Math.max(1,floors)
    const home=/Жилой|Общежитие/.test(kind)&&floors>=4,office=/Торговля|Коммерция|Офис|Здание/.test(kind)
    for(const r of [ring,...holes.map(h=>turn(h,false))])segments([...r,r[0]],(at,l)=>{
      if(l<.3)return
      const P=(u,h,o)=>{const q=at(u,-o);return[q[0],q[1],h]}   // −v — наружу для обхода против часовой
      const rect=(u0,u1,a,b,o,to=M)=>to.quad(P(u0,a,o),P(u1,a,o),P(u1,b,o),P(u0,b,o),f)
      if(shed){for(const u of [0,l/2])M.bar(P(u+.15,0,-.3),P(u+.4,0,-.3),.25,z-.5,top,f);M.bar(P(0,0,-.1),P(l,0,-.1),.5,top-.3,top+.2,f);return}
      if(tent){const n=Math.round(l/4.6);for(let i=0;i<=n;i++)M.bar(P(Math.max(0,l*i/n-.09),0,.1),P(Math.min(l,l*i/n+.09),0,.1),.25,z-.5,top,f);return}
      if(stand)return
      const bays=l<2.4?0:Math.max(1,Math.round(l/(home?3.2:office&&height>8?2.7:3.4))),bw=l/Math.max(1,bays)
      const ww=Math.min(bw-.7,home?1.65:office?bw*.68:1.4)/2,sill=low?1.1:office?.75:.95,wh=Math.min(low?1.2:office?pitch*.58:1.55,pitch-sill-.35),z0=z+.15
      {const a=at(0,0),b=at(l,0);M.w={x:a[0],y:a[1],dx:(b[0]-a[0])/l,dy:(b[1]-a[1])/l,z:z0,bay:bw,floor:pitch}}
      if(!floors||!bays||ww<.3||wh<.5){rect(0,l,z-3,top,FRONT);M.quad(P(0,top,0),P(0,top,FRONT),P(l,top,FRONT),P(l,top,0),f)}
      else{
        rect(0,l,z-3,z0+sill,FRONT)
        for(let k=0;k<floors;k++){
          const a=z0+k*pitch+sill,b=a+wh,next=k===floors-1?top:a+pitch
          rect(0,l,b,next,FRONT)
          for(let i=0;i<=bays;i++){const u0=i?(i-.5)*bw+ww:0,u1=i<bays?(i+.5)*bw-ww:l;rect(u0,u1,a,b,FRONT)}
          for(let i=0;i<bays;i++){
            const c=(i+.5)*bw,u0=c-ww,u1=c+ww
            M.quad(P(u0,a,PANE),P(u0,b,PANE),P(u0,b,FRONT),P(u0,a,FRONT),f);M.quad(P(u1,a,FRONT),P(u1,b,FRONT),P(u1,b,PANE),P(u1,a,PANE),f)
            M.quad(P(u0,a,FRONT),P(u1,a,FRONT),P(u1,a,PANE),P(u0,a,PANE),f);F.quad(P(u0,b,PANE),P(u1,b,PANE),P(u1,b,FRONT),P(u0,b,FRONT),f)
            M.of(MAT.pane,()=>rect(u0,u1,a,b,PANE+.012))
            rect(c-.04,c+.04,a,b,PANE+.07,F);if(wh>1.3)rect(u0,u1,a+wh*.68,a+wh*.68+.07,PANE+.07,F)
            F.bar(P(u0-.08,a,FRONT),P(u1+.08,a,FRONT),.22,-.07,0,f)
            if(home&&k&&l>9&&i%3===1){   // балкон: плита и экран
              const h=a-sill,A=P(c-1.5,h,FRONT+.55),B=P(c+1.5,h,FRONT+.55);M.bar(A,B,1.1,-.12,.05,f)
              M.bar(P(c-1.5,h,FRONT+1.05),P(c+1.5,h,FRONT+1.05),.08,.05,1.05,f)
              for(const s of [-1.46,1.46])M.bar(P(c+s,h,FRONT),P(c+s,h,FRONT+1.05),.08,.05,1.05,f)
            }
          }
        }
      }
      if(!roofs.has(id)){M.bar(P(-.1,top,.12),P(l+.1,top,.12),.42,-.1,height>9?.75:.25,f)}
      else M.bar(P(-.2,top,.35),P(l+.2,top,.35),.7,-.14,.06,f)
      if(floors&&height>5&&l>14&&!home)M.bar(P(l/2-1.7,z,FRONT+.9),P(l/2+1.7,z,FRONT+.9),1.8,2.9,3.1,f)
    })
    if(height>24&&!tent&&!stand){   // надстройка лифтов и вентиляция на плоской крыше
      let b=0,u=[1,0];for(let i=0;i<ring.length;i++){const q=ring[(i+1)%ring.length],d=Math.hypot(q[0]-ring[i][0],q[1]-ring[i][1]);if(d>b){b=d;u=[(q[0]-ring[i][0])/d,(q[1]-ring[i][1])/d]}}
      const hit=(x,y)=>{let c=false;for(const r of [ring,...holes])for(let i=0,j=r.length-1;i<r.length;j=i++)if((r[i][1]>y)!==(r[j][1]>y)&&x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0])c=!c;return c}
      const cx=ring.reduce((s,a)=>s+a[0],0)/ring.length,cy=ring.reduce((s,a)=>s+a[1],0)/ring.length,n=Math.max(1,Math.round(b/26))
      const put=(a,v,l,w,h)=>{const P=(s,t)=>[cx+u[0]*(a+s)-u[1]*(v+t),cy+u[1]*(a+s)+u[0]*(v+t)];if([[-1,-1],[-1,1],[1,-1],[1,1]].every(([s,t])=>hit(...P(s*(l/2+1),t*(w/2+1)))))M.bar([...P(-l/2,0),top],[...P(l/2,0),top],w,0,h,f)}
      for(let i=0;i<n;i++){const a=((i+.5)/n-.5)*b;put(a,0,6.4,4.6,3);put(a+6.2,1.2,1.6,1.2,1.5);put(a-6.4,-1.4,1.2,2.6,1.2)}
    }
    for(const [c,rise] of roofs.get(id)||[])M.of(MAT.roof,()=>{   // двускатная крыша со свесом и фронтонами
      const o=tent?.1:.55,[A,B,C,D]=c,ux=B[0]-A[0],uy=B[1]-A[1],L=Math.hypot(ux,uy),vx=D[0]-A[0],vy=D[1]-A[1],W=Math.hypot(vx,vy)
      const q=(u,v,h)=>[A[0]+ux/L*u+vx/W*v,A[1]+uy/L*u+vy/W*v,top+h],s=rise/(W/2),e=-o*s
      M.quad(q(-o,-o,e+.12),q(L+o,-o,e+.12),q(L+o,W/2,rise+.12),q(-o,W/2,rise+.12),f);M.quad(q(-o,W/2,rise+.12),q(L+o,W/2,rise+.12),q(L+o,W+o,e+.12),q(-o,W+o,e+.12),f)
      M.of(MAT.wall,()=>{M.quad(q(0,W/2,rise),q(0,W/2,rise),q(0,0,0),q(0,W,0),f);M.quad(q(L,W/2,rise),q(L,W/2,rise),q(L,W,0),q(L,0,0),f)})
      for(const v of [-o,W+o])M.bar(q(-o,v,e),q(L+o,v,e),.08,-.05,.14,f)
      if(tent)for(let u=4.6;u<L;u+=4.6){M.bar(q(u,0,.14),q(u,W/2,rise+.14),.16,0,.09,f);M.bar(q(u,W/2,rise+.14),q(u,W,.14),.16,0,.09,f)}
    })
    if(stand){   // трибуна стадиона: ряды поднимаются на запад
      const X=ring.map(a=>a[0]),Y=ring.map(a=>a[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y)
      for(let i=0;i<9;i++)M.bar([x1-.4+i*.85,y0,z],[x1-.4+i*.85,y1,z],.85,-1,height-i*height/9.5,f)
      for(let y=y0+4;y<y1;y+=9)M.bar([x0,y,z],[x1,y,z],.35,height,height+3.4,f)
      M.bar([(x0+x1)/2,y0,z],[(x0+x1)/2,y1,z],x1-x0+4,height+3.4,height+3.7,f)
    }
  }
}
