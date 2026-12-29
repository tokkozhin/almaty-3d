// Наружный свет зданий ночью: сколько его и какой он, зависит от назначения и размера дома. По ночным фото Dostyk Plaza, MEGA и Esentai стены молла
// почти не освещены: светят стекло изнутри (facade.js), линии и вывески моделей. У жилого дома горят подъезды и редко фасад на улицу, у частного — лампа у входа. Это догадка по типу дома, а не съёмка; точные огни мест ставит light() в extra.
// Случайность берётся от места, поэтому при пересборке клетки огни не меняются.
export const HOUSE=10   // прибавка к размеру лампы: по ней lamps.js узнаёт свет зданий, у него свой ползунок
export const hash=(x,y,k=0)=>{const s=Math.sin(x*12.9898+y*78.233+k*37.719)*43758.5453;return s-Math.floor(s)}
// разнобой уличных фонарей: часть потускнела, единицы не горят, цвет чуть гуляет от лампы к лампе
export const vary=(x,y)=>{const r=hash(Math.round(x),Math.round(y));return r<.04?0:r<.16?.45:.7+.65*hash(Math.round(x),Math.round(y),1)}
export const tint=(c,x,y)=>{const t=(hash(Math.round(x),Math.round(y),2)-.5)*.24;return[c[0]*(1+t*.3),c[1],c[2]*(1-t)]}
// старые натриевые улицы среди белых светодиодных: один участок города — один цвет
export const amber=(x,y)=>hash(Math.floor(x/650),Math.floor(y/650),6)<.32
const COOL=[.88,.96,1.08],DAY=[1.04,.97,.84],WARM=[1.1,.8,.5],AMBER=[1.15,.66,.3]
// step — шаг вдоль стены, м; out — вынос от стены; h, r — высота и радиус; k — сила; back — доля силы на стороне без улицы; skip — доля пустых мест; wash — подсветка стены
const RULES={
  mall:{step:15,out:4,h:4.5,r:15,k:.75,back:.35,skip:.25,wash:.3,masts:38,c:[DAY,COOL,DAY]},
  shop:{step:10,out:2.6,h:3.4,r:11,k:.95,back:.12,skip:.3,wash:0,c:[COOL,DAY,WARM]},
  office:{step:18,out:3,h:3.8,r:12,k:.7,back:.2,skip:.45,wash:.25,c:[DAY,COOL,WARM]},
  hotel:{step:11,out:3,h:4.5,r:17,k:1.3,back:.25,skip:.25,wash:1.1,c:[WARM,DAY]},
  public:{step:20,out:3,h:4.5,r:16,k:.75,back:.5,skip:.45,wash:0,c:[DAY,WARM]},
  temple:{step:9,out:4,h:1.6,r:18,k:1.3,back:.8,skip:.1,wash:1.2,c:[AMBER,DAY]},
  works:{step:32,out:2,h:6,r:20,k:1,back:.8,skip:.55,wash:0,c:[COOL,AMBER]},
  plain:{step:24,out:2,h:3.6,r:12,k:.7,back:.4,skip:.5,wash:0,c:[WARM,DAY,AMBER]},
  flats:{step:19,out:2,h:2.9,r:10,k:.8,back:.55,skip:.35,wash:0,c:[WARM,DAY,AMBER,COOL]}
}
const area=p=>Math.abs(p.reduce((s,a,i)=>{const b=p[(i+1)%p.length];return s+a[0]*b[1]-b[0]*a[1]},0))/2
export function rule(kind,S){
  if(/Торговля|Коммерция|Транспорт/.test(kind))return S>2500?'mall':'shop'
  if(kind==='Гостиница')return'hotel'
  if(kind==='Офисы')return'office'
  if(/Мечеть|Храм|Достопримечательность/.test(kind))return'temple'
  if(/Школа|Детский сад|Вуз|Колледж|Медицина|Общественное|Спорт/.test(kind))return'public'
  if(/Производство|Склад|Служебное/.test(kind))return'works'
  if(/Жилой дом|Общежитие/.test(kind))return'flats'
  if(kind==='Здание'&&S>350)return'plain'
  return null
}
// homes — дома клетки, busy(x, y) — точка внутри дома, mast(x, y, h) — поставить мачту, dark(x, y) — рядом дорожка, где фонари расставлены вручную
export function nightlights(homes,{light,gz,onRoad,busy,segments,mast,dark=()=>false}){
  for(const {p,height,kind} of homes){
    const S=area(p),[a0,b0]=p[0],id=hash(Math.round(a0),Math.round(b0),3),name=rule(kind,S)
    if(!name){   // частный дом: лампа у входа, и то не у каждого
      if(!/Частный дом|Здание/.test(kind)||S<45||id>.3)continue
      const i=Math.floor(id*97)%p.length,q=p[(i+1)%p.length],o=p[i],l=Math.hypot(q[0]-o[0],q[1]-o[1]);if(l<3)continue
      for(const s of [1,-1]){const x=(o[0]+q[0])/2+s*(q[1]-o[1])/l*1.1,y=(o[1]+q[1])/2-s*(q[0]-o[0])/l*1.1;if(busy(x,y))continue;const c=id<.18?WARM:DAY,k=.5+id*2;light(x,y,gz(x,y)+2.5,8,c[0]*k,c[1]*k,c[2]*k,.35);break}
      continue
    }
    const R=RULES[name],own=.65+.8*id,wash=name==='flats'?(id<.12&&height>12?.8:0):R.wash,c=R.c[Math.floor(id*31)%R.c.length],ccw=p.reduce((s,a,i)=>{const b=p[(i+1)%p.length];return s+a[0]*b[1]-b[0]*a[1]},0)>0?-1:1
    let u=R.step*(.3+.5*id),m=0
    segments([...p,p[0]],(at,l)=>{
      const mid=at(l/2,ccw*16),near=at(l/2,ccw*9),street=onRoad(...mid,7)||onRoad(...near,5)   // лицом к улице или парковке
      for(;u<l;u+=R.step){
        const [x,y]=at(u,ccw*R.out),r=hash(Math.round(x),Math.round(y),4);if(r<R.skip||busy(x,y))continue
        const k=R.k*own*(street?1:R.back)*(.55+.9*hash(Math.round(x),Math.round(y),5)),z=gz(x,y)
        light(x,y,z+R.h,R.r,c[0]*k,c[1]*k,c[2]*k,R.r<12?.35:0)
        if(wash&&street&&height>9){const w=at(u,ccw*3.2),q=wash*own;light(...w,z+Math.min(height*.62,22),Math.min(20,8+height*.35),c[0]*q,c[1]*q,c[2]*q,0)}   // стена светлее внизу и посередине, верх уходит в темноту
      }
      u-=l
      if(R.masts&&mast){for(;m<l;m+=R.masts){const [x,y]=at(m,ccw*21);if(busy(x,y)||onRoad(x,y,.6)||dark(x,y))continue;mast(x,y,11);light(x,y,gz(x,y)+10.6,26,1*COOL[0],1*COOL[1],1*COOL[2],1)}m-=l}
    })
  }
}
