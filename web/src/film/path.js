// Математика съёмки без браузера: ключи параметров, разгон, гладкие траектории. Проверяется в web/film.test.mjs.
// Точка — [x, y, z]: метры на восток, на север и вверх, z — над уровнем рельефа карты (не над землёй).
export const clamp=(v,a,b)=>Math.min(b,Math.max(a,v)),mix=(a,b,k)=>a+(b-a)*k
export const sub=(a,b)=>a.map((v,i)=>v-b[i]),len=a=>Math.hypot(...a),far=(a,b)=>len(sub(a,b))
const minutes=v=>{const m=typeof v==='string'&&/^(\d{1,2}):(\d\d)(?::(\d\d))?$/.exec(v);return m?+m[1]*60+ +m[2]+(+m[3]||0)/60:v}
export const value=v=>{const q=minutes(v);if(typeof q!=='number'&&typeof q!=='boolean'||Number.isNaN(q))throw new Error('Не число: '+JSON.stringify(v));return q}

// ---- ключи: [[секунда, значение, переход]…]. Переход к следующему ключу: smooth (по умолчанию), linear, hold.
// smooth не перелетает за значения ключей, на первом и последнем ключе и на вершинах скорость равна нулю. loose — [начало, конец] без остановки
export function track(list,loose=[false,false]){
  if(!Array.isArray(list))list=[[0,list]]
  const K=list.map(([t,v,e='smooth'])=>{if(!Number.isFinite(t))throw new Error('У ключа нет времени: '+JSON.stringify([t,v]));v=value(v);if(typeof v==='boolean'){if(e!=='smooth'&&e!=='hold'&&e!=='linear'&&!(e>=0&&e<=60))throw new Error('Плавность — секунды от 0 до 60: '+e);return{t,v,e:'hold'}}if(!['smooth','linear','hold'].includes(e))throw new Error('Неизвестный переход '+e);return{t,v,e}}).sort((a,b)=>a.t-b.t),n=K.length
  if(!n)throw new Error('Пустой список ключей')
  for(let i=1;i<n;i++)if(K[i].t===K[i-1].t)throw new Error('Два ключа в одну секунду: '+K[i].t)
  const d=K.slice(1).map((k,i)=>(k.v-K[i].v)/(k.t-K[i].t)),m=K.map((k,i)=>{if(!i||i===n-1)return n>1&&loose[i?1:0]?d[i?n-2:0]:0;if(d[i-1]*d[i]<=0)return 0;const a=K[i].t-K[i-1].t,b=K[i+1].t-K[i].t;return 3*(a+b)/((2*b+a)/d[i-1]+(b+2*a)/d[i])})
  return t=>{
    if(t<=K[0].t)return K[0].v;if(t>=K[n-1].t)return K[n-1].v
    let i=0;while(t>=K[i+1].t)i++;const a=K[i],b=K[i+1],h=b.t-a.t,q=(t-a.t)/h;if(a.e==='hold')return a.v;if(a.e==='linear')return mix(a.v,b.v,q)
    const q2=q*q,q3=q2*q;return(2*q3-3*q2+1)*a.v+(q3-2*q2+q)*h*m[i]+(3*q2-2*q3)*b.v+(q3-q2)*h*m[i+1]
  }
}

// ---- тогл слоя → доля показа 0…1. Третье число ключа — за сколько секунд слой проявится или погаснет, начиная с секунды ключа; без него — SOFT, 0 — сразу.
// До первого ключа слой такой же, как в нём: чтобы он появился позже, нужен ключ «выключено» на нулевой секунде
export const SOFT=1
export function fades(list){
  if(!Array.isArray(list))list=[[0,list]]
  const K=list.map(([t,v,e])=>({t,v:value(v)?1:0,d:typeof e==='number'?e:e==='hold'?0:SOFT})).sort((a,b)=>a.t-b.t),go=(x,k,t)=>k.d<=0?k.v:x<k.v?Math.min(k.v,x+(t-k.t)/k.d):Math.max(k.v,x-(t-k.t)/k.d)
  const share=t=>{let x=K[0].v,i=1;for(;i<K.length&&K[i].t<=t;i++)x=go(x,K[i],Math.min(t,K[i+1]?.t??1e9));return x*x*(3-2*x)}
  // смены, которые идут на секунде t: [начало, длительность]
  share.turn=t=>{for(let i=K.length-1;i>0;i--)if(K[i].t<=t+1e-6)return K[i].v!==K[i-1].v&&K[i].d>0&&t<K[i].t+K[i].d?[K[i].t,K[i].d]:null;return null}
  share.any=K.some(k=>k.v);return share
}

// ---- разгон и торможение: доли длительности, за которые скорость плавно растёт от нуля и падает до нуля. Между ними скорость ровная
export const EASE={soft:[.3,.3],linear:[0,0],in:[.4,0],out:[0,.4],gentle:[.5,.5]}
export function ease(e='soft'){
  const [a,b]=Array.isArray(e)?e:EASE[e]||(()=>{throw new Error('Неизвестный разгон '+e)})();if(!(a>=0&&b>=0&&a+b<=1))throw new Error('Разгон и торможение вместе больше длительности')
  const I=q=>q*q*q-q*q*q*q/2,v=1/(1-(a+b)/2)   // интеграл smoothstep
  return u=>{u=clamp(u,0,1);let s=u<a?a*I(u/a):u-a/2;if(b&&u>1-b)s=1-a/2-b/2-b*I((1-u)/b);return clamp(s*v,0,1)}
}

// ---- гладкая кривая через точки: кубический сплайн, без скачков скорости и ускорения
function spline(U,Y){
  const n=U.length;if(n===1)return()=>Y[0];if(n===2)return u=>mix(Y[0],Y[1],(u-U[0])/(U[1]-U[0]))
  const h=U.slice(1).map((u,i)=>u-U[i]),M=new Array(n).fill(0),c=[],d=[]
  for(let i=1;i<n-1;i++){const w=2*(h[i-1]+h[i])-(i>1?h[i-1]*c[i-1]:0);c[i]=h[i]/w;d[i]=(6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])-(i>1?h[i-1]*d[i-1]:0))/w}
  for(let i=n-2;i>0;i--)M[i]=d[i]-(i<n-2?c[i]*M[i+1]:0)
  return u=>{let i=0;while(i<n-2&&u>U[i+1])i++;const a=(U[i+1]-u)/h[i],b=1-a;return a*Y[i]+b*Y[i+1]+((a**3-a)*M[i]+(b**3-b)*M[i+1])*h[i]*h[i]/6}
}
export function curve(P){
  const U=[0];for(let i=1;i<P.length;i++){const d=far(P[i],P[i-1]);if(d<.01)throw new Error('Две точки пути стоят на одном месте: '+(i-1)+' и '+i);U.push(U[i-1]+Math.sqrt(d))}
  const S=P[0].map((_,k)=>spline(U,P.map(p=>p[k]))),at=u=>S.map(f=>f(u)),N=Math.max(2,P.length*200),L=[0],end=U.at(-1);let p=at(0)
  for(let i=1;i<=N;i++){const q=at(end*i/N);L.push(L[i-1]+far(p,q));p=q}
  // s — пройденные метры → параметр кривой
  const param=s=>{let a=0,b=N;while(b-a>1){const m=a+b>>1;L[m]<=s?a=m:b=m}const d=L[b]-L[a];return end*(a+(d?clamp((s-L[a])/d,0,1):0))/N}
  const metres=u=>{const q=clamp(u/end,0,1)*N,i=Math.min(N-1,Math.floor(q));return mix(L[i],L[i+1],q-i)}
  return{length:L[N],knots:U,param,metres,at,point:s=>at(param(s))}
}

// ---- движение камеры → t (секунды плана) → {pos, look}. find(цель) даёт точку [x, y, z], gz(x, y) — высоту земли
const pair=(v,d)=>v==null?[d,d]:Array.isArray(v)?v:[v,v]
export function motion(m,sec,{find,gz}){
  const go=ease(m.ease),spot=(p,h=0)=>{if(p.length!==2&&p.length!==3||!p.every(Number.isFinite))throw new Error('Точка камеры — [x, y, высота над землёй]: '+JSON.stringify(p));return[p[0],p[1],gz(p[0],p[1])+(p[2]??h)]}
  const goal=v=>typeof v==='string'?find(v):spot(v)
  if(m.move==='orbit'){
    const c=goal(m.target),[r0,r1]=pair(m.radius,400),[h0,h1]=pair(m.height,150),[a0,a1]=pair(m.angle,0),[l0,l1]=pair(m.lift,0),g=gz(c[0],c[1])
    if(!(r0>0&&r1>0))throw new Error('Радиус облёта должен быть больше нуля')
    return t=>{const q=go(t/sec),a=mix(a0,a1,q)*Math.PI/180,r=r0*(r1/r0)**q;return{pos:[c[0]+Math.sin(a)*r,c[1]+Math.cos(a)*r,g+mix(h0,h1,q)],look:[c[0],c[1],c[2]+mix(l0,l1,q)]}}
  }
  if(m.move==='path'){
    const P=m.points;if(!P?.length)throw new Error('Для пути нужны точки');const A=P.map(p=>spot(p.at,50)),dated=P.filter(p=>p.sec!=null).length
    if(P.some(p=>p.look)&&!P.every(p=>p.look))throw new Error('look: укажите у всех точек или ни у одной')
    if(P.length===1){const look=P[0].look?goal(P[0].look):m.target?goal(m.target):null;if(!look)throw new Error('Одна точка: укажите, куда смотреть (look или target)');return()=>({pos:[...A[0]],look:[...look]})}
    if(dated&&dated!==P.length)throw new Error('Время точек (sec): укажите у всех или ни у одной')
    // точки поставлены по времени: путь и взгляд — одна кривая, поэтому камера может стоять на месте и только поворачиваться, а может и замереть
    if(dated&&P.every(p=>p.look)){
      const W=.3,Q=P.map((p,i)=>[...A[i],...goal(p.look).map(v=>v*W)]),keep=[0],on=[0];for(let i=1;i<Q.length;i++){if(far(Q[i],Q[keep.at(-1)])>=.01)keep.push(i);on.push(keep.length-1)}
      const cut=q=>({pos:q.slice(0,3),look:q.slice(3).map(v=>v/W)});if(keep.length===1)return()=>cut(Q[0])
      const C=curve(keep.map(i=>Q[i])),when=track(P.map((p,i)=>[p.sec,C.metres(C.knots[on[i]])]),{linear:[true,true],in:[false,true],out:[true,false]}[m.ease]);return t=>cut(C.point(when(t)))
    }
    const C=curve(A),when=dated?track(P.map((p,i)=>[p.sec,C.metres(C.knots[i])])):t=>go(t/sec)*C.length
    // куда смотреть: общая цель, своя у каждой точки или вперёд по ходу
    let see
    if(P[0].look){const G=P.map(p=>goal(p.look)),S=[0,1,2].map(k=>spline(C.knots,G.map(p=>p[k])));see=s=>{const u=C.param(s);return S.map(f=>f(u))}}
    else if(m.target){const c=goal(m.target);see=()=>c}
    else{const d=m.ahead??150,E=C.length,tan=sub(C.point(E),C.point(E-.5)).map(v=>v*2),drop=m.drop??0;see=s=>{const q=s+d,p=q<=E?C.point(q):C.point(E).map((v,i)=>v+tan[i]*(q-E));return[p[0],p[1],p[2]-drop]}}
    return t=>{const s=when(t);return{pos:C.point(s),look:see(s)}}
  }
  throw new Error('Неизвестное движение камеры '+m.move+'. Есть orbit и path')
}

// объектив в мм полного кадра (длинная сторона 36 мм) ⇄ вертикальный угол
export const fov=(mm,aspect)=>2*Math.atan(18/Math.max(aspect,1)/mm)*180/Math.PI,mm=(fov,aspect)=>18/Math.max(aspect,1)/Math.tan(fov*Math.PI/360)
// дрожание руки: сумма несовпадающих волн, −1…1
export const wobble=(t,k)=>(Math.sin(t*2.1+k*1.7)+.6*Math.sin(t*4.7+k*4.1)+.3*Math.sin(t*9.3+k*2.9))/1.9

// изометрия: 0 — обычный объектив, 1 — почти параллельный взгляд, как у карты. Камера отходит ровно настолько, чтобы место в середине кадра осталось того же размера
export const ISO=2
export function flatten(pos,look,f,k){if(!(k>0)||f<=ISO)return{pos,fov:f};const g=f*(ISO/f)**k,K=Math.tan(f*Math.PI/360)/Math.tan(g*Math.PI/360);return{pos:look.map((v,i)=>v+(pos[i]-v)*K),fov:g}}

// ---- сценарий целиком. names — Map ключ → пределы, spec режимов из registry.js
export const CAMERA={whiteSky:[0,100],lens:[8,400],roll:[-180,180],dof:[0,100],focus:[1,50000],shake:[0,5],shadow:[0,3],time:[0,1440],sunAlt:[-20,89],sunAz:[-720,720],photo:[0,100],grow:[0,1],iso:[0,1],bright:[-6,4]}
export const DEFAULT={whiteSky:0,lens:35,roll:0,dof:0,shake:0,shadow:.5,time:780,photo:100,grow:1,iso:0,bright:0}
// Скорость и ускорение непрерывны на входе, в конце обе величины равны нулю.
export function cameraTime(s,t){
  const d=Math.min(s.sec,s.camera?.brake||0),start=s.sec-d
  if(d<=0||t<=start)return t
  const u=(s.sec-t)/d
  return s.sec-d*u**3*(6-8*u+3*u*u)
}
export function pointTime(s,t){
  if(!s.camera?.brake||t<=s.sec-s.camera.brake||t>=s.sec)return t
  let a=0,b=s.sec
  for(let i=0;i<40;i++){const mid=(a+b)/2;if(cameraTime(s,mid)<t)a=mid;else b=mid}
  return (a+b)/2
}
export function compile(film,{find,gz,photo=new Map(),layers=new Set(),life=new Map()}){
  const [w,h]=film.size||[3840,2160],fps=film.fps||30;if(!(film.shots?.length))throw new Error('В ролике нет планов (shots)');if(w%2||h%2)throw new Error('Стороны кадра должны быть чётными')
  if(!(fps>=1&&fps<=120))throw new Error('fps: от 1 до 120');let at=0
  const shots=film.shots.map((s,n)=>{
    try{
      if(!(s.sec>0))throw new Error('нет длительности sec');const all={...DEFAULT,...film.set,...s.set,...s.keys},T={},L={},end=at
      for(const [k,v] of Object.entries(all)){
        const p=k.startsWith('photo.')?photo.get(k.slice(6)):k.startsWith('layer.')?layers.has(k.slice(6))&&{bool:true}:k.startsWith('life.')?life.get(k.slice(5)):CAMERA[k]&&{lo:CAMERA[k][0],hi:CAMERA[k][1]};if(!p)throw new Error('неизвестный параметр '+k)
        for(const q of Array.isArray(v)?v:[[0,v]]){const x=value(q[1]);if(p.bool?typeof x!=='boolean':!(x>=p.lo&&x<=p.hi))throw new Error(`${k}: ${JSON.stringify(q[1])} вне пределов ${p.bool?'true/false':p.lo+'…'+p.hi}`);if(q[0]>s.sec)throw new Error(`${k}: ключ на ${q[0]} с позже конца плана`)}
        T[k]=track(v);if(k.startsWith('layer.'))L[k.slice(6)]=fades(v)
      }
      const move=motion(s.camera||{},s.sec,{find,gz}),wide=s.camera.zoom==='dolly'&&(()=>{const o=move(0);return far(o.pos,o.look)/T.lens(0)})()   // долли-зум: цель остаётся одного размера
      const frames=Math.round(s.sec*fps);at+=frames;const drift={}
      for(const [k,f] of [['wind',T['photo.wind']],['smog',T['photo.smwind']],['flow',T['photo.wrun']||(()=>photo.get('wrun')?.def||0)]]){const A=[0];if(f)for(let i=1;i<=frames;i++)A.push(A[i-1]+f((i-.5)/fps)/fps);drift[k]=f?t=>{const q=clamp(t*fps,0,frames),i=Math.min(frames-1,Math.floor(q));return mix(A[i],A[i+1],q-i)}:()=>null}
      return{n,texts:s.texts||[],name:s.name||'план '+(n+1),sec:s.sec,from:end,frames,theme:s.theme||film.theme||'white',drift,src:JSON.stringify([s.camera,all]),layers:L,
        at(t){
          const o=move(cameraTime(s,t)),v={};for(const k in T)v[k]=T[k](t);if(wide)v.lens=clamp(far(o.pos,o.look)/wide,8,400)
          if(v.shake){const d=far(o.pos,o.look)*v.shake*Math.PI/180,a=Math.atan2(o.look[1]-o.pos[1],o.look[0]-o.pos[0]);const x=wobble(t,1)*d;o.look=[o.look[0]-Math.sin(a)*x,o.look[1]+Math.cos(a)*x,o.look[2]+wobble(t,2)*d*.7];v.roll+=wobble(t,3)*v.shake*.4}
          const part={},live={};for(const k in L)part[k]=L[k](t);for(const k in v)if(k.startsWith('life.'))live[k.slice(5)]=v[k]
          return{...o,part,life:live,time:v.time,eye:o.pos,...flatten(o.pos,o.look,fov(v.lens,w/h),v.iso),v}
        }}
    }catch(e){throw new Error(`${s.name||'план '+(n+1)}: ${e.message}`)}
  })
  return{w,h,fps,soundtrack:film.soundtrack,samples:film.samples||16,shutter:film.shutter??180,date:film.date||'2026-06-21',detail:film.detail||1.4,memory:!!film.memory,shots,frames:at,shot:i=>shots.find(s=>i<s.from+s.frames)}
}

// ---- проверка движения: рывки и быстрые повороты. Возвращает числа и список замечаний
export function survey(F,s,high=()=>-1e9){
  const n=s.frames,P=[],dt=1/F.fps,notes=[],say=(i,x)=>{const l=notes.at(-1);if(l&&l.text===x&&i<=l.last+F.fps*.5)l.last=i;else notes.push({sec:+(i*dt).toFixed(2),last:i,text:x})}
  for(let i=0;i<n;i++){const o=s.at(i*dt),d=sub(o.look,o.pos),D=len(d);P.push({p:o.pos,D,dir:d.map(v=>v/D),fov:o.fov})}
  let speed=0,turn=0,low=1e9,jolt=0;const W=P.slice(1).map((b,i)=>{const a=P[i],w=2*Math.asin(clamp(far(a.dir,b.dir)/2,0,1))*180/Math.PI/dt,v=far(a.p,b.p)/dt;speed=Math.max(speed,v);turn=Math.max(turn,w);if(w>a.fov*.6)say(i,'слишком быстрый поворот: кадр сменяется быстрее, чем за 2 секунды');return{v,rate:sub(b.dir,a.dir).map(x=>x/dt*180/Math.PI/a.fov),move:sub(b.p,a.p).map(x=>x/dt/a.D)}})
  // рывок — скачок скорости между соседними кадрами, в долях кадра в секунду
  for(let i=1;i<W.length;i++){const j=Math.max(far(W[i].rate,W[i-1].rate),far(W[i].move,W[i-1].move));jolt=Math.max(jolt,j);if(j>.06*30/F.fps+.01)say(i,'рывок: скорость меняется скачком')}
  P.forEach((q,i)=>{const h=q.p[2]-high(q.p[0],q.p[1]);low=Math.min(low,h);if(h<2)say(i,'камера проходит сквозь дом или землю');else if(h<6)say(i,'камера ближе 6 м к крыше или земле')})
  return{план:s.name,секунд:s.sec,скорость_макс_м_с:+speed.toFixed(1),поворот_макс_град_с:+turn.toFixed(1),рывок_макс:+jolt.toFixed(4),запас_высоты_м:+low.toFixed(1),замечания:notes.map(({sec,text})=>`${sec} с — ${text}`)}
}
