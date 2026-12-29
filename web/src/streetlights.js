// Уличные фонари: шаг, высота и цвет — одни на весь город. Вблизи их ставит клетка (cellbuild.js) вместе со столбами,
// издали — citylights по графу дорог, без загрузки клеток. Правила общие, поэтому смена одних другими незаметна.
import {along,WALK} from './groundwork.js'
import {onGrid} from './cells.js'
import {amber} from './nightlights.js'
const WARM=[1,.82,.60],ROAD=[1.6,1.46,1.24],SODIUM=[1,.58,.22]   // цвет света: светодиоды улиц и проспектов, жёлтый натрий на старых участках (nightlights.js: amber)
export const LAMP={road:{step:32,h:10,r:34,c:ROAD},street:{step:29,h:6,r:18,c:WARM},path:{step:21,h:4.1,r:13,c:WARM}}
// вид дороги по скорости из graph_all.py: 55–75 — проспекты, 90 — трасса без фонарей, 0 и 14 — дорожки и проезды, за городом они не освещены
const kind=(f,v)=>f&8?null:!(f&3)?'path':v>=90?null:v>=55?'road':'street'
// graph — граф маршрутов (router.js), координаты в дециметрах. Ответ: места в осях сцены и вид в четвёртом: 1 — проспект, +2 — натрий
export function citylights(land,{x,y,a,b,px,py,c,f,v}){
  let out=new Float32Array(1<<20),n=0
  for(let e=0,q=0;e<a.length;e++){
    const from=q;q+=c[e]
    const k=kind(f[e],v[e]);if(!k)continue
    const p=[[x[a[e]]/10,y[a[e]]/10]];for(let i=from;i<q;i++)p.push([px[i]/10,py[i]/10]);p.push([x[b[e]]/10,y[b[e]]/10])
    const L=LAMP[k],town=k==='path'||v[e]<15
    // рёбра короче шага тоже получают свою долю фонарей: начало отсчёта у каждого ребра своё
    along(p,L.step,at=>{
      const [u,w]=at(k==='path'?1.5:-2.5);if(town&&!onGrid(u,w))return
      if(n+4>out.length){const o=new Float32Array(out.length*2);o.set(out);out=o}
      out[n]=u;out[n+1]=land.gz(u,w)+WALK+L.h;out[n+2]=-w;out[n+3]=(k==='road'?1:0)+(amber(u,w)?2:0);n+=4
    },(e*.618034)%1)
  }
  return out.slice(0,n)
}
export const TINT={road:ROAD,street:WARM,sodium:SODIUM}
// цвет фонаря вида L в этом месте
export const lampColor=(L,x,y)=>amber(x,y)?SODIUM.map(c=>c*(L===LAMP.road?1.6:1)):L.c
