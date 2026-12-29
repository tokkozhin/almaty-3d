// Копилка четырёхугольников с плоскими нормалями: стены, полосы, ящики. Координаты — метры карты, z вверх. Работает в фоновом потоке, без Three.js.
// Вершина занимает 16 байт: место от середины клетки (Int16, шаг u — 1 см, а у клеток с очень длинными предметами 2 или 4 см), нормаль, а дальше цвет со слоем (pen).
// Проёмы в стенах (houses) плотнее: 28 байт на весь четырёхугольник — четыре угла и номер дома, нормаль считает видеокарта.
const REACH=32700
// слой, вместе с которым деталь включается и выключается; к нему прибавляются признаки
export const LAY={road:0,roads:1,streets:2,paths:3,pitches:4,rail:5,green:6,buildings:7,ramps:8,water:8}
export const JET=48   // струя фонтана: зимой её нет (cellmap.js)
export const PAINT=16,FLAT=32   // краска лежит на асфальте и не должна мерцать; плоское не отбрасывает тень
// из чего сделано: у мелочи — два старших бита рядом со слоем, у стен домов (houses) — дробная часть номера дома. Цвет материалу даёт слой «Цвета» (looks.js, cellmap.js)
export const METAL=64,WOOD=128,PLAY=192,MAT={wall:0,roof:1/32,frame:2/32,glass:3/32,corner:4/32,pane:5/32}   // pane — стекло в проёме, corner — угол между новыми стенами: оба видны только со слоем «Цвета»
const lin=v=>{v/=255;return Math.round((v<=.04045?v/12.92:((v+.055)/1.055)**2.4)*255)}
export const ink=(c,key)=>[lin(c>>16),lin(c>>8&255),lin(c&255),key]
export class Mesher{
  constructor([x,y,z],houses=false){this.o=[x,y,z];this.u=.01;this.n=0;this.cap=2048;this.houses=houses;this.P=new Int16Array(this.cap*(houses?12:16));this.N=new Int8Array(houses?0:this.cap*16);this.C=houses?new Float32Array(this.cap):new Uint8Array(this.cap*16);this.c=[255,255,255,8];this.m=0;this.w=null;this.A=houses?new Uint16Array(this.cap*4):null;this.lo=[1e9,1e9,1e9];this.hi=[-1e9,-1e9,-1e9]}
  pen(c,key){this.c=ink(c,key);return this}
  of(mat,fn){const m=this.m;this.m=mat;fn();this.m=m}   // всё, что поставит fn, — из этого материала (MAT)
  grow(){this.cap*=2;for(const k of ['P','N','C']){const a=new this[k].constructor(this[k].length*2);a.set(this[k]);this[k]=a}if(this.A){const a=new Uint16Array(this.cap*4);a.set(this.A);this.A=a}}
  quad(a,b,c,d,f){
    if(this.n===this.cap)this.grow()
    for(const p of [a,b,c,d])while(Math.max(Math.abs(p[0]-this.o[0]),Math.abs(p[1]-this.o[1]),Math.abs(p[2]-this.o[2]))/this.u>REACH){this.u*=2;for(let i=0;i<this.P.length;i++)this.P[i]=Math.round(this.P[i]/2)}
    if(this.houses){
      const {P,lo,hi,o}=this;let i=this.n*12
      for(const p of [a,b,c,d])for(let k=0;k<3;k++){const v=p[k];if(v<lo[k])lo[k]=v;if(v>hi[k])hi[k]=v;P[i++]=Math.round((v-o[k])/this.u)}
      // место на фасаде для рисунка (facade.js): вдоль стены и над первым этажом от угла a, шаг осей и этажей; всё по 2 см. У откосов шага осей нет
      const w=this.w;if(w){const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy),s=(dx*w.dx+dy*w.dy)/(l||1),q=v=>Math.max(0,Math.min(65535,Math.round(v*50)));this.A.set([q((a[0]-w.x)*w.dx+(a[1]-w.y)*w.dy+20),q(a[2]-w.z+20),w.bay&&s>.999?q(w.bay):0,q(w.floor)],this.n*4)}
      this.C[this.n++]=f+this.m;return
    }
    const ux=b[0]-a[0],uy=b[1]-a[1],uz=b[2]-a[2],vx=d[0]-a[0],vy=d[1]-a[1],vz=d[2]-a[2]
    const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=127/(Math.hypot(x,y,z)||1),[ox,oy,oz]=this.o,{P,N,C,lo,hi}=this
    let i=this.n*16
    for(const p of [a,b,c,d]){
      for(let k=0;k<3;k++){if(p[k]<lo[k])lo[k]=p[k];if(p[k]>hi[k])hi[k]=p[k]}
      P[i]=Math.round((p[0]-ox)/this.u);P[i+1]=Math.round((p[1]-oy)/this.u);P[i+2]=Math.round((p[2]-oz)/this.u)
      N[i]=x*l;N[i+1]=y*l;N[i+2]=z*l
      C[i]=this.c[0];C[i+1]=this.c[1];C[i+2]=this.c[2];C[i+3]=this.c[3]
      i+=4
    }
    this.n++
  }
  // ящик между точками a и b (по оси), ширина w вбок, от z0 до z1 относительно высоты каждого конца
  bar(a,b,w,z0,z1,f){
    const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1,x=-dy/l*w/2,y=dx/l*w/2
    const P=(q,s,z)=>[q[0]+x*s,q[1]+y*s,q[2]+z]
    const A=P(a,1,z0),B=P(a,-1,z0),C=P(b,-1,z0),D=P(b,1,z0),E=P(a,1,z1),F=P(a,-1,z1),G=P(b,-1,z1),H=P(b,1,z1)
    this.quad(F,G,H,E,f);this.quad(B,C,G,F,f);this.quad(D,A,E,H,f);this.quad(A,B,F,E,f);this.quad(C,D,H,G,f);this.quad(A,D,C,B,f)
  }
  post(x,y,z0,z1,w){this.bar([x-w/2,y,0],[x+w/2,y,0],w,z0,z1)}
  // готовые массивы; bs — шар вокруг геометрии в метрах карты
  take(){
    if(!this.n)return null
    const {lo,hi,n,u}=this,m=n*16
    const bs=[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2,Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2]
    return this.houses?{n,u,quad:this.P.slice(0,n*12),fid:this.C.slice(0,n),wal:this.A.slice(0,n*4),bs}:{n,u,pos:this.P.slice(0,m),nor:this.N.slice(0,m),col:this.C.slice(0,m),bs}
  }
}
// одинаковые бруски: столбы, ступени, ворота. Матрица и цвет со слоем на каждый
export class Boxes{
  constructor(){this.v=[]}
  solid(key,x,y,z,w,d,h,a,c=0xffffff,slope=0,mat=0){this.v.push([LAY[key]|mat,x,y,z,w,d,h,a,c,slope])}   // slope — уклон вдоль длины w, mat — материал
  take(){
    const n=this.v.length;if(!n)return null
    const m=new Float32Array(n*16),col=new Uint8Array(n*4),lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9]
    this.v.forEach(([key,x,y,z,w,d,h,a,c,slope],i)=>{
      const l=w*Math.hypot(1,slope),b=-Math.atan(slope),C=Math.cos(a),S=Math.sin(a),c1=Math.cos(b),s1=Math.sin(b),r=Math.max(l,d,h)/2
      m.set([C*c1*l,S*c1*l,-s1*l,0,-S*d,C*d,0,0,C*s1*h,S*s1*h,c1*h,0,x,y,z,1],i*16);col.set(ink(c,key),i*4)
      ;[x,y,z].forEach((v,k)=>{lo[k]=Math.min(lo[k],v-r);hi[k]=Math.max(hi[k],v+r)})
    })
    return{n,m,col,bs:[(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,(lo[2]+hi[2])/2,Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2]}
  }
}
