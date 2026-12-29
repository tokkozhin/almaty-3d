import {LAY,PAINT,FLAT,METAL} from './mesher.js'
import {WALK} from './groundwork.js'
import {LINES,WHITE} from './marking.js'

const SEED=P=>Math.abs(Math.round(P[0][0]*7+P[0][1]*13))%256
/** разметка полотна, поднятого или опущенного: полосы, середина, края. at(u, v) — точка на куске длиной l, open(k) — рисовать ли край со стороны k */
export function deckLines(F,[n,f,one],w,s,l,at,open=()=>true,rim=.32){
  F.pen(WHITE,LAY.road|FLAT|PAINT)
  const put=(a,b,v,t)=>F.quad(at(a,v-t/2),at(b,v-t/2),at(b,v+t/2),at(a,v+t/2)),W=w-.5
  for(let k=1;k<n;k++){
    const v=-W/2+W*k/n
    if(!one&&k===f&&n>2){for(const d of LINES[2].at)put(0,l,v+d,LINES[2].w);continue}
    const [on,off]=LINES[1].dash,P=on+off;for(let u=-(s%P);u<l;u+=P){const a=Math.max(0,u),b=Math.min(l,u+on);if(b-a>.2)put(a,b,v,LINES[1].w)}
  }
  if(n>1)for(const k of [-1,1])if(open(k))put(0,l,k*(w/2-rim),LINES[4].w)
}

// Дороги второго уровня: эстакады, путепроводы, надземные переходы (levels.py). Высота в точке — от земли, поэтому пандус сам приходит на уровень улицы.
// Низкая часть пандуса стоит на подпорных стенках, высокая — на опорах; опора не ставится посреди нижней дороги.
// Клетка получает эстакады целиком (стыки и общие парапеты считаются по всей линии), а рисует отрезки, середина которых в ней: mine(x, y). Опоры расставлены заранее (cells.py).
// F — копилка деталей, видных на любом расстоянии. Возвращает полотно: оно красится как земля.
// ghosts — [ширина, [[x, y, высота], …]]: полотна, которые рисует cuttings.js
export function viaducts(land,F,list,mine,cloth,ghosts=[]){
  const pos=[],nor=[],kind=[],idx=[]
  const deck=(a,b,c,d,k)=>{const n=pos.length/3;for(const p of [a,b,c,d]){pos.push(...p);nor.push(0,0,127,0);kind.push(k)}idx.push(n,n+1,n+2,n,n+2,n+3)}
  // стыки: у продолжения той же дороги общий поперечник и общая ширина; где полотна сливаются, парапета между ними нет
  const L=list.map(([w,walk,steps,raw,piers,lanes=[1,1,1,4]])=>({w,walk,steps,piers,lanes,P:raw.filter((p,i)=>!i||Math.hypot(p[0]-raw[i-1][0],p[1]-raw[i-1][1])>.05)})).filter(l=>l.P.length>1)
  const C=16,grid=new Map(),ends=new Map(),key=p=>Math.round(p[0]*2)+','+Math.round(p[1]*2)
  ;[...L,...ghosts.map(([w,P])=>({w,P,ghost:true}))].forEach((l,n)=>{
    if(!l.ghost)for(const e of [0,1]){const p=e?l.P.at(-1):l.P[0],q=e?l.P.at(-2):l.P[1],d=Math.hypot(p[0]-q[0],p[1]-q[1]),k=key(p);(ends.get(k)||ends.set(k,[]).get(k)).push({n,h:p[2],x:(p[0]-q[0])/d,y:(p[1]-q[1])/d})}
    if(!l.walk)for(let i=1;i<l.P.length;i++){
      const a=l.P[i-1],b=l.P[i],r=l.w/2+2
      for(let u=Math.floor((Math.min(a[0],b[0])-r)/C);u<=(Math.max(a[0],b[0])+r)/C;u++)for(let v=Math.floor((Math.min(a[1],b[1])-r)/C);v<=(Math.max(a[1],b[1])+r)/C;v++){const k=u*8192+v;(grid.get(k)||grid.set(k,[]).get(k)).push([n,a,b,l.w/2])}
    }
  })
  const merged=(n,x,y,h)=>(grid.get(Math.floor(x/C)*8192+Math.floor(y/C))||[]).some(([m,a,b,w])=>{
    if(m===n)return false
    const dx=b[0]-a[0],dy=b[1]-a[1],t=Math.min(1,Math.max(0,((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy)))
    return Math.hypot(a[0]+dx*t-x,a[1]+dy*t-y)<w+.1&&Math.abs(a[2]+(b[2]-a[2])*t-h)<1.3
  })
  const mate=(n,e)=>{   // самое прямое продолжение за концом e
    const l=L[n],p=e?l.P.at(-1):l.P[0],J=ends.get(key(p))||[],me=J.find(j=>j.n===n);let best=null,c=-.8
    if(me)for(const j of J)if(j.n!==n&&L[j.n].walk===l.walk&&Math.abs(j.h-p[2])<.5){const d=j.x*me.x+j.y*me.y;if(d<c){c=d;best=j}}
    return best&&{x:me.x-best.x,y:me.y-best.y,w:L[best.n].w}
  }
  const tilt=(p,x,y)=>{const k=1-Math.min(1,p[2]/1.5),z=land.gz(p[0],p[1]);return{tl:(land.gz(p[0]+x,p[1]+y)-z)*k||1e-9,tr:(land.gz(p[0]-x,p[1]-y)-z)*k}}   // у земли полотно лежит по её поперечному уклону
  for(const [n,{w,walk,steps,piers,lanes,P}] of L.entries()){
    const head=mate(n,0),tail=mate(n,1)
    // поперечник в каждой точке — по биссектрисе, поэтому полотно на повороте без щелей
    const Q=P.map((p,i)=>{
      const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],m=!i&&head||i===P.length-1&&tail,s=!i?-1:1,dx=m?m.x*s:b[0]-a[0],dy=m?m.y*s:b[1]-a[1],l=Math.hypot(dx,dy)||1,k=m&&!steps?(w+m.w)/2/w:1
      return{k,x:p[0],y:p[1],h:p[2],z:land.gz(p[0],p[1])+(walk?WALK:.335)+p[2],nx:-dy/l*k,ny:dx/l*k,...(walk?{}:tilt(p,-dy/l*k*w/2,dx/l*k*w/2))}
    })
    const at=(q,v,z=0)=>[q.x+q.nx*v,q.y+q.ny*v,q.z+z+(q.tl?Math.abs(v)/(w/2)*(v>0?q.tl:q.tr):0)],M=F,half=w/2,edge=half+(walk?.06:.45),thick=walk?.45:1.15
    let s=0;F.pen(walk?0xf4f4f4:0xf1f1f0,walk?LAY.paths:LAY.road)
    for(let i=1;i<Q.length;i++){
      const a=Q[i-1],b=Q[i],l=Math.hypot(b.x-a.x,b.y-a.y),low=!walk&&Math.max(a.h,b.h)<2.4
      if(!mine((a.x+b.x)/2,(a.y+b.y)/2)){s+=l;continue}
      if(steps){
        const n=Math.max(1,Math.round(l/.36)),mix=(t,k)=>a[k]+(b[k]-a[k])*t
        for(let j=0;j<n;j++){const q=t=>[mix(t,'x'),mix(t,'y'),mix((j+.5)/n,'z')];M.bar(q(j/n),q((j+1)/n),w,-.3,0)}
      }else deck(at(a,-half),at(b,-half),at(b,half),at(a,half),walk?3:7)
      const da=low?a.h+.6:thick,db=low?b.h+.6:thick
      if(!steps)M.quad(at(a,edge,-da),at(b,edge,-db),at(b,-edge,-db),at(a,-edge,-da))
      for(const k of [-1,1]){
        const o=k*edge,i0=k*half,mx=(a.x+b.x)/2+(a.nx+b.nx)/2*o*1.03,my=(a.y+b.y)/2+(a.ny+b.ny)/2*o*1.03
        if(!walk&&merged(n,mx,my,(a.h+b.h)/2))continue
        const q=k>0?(...v)=>M.quad(...v.reverse()):(...v)=>M.quad(...v),ta=walk?0:.85*Math.min(1,a.h/.8),tb=walk?0:.85*Math.min(1,b.h/.8),fa=walk?1:Math.min(1,a.h/.8),fb=walk?1:Math.min(1,b.h/.8)   // к земле парапет сходит на нет
        if(!steps)q(at(a,o,-da),at(b,o,-db),at(b,o,tb),at(a,o,ta))
        if(!walk){q(at(a,o,ta),at(b,o,tb),at(b,i0,tb),at(a,i0,ta));q(at(b,i0,0),at(a,i0,0),at(a,i0,ta),at(b,i0,tb))}
        const r=walk?1.1:1.2
        if(Math.max(fa,fb)<.3)continue
        F.pen(walk?0xf4f4f4:0xf1f1f0,(walk?LAY.paths:LAY.road)|METAL);M.bar(at(a,o,r*fa),at(b,o,r*fb),.07,-.04,.04);if(walk)M.bar(at(a,o,.58),at(b,o,.58),.04,-.02,.02)
        const m=Math.max(1,Math.round(l/2));for(let j=0;j<m;j++){const t=j/m,x=(u,v)=>u+(v-u)*t,A=at(a,o,ta),B=at(b,o,tb);M.post(x(A[0],B[0]),x(A[1],B[1]),x(A[2],B[2]),x(A[2],B[2])+(walk?r:.35*Math.min(fa,fb)),.06)}
        F.pen(walk?0xf4f4f4:0xf1f1f0,walk?LAY.paths:LAY.road)
      }
      // опоры
      for(const [k,t] of piers)if(k===i){
        const x=a.x+(b.x-a.x)*t,y=a.y+(b.y-a.y)*t,z=a.z+(b.z-a.z)*t,g=land.gz(x,y)
        if(walk)M.post(x,y,g,z-.4,.45)
        else{const c=w>9?[-w*.27,w*.27]:[0];for(const v of c)M.post(x+a.nx*v,y+a.ny*v,g,z-1.1,1.1);M.bar([x-a.nx*(half-.3),y-a.ny*(half-.3),z],[x+a.nx*(half-.3),y+a.ny*(half-.3),z],1.3,-1.9,-1.1)}
      }
      if(!walk){
        deckLines(F,lanes,w,s,l,(u,v)=>{const t=u/l,m=(p,k)=>p[k]+(b[k]-p[k])*t;return[m(a,'x')+m(a,'nx')*v,m(a,'y')+m(a,'ny')*v,m(a,'z')+(m(a,'tl')&&Math.abs(v)/(w/2)*m(a,v>0?'tl':'tr'))+.03]},k=>!merged(n,(a.x+b.x)/2+(a.nx+b.nx)/2*edge*k*1.03,(a.y+b.y)/2+(a.ny+b.ny)/2*edge*k*1.03,(a.h+b.h)/2))
        cloth.strip([[a,s],[b,s+l]].map(([q,u])=>({x:q.x,y:q.y,z:q.z+.045,nx:q.nx,ny:q.ny,u,w,e:Math.min(20,...(i===1&&q===a||i===Q.length-1&&q===b?[0]:[20]))})),0,SEED(P),lanes[3],lanes[0])
        F.pen(0xf1f1f0,LAY.road)
      }
      s+=l
    }
  }
  return{pos,nor,kind,idx}
}
