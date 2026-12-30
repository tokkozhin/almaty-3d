// Чистая геометрия участка, без Three.js: работает в фоновом потоке.
import earcut from 'earcut';import {Hull} from './hull.js';import {flowAt} from './flow.js';
// Детализация: у каждого куска геометрии есть «порог» — сколько метров может приходиться на пиксель, пока он ещё виден.
// Куски лежат от стойких к мелким, поэтому лишнее отсекается одним числом, без перестройки (city.js: range).
export const FADE={6:[7,13],10:[4,8],2:[5,9],4:[5,9],3:[2,4.5]};          // слои земли: начало и конец растворения, м/пиксель
export const PX={box:[.25,.8],big:.35,area:.7};  // размеры в пикселях: исчез / показан целиком
const sphere=(p,st)=>{let a=1e9,b=1e9,c=1e9,d=-1e9,e=-1e9,f=-1e9;for(let i=0;i<p.length;i+=st){const x=p[i],y=p[i+1],z=p[i+2];if(x<a)a=x;if(x>d)d=x;if(y<b)b=y;if(y>e)e=y;if(z<c)c=z;if(z>f)f=z}return[(a+d)/2,(b+e)/2,(c+f)/2,Math.hypot(d-a,e-b,f-c)/2]};
export const ORDER=[0,2,3,3.5,4,5,6,7,2,1,5.5,6];
const rings=(rn,ax,ay,s,ox,oy)=>{const m=rn[s.r++],o=[];for(let k=0;k<m;k++){const c=rn[s.r++],a=new Array(c);for(let i=0;i<c;i++,s.c++)a[i]=[ox+ax[s.c]*s.q,oy+ay[s.c]*s.q];o.push(a)}return o};
const cutIdx=rs=>{const f=[],h=[];rs.forEach((r,i)=>{if(i)h.push(f.length/2);for(const p of r)f.push(p[0]-rs[0][0][0],p[1]-rs[0][0][1])});return[rs.flat(),earcut(f,h,2)]};
// слои земли: каждый треугольник режется по треугольникам рельефа, поэтому дорога лежит строго на земле и в городе, и в горах
export function buildLayers(land,{x:ox,y:oy,half,rn,ax,ay,L,q,bed=false}){   // bed — в слое 10 русло реки, а не рельсы
  const {st,tri,ch,vx,vy,vz,nn}=land;let cap=60000,P=new Float32Array(cap*3),M=new Int8Array(cap*4),K=new Float32Array(cap),F=null,I=[],n=0,run=false;   // F — течение (flow.js), есть только у участков с водой; run — вода движется: река или большое озеро
  const grow=()=>{cap*=2;const p=new Float32Array(cap*3);p.set(P);P=p;const m=new Int8Array(cap*4);m.set(M);M=m;const k=new Float32Array(cap);k.set(K);K=k;if(F){const f=new Int8Array(cap*4);f.set(F);F=f}};
  // вершины дерева, из которых состоит участок
  const roots=[];
  const collect=k=>{if(!st[k])return;const a=tri[k*3],b=tri[k*3+1],c=tri[k*3+2];if(Math.min(vx[a],vx[b],vx[c])>=ox+half-.01||Math.max(vx[a],vx[b],vx[c])<=ox-half+.01||Math.min(vy[a],vy[b],vy[c])>=oy+half-.01||Math.max(vy[a],vy[b],vy[c])<=oy-half+.01)return;if(st[k]===1&&Math.abs(vx[a]-vx[b])+Math.abs(vy[a]-vy[b])>half*2.01){collect(ch[k]);collect(ch[k]+1)}else roots.push(k)};collect(0);collect(1);
  let T,ord,lay;const seen=new Map(),R=[];   // соседние треугольники одного контура делят вершины: видеокарта считает каждую один раз
  const emit=(k,poly)=>{let A=0;for(let i=1;i<poly.length-1;i++)A+=(poly[i][0]-poly[0][0])*(poly[i+1][1]-poly[0][1])-(poly[i+1][0]-poly[0][0])*(poly[i][1]-poly[0][1]);if(A<.02)return;while(n+poly.length>cap)grow();const a=tri[k*3],b=tri[k*3+1],c=tri[k*3+2],ux=vx[a]-vx[c],uy=vy[a]-vy[c],wx=vx[b]-vx[c],wy=vy[b]-vy[c],l=ux*ux+uy*uy;let h=0;
    for(const [x,y] of poly){const key=Math.round((x-ox+2000)*100)*524288+Math.round((y-oy+2000)*100),e=seen.get(key);if(e!==undefined){R[h++]=e;continue}seen.set(key,n);R[h++]=n;const i=((x-vx[c])*ux+(y-vy[c])*uy)/l,j=((x-vx[c])*wx+(y-vy[c])*wy)/l,o=1-i-j;P[n*3]=x;P[n*3+1]=y;P[n*3+2]=vz[c]*o+vz[a]*i+vz[b]*j+.05+.03*ord;for(let d=0;d<3;d++)M[n*4+d]=Math.max(-127,Math.min(127,Math.round((nn[c*3+d]*o+nn[a*3+d]*i+nn[b*3+d]*j)*127)));K[n]=lay;if(F&&(lay===5||lay===10&&bed)){const q=flowAt(x,y);F[n*4]=q[0];F[n*4+1]=q[1];if(Math.abs(q[0])+Math.abs(q[1])>8)run=true}n++}
    for(let i=1;i<poly.length-1;i++){const u=R[0],v=R[i],w=R[i+1];if(u!==v&&v!==w&&u!==w)I.push(u,v,w)}};
  const side=(p,a,b)=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);
  const walk=k=>{if(!st[k]||full.has(k))return;const a=tri[k*3],b=tri[k*3+2],c=tri[k*3+1],Q=[[vx[a],vy[a]],[vx[b],vy[b]],[vx[c],vy[c]]];   // против часовой
    for(let i=0;i<3;i++){const u=T[i],v=T[(i+1)%3];if(side(Q[0],u,v)<=0&&side(Q[1],u,v)<=0&&side(Q[2],u,v)<=0)return}
    let all=true;for(let i=0;i<3;i++){const u=Q[i],v=Q[(i+1)%3],d0=side(T[0],u,v),d1=side(T[1],u,v),d2=side(T[2],u,v);if(d0<=0&&d1<=0&&d2<=0)return;if(d0<0||d1<0||d2<0)all=false}
    if(st[k]===1){walk(ch[k]);walk(ch[k]+1);return}
    if(all)return emit(k,T);let p=T;for(let i=0;i<3&&p.length;i++){const u=Q[i],v=Q[(i+1)%3],o=[];for(let j=0;j<p.length;j++){const A=p[j],B=p[(j+1)%p.length],da=side(A,u,v),db=side(B,u,v);if(da>=0)o.push(A);if(da>0&&db<0||da<0&&db>0){const t=da/(da-db);o.push([A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t])}}p=o}if(p.length>2)emit(k,p)};
  // большие контуры (лес, скалы, снег): внутри берём треугольники рельефа целиком, режем только те, через которые проходит край
  const full=new Set(),whole=k=>{if(!st[k])return;if(st[k]===1){whole(ch[k]);whole(ch[k]+1);return}const a=tri[k*3],b=tri[k*3+2],c=tri[k*3+1];emit(k,[[vx[a],vy[a]],[vx[b],vy[b]],[vx[c],vy[c]]])};
  const fill=(k,E,rs)=>{if(!st[k])return;const a=tri[k*3],b=tri[k*3+2],c=tri[k*3+1],Q=[[vx[a],vy[a]],[vx[b],vy[b]],[vx[c],vy[c]]],x0=Math.min(Q[0][0],Q[1][0],Q[2][0]),x1=Math.max(Q[0][0],Q[1][0],Q[2][0]),y0=Math.min(Q[0][1],Q[1][1],Q[2][1]),y1=Math.max(Q[0][1],Q[1][1],Q[2][1]),e=[];
    for(const g of E){const [u,v]=g;if(Math.max(u[0],v[0])<=x0||Math.min(u[0],v[0])>=x1||Math.max(u[1],v[1])<=y0||Math.min(u[1],v[1])>=y1)continue;let out=false;for(let i=0;i<3&&!out;i++)out=side(u,Q[i],Q[(i+1)%3])<=0&&side(v,Q[i],Q[(i+1)%3])<=0;if(!out)e.push(g)}
    if(!e.length){const x=(Q[0][0]+Q[1][0]+Q[2][0])/3,y=(Q[0][1]+Q[1][1]+Q[2][1])/3;let c=false;for(const r of rs)for(let i=0,j=r.length-1;i<r.length;j=i++)if((r[i][1]>y)!==(r[j][1]>y)&&x<(r[j][0]-r[i][0])*(y-r[i][1])/(r[j][1]-r[i][1])+r[i][0])c=!c;if(c)full.add(k);return}
    if(st[k]===1){fill(ch[k],e,rs);fill(ch[k]+1,e,rs)}};
  const s={r:0,c:0,q},parts=[];
  for(const [k,cnt] of L){lay=k;if(!F&&(k===5||k===10&&bed))F=new Int8Array(cap*4);ord=ORDER[k];for(let i=0;i<cnt;i++){const rs=rings(rn,ax,ay,s,ox,oy),[v,ix]=cutIdx(rs),i0=I.length;let A=0;full.clear();seen.clear();if(k===1||k===5||k===8||k===9){for(let j=0;j<ix.length;j+=3)A+=Math.abs(side(v[ix[j+2]],v[ix[j]],v[ix[j+1]]))/2;if(A>3000){const E=[];for(const r of rs)for(let i=0;i<r.length;i++)E.push([r[i],r[(i+1)%r.length]]);for(const r of roots)fill(r,E,rs);for(const f of full)whole(f)}A=0}for(let j=0;j<ix.length;j+=3){const a=v[ix[j]],b=v[ix[j+1]],c=v[ix[j+2]],d=side(c,a,b);if(Math.abs(d)<.02)continue;A+=Math.abs(d)/2;T=d>0?[a,b,c]:[a,c,b];for(const r of roots)walk(r)}if(F&&(k===5||k===10)&&A>3000)run=true;if(I.length>i0)parts.push([FADE[k]?FADE[k][1]:k===7?1e9:Math.sqrt(A)/PX.area,i0,I.length])}}
  parts.sort((a,b)=>b[0]-a[0]);const X=n<65536?new Uint16Array(I.length):new Uint32Array(I.length),cut=new Float32Array(parts.length),end=new Uint32Array(parts.length);let w=0;parts.forEach(([c,a,b],i)=>{for(let j=a;j<b;j++)X[w++]=I[j];cut[i]=c;end[i]=w});const pos=P.slice(0,n*3);
  return{pos,nor:M.slice(0,n*4),k:K.slice(0,n),flow:F&&F.slice(0,n*4),run,idx:X,cut,end,bs:n?sphere(pos,3):null}
}
// здания: координаты в шагах 5 см от центра участка, номер объекта в каждой вершине
export const U=.05;
export function buildHouses(land,{x:ox,y:oy,rn,ax,ay,n,f0,h,q}){
  const s={r:0,c:0,q},B=[];let nv=0,lo=1e9,hi=-1e9;
  for(let i=0;i<n;i++){const rs=rings(rn,ax,ay,s,ox,oy);let c=0,x=0,y=0,zb=1e9,A=0;const r0=rs[0];for(let j=0;j<r0.length;j++){const [u,v]=r0[j],w=r0[(j+1)%r0.length];A+=(u-ox)*(w[1]-oy)-(w[0]-ox)*(v-oy);x+=u;y+=v;c++;zb=Math.min(zb,land.gz(u,v))}const z1=land.gz(x/c,y/c)+h[i]/10;B.push({f:f0+i,rs,z0:zb-1.5,z1:Math.max(z1,zb+2),cut:Math.max(Math.sqrt(Math.abs(A)/2),h[i]/10*.8)/PX.big});for(const r of rs)nv+=r.length*5;lo=Math.min(lo,zb-1.5);hi=Math.max(hi,z1)}
  if(!B.length)return null;B.sort((a,b)=>b.cut-a.cut);const cut=Float32Array.from(B,b=>b.cut),end=new Uint32Array(B.length);let bi=0;const oz=Math.round((lo+hi)/2),P=new Int16Array(nv*4),N=new Int8Array(nv*4),D=new Uint16Array(nv*2),F=new Float32Array(nv),I=[];let v=0;
  const put=(f,x,y,z,d,a,b,c)=>{P[v*4]=Math.round((x-ox)/U);P[v*4+1]=Math.round((y-oy)/U);P[v*4+2]=Math.round((z-oz)/U);N[v*4]=a*127;N[v*4+1]=b*127;N[v*4+2]=c*127;D[v*2]=Math.max(0,d/U);F[v]=f;return v++};
  for(const {f,rs,z0,z1} of B){const [all,ix]=cutIdx(rs),s0=v,top=all.map(p=>Math.max(0,z1-land.gz(p[0],p[1])-.3));all.forEach((p,i)=>put(f,p[0],p[1],z1,top[i],0,0,1));for(let j=0;j<ix.length;j+=3){const a=all[ix[j]],b=all[ix[j+1]],c=all[ix[j+2]];(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])>0?I.push(s0+ix[j],s0+ix[j+1],s0+ix[j+2]):I.push(s0+ix[j],s0+ix[j+2],s0+ix[j+1])}
    let w=0;for(const a of rs){const m=a.length;for(let i=0;i<m;i++){const j=(i+1)%m,A=a[i],C=a[j],dx=C[0]-A[0],dy=C[1]-A[1],l=Math.hypot(dx,dy)||1,nx=dy/l,ny=-dx/l,e=put(f,A[0],A[1],z0,0,nx,ny,0);put(f,C[0],C[1],z0,0,nx,ny,0);put(f,C[0],C[1],z1,top[w+j],nx,ny,0);put(f,A[0],A[1],z1,top[w+i],nx,ny,0);I.push(e,e+1,e+2,e,e+2,e+3)}w+=m}end[bi++]=I.length}
  return{pos:P,nor:N,hgt:D,fid:F,idx:v<65536?new Uint16Array(I):new Uint32Array(I),oz,cut,end,bs:sphere(P,4)}
}
// много одинаковых предметов: готовые матрицы, крупные первыми. V = [x,y,z, угол, длина, ширина, высота, номер]
function instances(V,px,max=1e9){const n=V.length,m=new Float32Array(n*16),fid=new Float32Array(n),cut=new Float32Array(n);for(const v of V)v.s=Math.max(Math.sqrt(v[4]*v[5]),v[6]);V.sort((a,b)=>b.s-a.s);
  let a=1e9,b=1e9,c=1e9,d=-1e9,e=-1e9,f=-1e9;V.forEach((v,i)=>{const [x,y,z,t,l,w,h,id]=v,C=Math.cos(t),S=Math.sin(t);m.set([C*l,S*l,0,0,-S*w,C*w,0,0,0,0,h,0,x,y,z,1],i*16);fid[i]=id;cut[i]=Math.min(max,v.s/px);const r=Math.max(l,w);a=Math.min(a,x-r);d=Math.max(d,x+r);b=Math.min(b,y-r);e=Math.max(e,y+r);c=Math.min(c,z);f=Math.max(f,z+h)});
  return n?{m,fid,cut,n,bs:[(a+d)/2,(b+e)/2,(c+f)/2,Math.hypot(d-a,e-b,f-c)/2]}:null}
// частные дома издалека: повёрнутые коробки
export function buildBoxes(land,{x:ox,y:oy,rn,ax,ay,n,f0,h,q}){const s={r:0,c:0,q},O=[];
  for(let i=0;i<n;i++){const r=rings(rn,ax,ay,s,ox,oy)[0];let b=0,a=0;for(let j=0;j<r.length;j++){const p=r[j],w=r[(j+1)%r.length],l=Math.hypot(w[0]-p[0],w[1]-p[1]);if(l>b){b=l;a=Math.atan2(w[1]-p[1],w[0]-p[0])}}const c=Math.cos(a),d=Math.sin(a);let u0=1e9,u1=-1e9,v0=1e9,v1=-1e9;for(const [X,Y] of r){const u=X*c+Y*d,v=Y*c-X*d;u0=Math.min(u0,u);u1=Math.max(u1,u);v0=Math.min(v0,v);v1=Math.max(v1,v)}const u=(u0+u1)/2,v=(v0+v1)/2,X=u*c-v*d,Y=u*d+v*c;O.push([X,Y,land.gz(X,Y)-.5,a,u1-u0,v1-v0,h[i]/10+.5,f0+i])}return instances(O,PX.box[0])}
// детальная модель из файла detail/*.gzbin. Дробная часть номера отличает её от обычного объёма того же дома
// шаг со знаком минус — в файле есть материал каждой вершины (meshkit.py), он ложится в дробную часть номера дома шагом 1/32
const made=(buf,k,nv,f)=>{const o=new Float32Array(nv).fill(f+.25);if(k<0){const m=new Uint8Array(buf,12+nv*9,nv);for(let i=0;i<nv;i++)o[i]+=m[i]/32}return o};
function buildModel(land,{buf,x,y,z,f}){const d=new DataView(buf),k0=d.getFloat32(0,true),k=Math.abs(k0),nv=d.getUint32(4,true),ni=d.getUint32(8,true),p=new Int16Array(buf,12,nv*3),m=new Int8Array(buf,12+nv*6,nv*3),q=new Int32Array(buf,Math.ceil((12+nv*(k0<0?10:9))/4)*4,ni),pos=new Float32Array(nv*3),nor=new Int8Array(nv*4),hgt=new Float32Array(nv),idx=nv<65536?new Uint16Array(ni):new Uint32Array(ni),o=[x,y,z];
  for(let i=0;i<nv;i++){for(let c=0;c<3;c++){pos[i*3+c]=p[c*nv+i]/k+o[c];nor[i*4+c]=m[c*nv+i]}hgt[i]=Math.max(0,pos[i*3+2]-land.gz(pos[i*3],pos[i*3+1])-.3)}let s=0;for(let i=0;i<ni;i++){s+=q[i];idx[i]=s}return{pos,nor,hgt,idx,fid:made(buf,k0,nv,f),bs:sphere(pos,3)}}
// hull — coarse shape for the visibility check (cull.js)
const COLUMN=104,shape=(g,st,step,o,u)=>{if(g?.idx.length)g.hull=new Hull(step).tris(g.pos,st,g.idx,o,u).take();return g};
export function run(land,job){const o={};if(job.C){o.boxes=buildBoxes(land,job.C);if(o.boxes)o.boxes.hull=new Hull(COLUMN).cubes(o.boxes.m,o.boxes.n,true).take()}if(job.L)o.ground=shape(buildLayers(land,job.L),3,COLUMN);if(job.B){const h=o.houses=buildHouses(land,job.B);if(h)shape(h,4,COLUMN,[job.B.x,job.B.y,h.oz],U)}if(job.M)o.model=shape(buildModel(land,job.M),3,32);return o}
