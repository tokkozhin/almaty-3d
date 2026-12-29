// Файл деревьев (woods.py) → готовые данные для видеокарты. Работает в фоновом потоке.
// Дерево занимает 16 байт: x, y, z (float) и четыре байта — высота, радиус кроны, случайное число, оттенок.
import {CELL,GX,GY} from './grid.js'
export const P=8,PATCH=CELL/P,KINDS=9,RUNS=KINDS*P*P
const TONE=[.62,.70,.66,.88,.97,.90,1.06,1.03,1.0]   // насколько порода темнее или светлее листвы темы; порядок пород — KINDS в forest.js
export const hash=(x,y,z)=>{const s=Math.sin(x*12.99+y*78.23+z*37.72)*43758.55;return s-Math.floor(s)}
// buf — распакованный файл, gz(x, y) — высота земли. cells: [i, j, первое дерево, сколько, из них хвойных]; order: номера деревьев от высоких к низким; runs: начало каждого куска породы внутри клетки; high: середина и радиус кусков по высоте
export function grow(buf,gz){
  const n=new DataView(buf).getUint32(0,true),A=new Uint8Array(buf),head=JSON.parse(new TextDecoder().decode(A.subarray(4,4+n))).cells
  const m=head.length*RUNS,c=4+n,s=c+2*m,N=head.reduce((v,q)=>v+q[2],0),F=new Float32Array(N*4),U=new Uint8Array(F.buffer),runs=new Uint16Array(head.length*(RUNS+1)),high=new Float32Array(head.length*P*P*2),order=new Uint32Array(N),cells=[]
  let t=0
  head.forEach(([i,j,q],h)=>{
    const lo=new Float32Array(P*P).fill(1e9),hi=new Float32Array(P*P).fill(-1e9),t0=t
    for(let r=0;r<RUNS;r++){
      const p=r%(P*P),k=(r-p)/(P*P),x0=GX+i*CELL+p%P*PATCH,y0=GY+j*CELL+Math.floor(p/P)*PATCH,a=c+h*RUNS+r,w=A[a]|A[a+m]<<8
      runs[h*(RUNS+1)+r]=t-t0
      for(let e=t+w;t<e;t++){
        const x=x0+(A[s+t]+.5)*PATCH/256,y=y0+(A[s+N+t]+.5)*PATCH/256,z=gz(x,y),o=t*16
        F[t*4]=x;F[t*4+1]=y;F[t*4+2]=z;U[o+12]=A[s+N*2+t];U[o+13]=A[s+N*3+t];U[o+14]=hash(x,y,k)*255;U[o+15]=TONE[k]*(.93+.12*hash(y,x,k))*200
        if(z<lo[p])lo[p]=z;if(z>hi[p])hi[p]=z
      }
    }
    runs[h*(RUNS+1)+RUNS]=t-t0
    // порядок для дальнего вида: сначала хвойные, потом остальные, в каждой группе от высоких к низким
    const cone=runs[h*(RUNS+1)+3*P*P];cells.push([i,j,t0,q,cone])
    for(const [a,b] of [[t0,t0+cone],[t0+cone,t]]){
      const at=new Uint32Array(257);for(let v=a;v<b;v++)at[256-U[v*16+12]]++
      for(let v=1;v<257;v++)at[v]+=at[v-1]
      for(let v=a;v<b;v++)order[a+at[255-U[v*16+12]]++]=v
    }
    for(let p=0;p<P*P;p++){const o=(h*P*P+p)*2;high[o]=lo[p]>hi[p]?0:(lo[p]+hi[p])/2+6;high[o+1]=lo[p]>hi[p]?0:Math.hypot(PATCH*.71,(hi[p]-lo[p])/2+8)}
  })
  return{n:N,data:new Uint32Array(F.buffer),order,cells,runs,high}
}
