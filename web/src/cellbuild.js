// Сборка клетки 352 м целиком: земля, развязки, тоннели, мелочь, проёмы в стенах, вырез под воду. Работает в фоновом потоке (worker.js), без Three.js.
// Два шага: open читает файл клетки и отдаёт номера её домов, build получает их высоты и контуры и возвращает готовые массивы для видеокарты.
import {Mesher,Boxes,METAL,WOOD,PLAY} from './mesher.js'
import {underpasses,flare,PARK} from './underpasses.js'
import {Cloth} from './wear.js'
import {Hull} from './hull.js'
import {viaducts} from './viaducts.js'
import {cuttings,halves,sections} from './cuttings.js'
import {furnish} from './furniture.js'
import {frontage,TENT} from './frontage.js'
import {ground,groundwork,segments,along,ROAD,WALK,CELL as S} from './groundwork.js'
import {unpack,extras,onGrid} from './cells.js'
import {LAMP,lampColor} from './streetlights.js'
import {nightlights,vary,tint,HOUSE} from './nightlights.js'

const WHITE=0xffffff,SOFT=0xf2f2f2,GREY=0xdfe1e2
const inRing=(x,y,ring)=>{
  let odd=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [a,b]=ring[i],[c,d]=ring[j]
    if((b>y)!==(d>y)&&x<a+(c-a)*(y-b)/(d-b))odd=!odd
  }
  return odd
}
const edges=p=>{const X=p.map(q=>q[0]),Y=p.map(q=>q[1]);return[Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)]}
// проезжая часть клетки и края соседних дорог разложены по квадратам 12 м: быстрый ответ, лежит ли точка на дороге
function roadIndex(roads){
  const cells=new Map(),C=12
  for(const [w,,,p] of roads)segments(p,(at,l,a)=>{
    const [x,y]=at(0),[u,v]=at(l),r=w/2+3,s=[x,y,Math.cos(a),Math.sin(a),l,w/2]
    for(let i=Math.floor((Math.min(x,u)-r)/C);i<=(Math.max(x,u)+r)/C;i++)for(let j=Math.floor((Math.min(y,v)-r)/C);j<=(Math.max(y,v)+r)/C;j++){
      const k=i*4096+j;(cells.get(k)||cells.set(k,[]).get(k)).push(s)
    }
  })
  return(x,y,m=0)=>(cells.get(Math.floor(x/C)*4096+Math.floor(y/C))||[]).some(([a,b,c,s,l,w])=>{
    const dx=x-a,dy=y-b,t=Math.min(l,Math.max(0,dx*c+dy*s));return(dx-t*c)**2+(dy-t*s)**2<(w+m)**2
  })
}
// вырез в рельефе под водой и открытыми рампами: одна картинка W×W на клетку, белое — земли нет
let pen
function carve(cell,site,W){
  const b=[cell.x-S/2,cell.y-S/2,cell.x+S/2,cell.y+S/2],beds=site.beds.flat()
  const near=[...site.tunnels.flatMap(([w,,a,,e,,,m=[w,w]])=>[[w,a,m[0]],[w,e,m[1]]]),...site.garages.map(p=>[PARK,p,PARK])].filter(([w,p])=>{const e=edges(p);return e[0]-w<b[2]&&e[2]+w>b[0]&&e[1]-w<b[3]&&e[3]+w>b[1]})
  if(!near.length&&!beds.length&&!site.cuttings)return null
  if(!pen)pen=(typeof OffscreenCanvas==='undefined'?document.createElement('canvas'):new OffscreenCanvas(W,W)).getContext('2d',{willReadFrequently:true})
  const g=pen,k=W/S;g.canvas.width=g.canvas.height=W
  g.setTransform(k,0,0,k,-b[0]*k,-b[1]*k);g.fillStyle=g.strokeStyle='#fff'
  for(const p of beds){g.beginPath();for(const ring of p){ring.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()}g.fill('evenodd')}
  for(const [w,p,m] of near){const l=p.slice(1).reduce((s,q,i)=>s+Math.hypot(q[0]-p[i][0],q[1]-p[i][1]),0);let s=0
    segments(p,(at,n)=>{for(let u=0;u<n;u+=2){const v=Math.min(n,u+2);g.beginPath();g.moveTo(...at(u));g.lineTo(...at(v));g.lineWidth=flare(w,m,l-s-(u+v)/2,l)+.5;g.stroke()}s+=n})}
  for(const c of site.cuttings||[])sections(c).forEach((q,i,Q)=>{const p=Q[i+1];if(!p||q.mode)return;g.beginPath();for(const [o,s] of [[q,1],[p,1],[p,-1],[q,-1]])g.lineTo(o.x+o.nx*s*(q.e+.3),o.y+o.ny*s*(q.e+.3));g.closePath();g.fill();g.lineWidth=.1;g.stroke()})
  const px=g.getImageData(0,0,W,W).data,out=new Uint8Array(W*W)
  for(let i=0;i<out.length;i++)out[i]=px[i*4+3]
  return out
}
const sites=new Map()   // прочитанные клетки ждут второго шага
export const forget=k=>sites.delete(k)
export async function open(k,buf){
  const site=await unpack(new Blob([buf]).stream()).json();sites.set(k,site)
  return site.buildings
}
// homes: [номер, id, контуры, высота, этажи, назначение, фасад нужен]
export function build(land,{k,i,j,x,y,homes:list,W}){
  const site=sites.get(k);sites.delete(k)
  if(!site)return null
  const cell={i,j,x,y},inside=onGrid,mine=(u,v)=>u>=x-S/2&&v>=y-S/2&&u<x+S/2&&v<y+S/2,gz=(u,v)=>land.gz(u,v)+WALK
  const o=[x,y,Math.round(land.gz(x,y))],onRoad=roadIndex([...site.roads,...site.around.map(([w,p])=>[w,,,p])])
  // near — мелочь, которая видна только вблизи, far — рампы, эстакады и штучные детали
  const lamps=[],light=(x,y,z,r,cr=1,cg=.8,cb=.55,dot=1)=>lamps.push(x,y,z,r,cr,cg,cb,dot),near=new Mesher(o),far=new Mesher(o),walls=new Mesher(o,true),trim=new Mesher(o,true),K=new Boxes(),E=new Boxes(),solid=K.solid.bind(K),put=E.solid.bind(E)
  const street=(u,v,h,L)=>{const k=vary(u,v);if(k)light(u,v,h,L.r,...tint(lampColor(L,u,v),u,v).map(c=>c*k))}
  const cloth=new Cloth(o),dive=underpasses(land,far,put,site,mine,cloth),deck=viaducts(land,far,site.viaducts,mine,cloth,(site.cuttings||[]).flatMap(c=>halves(land,c)))
  const road=cuttings(land,far,site.cuttings,mine,cloth,(u,v,h,{r,warm})=>warm?light(u,v,h,r,1,.86,.62,.9):street(u,v,h,LAMP.road))
  cloth.lay(site.wear,x-S/2,y-S/2,(u,v)=>land.gz(u,v)+ROAD+.045)
  for(const {rect:[c,r,w,h],make} of extras)if(i>=c&&i<c+w&&j>=r&&j<r+h)make({light:(u,v,h,r,...c)=>{if(mine(u,v))light(u,v,h,r,...c)},solid:(q,u,v,...a)=>{if(mine(u,v))put(q,u,v,...a)},put,gz,roads:site.roads,onRoad,segments,along,WHITE,SOFT,GREY,METAL,WOOD,PLAY})
  const earth=join(join(join(ground(land,site,x,y),deck),dive),road)
  groundwork(land,near,onRoad,site,x-S/2,y-S/2)
  const homes=list.map(([f,id,[p,...holes],height,levels,kind,face])=>({f,id,p,holes,height,levels,kind,face,b:edges(p)}))
  const occupied=(u,v)=>homes.some(({p,b})=>u>b[0]&&v>b[1]&&u<b[2]&&v<b[3]&&inRing(u,v,p))
  for(const [sport,[x,y],L,w,a,big] of site.courts){
    if(sport!=='soccer')continue
    const l=big?52.5:L/2-1,gw=big?3.66:1.8,gh=big?2.44:2
    for(const d of [-1,1]){
      const P=(u,v)=>[x+Math.cos(a)*u-Math.sin(a)*v,y+Math.sin(a)*u+Math.cos(a)*v],z=gz(...P(d*l,0)),b=(u,v,h,w,t,k)=>solid('pitches',...P(d*(l+u),v),z+h,w,t,k,a,WHITE,0,METAL)
      for(const s of [-gw,gw]){b(0,s,gh/2,.12,.12,gh);b(1.6,s,gh/2,.06,.06,gh);b(.8,s,gh,1.6,.06,.06)}
      b(0,0,gh,.12,gw*2,.12);b(1.6,0,gh,.06,gw*2,.06)
      for(let i=1;i<12;i++)b(1.6,gw*(i/6-1),gh/2,.02,.02,gh)
    }
    if(!big)continue
    for(const s of [-1,1])for(const d of [-1,1]){const u=x+s*45,v=y+d*57,h=gz(u,v);solid('pitches',u,v,h+10,.4,.4,20,0,WHITE,0,METAL);for(let n=-2;n<=2;n++)solid('pitches',u+n*.8,v,h+20,.65,.2,1.5,0,WHITE,0,METAL)}
  }
  // ---- ограды, лестницы, фонари
  const rise=([x,y],a)=>{const u=Math.cos(a),v=Math.sin(a);return(gz(x+u,y+v)-gz(x-u,y-v))/2||0}
  for(const p of site.walls)along(p,2,(at,a)=>{const q=at();solid('streets',...q,gz(...q)+.6,2.04,.25,1.5,a,WHITE,rise(q,a))})
  furnish(site,solid,gz,rise)
  for(const [steps,w,p] of site.paths){
    if(steps)along(p,.36,(at,a)=>{
      const q=at();if(!inside(...q))return
      solid('paths',...q,gz(...q)+.04,.36,w,.3,a)
    })
    if(steps)along(p,1.4,(at,a)=>{for(const s of [-w/2,w/2]){const q=at(s);if(!inside(...q))continue;const z=gz(...q);solid('paths',...q,z+1.1,1.42,.06,.06,a,WHITE,rise(q,a),METAL);solid('paths',...q,z+.6,.06,.06,1,a,WHITE,0,METAL)}})
    else if(steps!==null)along(p,LAMP.path.step,(at,a)=>{   // null — дорожка без фонарей (dark в site/<лист>.py)
      const q=at(w/2+.54);if(!inside(...q)||occupied(...q)||onRoad(...q,.3))return
      const z=gz(...q);solid('paths',...q,z+1.9,.12,.12,3.8,a,GREY,0,METAL);solid('paths',...q,z+4.1,.24,.24,.5,a);street(q[0],q[1],z+LAMP.path.h,LAMP.path)
    })
  }
  for(const [w,n,main,p] of site.roads){if(!n)continue;const L=main?LAMP.road:LAMP.street;along(p,L.step,(at,a)=>{
    const s=[-1,1].find(s=>!onRoad(...at(s*(w/2+.9)),.25)&&inside(...at(s*(w/2+.9)))&&!occupied(...at(s*(w/2+.9))))
    if(!s)return
    const q=at(s*(w/2+.9)),z=gz(...q),h=L.h,key=main?'roads':'streets'
    solid(key,...q,z+h/2,.17,.17,h,a,GREY,0,METAL);solid(key,...at(s*(w/2-.1)),z+h,.12,2.1,.12,a,GREY,0,METAL);solid(key,...at(s*(w/2-.95)),z+h-.08,.36,.85,.14,a,WHITE,0,METAL);{const l=at(s*(w/2-.95));street(l[0],l[1],z+h-.35,L)}
  })}
  const own=site.paths.filter(q=>q[0]===null),dark=(x,y)=>own.some(([,w,p])=>p.some((b,i)=>{if(!i)return false;const a=p[i-1],u=b[0]-a[0],v=b[1]-a[1],t=Math.min(1,Math.max(0,((x-a[0])*u+(y-a[1])*v)/(u*u+v*v||1)));return Math.hypot(a[0]+u*t-x,a[1]+v*t-y)<w/2+8}))
  nightlights(homes,{dark,light:(u,v,h,r,cr,cg,cb,dot)=>light(u,v,h,r,cr,cg,cb,HOUSE+dot),gz,onRoad,busy:occupied,segments,mast:(u,v,h)=>{const z=gz(u,v);solid('streets',u,v,z+h/2,.2,.2,h,0,GREY,0,METAL);solid('streets',u,v,z+h,1.5,.4,.16,0,WHITE,0,METAL)}})
  // ---- проёмы в стенах. swap — навесы и трибуна: их обычный объём надо спрятать
  // panes — дома, у которых за проёмами видна стена обычного объёма: она служит стеклом
  const records=[],swap=[],panes=[]
  for(const {f,id,p,holes,height,levels,kind,face} of homes){
    if(!face)continue
    const alone=id==='w1084733660'||/Навес/.test(kind);if(alone)swap.push(f);else if(!TENT.has(id))panes.push(f)
    // дробная часть номера: видимость берётся не у обычного объёма, а у подробного вида, иначе навес исчез бы вместе с ним
    records.push({f:alone?f+.5:f,id,p,holes,height,levels,kind,series:height>10&&height<21?site.series?.[id]:null,z:land.gz(p.reduce((v,a)=>v+a[0],0)/p.length,p.reduce((v,a)=>v+a[1],0)/p.length)})
  }
  frontage(records,site.gables,walls,trim,segments)
  const made={near:near.take(),far:far.take(),wear:cloth.take(),walls:walls.take(),trim:trim.take(),boxes:K.take(),props:E.take()}
  // coarse shape of the whole cell for the visibility check (cull.js)
  const hull=new Hull(44).tris(earth.pos,3,earth.idx);if(made.wear)hull.tris(made.wear.pos,3,made.wear.idx,o)
  for(const k of ['near','far'])if(made[k])hull.quads(made[k].pos,4,made[k].n,o,made[k].u)
  for(const k of ['walls','trim'])if(made[k])hull.quads(made[k].quad,3,made[k].n,o,made[k].u)
  for(const k of ['boxes','props'])if(made[k])hull.cubes(made[k].m,made[k].n)
  return{o,earth,lamps:new Float32Array(lamps),...made,hull:hull.take(),swap,panes,wet:carve(cell,site,W)}
}
// полотно эстакад добавляется к земле: красится так же и рисуется тем же вызовом
function join(g,d){
  if(!d.idx.length)return g
  const n=g.k.length,m=d.kind.length,cat=(T,a,b)=>{const o=new T(a.length+b.length);o.set(a);o.set(b,a.length);return o},idx=cat(n+m<65536?Uint16Array:Uint32Array,g.idx,d.idx.map(i=>i+n)),pos=cat(Float32Array,g.pos,d.pos)
  const lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<pos.length;i++){const k=i%3;if(pos[i]<lo[k])lo[k]=pos[i];if(pos[i]>hi[k])hi[k]=pos[i]}
  return{pos,nor:cat(Int8Array,g.nor,d.nor),k:cat(Float32Array,g.k,d.kind),idx,bs:[0,1,2].map(k=>(lo[k]+hi[k])/2).concat(Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2)}
}
