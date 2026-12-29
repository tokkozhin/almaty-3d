// Движение машин рядом с камерой. Каждая держит дистанцию (модель IDM), тормозит перед красным, пешеходом и занятым перекрёстком, поворачивает со своей полосы.
// Время идёт шагами, которые задаёт карта, случайные числа — свои: при одинаковых шагах и камере движение повторяется.
import {wrap} from './net.js'
// длина, база, доля в потоке. Порядок — тот же, что у форм в cars.js
export const FLEET=[{name:'седан',l:4.85,b:2.8,k:40},{name:'хэтчбек',l:4.05,b:2.5,k:13},{name:'кроссовер',l:4.6,b:2.68,k:30},{name:'внедорожник',l:4.9,b:2.8,k:10},{name:'фургон',l:5.6,b:3.4,k:5},{name:'автобус',l:12,b:6,k:2}]
const RUSH=[11,11,14,13,9,4.5,2.6,1.4,.8]   // машин на километр полосы при плотности 100 %
const ACC=1.7,BRAKE=2.6,GAP=2.1,HEAD=1.15,SEE=70
export const random=seed=>()=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
// номер цвета кузова: белых, чёрных и серых большинство, как на улицах города
const SHARE=[30,17,14,12,6,5,4,3,3,2,2,2],pickOf=(list,r)=>{let s=0;for(const v of list)s+=v;r*=s;for(let i=0;i<list.length;i++){r-=list[i];if(r<0)return i}return list.length-1}
export const colorOf=(type,r)=>type===5?12+(r*3|0):type===4&&r<.7?0:pickOf(SHARE,r)
export const typeOf=(r,bus=true)=>pickOf(FLEET.map((f,i)=>i===5&&!bus?0:f.k),r)
export function makeTraffic(net,max,seed=1){
  let cars=[],lanes=[],sum=[],want=0,time=0,rest=0,id=0,rnd=random(seed);const hold=new Map(),peds=new Map(),o={},o2={}
  const set=(car,seg,s)=>{car.seg=seg;car.s=s;seg.cars.push(car)}
  // куда ехать с полосы L: прямо чаще, на дорогу крупнее чаще; поворот — только со своего края
  function next(L){
    if(!L.outs){
      const a=net.dir(L.h^1)+Math.PI,out=[];for(const h of net.around(L.node)){if(h>>1===L.h>>1||!net.count(h))continue
        const n=net.count(h),t=wrap(net.dir(h)-a),big=Math.abs(t);if(big>2.7)continue
        const side=big<.6?0:t<0?-1:1,edge=side<0?L.k===0:side>0?L.k===L.of-1:true,kind=net.ek[h>>1],B=net.lane(h,side<0?0:side>0?n-1:Math.min(L.k,n-1));if(B.deep)continue
        out.push([B,(side?1:4)*(edge?1:.01)*Math.max(.03,Math.min(2.4,(9-kind)*.4)*(kind===8&&L.kind<8?.12:1))])}
      L.outs=out;L.odds=out.map(q=>q[1])
    }
    return L.outs.length?net.turn(L,L.outs[pickOf(L.odds,rnd())][0]):null
  }
  function plan(c){   // путь вперёд не короче SEE
    let l=c.seg.len-c.s;for(const q of c.way)l+=q.len
    while(l<SEE){const e=c.way.at(-1)||c.seg,n=e.lane?next(e):e.to;if(!n)break;c.way.push(n);l+=n.len}
  }
  function add(L,s,v,f=0,bus=true){
    const r=rnd(),type=typeOf(r,bus&&L.kind<5&&L.of>1),color=colorOf(type,rnd());
    const c={id:id++,type,color,l:FLEET[type].l,b:FLEET[type].b,v,a:0,f,out:false,stuck:0,way:[],prev:null,seg:null,s:0,spin:rnd()*6,steer:0,yaw:0,pitch:0,mood:.86+rnd()*.3,x:0,y:0,z:0,held:null,passed:null}
    c.seg=L;c.s=s;let i=L.cars.findIndex(q=>q.s<s);if(i<0)i=L.cars.length;L.cars.splice(i,0,c);cars.push(c);place(c);c.yaw=c.aim;return c
  }
  const drop=c=>{const i=c.seg.cars.indexOf(c);if(i>=0)c.seg.cars.splice(i,1);free(c)}
  const free=c=>{if(!c.held)return;const n=c.held.node,h=hold.get(n);if(h){const i=h.indexOf(c);if(i>=0)h.splice(i,1);if(!h.length)hold.delete(n)}c.held=null}
  // место на пути со сдвигом назад: задняя ось может быть ещё на прошлом куске
  function back(c,s,o){if(s>=0||!c.prev)return c.seg.at(s,o);const p=c.prev;if(p.len+s>=0||!c.prev2)return p.at(p.len+s,o);return c.prev2.at(c.prev2.len+p.len+s,o)}
  function place(c){
    back(c,c.s-c.l*.18,o);back(c,c.s-c.l*.18-c.b,o2);const dx=o.x-o2.x,dy=o.y-o2.y,d=Math.hypot(dx,dy)||1;c.x=(o.x+o2.x)/2;c.y=(o.y+o2.y)/2;c.z=(o.z+o2.z)/2;c.aim=Math.atan2(dy,dx);c.pitch=Math.atan2(o.z-o2.z,d)
  }
  const last=q=>q.cars[q.cars.length-1]
  // можно ли въехать на поворот T
  function enter(c,T,d,need){
    const n=T.node,sig=net.light.get(n),head=net.dir(T.from.h^1)+Math.PI
    if(sig&&c.passed!==sig){if(!net.green(sig,head,time,c.v>4?Math.min(3,d/Math.max(c.v,1)):0))return false}
    if((peds.get(n)??-9)>time-.35)return false
    if(net.deg[n]<3)return true
    if(c.held===T)return true
    if(d>need)return false
    const h=hold.get(n);if(h)for(const q of h)if(net.conflict(q.held,T))return false
    const e=last(T.to);if(e&&e.s-e.l<c.l*.6+1.2&&e.v<2)return false   // на той стороне нет места: перекрёсток не занимаем
    free(c);c.held=T;h?h.push(c):hold.set(n,[c]);return true
  }
  function drive(c,dt){
    plan(c);const v=c.v;let v0=c.seg.v*c.mood*rate,acc=1e9
    const follow=(gap,vl)=>{const s=GAP+Math.max(0,v*HEAD+v*(v-vl)/(2*Math.sqrt(ACC*BRAKE)));acc=Math.min(acc,-ACC*(s/Math.max(gap,.15))**2)}
    // ближайшая машина впереди и ближайшая точка, где надо остановиться
    let d=-c.s,seen=false,i=c.seg.cars.indexOf(c);const f=c.seg.cars[i-1];if(f){follow(f.s-f.l-c.s,f.v);seen=true}
    let seg=c.seg,front=i===0;d+=seg.len
    for(let k=0;k<c.way.length&&d<SEE;k++){
      const q=c.way[k]
      if(!q.lane){
        const need=v*v/(2*BRAKE)+7;if(d<need+14&&!(front&&enter(c,q,d,need))){follow(Math.max(.05,d-.3+GAP-.6),0);break}
        v0=Math.min(v0,Math.sqrt(q.v*q.v*rate*rate+2*1.6*Math.max(0,d)))
      }
      const e=last(q);if(!seen&&e){follow(d+e.s-e.l,e.v);seen=true}
      if(q.cars.length)front=false
      d+=q.len;seg=q
    }
    if(!c.way.length&&c.seg.len-c.s<9)c.out=true   // тупик: машина заехала во двор
    acc=(acc>1e8?0:acc)+ACC*(1-(v/Math.max(.3,v0))**4);if(!rate)acc=v>0?Math.min(acc,-2.2):0;acc=Math.max(-7,Math.min(ACC,acc));c.a+=(acc-c.a)*Math.min(1,dt*8)
    c.v=Math.max(0,v+acc*dt);let m=c.v*dt;if(f)m=Math.max(0,Math.min(m,f.s-f.l-c.s-.4));c.s+=m;c.stuck=c.v<.15&&rate?c.stuck+dt:0;c.spin=(c.spin+m/.335)%6.2831853
    while(c.s>c.seg.len){
      const n=c.way.shift(),s=c.s-c.seg.len;if(!n){c.s=c.seg.len;c.v=0;c.out=true;break}
      const at=c.seg.cars.indexOf(c);c.seg.cars.splice(at,1);if(!n.lane){const sig=net.light.get(n.node);if(sig)c.passed=sig}
      c.prev2=c.prev;c.prev=c.seg;set(c,n,s)
    }
    if(c.held&&c.seg.lane&&c.seg!==c.held.from&&c.s>c.l*.8)free(c)
    if(c.passed&&c.seg.lane&&c.s>30)c.passed=null
    const y=c.aim;place(c);const t=wrap(c.aim-y);c.steer+=(Math.max(-.6,Math.min(.6,m>.004?Math.atan(t/m*c.b):c.steer))-c.steer)*Math.min(1,dt*6);c.yaw=c.aim
  }
  let rate=1,cx=0,cy=0,R=0
  const T={
    get cars(){return cars},get want(){return want},get time(){return time},peds,
    speed(k){rate=Math.max(0,k)},
    // круг, в котором живёт движение: рёбра edges и плотность density. fill — заполнить сразу
    area(x,y,r,edges,density,fill){
      cx=x;cy=y;R=r;lanes=[];sum=[];want=0
      for(const i of edges){if(net.ek[i]>8)continue;for(const h of[i*2,i*2+1])for(let k=0;k<net.count(h);k++){const L=net.lane(h,k);if(L.deep||L.len<6)continue;const m=Math.floor(L.n/2);if(Math.hypot(L.x[m]-x,L.y[m]-y)>r+L.len/2)continue;want+=RUSH[L.kind]*L.len/1000*density;lanes.push(L);sum.push(want)}}
      cars=cars.filter(c=>Math.hypot(c.x-x,c.y-y)<r*1.12+20||(drop(c),false));if(want>max)want=max
      if(fill)this.balance(true,fill===2?0:1)
    },
    clear(){for(const c of cars)drop(c);cars=[];hold.clear();peds.clear()},
    seed(n,t=0){this.clear();rnd=random(n);time=t;id=0;rest=0},
    // добавить недостающие машины, лишние убрать
    balance(all=false,shown=1){
      if(!lanes.length)return;const total=sum.at(-1);let n=Math.round(want)-cars.reduce((s,c)=>s+(c.out?0:1),0)
      if(n<0){for(let i=cars.length-1;i>=0&&n<0;i--)if(!cars[i].out){cars[i].out=true;n++}return}
      for(let q=0,tries=all?n*3:Math.min(40,n*3);q<tries&&n>0;q++){
        const r=rnd()*total;let a=0,b=sum.length-1;while(a<b){const m=a+b>>1;sum[m]<r?a=m+1:b=m}
        const L=lanes[a],s=Math.min(L.len-.1,5+rnd()*(L.len-5)),v=L.v*.75*rate;if(L.len<8||Math.hypot(L.x[0]-cx,L.y[0]-cy)>R+L.len)continue
        if(L.cars.some(c=>c.s>s?c.s-c.l-s<4+v*.6:s-c.s<14+c.v*.6))continue
        const f=add(L,s,L.len-s<v*3?v*.3:v,all?shown:0,L.len>30&&s>14);if(s<f.l&&f.type===5)f.out=true;n--
      }
    },
    step(dt){
      if(dt<=0)return;time+=dt
      for(const c of cars){drive(c,dt);if(c.stuck>75)c.out=true;c.f=c.out?Math.max(0,c.f-dt*1.6):Math.min(1,c.f+dt*1.6)}
      if(cars.some(c=>c.out&&c.f<=0))cars=cars.filter(c=>!(c.out&&c.f<=0)||(drop(c),false))
      rest+=dt;if(rest>.25){rest=0;this.balance();for(const [n,t] of peds)if(t<time-2)peds.delete(n)}
    },
    // едет ли кто-нибудь к узлу n так, что пешеходу лучше подождать
    danger(n){for(const h of net.around(n)){const g=h^1;for(let k=0;k<net.count(g);k++){const L=net.lanes.get(g*8+k);for(const c of L?.cars||[]){const d=L.len-c.s;if(c.v>1.5&&d<c.v*2.4+3)return true}}}
      return!!hold.get(n)?.length}
  }
  return T
}
