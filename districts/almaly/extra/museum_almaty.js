// Музей Алматы, Кабанбай Батыра, 132: щит музея с барсом, перила у дорожки, скамьи и шлагбаум в западном проезде, урны, флаг, свет входа.
// Местные оси те же, что в models/museum_almaty.py: начало — середина уличного фасада, u на восток, v на север. Источники — ../models/museum_almaty.sources.json
export const rect=[5,13,1,1]
export default function({light,solid,gz,METAL,WOOD}){
  const t=3.7*Math.PI/180,C=Math.cos(t),S=Math.sin(t),P=(u,v)=>[3576.8+u*C-v*S,5246+u*S+v*C]
  const BLACK=0x2c2e30,BROWN=0x7a3b1e,STONE=0x8a6f66,DARK=0x4a4a4c,BOARD=0x1f3560,WHITE=0xeeeae0,SPOT=0xcfc6ac
  const put=(u,v,z,w,d,h,col,mat=0,a=0)=>{const [x,y]=P(u,v);solid('paths',x,y,z,w,d,h,t+a,col,0,mat)}
  const on=(u,v,h,w,d,e,col,mat,a)=>put(u,v,gz(...P(u,v))+h,w,d,e,col,mat,a)
  // ---- щит «Алматы музейі»: каменная тумба, деревянная рама под двускатной крышей
  {const u=-15,v=2.6,z=gz(...P(u,v))
    put(u,v,z+.3,3.3,.7,1.0,STONE);put(u,v,z+1.75,3.1,.22,1.9,BROWN,WOOD);put(u,v+.13,z+1.75,2.6,.04,1.45,BOARD)
    for(let i=0;i<3;i++)put(u-.45,v+.16,z+2.15-i*.3,1.3,.02,.1,WHITE);put(u+.75,v+.16,z+1.6,.6,.02,.6,SPOT)
    put(u,v,z+2.82,3.5,.65,.14,BROWN,WOOD);put(u,v,z+2.96,3.2,.4,.14,BROWN,WOOD)}
  // ---- скульптура барса перед щитом
  {const u=-14.2,v=3.9,z=gz(...P(u,v));put(u,v,z+.12,2.0,.8,.3,DARK)
    put(u,v,z+.72,1.25,.34,.38,SPOT);put(u+.7,v,z+.98,.34,.3,.32,SPOT);put(u+.86,v,z+.93,.14,.18,.16,SPOT)
    for(const s of [-.11,.11])put(u+.68,v+s,z+1.18,.07,.07,.1,SPOT)
    for(const k of [-.48,.48])for(const s of [-.12,.12])put(u+k,v+s,z+.42,.14,.12,.34,SPOT)
    for(let i=0;i<5;i++)put(u-.68-i*.14,v,z+.7-.09*i+(i==4?.12:0),.18,.12,.12,SPOT)}
  // ---- перила вдоль дорожки от тротуара к крыльцу
  for(const u of [-3.3,3.3]){for(let v=8.4;v<=12.6;v+=1.4)on(u,v,.5,.07,.07,1.0,BLACK,METAL);for(const h of [.98,.55])on(u,10.5,h,.05,4.3,.05,BLACK,METAL)}
  // ---- западный проезд: скамьи, столбики, шлагбаум
  for(const v of [-8,-1,5]){const u=-42.6;for(const k of [-.7,.7])on(u,v+k,.2,.5,.12,.4,DARK);on(u,v,.45,.55,1.9,.08,BROWN,WOOD)}
  for(const u of [-41.4,-37.8])on(u,7.6,.45,.22,.22,.9,DARK,METAL)
  {const b=-39.6,v=7.6;for(let i=0;i<8;i++)on(b-1.5+i*.43,v,.9,.43,.08,.1,i%2?0xc0392b:WHITE,METAL)}
  for(const [u,v] of [[5.2,6.6],[-23,6.8]]){on(u,v,.35,.36,.36,.7,DARK,METAL);on(u,v,.73,.44,.44,.05,DARK,METAL)}
  // ---- флаг на крыше
  {const z=gz(...P(0,6))+10.4;for(let i=0;i<4;i++)put(.22+.34*i,1.2+.07*Math.sin(i*1.5),z+3.6,.36,.03,1.0,0x2fb4c8)}
  // ---- ночь: ночных снимков нет; слабый тёплый свет под козырьком крыльца — оценка
  light(...P(0,3.6),gz(...P(0,6))+4.9,6,.85,.66,.42,.25)
}
