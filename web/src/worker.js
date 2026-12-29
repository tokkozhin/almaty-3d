// Фоновый поток: участки обычной карты и модели (tile.js), клетки подробного города (cellbuild.js), деревья (trees.js), огни города (streetlights.js).
import {Land} from './land.js'
import {run} from './tile.js'
import {open,build,forget} from './cellbuild.js'
import {grow} from './trees.js'
import {unpack} from './cells.js'
import {WALK} from './groundwork.js'
import {citylights} from './streetlights.js'
let land
// все массивы результата уходят без копирования
const buffers=(o,out=new Set())=>{
  if(o?.buffer)out.add(o.buffer)
  else if(Array.isArray(o)){if(typeof o[0]==='object')for(const v of o)buffers(v,out)}
  else if(o&&typeof o==='object')for(const v of Object.values(o))buffers(v,out)
  return out
}
const trees=async(land,buf)=>grow(await unpack(new Blob([buf]).stream()).arrayBuffer(),(x,y)=>land.gz(x,y)+WALK)
export const work=(land,d)=>d.grow?trees(land,d.grow):d.open?open(d.open.k,d.open.buf):d.build?build(land,d.build):d.lights?citylights(land,d.lights):run(land,d.job)
if(typeof document==='undefined')onmessage=async e=>{
  const d=e.data
  if(d.core){land=new Land(d.core);return}
  if(d.forget)return forget(d.forget)
  try{const t=performance.now(),o=await work(land,d);postMessage({id:d.id,o,ms:performance.now()-t},[...buffers(o)])}
  catch(err){postMessage({id:d.id,error:String(err?.stack||err)})}
}
