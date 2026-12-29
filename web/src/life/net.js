// Дорожная и пешеходная сеть города (life.py → life.gzbin): рёбра между узлами, полосы, повороты, светофоры. Без Three.js, проверка — web/life.test.mjs.
// Полосы и повороты считаются по требованию: в работе всегда только то, что рядом с камерой.
export const KIND={motorway:0,trunk:1,primary:2,secondary:3,tertiary:4,unclassified:5,residential:6,living:7,service:8,foot:9,steps:10,crossing:11,side:12}
const SPEED=[85,65,56,52,44,36,28,16,13].map(v=>v/3.6)   // обычная скорость по виду дороги, м/с
export const ROAD=.30,WALK=.46                            // те же высоты, что у земли (groundwork.js)
const CELL=160,SIGNAL=45                                  // шаг таблицы быстрого поиска; светофоры ближе этого — один перекрёсток, м
const SIZE={i4:4,u4:4,i2:2,u2:2,u1:1},TYPE={i4:Int32Array,u4:Uint32Array,i2:Int16Array,u2:Uint16Array,u1:Uint8Array},DELTA=new Set(['nx','ny','ea','eb','sx','sy'])
export function parse(raw){
  const n=new DataView(raw).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,n))),out={}
  for(const k in H){
    const [t,at,m]=H[k],z=SIZE[t],src=new Uint8Array(raw,4+n+at,m*z),b=new Uint8Array(m*z)
    for(let j=0;j<z;j++)for(let i=0;i<m;i++)b[i*z+j]=src[j*m+i]
    const a=out[k]=new TYPE[t](b.buffer);if(DELTA.has(k))for(let i=1;i<m;i++)a[i]+=a[i-1]
  }
  return out
}
export const wrap=a=>a-Math.PI*2*Math.round(a/(Math.PI*2))
export const hash=n=>{n=Math.imul(n^n>>>15,2654435761);n=Math.imul(n^n>>>13,3266489917);return((n^n>>>16)>>>0)/4294967296}
// линия с длиной: точка и направление на пути s
export class Path{
  constructor(P){
    const n=P.length;this.n=n;this.x=new Float32Array(n);this.y=new Float32Array(n);this.z=new Float32Array(n);this.s=new Float32Array(n)
    // координаты города велики для float32 с шагом в миллиметры, но сантиметр сохраняется
    P.forEach((p,i)=>{this.x[i]=p[0];this.y[i]=p[1];this.z[i]=p[2]||0;if(i)this.s[i]=this.s[i-1]+Math.hypot(p[0]-P[i-1][0],p[1]-P[i-1][1])});this.len=this.s[n-1]
  }
  at(s,o){
    const S=this.s;let a=0,b=this.n-1;while(b-a>1){const m=a+b>>1;S[m]>s?b=m:a=m}
    const l=S[b]-S[a]||1e-6,t=(s-S[a])/l;o.x=this.x[a]+(this.x[b]-this.x[a])*t;o.y=this.y[a]+(this.y[b]-this.y[a])*t;o.z=this.z[a]+(this.z[b]-this.z[a])*t;o.i=a;return o
  }
}
export class Net{
  constructor(D,gz){
    Object.assign(this,D);this.gz=gz;const n=this.nx.length,m=this.ea.length;this.n=n;this.m=m
    this.off=new Uint32Array(m+1);for(let i=0;i<m;i++)this.off[i+1]=this.off[i]+this.ec[i]
    // рёбра узла: сначала дорожные (их deg), потом пешеходные
    const c=new Uint32Array(n+1);this.deg=new Uint8Array(n);for(let i=0;i<m;i++){c[this.ea[i]+1]++;c[this.eb[i]+1]++;if(this.ek[i]<9){this.deg[this.ea[i]]++;this.deg[this.eb[i]]++}}
    for(let i=0;i<n;i++)c[i+1]+=c[i];this.first=c;const put=c.slice(),list=this.list=new Uint32Array(m*2)
    for(const foot of[false,true])for(let i=0;i<m;i++)if(this.ek[i]>8===foot){list[put[this.ea[i]]++]=i*2;list[put[this.eb[i]]++]=i*2+1}   // чётное — ребро выходит из узла вперёд, нечётное — назад
    // какие рёбра рядом
    this.grid=new Map();this.long=new Float32Array(m)
    for(let i=0;i<m;i++){
      let x=this.nx[this.ea[i]],y=this.ny[this.ea[i]],l=0,last='';const add=(x,y)=>{const k=Math.floor(x/100/CELL)*4096+Math.floor(y/100/CELL);if(k!==last){last=k;const a=this.grid.get(k);a?a.at(-1)!==i&&a.push(i):this.grid.set(k,[i])}};add(x,y)
      for(let k=this.off[i];k<=this.off[i+1];k++){const end=k===this.off[i+1],u=end?this.nx[this.eb[i]]:x+this.px[k],v=end?this.ny[this.eb[i]]:y+this.py[k],d=Math.hypot(u-x,v-y);for(let q=1,w=Math.ceil(d/6000);q<=w;q++)add(x+(u-x)*q/w,y+(v-y)*q/w);l+=d;x=u;y=v}
      this.long[i]=l/100
    }
    this.lanes=new Map();this.turns=new Map();this.foot=new Map();this.clash=new Map();this.signals()
  }
  X(n){return this.nx[n]/100}
  Y(n){return this.ny[n]/100}
  points(i){   // [x, y, высота над землёй] вперёд
    let x=this.nx[this.ea[i]],y=this.ny[this.ea[i]];const P=[[x/100,y/100,this.ha[i]/100]]
    for(let k=this.off[i];k<this.off[i+1];k++){x+=this.px[k];y+=this.py[k];P.push([x/100,y/100,this.ph[k]/100])}
    P.push([this.X(this.eb[i]),this.Y(this.eb[i]),this.hb[i]/100]);return P
  }
  // направление ребра h (номер×2 + 1, если назад) у своего начала
  dir(h){
    const i=h>>1,back=h&1,P=this._d??=new Map();if(P.has(h))return P.get(h)
    let p=this.points(i);if(back)p.reverse();let k=1;while(k<p.length-1&&Math.hypot(p[k][0]-p[0][0],p[k][1]-p[0][1])<3)k++
    const a=Math.atan2(p[k][1]-p[0][1],p[k][0]-p[0][0]);P.set(h,a);return a
  }
  start(h){return h&1?this.eb[h>>1]:this.ea[h>>1]}
  end(h){return h&1?this.ea[h>>1]:this.eb[h>>1]}
  count(h){return h&1?this.em[h>>1]:this.el[h>>1]}   // полос в эту сторону
  *around(n,foot=false){for(let k=this.first[n]+(foot?this.deg[n]:0),e=foot?this.first[n+1]:this.first[n]+this.deg[n];k<e;k++)yield this.list[k]}
  // половина самой широкой дороги узла
  reach(n){let w=0;for(const h of this.around(n))w=Math.max(w,this.ew[h>>1]/20);return w}
  // сколько отступить от узла, чтобы не стоять на поперечной дороге
  trim(h){
    const n=this.start(h),a=this.dir(h);let t=this.nf[n]&2?4.2:1.6
    if(this.deg[n]>2)for(const o of this.around(n)){if(o>>1===h>>1)continue;const d=Math.abs(wrap(this.dir(o)-a));if(d<2.5)t=Math.max(t,this.ew[o>>1]/20/Math.max(.55,Math.sin(Math.min(d,Math.PI/2)))+(this.ek[o>>1]===8?1:2.6))}
    return Math.min(t,this.long[h>>1]*.42)
  }
  // полоса k (0 — правая) ребра h: своя линия со всеми высотами
  lane(h,k){
    const key=h*8+k;let L=this.lanes.get(key);if(L)return L
    const i=h>>1,w=this.ew[i]/10,mine=this.count(h),all=this.el[i]+this.em[i],P=this.points(i);if(h&1)P.reverse()
    // полосы делят полотно поровну; на узкой дороге встречные машины жмутся к краям
    const o=all===1?0:this.el[i]&&this.em[i]&&all===2?Math.max(w/4,Math.min(1.25,w/2-.9)):w/2-(k+.5)*w/all
    const Q=[],a=this.trim(h),b=this.trim(h^1),l=new Path(P),q={},r={};const S=[a];for(const s of l.s)if(s>a+.4&&s<l.len-b-.4)S.push(s);S.push(Math.max(a+.05,l.len-b))
    const fine=[S[0]];for(let j=1;j<S.length;j++){const d=S[j]-S[j-1],m=Math.ceil(d/9);for(let c=1;c<=m;c++)fine.push(S[j-1]+d*c/m)}
    for(const s of fine){
      l.at(Math.max(0,s-.8),q);l.at(Math.min(l.len,s+.8),r);const d=Math.hypot(r.x-q.x,r.y-q.y)||1,ux=(r.x-q.x)/d,uy=(r.y-q.y)/d;l.at(s,q)
      const x=q.x+uy*o,y=q.y-ux*o;Q.push([x,y,(q.z>.1||q.z<-.1?this.gz(q.x,q.y)+.035:this.gz(x,y))+ROAD+q.z])
    }
    L=new Path(Q);Object.assign(L,{key,h,k,of:mine,kind:this.ek[i],v:SPEED[this.ek[i]],cars:[],node:this.end(h),lane:true,deep:P.some(p=>p[2]<-6)});this.lanes.set(key,L);return L
  }
  // поворот с полосы A на полосу B
  turn(A,B){
    const key=A.key+'>'+B.key;let T=this.turns.get(key);if(T)return T
    const e=A.n-1,p=[A.x[e],A.y[e]],q=[B.x[0],B.y[0]],u=Math.atan2(A.y[e]-A.y[e-1],A.x[e]-A.x[e-1]),v=Math.atan2(B.y[1]-B.y[0],B.x[1]-B.x[0]),l=Math.hypot(q[0]-p[0],q[1]-p[1]),a=wrap(v-u),c=l*(.36+.1*Math.min(1,Math.abs(a)/2)),P=[],m=Math.max(2,Math.min(10,Math.ceil(l/1.6)))
    for(let i=0;i<=m;i++){
      const t=i/m,f=1-t,k0=f*f*f,k1=3*f*f*t,k2=3*f*t*t,k3=t*t*t,x=p[0]*k0+(p[0]+Math.cos(u)*c)*k1+(q[0]-Math.cos(v)*c)*k2+q[0]*k3,y=p[1]*k0+(p[1]+Math.sin(u)*c)*k1+(q[1]-Math.sin(v)*c)*k2+q[1]*k3
      P.push([x,y,A.z[e]*f+B.z[0]*t])
    }
    T=new Path(P);const r=T.len/Math.max(.02,Math.abs(a));Object.assign(T,{key,from:A,to:B,node:A.node,angle:a,v:Math.min(A.v,B.v,Math.sqrt(2.6*r)+.6),cars:[],lane:false});this.turns.set(key,T);return T
  }
  // мешают ли друг другу два поворота одного узла
  conflict(a,b){
    if(a===b||a.from===b.from)return false
    const k=a.key<b.key?a.key+'|'+b.key:b.key+'|'+a.key;let c=this.clash.get(k);if(c!==undefined)return c
    c=false;const p={},q={};for(let s=0;s<=a.len&&!c;s+=.9){a.at(s,p);for(let r=0;r<=b.len;r+=.9){b.at(r,q);if((p.x-q.x)**2+(p.y-q.y)**2<4.4){c=true;break}}}
    this.clash.set(k,c);return c
  }
  // тропа ребра h для пешехода
  trail(h){
    let L=this.foot.get(h);if(L)return L
    const P=this.points(h>>1);if(h&1)P.reverse();const l=new Path(P),Q=[],q={};for(let j=0,m=Math.max(1,Math.ceil(l.len/5));j<=m;j++){l.at(l.len*j/m,q);Q.push([q.x,q.y,this.gz(q.x,q.y)+q.z])}
    for(const p of P.slice(1,-1))Q.push([p[0],p[1],this.gz(p[0],p[1])+p[2],1]);
    if(P.length>2){const s=p=>{let b=1e9,r=0;for(let i=1;i<l.n;i++){const dx=l.x[i]-l.x[i-1],dy=l.y[i]-l.y[i-1],t=Math.max(0,Math.min(1,((p[0]-l.x[i-1])*dx+(p[1]-l.y[i-1])*dy)/(dx*dx+dy*dy||1))),d=Math.hypot(p[0]-l.x[i-1]-dx*t,p[1]-l.y[i-1]-dy*t);if(d<b-1e-3){b=d;r=l.s[i-1]+(l.s[i]-l.s[i-1])*t}}return r};Q.forEach(p=>p.push(s(p)));Q.sort((a,b)=>a.at(-1)-b.at(-1))}
    const seen=Q.filter((p,i)=>!i||Math.hypot(p[0]-Q[i-1][0],p[1]-Q[i-1][1])>.02);if(seen.length<2)seen.push([seen[0][0]+.02,seen[0][1],seen[0][2]])
    L=new Path(seen);const a=this.start(h),b=this.end(h);Object.assign(L,{h,kind:this.ek[h>>1],a,b,wa:this.deg[a]?this.reach(a)+.4:0,wb:this.deg[b]?this.reach(b)+.4:0});this.foot.set(h,L);return L
  }
  // ---- светофоры: узлы рядом работают вместе. Главная ось — самая широкая дорога, поперечная получает вторую половину цикла
  signals(){
    const S=[];for(let i=0;i<this.n;i++)if(this.nf[i]&1&&this.deg[i])S.push(i)
    const up=new Map(S.map(i=>[i,i])),root=i=>{while(up.get(i)!==i)i=up.get(i);return i},G=new Map(),key=i=>Math.floor(this.X(i)/SIGNAL)*4096+Math.floor(this.Y(i)/SIGNAL)
    for(const i of S){const k=key(i);for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(const j of G.get(k+a*4096+b)||[])if(Math.hypot(this.X(i)-this.X(j),this.Y(i)-this.Y(j))<SIGNAL)up.set(root(i),root(j));(G.get(k)||G.set(k,[]).get(k)).push(i)}
    this.light=new Map();const by=new Map()
    for(const i of S){const r=root(i);let c=by.get(r);if(!c)by.set(r,c={id:r,x:0,y:0,n:0,w:0,axis:0});c.x+=this.X(i);c.y+=this.Y(i);c.n++;for(const h of this.around(i))if(this.ew[h>>1]>c.w){c.w=this.ew[h>>1];c.axis=this.dir(h)}this.light.set(i,c)}
    this.crossings=[...by.values()];this.near=new Map()
    for(const c of this.crossings){c.x/=c.n;c.y/=c.n;c.period=64+Math.round(hash(c.id)*5)*4;c.shift=hash(c.id+7)*c.period;const k=Math.floor(c.x/100)*4096+Math.floor(c.y/100);(this.near.get(k)||this.near.set(k,[]).get(k)).push(c)}
  }
  // светофор у этой точки: переходы рядом с перекрёстком живут по его циклу
  lightAt(x,y){let best=null,d=48;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++)for(const c of this.near.get((Math.floor(x/100)+a)*4096+Math.floor(y/100)+b)||[]){const q=Math.hypot(c.x-x,c.y-y);if(q<d){d=q;best=c}}return best}
  // горит ли зелёный тем, кто едет или идёт под углом a. left — сколько секунд ещё нужно
  green(c,a,t,left=0){
    const p=((t+c.shift)%c.period+c.period)%c.period/c.period,main=Math.abs(Math.cos(a-c.axis))>.7071,e=left/c.period
    return main?p<.5-e:p>.55&&p<.95-e
  }
  // рёбра не дальше r от точки
  within(x,y,r,out=new Set()){
    for(let i=Math.floor((x-r)/CELL);i<=(x+r)/CELL;i++)for(let j=Math.floor((y-r)/CELL);j<=(y+r)/CELL;j++){const dx=Math.max(i*CELL-x,0,x-(i+1)*CELL),dy=Math.max(j*CELL-y,0,y-(j+1)*CELL);if(dx*dx+dy*dy<r*r)for(const e of this.grid.get(i*4096+j)||[])out.add(e)}
    return out
  }
  // забыть линии далеко от камеры
  prune(keep){for(const M of[this.lanes,this.foot])if(M.size>12000)for(const [k,L] of M)if(!keep.has(M===this.lanes?L.h>>1:k>>1)&&!L.cars?.length)M.delete(k);if(this.turns.size>20000){for(const [k,T] of this.turns)if(!T.cars.length)this.turns.delete(k);this.clash.clear()}}
}
