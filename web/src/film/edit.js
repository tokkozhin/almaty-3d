// Правка сценария ролика без браузера: точки камеры, ключи, планы, замки. Панель (studio.js) меняет ролик только через эти функции.
// Каждая правка меняет переданный film на месте; ошибка с понятным текстом — правка невозможна, film остаётся прежним.
import {track,clamp,far,sub,DEFAULT} from './path.js'
const r=(v,q=1000)=>Math.round(v*q)/q,same=(a,b)=>Math.abs(a-b)<.02
export const total=f=>f.shots.reduce((s,q)=>s+q.sec,0)
export const startOf=(f,i)=>f.shots.slice(0,i).reduce((s,q)=>s+q.sec,0)
// секунда ролика → план и секунда внутри него
export function locate(f,T){let from=0;for(let i=0;i<f.shots.length;i++){const s=f.shots[i];if(T<from+s.sec-1e-9||i===f.shots.length-1)return{i,s,from,t:clamp(T-from,0,s.sec)};from+=s.sec}}
export const hhmm=v=>{const m=Math.round(v)%1440;return String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')}

// ---- замки: lock у плана — true (весь план) или список: "camera", имена параметров
export const locked=(s,k)=>s.lock===true||!!s.lock?.includes?.(k)
const free=(s,k)=>{if(locked(s,k))throw new Error('Закреплено: сначала снимите замок')}
export function toggleLock(s,k){const L=Array.isArray(s.lock)?s.lock:[];if(k==='*'){if(s.lock===true)delete s.lock;else s.lock=true;return}if(s.lock===true)throw new Error('Закреплён весь план');const n=L.includes(k)?L.filter(x=>x!==k):[...L,k];if(n.length)s.lock=n;else delete s.lock}

// ---- параметры
const raw=(f,s,k)=>s.keys?.[k]??s.set?.[k]??f.set?.[k]
export const keysOf=(s,k)=>Array.isArray(s.keys?.[k])?s.keys[k]:[]
export const tracksOf=s=>Object.keys(s.keys||{}).filter(k=>keysOf(s,k).length)
export function valueAt(f,s,k,t,base={}){const v=raw(f,s,k)??base[k]??DEFAULT[k];return v==null?null:track(v)(t)}
export const keyAt=(s,k,t)=>keysOf(s,k).findIndex(q=>same(q[0],t))
export function setKey(s,k,t,v,e){
  free(s,k);if(k==='time'&&typeof v==='number')v=hhmm(v);else if(typeof v==='number')v=r(v);t=r(clamp(t,0,s.sec));const L=[...keysOf(s,k)],i=keyAt(s,k,t),q=e??(i>=0?L[i][2]:undefined),n=q!=null&&q!=='smooth'?[i>=0?L[i][0]:t,v,q]:[i>=0?L[i][0]:t,v]
  if(i>=0)L[i]=n;else L.push(n);L.sort((a,b)=>a[0]-b[0]);(s.keys??={})[k]=L;return L.indexOf(n)
}
// последний ключ убран — значение остаётся постоянным, картинка не прыгает
export function dropKey(s,k,i){free(s,k);const L=[...keysOf(s,k)],[q]=L.splice(i,1);if(!q)return;if(L.length)s.keys[k]=L;else{delete s.keys[k];(s.set??={})[k]=q[1]}}
export function dropTrack(s,k){free(s,k);delete s.keys?.[k];delete s.set?.[k]}
// сдвиг во времени: ключ не перескакивает соседей
const between=(L,i,t,sec,at)=>r(clamp(t,i?at(L[i-1])+.05:0,i<L.length-1?at(L[i+1])-.05:sec))
export function moveKey(s,k,i,t){free(s,k);const L=keysOf(s,k);L[i][0]=between(L,i,t,s.sec,q=>q[0]);return L[i][0]}

// ---- камера. point: {at:[x,y,h], look:[x,y,h]}
const dated=s=>s.camera?.move==='path'&&s.camera.points.every(p=>p.sec!=null&&p.look)
// секунда каждой точки: у пути без времени — по проходу камеры (stamp считает панель)
export const pointsOf=s=>s.camera?.move==='path'?s.camera.points:[]
const neat=p=>({at:p.at.map(v=>r(v,10)),look:p.look.map(v=>r(v,10))})
export function setPoint(s,t,p){
  free(s,'camera');if(!dated(s))throw new Error('Сначала превратите движение в точки');t=r(clamp(t,0,s.sec));const L=s.camera.points,i=L.findIndex(q=>same(q.sec,t)),n={sec:i>=0?L[i].sec:t,...neat(p)}
  if(i>=0)L[i]=n;else L.push(n);L.sort((a,b)=>a.sec-b.sec);return L.indexOf(n)
}
export function dropPoint(s,i){free(s,'camera');if(s.camera.points.length<2)throw new Error('Последнюю точку убрать нельзя: камере надо где-то стоять');s.camera.points.splice(i,1)}
export function movePoint(s,i,t){free(s,'camera');const L=s.camera.points;if(L[i].sec==null)throw new Error('Сначала превратите движение в точки');L[i].sec=between(L,i,t,s.sec,p=>p.sec);return L[i].sec}
// любое движение → точки по времени. at(t) — камера плана {pos, look}, ground(x, y) — земля
export function toPoints(s,at,ground,n=Math.max(3,Math.min(9,Math.round(s.sec/2)+1))){
  free(s,'camera');const e=s.camera.ease;s.camera={move:'path',points:Array.from({length:n},(_,i)=>{const t=s.sec*i/(n-1),o=at(t);return{sec:r(t),...neat({at:up(o.pos,ground),look:up(o.look,ground)})}}),...(typeof e==='string'?{ease:e}:{})}
}
const up=(p,g)=>[p[0],p[1],p[2]-g(p[0],p[1])]
// облёт по виду: с какой стороны, как далеко и высоко стоит камера; end — 0 начало, 1 конец
export function orbitFrom(s,end,eye,look,c,ground){
  free(s,'camera');const o=s.camera,d=sub(eye,c),R=Math.hypot(d[0],d[1]),g=ground(c[0],c[1]);if(R<5)throw new Error('Камера прямо над целью: отойдите в сторону');const f=sub(look,eye),slope=f[2]/Math.max(1,Math.hypot(f[0],f[1]))
  const put=(k,v,d)=>{const p=Array.isArray(o[k])?[...o[k]]:[o[k]??d,o[k]??d];p[end]=r(v,10);o[k]=p}
  let a=Math.atan2(d[0],d[1])*180/Math.PI;const other=(Array.isArray(o.angle)?o.angle:[o.angle??a,o.angle??a])[1-end];while(a-other>180)a-=360;while(other-a>180)a+=360
  put('angle',a,a);put('radius',R,R);put('height',eye[2]-g,eye[2]-g);put('lift',eye[2]+slope*R-c[2],0)
}
// записанный рукой пролёт [{t, at, look}] → немного гладких точек: дрожание усредняется, на прямых точек меньше
export function flight(list){
  if(list.length<8||list.at(-1).t-list[0].t<1)throw new Error('Пролёт короче секунды');const t0=list[0].t,end=list.at(-1).t-t0,smooth=t=>{let w=0;const s=[0,0,0,0,0,0],B=Math.max(.04,Math.min(.35,t/2,(end-t)/2));for(const q of list){const g=Math.exp(-(((q.t-t0-t)/B)**2)/2);if(g<1e-3)continue;w+=g;[...q.at,...q.look].forEach((v,i)=>s[i]+=v*g)}return s.map(v=>v/w)}
  const N=Math.ceil(end/.25),P=Array.from({length:N+1},(_,i)=>({t:end*i/N,v:smooth(end*i/N)})),keep=new Set([0,N]),tol=Math.max(1.5,far(P[0].v.slice(0,3),P[0].v.slice(3))*.01)
  const cut=(a,b)=>{let m=0,k=-1;for(let i=a+1;i<b;i++){const q=(i-a)/(b-a),e=far(P[i].v,P[a].v.map((v,j)=>v+(P[b].v[j]-v)*q));if(e>m){m=e;k=i}}if(k>0&&m>tol&&(P[b].t-P[a].t)>1){keep.add(k);cut(a,k);cut(k,b)}};cut(0,N)
  return{sec:r(end),points:[...keep].sort((a,b)=>a-b).map(i=>({sec:r(P[i].t),...neat({at:P[i].v.slice(0,3),look:P[i].v.slice(3)})}))}
}

// ---- планы
const times=s=>[...tracksOf(s).flatMap(k=>keysOf(s,k).map(q=>q[0])),...pointsOf(s).map(p=>p.sec??0),...(s.texts||[]).map(a=>a.end),...(s.notes||[]).map(n=>n.sec)]
// новая длительность: ключи остаются на своих секундах (короче последнего нельзя) или растягиваются вместе с планом
export function setLength(s,sec,stretch=false){
  if(!(sec>0))throw new Error('Длительность должна быть больше нуля');sec=r(clamp(sec,.5,600));if(s.lock===true)throw new Error('План закреплён')
  if(stretch){for(const k of tracksOf(s))free(s,k);free(s,'camera');const q=sec/s.sec;if(s.camera?.brake)s.camera.brake*=q;for(const k of tracksOf(s))for(const x of s.keys[k])x[0]=r(x[0]*q);for(const p of pointsOf(s))if(p.sec!=null)p.sec=r(p.sec*q);for(const n of s.notes||[])n.sec=r(n.sec*q);for(const a of s.texts||[])for(const k of ["start","end","fade"])a[k]*=q}
  else sec=Math.max(sec,...times(s),.5)
  s.sec=sec;return sec
}
export function addShot(f,i,point,sec=6){const n={name:'план '+(f.shots.length+1),sec,camera:{move:'path',points:[{sec:0,...neat(point)}]}};f.shots.splice(i+1,0,n);return i+1}
export function copyShot(f,i){const n=structuredClone(f.shots[i]);n.name=(n.name||'план '+(i+1))+' — копия';delete n.lock;f.shots.splice(i+1,0,n);return i+1}
export function dropShot(f,i){if(f.shots.length<2)throw new Error('Единственный план убрать нельзя');if(f.shots[i].lock)throw new Error('В плане есть закреплённое');f.shots.splice(i,1)}
export function shiftShot(f,i,d){const j=i+d;if(j<0||j>=f.shots.length)return i;[f.shots[i],f.shots[j]]=[f.shots[j],f.shots[i]];return j}

// ---- пометки для агента
export function setNote(s,t,text){t=r(t);const L=(s.notes||[]).filter(n=>!same(n.sec,t));if(text.trim())L.push({sec:t,text:text.trim()});L.sort((a,b)=>a.sec-b.sec);if(L.length)s.notes=L;else delete s.notes}

// ---- заготовки переходов: ключи на весь план
export const RECIPES={
  'День → ночь':{time:[[0,'18:50'],[1,'20:20']],'photo.auto':[[0,0]],'photo.ev':[[0,.9],[.5,.7],[1,1.3]],'photo.wlit':[[0,18],[1,34]]},
  'Макет → реальность':{photo:[[.15,0],[.8,100]]},
  'Город вырастает':{grow:[[.05,0],[.75,1]]},
  'Перевод фокуса':{dof:[[0,60]],focus:[[.2,250],[.8,3000]]},
  'Пересвет в конце':{'photo.auto':[[0,0]],'photo.ev':[[.8,.6],[1,3]]}
}
export function recipe(s,name){const R=RECIPES[name];for(const k in R)free(s,k);for(const k in R)(s.keys??={})[k]=R[k].map(([q,v])=>[r(q*s.sec),v])}

// ---- запись в файл: короткое — в строку, длинное — столбиком, чтобы файл легко читали и человек, и агент
export function format(v,pad=''){
  const line=x=>Array.isArray(x)?'['+x.map(line).join(', ')+']':x&&typeof x==='object'?'{'+Object.entries(x).filter(e=>e[1]!==undefined).map(([k,q])=>JSON.stringify(k)+': '+line(q)).join(', ')+'}':JSON.stringify(x)
  const one=line(v);if(one.length+pad.length<=150&&pad||!v||typeof v!=='object')return one
  const p=pad+'  ',a=Array.isArray(v);return(a?'[':'{')+'\n'+(a?v.map(q=>p+format(q,p)):Object.entries(v).filter(e=>e[1]!==undefined).map(([k,q])=>p+JSON.stringify(k)+': '+format(q,p))).join(',\n')+'\n'+pad+(a?']':'}')
}
