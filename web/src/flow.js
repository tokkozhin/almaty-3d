// Течение: куда и как быстро идёт вода в точке карты. Русла готовит flow.py (flow.json); работает в фоновом потоке вместе с землёй (tile.js).
// Запись: [полуширина, x, y, скорость, затем dx, dy, скорость …], всё в половинах метра, скорость — в двадцатых долях м/с. Одна точка — бассейн: вода стоит, зимой пусто.
import rivers from './flow.json' with {type:'json'}
const C=64,TOP=4   // квадрат сетки, м; скорость, которой отвечает 1 в атрибуте
let grid=null
const key=(i,j)=>(i+4096)*8192+j+4096
function lay(){
  grid=new Map()
  const put=s=>{const r=s[6];for(let i=Math.floor((Math.min(s[0],s[2])-r)/C);i<=(Math.max(s[0],s[2])+r)/C;i++)for(let j=Math.floor((Math.min(s[1],s[3])-r)/C);j<=(Math.max(s[1],s[3])+r)/C;j++){const k=key(i,j);(grid.get(k)||grid.set(k,[]).get(k)).push(s)}}
  for(const q of rivers){
    const r=q[0]/2;let x=q[1]/2,y=q[2]/2,v=q[3]/20
    if(q.length===4){put([x,y,x,y,0,0,r]);continue}
    for(let i=4;i<q.length;i+=3){const u=x+q[i]/2,w=y+q[i+1]/2,n=q[i+2]/20;if(u!==x||w!==y)put([x,y,u,w,v,n,r]);x=u;y=w;v=n}
  }
}
// → [x, y] для атрибута aFlow: направление × скорость. 0, 0 — стоячая вода, 5, 0 — малый бассейн
export function flowAt(x,y){
  if(!grid)lay()
  let best=1e9,o=[0,0]
  for(const [a,b,c,d,v,n,r] of grid.get(key(Math.floor(x/C),Math.floor(y/C)))||[]){
    const ux=c-a,uy=d-b,l=ux*ux+uy*uy,t=l?Math.max(0,Math.min(1,((x-a)*ux+(y-b)*uy)/l)):0,e=Math.hypot(x-a-ux*t,y-b-uy*t)
    if(e>r||e>=best)continue
    best=e;if(!l){o=[5,0];continue}
    const s=Math.max(.3,Math.min(TOP,v+(n-v)*t))/TOP*127/Math.sqrt(l);o=[Math.round(ux*s),Math.round(uy*s)]
  }
  return o
}
