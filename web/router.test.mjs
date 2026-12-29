// 300 маршрутов по городу; считают четыре потока, точки и проверки от их числа не зависят
import {Worker,isMainThread,workerData,parentPort} from 'worker_threads';import {readFileSync} from 'fs';import {gunzipSync} from 'zlib';import {Router} from './src/router.js';import {norm} from './src/search.js';
const JOBS=4;
if(isMainThread){
  const R=await Promise.all(Array.from({length:JOBS},(_,k)=>new Promise((ok,no)=>{const w=new Worker(new URL(import.meta.url),{workerData:k});w.once('message',ok);w.once('error',no);w.once('exit',c=>no(new Error('поток закончился без ответа: '+c)))})));
  const sum=k=>R.reduce((s,r)=>s+r[k],0),all=k=>R.flatMap(r=>r[k]).sort((a,b)=>a-b),T=all('T'),ratio=all('ratio'),n=sum('n'),bad=sum('bad')+(n!==300);
  console.log('маршрутов',n,'не найдено',sum('none'),'ошибок',bad,'время мс: медиана',T[n>>1].toFixed(1),'макс',T.at(-1).toFixed(0),'извилистость',ratio[ratio.length>>1].toFixed(2));
  console.log(norm('улица Розыбакиева, 247А'),'|',norm('Розыбакиев көшесі'));process.exit(bad?1:0)
}
const db=JSON.parse(gunzipSync(readFileSync(new URL('./public/db.gzbin',import.meta.url)))),g=db.graph,cum=a=>{for(let i=1;i<a.length;i++)a[i]+=a[i-1]};for(const k of['x','y','a','b','px','py'])cum(g[k]);const s=new Uint8Array(g.x.length);g.sg.forEach(i=>s[i]=1);g.sg=s;
const r=new Router(g);let t;
let bad=0,none=0,n=0,T=[],ratio=[],q=7;const rnd=()=>(q=(q*16807)%2147483647)/2147483647,P=()=>{const e=Math.floor(rnd()*g.a.length),v=g.a[e];return[g.x[v]/10+rnd()*40,g.y[v]/10+rnd()*40]}   // точки по всей карте, включая горы;
for(const m of['car','foot'])for(let i=0;i<150;i++){const A=P(),B=P();if(i%JOBS!==workerData)continue;t=performance.now();const o=r.route(A,B,m);T.push(performance.now()-t);n++;if(!o){none++;continue}
  // проверки: непрерывность линии, направление движения, запреты поворотов
  for(let k=1;k<o.points.length;k++)if(Math.hypot(o.points[k][0]-o.points[k-1][0],o.points[k][1]-o.points[k-1][1])>1500)bad++;
  const len=o.points.reduce((s,p,k)=>k?s+Math.hypot(p[0]-o.points[k-1][0],p[1]-o.points[k-1][1]):0,0);if(Math.abs(len-o.dist)>Math.max(8,o.dist*.02)){bad++;console.log('длина',len|0,o.dist|0)}
  const st=o.steps.reduce((s,x)=>s+x.dist,0);if(Math.abs(st-o.dist)>1)bad++;const d=Math.hypot(A[0]-B[0],A[1]-B[1]);if(d>1500)ratio.push(o.dist/d);
  if(m==='car')for(let k=0;k<o.edges.length;k++){const e=o.edges[k];if(!(g.f[e]&3))bad++;if(k){const p=o.edges[k-1],v=[g.a[e],g.b[e]].find(v=>v===g.a[p]||v===g.b[p]);if(v===undefined)bad++;else if(r.no.has(p+':'+v+':'+e)&&![g.a[p],g.b[p]].every(z=>z===g.a[e]||z===g.b[e]))bad++}}}
parentPort.postMessage({bad,none,n,T,ratio});
