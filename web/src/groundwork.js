import {ORDER,buildLayers} from './tile.js'
import {LAY,PAINT,FLAT,METAL} from './mesher.js'
import {CELL} from './grid.js'
import {marking} from './marking.js'
export {CELL}

// Земля района: чёткие векторные куски вместо нарисованной картинки. Проезжая часть ниже тротуара на высоту бордюра.
export const ROAD=.30,WALK=.46
export const segments=(points,fn)=>{
  for(let i=1;i<points.length;i++){
    const [x,y]=points[i-1],dx=points[i][0]-x,dy=points[i][1]-y,l=Math.hypot(dx,dy)
    if(l>.01)fn((u,v=0)=>[x+(dx*u-dy*v)/l,y+(dy*u+dx*v)/l],l,Math.atan2(dy,dx))
  }
}
export const along=(points,step,fn,start=.5)=>{
  let u=step*start
  segments(points,(at,l,a)=>{
    for(;u<l;u+=step)fn((v=0)=>at(u,v),a)
    u-=l
  })
}
// высота каждого слоя над рельефом; 5 — мелкая вода, 10 — русло реки (на карте оба — вода)
const LIFT={7:ROAD,6:ROAD,2:ROAD+.02,1:WALK+.03,3:WALK+.01,4:WALK,0:WALK,5:-.45,10:-2.6,11:ROAD}   // 11 — дорога без асфальта
// доля грунта в точке: у асфальта 0, через l метров по дороге 1
const soil=(mouths,x,y)=>{
  let t=1
  for(const [u,v,a,l,w] of mouths||[]){const dx=x-u,dy=y-v,c=Math.cos(a),s=Math.sin(a),p=dx*c+dy*s;if(p<l&&p>-w-3&&Math.abs(dy*c-dx*s)<w)t=Math.min(t,Math.max(0,p/l))}
  return t
}
export function ground(land,D,x,y){
  const rn=[],ax=[],ay=[],L=[],put=(k,polys)=>{
    if(!polys?.length)return
    L.push([k,polys.length])
    for(const rings of polys){rn.push(rings.length);for(const r of rings){rn.push(r.length);for(const [u,v] of r){ax.push(u-x);ay.push(v-y)}}}
  }
  for(const k in D.ground)put(+k,D.ground[k])
  put(10,D.beds[0]);put(5,D.beds[1])
  const o=buildLayers(land,{x,y,half:CELL/2,rn,ax,ay,L,q:1,bed:true})
  for(let i=0;i<o.k.length;i++){
    const k=o.k[i];o.pos[i*3+2]+=LIFT[k]-.05-.03*ORDER[k];if(k===10)o.k[i]=5
    if(k===11){   // доля грунта лежит в дробной части слоя (surface.js): 6 — асфальт, 5,55 — грунт. Без бордюра дорога поднимается вровень с обочиной
      const t=soil(D.mouths,o.pos[i*3],o.pos[i*3+1]);o.k[i]=6-.45*t;o.pos[i*3+2]+=(WALK-ROAD-.005)*t
    }
  }
  return o
}
// всё, что лежит на земле: M — копилка мелочи, которая видна только вблизи
export function groundwork(land,M,onRoad,site,x0,y0){
  const z=(p,h)=>[p[0],p[1],land.gz(p[0],p[1])+h]
  const split=(at,l,step,fn)=>{const n=Math.max(1,Math.ceil(l/step));for(let i=0;i<n;i++)fn(u=>at(l*(i+u)/n,0),(u,v)=>at(l*(i+u)/n,v))}
  // бордюры: вертикальная грань и камень шириной 18 см вдоль всей кромки проезжей части
  M.pen(0xfbfbfb,LAY.road|FLAT)
  for(const c of site.kerbs)segments(c,(at,l)=>{
    if(l<.05)return
    split(at,l,9,(_,q)=>{
      const a=q(0,0),b=q(1,0),c=q(1,-.18),d=q(0,-.18)
      M.quad(z(b,ROAD-.1),z(a,ROAD-.1),z(a,WALK+.02),z(b,WALK+.02))
      M.quad(z(b,WALK+.02),z(a,WALK+.02),z(d,WALK+.02),z(c,WALK+.02))
    })
  })
  const strip=(a,b,w,h)=>{
    const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,x=-dy/l*w/2,y=dx/l*w/2
    M.quad(z([a[0]-x,a[1]-y],h),z([b[0]-x,b[1]-y],h),z([b[0]+x,b[1]+y],h),z([a[0]+x,a[1]+y],h))
  }
  marking(M,site,x0,y0,z,ROAD)
  M.pen(0xffffff,LAY.pitches|FLAT|PAINT)
  // спортивные площадки: размеры и поворот — по контуру
  const line=(P,...q)=>{for(let i=1;i<q.length;i++){const a=q[i-1],b=q[i],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/8));for(let j=0;j<n;j++){const m=t=>P(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);strip(m(j/n),m((j+1)/n),.13,WALK+.03)}}}
  const ring=(P,x,y,r,a0=0,a1=Math.PI*2)=>line(P,...Array.from({length:25},(_,i)=>{const t=a0+(a1-a0)*i/24;return[x+r*Math.cos(t),y+r*Math.sin(t)]}))
  const rect=(P,a,b,c,d)=>line(P,[a,b],[c,b],[c,d],[a,d],[a,b])
  for(const [sport,[x,y],L,W,a,big] of site.courts){
    if(sport==='tennis')continue
    const l=(big?105:L-2)/2,w=(big?68:W-2)/2,c=Math.cos(a),s=Math.sin(a),P=(u,v)=>[x+c*u-s*v,y+s*u+c*v]
    rect(P,-l,-w,l,w);line(P,[0,-w],[0,w]);ring(P,0,0,Math.min(9.15,w*.3))
    const soccer=sport==='soccer',D=soccer?Math.min(16.5,l*.32):5.8,B=soccer?Math.min(20.16,w*.6):2.45
    for(const k of [-1,1]){
      rect(P,k*l,-B,k*(l-D),B)
      if(soccer){rect(P,k*l,-B*.45,k*(l-D/3),B*.45)}else ring(P,k*(l-1.5),0,Math.min(6.7,w*.85),k>0?Math.PI/2:-Math.PI/2,k>0?Math.PI*1.5:Math.PI/2)
    }
    if(big)for(let i=0;i<=6;i++){   // беговая дорожка: шесть кругов
      const r=36.8+i*1.22,h=43,q=[];for(let j=0;j<=20;j++){const t=-Math.PI/2+Math.PI*j/20;q.push([h+r*Math.cos(t),r*Math.sin(t)])}
      for(let j=0;j<=20;j++){const t=Math.PI/2+Math.PI*j/20;q.push([-h+r*Math.cos(t),r*Math.sin(t)])}
      line(P,...q,q[0])
    }
  }
  // река: бетонное русло ниже набережных, перепады, перила
  M.pen(0xf4f4f4,LAY.water)
  site.banks.forEach((lines,k)=>{
    const D=k?-.7:-2.9
    for(const c of lines)segments(c,(at,l)=>{
      if(l<.05)return
      split(at,l,k?8:2,(_,q)=>{
        const a=q(0,0),b=q(1,0)
        const H=onRoad(...q(.5,0),1)?ROAD-.3:WALK+.12   // под мостом стенка заканчивается ниже полотна
        M.quad(z(a,D),z(b,D),z(b,H),z(a,H));M.quad(z(b,D),z(a,D),z(a,H),z(b,H))
        if(l>14&&!k&&!onRoad(...q(.5,0),2)){
          M.bar(z(a,0),z(b,0),.45,WALK-.1,WALK+.2);M.pen(0xf4f4f4,LAY.water|METAL)
          M.bar(z(a,0),z(b,0),.07,WALK+1.12,WALK+1.2);M.bar(z(a,0),z(b,0),.04,WALK+.65,WALK+.69)
          const p=z(a,0);M.post(p[0],p[1],p[2]+WALK,p[2]+WALK+1.15,.06);M.pen(0xf4f4f4,LAY.water)
        }
      })
    })
  })
  for(const p of site.weirs)segments(p,(at,l)=>M.bar(z(at(0),0),z(at(l),0),.6,-2.9,-1.95))
  // взлётная полоса: осевая, края и «зебра» порога
  if(site.runways?.length||site.thresholds?.length){
    M.pen(0xb4b9bd,LAY.road|FLAT|PAINT)
    for(const [w,p] of site.runways)segments(p,(at,l)=>{
      for(let u=0;u<l;u+=50)strip(at(u),at(Math.min(l,u+30)),.9,ROAD+.04)
      split(at,l,25,(_,q)=>{for(const s of [-1,1])strip(q(0,s*(w/2-1.5)),q(1,s*(w/2-1.5)),.9,ROAD+.04)})
    })
    for(const [x,y,w,a] of site.thresholds){
      const c=Math.cos(a),s=Math.sin(a),P=(u,v)=>[x+c*u-s*v,y+s*u+c*v],n=Math.floor(w/3.6/2)
      for(let i=-n;i<n;i++)for(const d of [-15,0])strip(P(d,(i+.5)*3.6),P(d+15,(i+.5)*3.6),1.8,ROAD+.045)
    }
  }
  // железная дорога: щебень и рельсы
  if(site.rails?.length){
    for(const p of site.rails)segments(p,(at,l)=>split(at,l,14,(_,q)=>{
      if(!onRoad(...q(.5,0)))M.pen(0xd3cfc7,LAY.rail).bar(z(q(0,0),0),z(q(1,0),0),3,ROAD-.3,WALK+.2)
      M.pen(0x8f9498,LAY.rail|METAL);for(const s of [-.76,.76])M.bar(z(q(0,s),0),z(q(1,s),0),.12,WALK,WALK+.36)
    }))
  }
  M.pen(0xf4f4f4,LAY.water)
  // мосты: плита под дорогой и парапеты; пешеходные мостики — настил, ступени и перила
  for(const [w,p] of site.bridges)segments(p,(at,l)=>split(at,l,5,(_,q)=>{
    M.bar(z(q(0,0),0),z(q(1,0),0),w+1,ROAD-1.5,ROAD-.7)   // плита ниже полотна с запасом: на поперечном уклоне она не должна проступать сквозь асфальт
    for(const s of [-1,1])if(![1,1.8,2.6,3.4,4.2,5].some(o=>onRoad(...q(.5,s*(w/2+o)),.1))){   // между двумя полотнами рядом парапета нет
      M.bar(z(q(0,s*(w/2+.3)),0),z(q(1,s*(w/2+.3)),0),.35,ROAD-1.2,WALK+.85);M.bar(z(q(0,s*(w/2+.3)),0),z(q(1,s*(w/2+.3)),0),.1,WALK+1.1,WALK+1.2)}
  }))
  for(const [w,steps,p] of site.footbridges){
    const len=p.slice(1).reduce((s,q,i)=>s+Math.hypot(q[0]-p[i][0],q[1]-p[i][1]),0),g0=land.gz(...p[0]),g1=land.gz(...p.at(-1));let s=0
    segments(p,(at,l)=>{
      const H=u=>g0+(g1-g0)*(s+u)/len+WALK+.06,E=(u,v=0)=>[...at(u,v),H(u)]
      if(steps)for(let u=0;u<l;u+=.34)M.bar(E(u),E(Math.min(l,u+.36)),w,-.3,0)
      else M.bar(E(0),E(l),w,-.4,0)
      M.pen(0xf4f4f4,LAY.water|METAL)
      for(const k of [-1,1]){
        M.bar(E(0,k*w/2),E(l,k*w/2),.07,1.08,1.15);M.bar(E(0,k*w/2),E(l,k*w/2),.04,.55,.59)
        for(let u=0;u<=l;u+=1.5){const q=E(u,k*w/2);M.post(q[0],q[1],q[2]-.3,q[2]+1.1,.06)}
      }
      M.pen(0xf4f4f4,LAY.water)
      s+=l
    })
  }
}
