// Велосипеды и самокаты рядом с камерой: едут по дорожкам и тротуарам, притормаживают в поворотах и у дороги, объезжают прохожих. На лестницы не заезжают, в тупике растворяются.
import {ROAD,WALK,wrap} from './net.js'
import {random} from './drive.js'
const BASE=[1.7,2]   // велосипедов и самокатов на километр дорожки при 100 %
const BRAKE=2.4,ACC=1.3
export function makeRiders(net,max,traffic,crowd,seed=3){
  let all=[],paths=[],sum=[],want=[0,0],total=0,time=0,rest=0,id=0,cx=0,cy=0,R=0,rate=1,rnd=random(seed);const o={},o2={},near=new Map()
  const fits=i=>net.ek[i]>=9&&net.ek[i]!==10,half=L=>Math.max(.12,Math.min(1.3,net.ew[L.h>>1]/20-.3))
  function add(type,L,s,f){
    const r=rnd(),p={id:id++,type,kind:type?r<.62?3:4:r<.5?0:r<.72?1:2,L,s,f,out:false,v0:type?4.3+rnd()*1.4:4+rnd()*1.7,v:0,home:-(.15+rnd()*.6),o:0,seed:rnd(),size:.96+rnd()*.07,phase:rnd()*6.28,spin:rnd()*6.28,gait:1,roll:0,wait:0,next:null,x:0,y:0,z:0,yaw:0,pitch:0,on:false}
    p.v=p.v0*.8*rate;p.o=p.home*half(L);all.push(p);aim(p);p.x=p.tx;p.y=p.ty;p.z=p.tz;p.yaw=p.ta;return p
  }
  function aim(p){
    const L=p.L;L.at(p.s,o);L.at(Math.min(L.len,p.s+.8),o2);let dx=o2.x-o.x,dy=o2.y-o.y;if(L.len-p.s<.8){L.at(Math.max(0,p.s-.8),o2);dx=o.x-o2.x;dy=o.y-o2.y}
    const d=Math.hypot(dx,dy)||1;p.on=L.wa&&p.s<L.wa||L.wb&&L.len-p.s<L.wb;p.ta=Math.atan2(dy,dx);p.tx=o.x-dy/d*p.o;p.ty=o.y+dx/d*p.o;p.tz=o.z+(p.on?ROAD:WALK+.01)
  }
  function turn(p){   // прямо чаще; назад не разворачивается
    const L=p.L,A=[];for(const h of net.around(L.b,true))if(h>>1!==L.h>>1&&fits(h>>1))A.push(h);if(!A.length)return-1
    const a=net.dir(L.h^1)+Math.PI,W=A.map(h=>Math.max(.02,1.05+Math.cos(net.dir(h)-a))**2*(.4+net.eg[h>>1]/20));let r=rnd()*W.reduce((s,v)=>s+v,0);for(let i=0;i<A.length;i++){r-=W[i];if(r<0)return A[i]}return A[0]
  }
  function ride(p,dt){
    const L=p.L,left=L.len-p.s;let v0=p.v0*rate;const slow=(d,v)=>{v0=Math.min(v0,Math.sqrt(v*v+2*BRAKE*Math.max(0,d)))},bend=a=>5.5/(1+2.6*Math.abs(a))
    if(p.next==null&&left<14)p.next=turn(p)
    if(p.next>=0&&left<14)slow(left-.5,Math.max(1.3,bend(wrap(net.dir(p.next)-net.dir(L.h^1)-Math.PI))));if(p.next===-1&&left<4)p.out=true
    L.at(Math.min(L.len,p.s+3),o);L.at(Math.min(L.len,p.s+4),o2);if(left>4.5)slow(2,Math.max(1.4,bend(wrap(Math.atan2(o2.y-o.y,o2.x-o.x)-p.ta))))
    if(L.wb&&!p.on){const d=left-L.wb;if(d>-.4&&d<p.v*p.v/2/BRAKE+3){const c=net.lightAt(net.X(L.b),net.Y(L.b)),go=c?net.green(c,p.ta,time,Math.min(7,L.wb*2/3)):p.wait>7||!traffic?.danger(L.b);if(!go){slow(d-.6,0);if(p.v<.3)p.wait+=dt}else if(p.v>1)p.wait=0}}
    if(p.on){if(L.wa&&p.s<L.wa)traffic?.peds.set(L.a,time);if(L.wb&&left<L.wb)traffic?.peds.set(L.b,time);v0=Math.min(v0,3.6)}
    // люди и другие ездоки впереди на той же дорожке: сдвинуться в сторону, а если некуда — ехать за ними
    const w=half(L);let to=p.home*w;for(const q of near.get(L.h>>1)||[]){if(q===p)continue;const same=q.L.h===L.h,d=(same?q.s:L.len-q.s)-p.s;if(d<-.6||d>6)continue;const y=same?q.o:-q.o,vq=same?q.v0?q.v:q.gait*q.v:-1;if(vq>p.v+.2||Math.abs(y-to)>.75)continue
      const a=y+.8,b=y-.8,A=a<=w,B=b>=-w;if(A||B)to=A&&(!B||Math.abs(a-p.o)<Math.abs(b-p.o))?a:b;else if(d>.5)slow(d-1.3,Math.max(.7,vq))}
    p.o+=Math.max(-1.1*dt,Math.min(1.1*dt,to-p.o))*Math.min(1,p.v)
    p.v+=Math.max(-3.4*dt,Math.min(ACC*dt,v0-p.v));if(p.v<.05&&v0<.05)p.v=0;const m=p.v*dt;p.s+=m
    p.gait+=((p.v>.45?1:0)-p.gait)*Math.min(1,dt*6);p.spin=(p.spin+m/(p.type?.12:.34))%6.2831853;p.phase=(p.phase+m*1.35)%6.2831853
    if(p.s>=L.len){if(p.next==null)p.next=turn(p);if(p.next<0){p.s=L.len;p.v=0;p.out=true}else{const s=p.s-L.len;p.L=net.trail(p.next);p.next=null;p.s=Math.min(s,p.L.len)}}
    aim(p);const x=p.x,y=p.y,z=p.z,gap=Math.hypot(p.tx-x,p.ty-y),k=Math.min(1,dt*7,gap>.01?(p.v*1.5+.4)*dt/gap:1);p.x+=(p.tx-p.x)*k;p.y+=(p.ty-p.y)*k;p.z+=(p.tz-p.z)*Math.min(1,dt*9)
    const g=Math.hypot(p.x-x,p.y-y),t=wrap((g>.01?Math.atan2(p.y-y,p.x-x):p.yaw)-p.yaw)*Math.min(1,dt*8);p.yaw+=t;const e=dt>0?t/dt:0,q=Math.min(1,dt*4)
    p.roll+=((p.gait<.5?p.type?.03:.09:Math.max(-.35,Math.min(.35,-Math.atan(p.v*e/9.8))))-p.roll)*q;if(g>.01)p.pitch+=(Math.max(-.25,Math.min(.25,Math.atan2(p.z-z,g)))-p.pitch)*q
  }
  const count=t=>all.reduce((s,p)=>s+(!p.out&&p.type===t?1:0),0)
  return{
    get all(){return all},get want(){return want[0]+want[1]},speed(k){rate=Math.max(0,k)},
    // density — [велосипеды, самокаты]
    area(x,y,r,edges,density,fill){
      cx=x;cy=y;R=r;paths=[];sum=[];total=0;for(const i of edges){if(!fits(i)||net.long[i]<5)continue;const a=net.ea[i];if(Math.hypot(net.X(a)-x,net.Y(a)-y)>r+net.long[i])continue;total+=(.35+net.eg[i]/10)*net.long[i]/1000;paths.push(i);sum.push(total)}
      all=all.filter(p=>Math.hypot(p.x-x,p.y-y)<r*1.1+10);want=density.map((d,t)=>Math.min(max/2,total*BASE[t]*d));if(fill)this.balance(true,fill===2?0:1)
    },
    clear(){all=[];near.clear()},seed(n,t=0){this.clear();rnd=random(n);time=t;id=0;rest=0},
    balance(now=false,shown=1){
      for(const t of[0,1]){let n=Math.round(want[t])-count(t);if(n<0){for(let i=all.length-1;i>=0&&n<0;i--)if(!all[i].out&&all[i].type===t){all[i].out=true;n++}continue}
        if(!paths.length)continue;if(!now)n=Math.min(n,6)
        for(let q=0,m=n*4+4;q<m&&n>0;q++){const r=rnd()*total;let a=0,b=sum.length-1;while(a<b){const k=a+b>>1;sum[k]<r?a=k+1:b=k}
          const L=net.trail(paths[a]*2+(rnd()<.5?1:0)),s=rnd()*L.len;L.at(s,o);if(Math.hypot(o.x-cx,o.y-cy)>R||L.wa&&s<L.wa+.5||L.wb&&L.len-s<L.wb+1||all.some(p=>Math.abs(p.x-o.x)<2.6&&Math.abs(p.y-o.y)<2.6))continue;add(t,L,s,now?shown:0);n--}}
    },
    step(dt){
      if(dt<=0)return;time+=dt;near.clear();if(all.length){const E=new Set(all.map(p=>p.L.h>>1));for(const list of[crowd?.all||[],all])for(const p of list){const e=p.L.h>>1;if(E.has(e)){const a=near.get(e);a?a.push(p):near.set(e,[p])}}}
      for(const p of all){ride(p,dt);p.f=p.out?Math.max(0,p.f-dt*1.6):Math.min(1,p.f+dt*1.6)}
      rest+=dt;if(rest>.3){rest=0;all=all.filter(p=>!p.out||p.f>0);this.balance()}
    }
  }
}
