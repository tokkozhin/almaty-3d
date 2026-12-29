// Прохожие рядом с камерой: идут по дорожкам, тротуарам и лестницам, парами и по одному, останавливаются, переходят дорогу на зелёный или когда машин нет.
import {ROAD,WALK,wrap} from './net.js'
import {random} from './drive.js'
const PACE=13   // прохожих на километр дорожки при количестве 100 % и обычной людности
export function makeCrowd(net,max,traffic,seed=2){
  let all=[],paths=[],sum=[],want=0,time=0,rest=0,id=0,cx=0,cy=0,R=0,rate=1,rnd=random(seed);const o={},o2={}
  function add(L,s,f,mate){
    const p={id:id++,L,s,f,out:false,o:mate?mate.o+(mate.o>0?-.62:.62):(rnd()-.5)*Math.min(1.7,net.ew[L.h>>1]/10-.6),v:mate?mate.v:1.02+rnd()*.5,seed:rnd(),kind:0,size:1,phase:rnd()*6.28,gait:1,stop:0,wait:0,mate:mate||null,x:0,y:0,z:0,yaw:0,on:false}
    const r=rnd();p.kind=r<.47?0:r<.76?1:2;p.size=mate&&rnd()<.3?.62+rnd()*.16:.93+rnd()*.12;if(p.size<.8)p.kind=0
    all.push(p);aim(p);p.x=p.tx;p.y=p.ty;p.z=p.tz;p.yaw=p.ta;return p
  }
  function aim(p){   // где он должен быть и куда смотреть
    const L=p.L;L.at(p.s,o);L.at(Math.min(L.len,p.s+.5),o2);let dx=o2.x-o.x,dy=o2.y-o.y;if(L.len-p.s<.5){L.at(Math.max(0,p.s-.5),o2);dx=o.x-o2.x;dy=o.y-o2.y}
    const d=Math.hypot(dx,dy)||1;p.on=L.wa&&p.s<L.wa||L.wb&&L.len-p.s<L.wb;const k=L.kind===10||L.kind===12?.45:1
    p.ta=Math.atan2(dy,dx);p.tx=o.x-dy/d*p.o*k;p.ty=o.y+dx/d*p.o*k;p.tz=o.z+(p.on?ROAD:WALK+.01)
  }
  // куда дальше из узла n: не назад, если есть выбор
  function turn(p){
    const L=p.L,n=L.b,A=[];for(const h of net.around(n,true))if(h>>1!==L.h>>1)A.push(h);if(!A.length)return L.h^1
    if(p.mate&&!p.mate.out&&p.mate.L!==L&&A.includes(p.mate.L.h))return p.mate.L.h
    const a=net.dir(L.h^1)+Math.PI,W=A.map(h=>(1.25+Math.cos(net.dir(h)-a))*(.4+net.eg[h>>1]/20));let r=rnd()*W.reduce((s,v)=>s+v,0);for(let i=0;i<A.length;i++){r-=W[i];if(r<0)return A[i]}return A[0]
  }
  function walk(p,dt){
    const L=p.L;let v=p.v*rate*(L.kind===10?.6:1)
    if(!rate)v=0;else if(p.stop>0){p.stop-=dt;v=0}else if(!p.on&&!p.mate&&rnd()<dt*.004){p.stop=4+rnd()*16;v=0}
    // перед дорогой: подождать зелёного или просвета. Кто уже на дороге, идёт до конца
    if(L.wb&&!p.on){
      const d=L.len-p.s-L.wb
      if(d<.5&&d>-.4&&v>0){const c=net.lightAt(net.X(L.b),net.Y(L.b)),go=c?net.green(c,p.ta,time,Math.min(9,L.wb*1.5/p.v)):p.wait>9||!traffic?.danger(L.b);if(!go){v=0;p.wait+=dt}else p.wait=0}
    }
    if(p.on){if(L.wa&&p.s<L.wa)traffic?.peds.set(L.a,time);if(L.wb&&L.len-p.s<L.wb)traffic?.peds.set(L.b,time);v*=1.15}
    p.gait+=((v>0?1:0)-p.gait)*Math.min(1,dt*7);p.s+=v*dt;p.phase=(p.phase+v*dt*4.3/p.size)%6.2831853
    if(p.s>=L.len){const s=p.s-L.len;p.L=net.trail(turn(p));p.s=Math.min(s,p.L.len);if(p.L.h===(L.h^1))p.o=-p.o}
    aim(p);const k=Math.min(1,dt*5);p.x+=(p.tx-p.x)*k;p.y+=(p.ty-p.y)*k;p.z+=(p.tz-p.z)*Math.min(1,dt*9);p.yaw+=wrap(p.ta-p.yaw)*Math.min(1,dt*6)
  }
  return{
    get all(){return all},get want(){return want},speed(k){rate=k},
    area(x,y,r,edges,density,fill){
      cx=x;cy=y;R=r;paths=[];sum=[];want=0
      for(const i of edges){if(net.ek[i]<9)continue;const a=net.ea[i];if(Math.hypot(net.X(a)-x,net.Y(a)-y)>r+net.long[i])continue;want+=PACE*net.eg[i]/10*net.long[i]/1000*density;paths.push(i);sum.push(want)}
      all=all.filter(p=>Math.hypot(p.x-x,p.y-y)<r*1.1+10);want=Math.min(want,max);if(fill)this.balance(true,fill===2?0:1)
    },
    clear(){all=[]},seed(n,t=0){all=[];rnd=random(n);time=t;id=0;rest=0},
    balance(now=false,shown=1){
      if(!paths.length)return;let n=Math.round(want)-all.reduce((s,p)=>s+(p.out?0:1),0)
      if(n<0){for(let i=all.length-1;i>=0&&n<0;i--)if(!all[i].out){all[i].out=true;n++}return}
      if(!now)n=Math.min(n,25)
      const total=sum.at(-1);for(let q=0,m=n*2+4;q<m&&n>0;q++){const r=rnd()*total;let a=0,b=sum.length-1;while(a<b){const k=a+b>>1;sum[k]<r?a=k+1:b=k}
        const L=net.trail(paths[a]*2+(rnd()<.5?1:0)),s=rnd()*L.len;L.at(s,o);if(Math.hypot(o.x-cx,o.y-cy)>R||L.wa&&s<L.wa+.5||L.wb&&L.len-s<L.wb+.5)continue
        const p=add(L,s,now?shown:0);n--;if(rnd()<.3&&n>0){add(L,s,p.f,p);n--}}
    },
    step(dt){
      if(dt<=0)return;time+=dt;for(const p of all){walk(p,dt);p.f=p.out?Math.max(0,p.f-dt*1.6):Math.min(1,p.f+dt*1.6)}
      rest+=dt;if(rest>.3){rest=0;all=all.filter(p=>!p.out||p.f>0);this.balance()}
    }
  }
}
