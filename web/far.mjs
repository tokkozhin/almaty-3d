// Simplified copies of the detailed models for a distant view: node web/far.mjs → web/public/far/<id>.gzbin and index.json. district.py models runs it by itself.
// A copy is the lightest one that still looks like its model at the size where it takes over (FAR): both are drawn here from six sides and compared.
// Same file format as the models. Only models whose file changed are recomputed (--force: all).
import {createHash} from 'node:crypto';import {existsSync,mkdirSync,readFileSync,readdirSync,rmSync,writeFileSync} from 'node:fs';import {gunzipSync,gzipSync} from 'node:zlib'
import {pathToFileURL,fileURLToPath} from 'node:url';import {Worker,isMainThread,parentPort} from 'node:worker_threads';import {availableParallelism} from 'node:os';import {SKIN} from './src/looks.js';import {MeshoptSimplifier as S} from 'three/examples/jsm/libs/meshopt_simplifier.module.js'
export const FAR=25,VERSION=1   // pixels; change VERSION together with the method
const at=p=>new URL('./public/'+p,import.meta.url),json=p=>JSON.parse(readFileSync(at(p),'utf8'))
export const sources=()=>[...json('detail/index.json').items.map(l=>({...l,file:`detail/${l.id}.gzbin`})),...readdirSync(at('models')).filter(d=>existsSync(at(`models/${d}/index.json`))).flatMap(d=>json(`models/${d}/index.json`).items.map(l=>({...l,file:`models/${d}/${l.id}.gzbin`})))]
export const mark=buf=>createHash('sha1').update(VERSION+':').update(buf).digest('hex').slice(0,10)
const STEPS=[1.5,1,.7,.5,.35,.25,.17]   // allowed shifts to try, in screen points
export const LIMIT={tone:.03,point:.07}   // how far a copy may be from its model, 0…1: mean difference of patches and of single points
export const point=h=>Math.max(h,60)/FAR/2   // metres in a screen point (two in a CSS pixel) at that size
export function read(gz){
  const b=gunzipSync(gz),k=b.readFloatLE(0),n=b.readUInt32LE(4),m=b.readUInt32LE(8),P=new Float32Array(n*3),I=new Uint32Array(m),q=Math.ceil((12+n*(k<0?10:9))/4)*4;let s=0
  for(let i=0;i<n;i++)for(let c=0;c<3;c++)P[i*3+c]=b.readInt16LE(12+(c*n+i)*2)/Math.abs(k);for(let i=0;i<m;i++)I[i]=s+=b.readInt32LE(q+i*4)
  return{k:Math.abs(k),P,I,M:k<0?b.subarray(12+n*9,12+n*10):new Uint8Array(n)}}
export function simplify({k,P,I,M},error){
  // First every flat patch on its own: joined patches lock each other and little can be removed. Then the whole model, its vertices joined by place and material
  // (normals are counted anew, so they must not hold the shape)
  const go=(p,J,e)=>S.simplify(J.filter((v,i)=>{const t=i-i%3;return J[t]!==J[t+1]&&J[t+1]!==J[t+2]&&J[t]!==J[t+2]}),p,3,0,e,['ErrorAbsolute','Prune','Permissive'])[0]
  const at=new Map(),p=[],mat=[],J=go(P,I,error/2).map(v=>{const key=[P[v*3],P[v*3+1],P[v*3+2],M[v]].join();let q=at.get(key);if(q===undefined){at.set(key,q=mat.length);p.push(P[v*3],P[v*3+1],P[v*3+2]);mat.push(M[v])}return q})
  const pos=new Float32Array(p),T=go(pos,J,error)
  // normals: faces of one place that meet at a small angle are smoothed together, the rest stay sharp
  const N=[],L=[],by=new Map(),place=v=>`${pos[v*3]},${pos[v*3+1]},${pos[v*3+2]}`
  for(let t=0;t<T.length;t+=3){const [a,b,c]=[T[t]*3,T[t+1]*3,T[t+2]*3],u=[0,1,2].map(i=>pos[b+i]-pos[a+i]),w=[0,1,2].map(i=>pos[c+i]-pos[a+i]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],l=Math.hypot(...n);if(l<1e-6)continue
    const f=N.push({n:n.map(x=>x/l),l})-1;for(let i=0;i<3;i++){const v=T[t+i],q=place(v);L.push([v,f]);(by.get(q)||by.set(q,[]).get(q)).push(f)}}
  const V=new Map(),out=[],idx=[];for(const [v,f] of L){const a=N[f].n,s=[0,0,0];for(const g of by.get(place(v))){const b=N[g].n;if(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]>.8)for(let i=0;i<3;i++)s[i]+=b[i]*N[g].l}
    const l=Math.hypot(...s)||1,r=[...[0,1,2].map(i=>Math.round(pos[v*3+i]*k)),...s.map(x=>Math.round(x/l*127)),mat[v]],q=r.join();let i=V.get(q);if(i===undefined){V.set(q,i=out.length);out.push(r)}idx.push(i)}
  return{k,V:out,I:idx}}
// brightness of a material, as looks.js paints it; roofs are darker than walls
const lum=c=>c[0]*.2126+c[1]*.7152+c[2]*.0722,TONE=[.55,.12,.12,.37,.165,.36,...SKIN.map(lum)],SUN=[.45,-.6,.66]
// a small drawing without colour: triangles as [x,y,z]×3 + material, seen from azimuth a and height e, two samples per point
function draw({P,I,M},step,a,e,box){
  const ca=Math.cos(a),sa=Math.sin(a),ce=Math.cos(e),se=Math.sin(e),n=P.length/3,X=new Float32Array(n),Y=new Float32Array(n),Z=new Float32Array(n),q=2/step
  for(let i=0;i<n;i++){const x=P[i*3],y=P[i*3+1],z=P[i*3+2],d=x*sa+y*ca;X[i]=(x*ca-y*sa)*q;Y[i]=(z*ce+d*se)*q;Z[i]=z*se-d*ce}
  if(!box){box=[1e9,1e9,-1e9,-1e9];for(let i=0;i<n;i++){box[0]=Math.min(box[0],X[i]);box[1]=Math.min(box[1],Y[i]);box[2]=Math.max(box[2],X[i]);box[3]=Math.max(box[3],Y[i])}box=box.map(Math.floor);box=[box[0]-2,box[1]-2,Math.ceil((box[2]-box[0]+5)/8)*8,Math.ceil((box[3]-box[1]+5)/8)*8]}
  const [x0,y0,w,h]=box,C=new Float32Array(w*h).fill(-1),D=new Float32Array(w*h).fill(-1e9)
  for(let t=0;t<I.length;t+=3){const i=I[t],j=I[t+1],k=I[t+2],ax=X[i],ay=Y[i],bx=X[j]-ax,by=Y[j]-ay,cx=X[k]-ax,cy=Y[k]-ay,s=bx*cy-by*cx;if(Math.abs(s)<1e-9)continue
    const u=[0,1,2].map(c=>P[j*3+c]-P[i*3+c]),v=[0,1,2].map(c=>P[k*3+c]-P[i*3+c]),N=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],l=Math.hypot(...N)||1,m=M[i],up=N[2]/l>.7
    const c=Math.pow((m===0&&up?.3:TONE[m]??.4)*(.35+.65*Math.max(0,(N[0]*SUN[0]+N[1]*SUN[1]+N[2]*SUN[2])/l)),1/2.2),bz=Z[j]-Z[i],cz=Z[k]-Z[i]
    const xa=Math.max(0,Math.ceil(Math.min(ax,ax+bx,ax+cx)-x0-.5)),xb=Math.min(w-1,Math.floor(Math.max(ax,ax+bx,ax+cx)-x0-.5)),ya=Math.max(0,Math.ceil(Math.min(ay,ay+by,ay+cy)-y0-.5)),yb=Math.min(h-1,Math.floor(Math.max(ay,ay+by,ay+cy)-y0-.5))
    for(let y=ya;y<=yb;y++)for(let x=xa;x<=xb;x++){const px=x+x0+.5-ax,py=y+y0+.5-ay,f=(px*cy-py*cx)/s,g=(bx*py-by*px)/s;if(f<0||g<0||f+g>1)continue;const z=Z[i]+f*bz+g*cz,o=y*w+x;if(z>D[o]){D[o]=z;C[o]=c}}}
  return{C,box}}
const VIEWS=[[.4,.6],[2,.6],[3.5,.6],[5.1,.6],[1.2,.2],[4.3,.2]]
// mean difference of two drawings in blocks of n samples, over the blocks the model touches; empty ground is middle grey
function apart(A,B,[,,w,h],n){let s=0,k=0;for(let y=0;y<h;y+=n)for(let x=0;x<w;x+=n){let a=0,b=0,c=0;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const o=(y+i)*w+x+j;if(A[o]>=0||B[o]>=0)c++;a+=A[o]<0?.45:A[o];b+=B[o]<0?.45:B[o]}if(c){s+=Math.abs(a-b)/n/n;k++}}return k?s/k:0}
export const plan=(g,step)=>VIEWS.map(([a,e])=>draw(g,step,a,e))
export function differ(ref,g,step){let tone=0,point=0;VIEWS.forEach(([a,e],i)=>{const {C}=draw(g,step,a,e,ref[i].box);tone=Math.max(tone,apart(ref[i].C,C,ref[i].box,8));point=Math.max(point,apart(ref[i].C,C,ref[i].box,2))});return{tone,point}}
const bare=({k,V,I})=>({P:Float32Array.from(V.flatMap(r=>[r[0]/k,r[1]/k,r[2]/k])),I,M:V.map(r=>r[6])})
// the lightest copy that looks the same, or null
export function choose(g,h){const step=point(h),ref=plan(g,step),n=g.I.length;let last=null;for(const k of STEPS){const o=simplify(g,step*k);if(o.I.length>n*.6)return null;if(!o.I.length)continue;const d=differ(ref,bare(o),step);if(d.tone<=LIMIT.tone&&d.point<=LIMIT.point)return{...o,...d,step:k}}return null}
export function pack({k,V,I}){
  const n=V.length,q=Math.ceil((12+n*10)/4)*4,b=Buffer.alloc(q+I.length*4);b.writeFloatLE(-k,0);b.writeUInt32LE(n,4);b.writeUInt32LE(I.length,8)
  V.forEach((r,i)=>{for(let c=0;c<3;c++){b.writeInt16LE(r[c],12+(c*n+i)*2);b.writeInt8(r[3+c],12+n*6+c*n+i)}b[12+n*9+i]=r[6]});let s=0;I.forEach((v,i)=>{b.writeInt32LE(v-s,q+i*4);s=v});return gzipSync(b,{level:9})}
// one model: triangles of its copy (0 — the model is drawn whole at any distance)
function make(l){const o=choose(read(readFileSync(at(l.file))),l.h);if(!o)return 0;writeFileSync(at(`far/${l.id}.gzbin`),pack(o));return o.I.length/3}
async function main(force){
  mkdirSync(at('far'),{recursive:true});const old=!force&&existsSync(at('far/index.json'))?json('far/index.json'):{},ix={},L=sources(),todo=[]
  for(const l of L){const m=mark(readFileSync(at(l.file))),was=old[l.id];if(was?.[0]===m&&(!was[1]||existsSync(at(`far/${l.id}.gzbin`))))ix[l.id]=was;else{ix[l.id]=[m,0];todo.push(l)}}
  const n=todo.length;todo.sort((a,b)=>b.tris-a.tris)
  if(n)await Promise.all(Array.from({length:Math.min(n,6,Math.max(1,availableParallelism()-2))},()=>new Promise((ok,bad)=>{const w=new Worker(fileURLToPath(import.meta.url)),next=()=>{const l=todo.shift();l?w.postMessage(l):w.terminate().then(ok)};w.on('error',bad);w.on('message',r=>{if(r)ix[r[0]][1]=r[1];next()})})))
  for(const f of readdirSync(at('far')))if(f.endsWith('.gzbin')&&!ix[f.slice(0,-6)]?.[1])rmSync(at('far/'+f))
  writeFileSync(at('far/index.json'),'{\n'+Object.keys(ix).sort().map(i=>`${JSON.stringify(i)}:${JSON.stringify(ix[i])}`).join(',\n')+'\n}\n')
  let full=0,far=0;for(const l of L){full+=l.tris;far+=ix[l.id][1]||l.tris}
  console.log('far copies:',Object.values(ix).filter(v=>v[1]).length,'of',L.length,'| recomputed',n,'| triangles',full,'→',far)}
if(!isMainThread){await S.ready;parentPort.on('message',l=>parentPort.postMessage([l.id,make(l)]));parentPort.postMessage(null)}
else if(import.meta.url===pathToFileURL(process.argv[1]||'').href)await main(process.argv.includes('--force'))
