import {LAY} from './mesher.js'
import {track,stops} from './marking.js'
import {deckLines} from './viaducts.js'

// Рампы, тоннели и въезды в паркинги. Клетка рисует только те куски, что стоят в ней: mine(x, y). Вырез в рельефе под открытыми рампами рисует cellbuild.js (carve).
// Полотно — тот же асфальт, что на улице: оно уходит в общую сетку земли, поэтому на въезде нет ни шва, ни смены покрытия. Уклон нарастает и гаснет плавно.
const TOP=.30          // высота проезжей части над рельефом, та же, что у дороги (groundwork.js: ROAD)
const EASE=.24         // доля рампы, на которой уклон нарастает (и столько же — гаснет)
/** доля глубины на доле пути t: 0 — у земли, 1 — у портала */
export const dip=t=>{const e=EASE,k=1/(1-e);t=Math.min(1,Math.max(0,t));return t<e?k*t*t/(2*e):t>1-e?1-k*(1-t)**2/(2*e):k*(t-e/2)}
export const PARK=4.6  // ширина въезда в паркинг
/** ширина рампы на расстоянии d от её начала у земли: клином от ширины улицы */
export const flare=(w,mouth,d,l)=>{const t=Math.min(1,d/Math.min(18,l*.5));return mouth+(w-mouth)*t*t*(3-2*t)}
export function underpasses(land,F,put,site,mine,cloth){
  const pos=[],nor=[],kind=[],idx=[]
  const solid=(key,x,y,...o)=>{if(mine(x,y))put(key,x,y,...o)}
  const quad=(a,b,d,e,c)=>F.pen(c,LAY.ramps|32).quad(a,b,d,e)   // стены тоннеля тень не отбрасывают
  function strip(path,w,drop,o){
    const {covered,garage,beams,mouth=w,lanes,k:lay}=o,T=track(path),L=T.l,raw=[...stops(T,0,L,2)],g=(x,y)=>land.gz(x,y)
    // путь считается от портала; s — путь от земли, чтобы штрихи шли без сбоя
    const Q=raw.map(u=>{
      const [x,y,nx,ny]=T.at(u),W=covered?w:flare(w,mouth,L-u,L),h=covered?drop:drop*dip((L-u)/L),v=W/2,l=[x+nx*v,y+ny*v],r=[x-nx*v,y-ny*v],zl=g(...l)+TOP,zr=g(...r)+TOP
      return{u,x,y,nx,ny,W,h,l:[...l,zl-h],r:[...r,zr-h],lt:[...l,covered?zl-.8:zl+.12],rt:[...r,covered?zr-.8:zr+.12]}
    })
    const seed=Math.abs(Math.round(path[0][0]+path[0][1]*3))%256
    for(let i=1;i<Q.length;i++){
      const a=Q[i-1],b=Q[i],l=b.u-a.u,mx=(a.x+b.x)/2,my=(a.y+b.y)/2,ang=Math.atan2(b.y-a.y,b.x-a.x);if(!mine(mx,my))continue
      const n=pos.length/3,sl=Math.hypot((b.l[2]-a.l[2])/l,1),dx=(b.x-a.x)/l,dy=(b.y-a.y)/l,sz=(b.l[2]-a.l[2])/l
      for(const p of [a.r,b.r,b.l,a.l]){pos.push(...p);nor.push(-dx*sz/sl*127,-dy*sz/sl*127,127/sl,0);kind.push(lay)}
      idx.push(n,n+1,n+2,n,n+2,n+3)
      const at=(u,o)=>{const t=u/l,m=o*2/(a.W+b.W)+.5,v=(m-.5)*(a.W+(b.W-a.W)*t),z=(p,q)=>p[2]+(q[2]-p[2])*t,zr=z(a.r,b.r),zl=z(a.l,b.l);return[a.x+(b.x-a.x)*t+(a.nx+(b.nx-a.nx)*t)*v,a.y+(b.y-a.y)*t+(a.ny+(b.ny-a.ny)*t)*v,zr+(zl-zr)*m+.03]}
      if(!garage)deckLines(F,lanes,(a.W+b.W)/2,a.u+500,l,at,undefined,.6)
      // плёнка износа гаснет к началу спуска, как и уличная с другой стороны: тон асфальта сходится
      cloth.strip([a,b].map(q=>({x:q.x,y:q.y,z:(q.l[2]+q.r[2])/2+.045,nx:q.nx,ny:q.ny,u:q.u,w:q.W,e:covered?20:Math.min(20,L-q.u)})),0,seed,garage?6:lanes[3],garage?1:lanes[0])
      const low=Math.max(a.h,b.h)
      quad(a.l,b.l,b.lt,a.lt,0xf0f0ef);quad(b.r,a.r,a.rt,b.rt,0xf0f0ef)
      if(covered){
        quad(a.rt,b.rt,b.lt,a.lt,0xe6e6e6)
        if(i%3===1)for(const s of [-1,1])solid('ramps',a.x+a.nx*s*a.W*.31,a.y+a.ny*s*a.W*.31,a.lt[2]-.06,1.3,.22,.09,ang,0xffffff)
        continue
      }
      // бордюр безопасности внизу стены, парапет поверху; к началу спуска парапет сходит на нет
      // бруски сплошные: соседние отрезки делят один поперечник, поэтому на расширении нет ни ступенек, ни щелей
      const beam=(p,q,s,o0,o1,za,zb,c)=>{
        const P=(c,p,o,z)=>[p[0]+c.nx*s*o,p[1]+c.ny*s*o,z],A=[P(a,p,o0,za[0]),P(a,p,o0,za[1]),P(a,p,o1,za[1]),P(a,p,o1,za[0])],B=[P(b,q,o0,zb[0]),P(b,q,o0,zb[1]),P(b,q,o1,zb[1]),P(b,q,o1,zb[0])]
        for(const j of [0,1,2])s>0?quad(A[j],B[j],B[j+1],A[j+1],c):quad(B[j],A[j],A[j+1],B[j+1],c)
      }
      for(const [p,q,s] of [[a.l,b.l,1],[a.r,b.r,-1]]){
        const ang=Math.atan2(q[1]-p[1],q[0]-p[0]),k=Math.min(1,(L-(a.u+b.u)/2)/7),X=(p[0]+q[0])/2,Y=(p[1]+q[1])/2,nx=(a.nx+b.nx)/2*s,ny=(a.ny+b.ny)/2*s,za=g(p[0],p[1])+TOP,zb=g(q[0],q[1])+TOP,z=(za+zb)/2,H=c=>.2+.75*Math.min(1,(L-c.u)/7),ha=H(a),hb=H(b)
        if(low>.5)beam(p,q,s,-.3,.05,[p[2]-.02,p[2]+.24],[q[2]-.02,q[2]+.24],0xf0f0f0)
        beam(p,q,s,-.03,.4,[za-.2,za+ha],[zb-.2,zb+hb],0xf7f7f7)
        if(k>.6){beam(p,q,s,.16,.23,[za+ha+.36,za+ha+.43],[zb+hb+.36,zb+hb+.43],0xffffff);if(i%2)solid('ramps',X+nx*.2,Y+ny*.2,z+(ha+hb)/2+.2,.07,.07,.4,ang,0xffffff)}
      }
    }
    if(covered)return
    {   // язык внахлёст на уличный асфальт: на стыке нет просвета
      const a=Q[Q.length-1],b=Q[Q.length-2],l=a.u-b.u,dx=(a.x-b.x)/l*.5,dy=(a.y-b.y)/l*.5,n=pos.length/3
      if(mine(a.x,a.y)){for(const [p,f,h] of [[a.r,0,0],[a.r,1,-.012],[a.l,1,-.012],[a.l,0,0]]){pos.push(p[0]+dx*f,p[1]+dy*f,p[2]-h);nor.push(0,0,127,0);kind.push(lay)}idx.push(n,n+1,n+2,n,n+2,n+3)}
    }
    const e=Q[0],d=Q[1],ang=Math.atan2(d.y-e.y,d.x-e.x),z=g(e.x,e.y)+TOP   // портал
    solid('ramps',e.x,e.y,z+.05,.7,w+1.2,1.7,ang,0xf4f4f4)
    if(garage){solid('ramps',e.x-Math.cos(ang)*.25,e.y-Math.sin(ang)*.25,z-drop/2,.2,w,drop,ang,0xb9bdc0);for(let k=0;k<8;k++){const v=(k-3.5)*w/8;solid('ramps',e.x+Math.cos(ang)*.4+e.nx*v,e.y+Math.sin(ang)*.4+e.ny*v,z-.62,.1,w/8,.19,ang,k%2?0xdddddd:0xffffff)}}
    if(beams&&w>6)for(const u of stops(T,2.5,L,5)){const [x,y,nx,ny]=T.at(u),h=drop*dip((L-u)/L);if(h>2.6&&u>2)solid('ramps',x,y,g(x,y)+.28,.42,flare(w,mouth,L-u,L)+.7,.6,Math.atan2(-nx,ny),0xf7f7f7)}
  }
  // тоннель, который делится под землёй, записан двумя: общий въезд рисует более широкий
  const own=(t,p)=>!site.tunnels.some(q=>q!==t&&(q[0]>t[0]||q[0]===t[0]&&site.tunnels.indexOf(q)<site.tunnels.indexOf(t))&&[q[2],q[4]].some(r=>Math.hypot(r[0][0]-p[0][0],r[0][1]-p[0][1])<1&&Math.hypot(r[r.length-1][0]-p[p.length-1][0],r[r.length-1][1]-p[p.length-1][1])<1))
  for(const t of site.tunnels){
    const [w,d,a,b,e,lanes=[1,1,1,4],beams=0,m=[w,w]]=t
    // полосы заданы по ходу крытой части: первая рампа идёт ей навстречу, вторая — вместе с ней
    const back=lanes[2]?lanes:[lanes[0],lanes[0]-lanes[1],0,lanes[3]]
    if(own(t,a))strip(a,w,d,{beams,mouth:m[0],lanes:back,k:7});strip(b,w,d,{covered:true,lanes,k:7});if(own(t,e))strip(e,w,d,{beams,mouth:m[1],lanes,k:7})
  }
  for(const p of site.garages)strip(p,PARK,3.25,{garage:true,lanes:[1,1,1,6],k:6})
  return{pos,nor,kind,idx}
}
