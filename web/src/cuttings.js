import {LAY,METAL,FLAT,PAINT} from './mesher.js'
import {WHITE} from './marking.js'

// Дорога со своим продольным профилем (corridor.py): насыпь, выемка с подпорными стенами, мост и тоннель на две половины в одном сооружении.
// Высота полотна в каждой точке задана, от рельефа зависит только верх стен. Клетка рисует отрезки, середина которых в ней: mine(x, y).
// Сечение от оси: разделительная ±1,75, проезжая часть до 14,25, отбойник, тротуар до 17, стена или перила. Вырез в рельефе — carve в cellbuild.js.
const TOP=.335,MID=1.75,ROAD=14.25,CEIL=5.6,HEAD=8.6,SLAB=1.5,LANES=[2.45,6.05,9.65,13.15]   // полосы 3,6 м, справа обочина
const RED=0xc9443c,WALL=0xf0f0ef,CAP=0xf7f7f7,IRON=0xdfe1e2
/** сечения: точка, поперечник, высота полотна, вид следующего куска, полуширина, путь */
export function sections([rows,piers]){
  let u=0;return rows.map(([x,y,z,mode,e],i)=>{
    const a=rows[Math.max(0,i-1)],b=rows[Math.min(rows.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;if(i)u+=Math.hypot(x-a[0],y-a[1])
    return{x,y,z:z+TOP,mode,e,u,nx:-(b[1]-a[1])/l,ny:(b[0]-a[0])/l,pier:piers.includes(i)}
  })
}
/** оси половин для стыка со съездами: парапет между слившимися полотнами не нужен */
export const halves=(land,c)=>[-8,8].map(v=>[12.5,sections(c).filter(q=>q.mode!==3).map(q=>{const x=q.x+q.nx*v,y=q.y+q.ny*v;return[x,y,q.z-TOP-land.gz(x,y)]})])
export function cuttings(land,F,list,mine,cloth,lamp){
  const pos=[],nor=[],kind=[],idx=[]
  for(const c of list||[]){
    const Q=sections(c),P=(q,v,h=0)=>[q.x+q.nx*v,q.y+q.ny*v,q.z+h],gz=(q,v)=>land.gz(q.x+q.nx*v,q.y+q.ny*v)-q.z
    const floor=(a,b,v,w,h,k)=>{const n=pos.length/3;for(const p of [P(a,v,h),P(b,v,h),P(b,w,h),P(a,w,h)]){pos.push(...p);nor.push(0,0,127,0);kind.push(k)}idx.push(n,n+1,n+2,n,n+2,n+3)}
    // грань, повёрнутая в сторону d — [вдоль, вбок, вверх]
    const face=(q,A,B,C,D,d)=>{
      const u=[B[0]-A[0],B[1]-A[1],B[2]-A[2]],v=[C[0]-A[0],C[1]-A[1],C[2]-A[2]],n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]],t=[q.ny*d[0]+q.nx*d[1],-q.nx*d[0]+q.ny*d[1],d[2]]
      n[0]*t[0]+n[1]*t[1]+n[2]*t[2]<0?F.quad(D,C,B,A):F.quad(A,B,C,D)
    }
    const side=(a,b,v,a0,a1,b0,b1,s)=>face(a,P(a,v,a0),P(b,v,b0),P(b,v,b1),P(a,v,a1),[0,s,0])
    const flat=(a,b,v,w,ha,hb,s=1)=>face(a,P(a,v,ha),P(b,v,hb),P(b,w,hb),P(a,w,ha),[0,0,s])
    const across=(q,v,w,h0,h1,s)=>face(q,P(q,v,h0),P(q,w,h0),P(q,w,h1),P(q,v,h1),[s,0,0])
    const rail=(a,b,v,ha,hb,post)=>{   // кованые перила: поручень, нижний прут и стойки
      F.pen(IRON,LAY.roads|METAL);for(const h of [1.1,.62,.15])F.bar(P(a,v,ha+h),P(b,v,hb+h),.05,-.025,.025)
      for(const t of post){const g=k=>a[k]+(b[k]-a[k])*t,x=g('x')+g('nx')*v,y=g('y')+g('ny')*v,z=g('z')+ha+(hb-ha)*t;F.post(x,y,z,z+1.15,.08)}
    }
    // верх и низ стены у края: выше земли, но не ниже бордюра
    const top=(q,s)=>Math.max(.3,gz(q,s*(q.e+.4))+.55),low=(q,s)=>Math.min(-.6,gz(q,s*(q.e+.4))-.7)
    const head=Q.map((q,i)=>i&&Q[i-1].mode!==q.mode&&(q.mode===1||Q[i-1].mode===1)?Math.max(HEAD,...[-15,-8,0,8,15].map(v=>gz(q,v)+.4)):0)
    {const g=c[2]||[];for(const q of g)if(mine(q[1],q[2])){F.pen(q[0]?RED:WHITE,LAY.road|FLAT|PAINT);face({nx:0,ny:1},...[1,4,7,10].map(k=>q.slice(k,k+3)),[0,0,1])}}
    for(let i=1;i<Q.length;i++){
      const a=Q[i-1],b=Q[i],m=a.mode,l=b.u-a.u,e=a.e,walk=e>16
      if(!mine((a.x+b.x)/2,(a.y+b.y)/2))continue
      const B={...b,e},half=[.25,.75]
      if(m===3){F.pen(CAP,LAY.road);flat(a,b,-MID,MID,.14,.14);for(const s of [-1,1]){side(a,b,s*MID,-.4,.14,-.4,.14,s);F.pen(IRON,LAY.roads|METAL);F.bar(P(a,s*1.2),P(b,s*1.2),.07,.5,.82);F.post(a.x+a.nx*s*1.1,a.y+a.ny*s*1.1,a.z,a.z+.78,.12);F.pen(CAP,LAY.road)}continue}
      for(const s of [-1,1]){
        floor(a,b,s<0?-ROAD:MID,s<0?-MID:ROAD,0,7)
        F.pen(WALL,LAY.road);side(a,b,s*MID,0,.14,0,.14,s)
        if(walk){floor(a,b,s<0?-e:ROAD,s<0?-ROAD:e,.15,3);side(a,b,s*ROAD,0,.15,0,.15,-s)}else if(e>ROAD+.2){flat(a,b,s*ROAD,s*e,.15,.15);side(a,b,s*ROAD,0,.15,0,.15,-s)}
        // разметка: край, полосы, край; на подходах и внутри тоннеля полосы сплошные
        F.pen(WHITE,LAY.road|FLAT|PAINT);const solid=a.u>=341&&a.u<616,one=(t0,t1,v,w)=>{const at=(t,o)=>{const k=t/l,p=P(a,o,.03),q=P(b,o,.03);return p.map((c,j)=>c+(q[j]-c)*k)};F.quad(at(t0,v-w/2),at(t1,v-w/2),at(t1,v+w/2),at(t0,v+w/2))}
        LANES.forEach((v,k)=>{if(k===3&&e<14.5)return;if(k===0||k===3||solid)return one(0,l,s*v,.15);for(let t=-(a.u%12);t<l;t+=12){const x=Math.max(0,t),y=Math.min(l,t+3);if(y-x>.2)one(x,y,s*v,.15)}})
        cloth.strip([a,b].map(q=>({x:q.x+q.nx*s*8,y:q.y+q.ny*s*8,z:q.z+.045,nx:q.nx,ny:q.ny,u:q.u,w:12.5,e:Math.min(20,q.u-176,Q.at(-1).u-q.u)})),0,s>0?71:142,4,3)
        // отбойники у разделительной и у тротуара
        for(const v of e>14.5?[1.2,14.6]:[1.2]){F.pen(IRON,LAY.roads|METAL);F.bar(P(a,s*v),P(b,s*v),.07,.5,.82);for(const t of half){const x=(k,n)=>a[k]+(b[k]-a[k])*t+(a[n]+(b[n]-a[n])*t)*s*(v+.1),z=a.z+(b.z-a.z)*t;F.post(x('x','nx'),x('y','ny'),z,z+.78,.12)}}
        F.pen(WALL,LAY.road)
        if(m===0){
          const ta=top({...a,e},s),tb=top(B,s),la=low({...a,e},s),lb=low(B,s),cut=e>14.5?Math.max(ta,tb):0
          if(e>14.5){side(a,b,s*e,0,ta,0,tb,-s);F.pen(CAP,LAY.road);flat(a,b,s*e,s*(e+.4),ta,tb);F.pen(WALL,LAY.road);side(a,b,s*(e+.4),la,ta,lb,tb,s);if(walk||cut>1)rail(a,b,s*(e+.2),ta,tb,half)}
          else side(a,b,s*e,la,0,lb,0,s)
        }else if(m===1){side(a,b,s*e,0,CEIL,0,CEIL,-s);side(a,b,s*.45,0,CEIL,0,CEIL,s);F.pen(0xe6e6e6,LAY.road);flat(a,b,s*.45,s*e,CEIL,CEIL,-1)}
        else{side(a,b,s*(e+.35),-SLAB,.3,-SLAB,.3,s);side(a,b,s*e,.1,.3,.1,.3,-s);F.pen(CAP,LAY.road);flat(a,b,s*e,s*(e+.35),.3,.3);rail(a,b,s*(e+.18),.3,.3,half)}
      }
      F.pen(CAP,LAY.road);if(m===1){}else{flat(a,b,-MID,MID,.14,.14)}
      if(m===1){for(const s of [-1,1])flat(a,b,s*.45,s*MID,.14,.14);flat(a,b,-e,e,CEIL+1.2,CEIL+1.2)}
      if(m===2){F.pen(WALL,LAY.road);flat(a,b,-e-.35,e+.35,-SLAB,-SLAB,-1);for(let v=-15;v<=15;v+=3)F.bar(P(a,v),P(b,v),.6,-SLAB-.35,-SLAB)}
      // светильники под потолком
      if(m===1&&i%2)for(const v of [-11,-5,5,11]){F.pen(0xffffff,LAY.roads);F.bar(P(a,v),P(b,v).map((q,k)=>(q+P(a,v)[k])/2),.3,CEIL-.12,CEIL-.02);if(i%4===1&&Math.abs(v)>6)lamp(...P(a,v*.75,CEIL-.3),{r:13,warm:1})}
      // мачты по обоим краям
      if(m!==1&&walk&&i%9===4)for(const s of [-1,1]){const v=s*(e-.35),p=P(a,v),o=Math.atan2(a.ny,a.nx);F.pen(IRON,LAY.roads|METAL);F.post(p[0],p[1],p[2],p[2]+10,.17);F.bar(P(a,v,10),P(a,v-s*2.4,10.4),.1,-.05,.05);F.pen(0xffffff,LAY.roads);F.bar(P(a,v-s*1.7,10.25),P(a,v-s*2.6,10.4),.34,-.12,0);lamp(...P(a,v-s*2.2,10.1),{})}
    }
    Q.forEach((q,i)=>{
      if(!i||!mine(q.x,q.y))return
      const was=Q[i-1].mode
      if(q.pier){F.pen(WALL,LAY.road);for(const v of [-13.5,-8,-2.7,2.7,8,13.5]){const g=gz(q,v);if(g<-3)F.post(q.x+q.nx*v,q.y+q.ny*v,q.z+g-.5,q.z-SLAB-1,1.1)}F.bar(P(q,-q.e+.6),P(q,q.e-.6),1.4,-SLAB-1.2,-SLAB-.2)}
      if(was===q.mode)return
      const e=q.e
      if(head[i]){   // портал: перемычка на два проёма, торец средней стены, перила поверху
        const s=q.mode===1?-1:1,h=head[i],o={...q,x:q.x+q.ny*s*.5,y:q.y-q.nx*s*.5}
        F.pen(WALL,LAY.road);across(o,-e-.4,e+.4,CEIL-.25,h,s);across(q,-e-.4,e+.4,CEIL-.25,h,-s);flat(q,o,-e-.4,e+.4,CEIL-.25,CEIL-.25,-1);across(o,-.45,.45,0,CEIL,s);for(const k of [-1,1])side(q,o,k*.45,0,CEIL,0,CEIL,k)
        F.pen(CAP,LAY.road);flat(q,o,-e-.4,e+.4,h,h);F.pen(IRON,LAY.roads|METAL);for(const r of [1.1,.62,.15])F.bar(P(o,-e,h+r),P(o,e,h+r),.05,-.025,.025);for(let v=-e;v<=e+.1;v+=e/8){const p=P(o,v,h);F.post(p[0],p[1],p[2],p[2]+1.15,.08)}
      }else{   // устой моста: торец насыпи под плитой
        const s=q.mode===2?1:-1;F.pen(WALL,LAY.road);across(q,-e-.4,e+.4,Math.min(-SLAB,gz(q,0),gz(q,-e),gz(q,e))-1.5,-.02,s)
      }
    })
  }
  return{pos,nor,kind,idx}
}
