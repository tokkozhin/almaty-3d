// Немецкий театр, Папанина, 70/1: кованая ограда вдоль тротуара, зелёный штакетник, жёлтый борт у въезда, шлагбаум, афиша, гербовые таблички, флаг, щит, остановка, свет входа.
// Местные оси те же, что в models/german_theatre.py: начало — юго-восточный угол фойе, u на восток, v на север. Источники — ../models/german_theatre.sources.json
export const rect=[9,30,2,2]
export default function({light,solid,gz,METAL,WOOD}){
  const t=-17.03*Math.PI/180,C=Math.cos(t),S=Math.sin(t),P=(u,v)=>[5217.7+u*C-v*S,11216.7+u*S+v*C]
  const BLACK=0x3a3c3d,GREEN=0x4f8f74,YELLOW=0xd9b32c,BLUE=0x2b55b0,GOLD=0xd8b545,GREY=0x9a9b97,CURB=0xa9a59b
  const Z=gz(...P(1,6)),put=(u,v,z,w,d,h,col,mat=0,a=0,key='paths')=>{const [x,y]=P(u,v);solid(key,x,y,z,w,d,h,t+a,col,0,mat)}
  const on=(u,v,h,w,d,e,col,mat,a,key)=>put(u,v,gz(...P(u,v))+h,w,d,e,col,mat,a,key)
  // ---- ограда a→b: бортик, стойки, два прута и пики; каждый пролёт идёт по рельефу
  const fence=(a,b,{h=.75,step=.17,col=BLACK,curb=true,bay=2.4,w=.02})=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]),r=Math.atan2(b[1]-a[1],b[0]-a[0]),n=Math.max(1,Math.round(L/bay)),l=L/n,at=s=>[a[0]+(b[0]-a[0])*s/L,a[1]+(b[1]-a[1])*s/L]
    for(let i=0;i<=n;i++)on(...at(i*l),h/2+.06,.06,.06,h+.16,col,METAL,r)
    for(let i=0;i<n;i++){const m=at((i+.5)*l),z=gz(...P(...m));if(curb)put(...m,z+.03,l,.24,.2,CURB,0,r)
      for(const k of [.24,h-.06])put(...m,z+k,l,.035,.035,col,METAL,r);const q=Math.round(l/step);for(let j=1;j<q;j++)put(...at((i+j/q)*l),z+h/2+.1,w,w,h-.02,col,METAL,r)}}
  fence([15.7,-23],[15.7,10.8],{});fence([15.6,19.3],[15.9,42.2],{});fence([15.9,42.2],[-3.6,42.5],{})
  fence([-3.6,42.5],[-40,42.7],{h:1.6,step:.4,col:GREEN,curb:false})
  fence([-.6,-.3],[-1.6,-12],{h:1.4,step:.26,col:GREEN,curb:false})
  // ---- жёлтый борт вдоль въезда и шлагбаум
  {const n=5,a=[13.4,19.1],b=[4.6,18.9];for(let i=0;i<=n;i++)on(a[0]+(b[0]-a[0])*i/n,19,.32,.06,.06,.64,YELLOW,METAL);for(const h of [.6,.32])for(let i=0;i<n;i++)on(a[0]+(b[0]-a[0])*(i+.5)/n,19,h,1.77,.05,.05,YELLOW,METAL)}
  on(15.2,18.9,.5,.28,.34,1,0xd9d9d4,METAL)
  // ---- жёлтая тактильная плитка от входа
  for(let i=0;i<9;i++)on(2.6+i*.62,6.3+i*.32,.004,.6,.3,.03,YELLOW,0,.48)
  // ---- афиша в раме, таблички с гербом
  put(.07,15.55,Z+2.95,.05,2.0,3.2,0xc98a3e);put(.1,15.0,Z+2.95,.02,.55,3.0,0x1f2024);put(.1,15.95,Z+3.5,.02,.9,1.7,0xe8dcc0);put(.1,15.95,Z+1.9,.02,.9,1.0,0x7e2b2b)
  for(const v of [2.55,9.75]){put(.04,v,Z+3.08,.05,1,.7,BLUE);put(.07,v,Z+3.27,.02,.2,.2,GOLD);for(const h of [3.02,2.92,2.84])put(.07,v,Z+h,.02,.7,.035,0xe9ecf2)}
  // ---- флаг на крыше фойе
  for(let i=0;i<5;i++)put(-.35+.06*Math.sin(i*1.5),13.6+.2+.36*i,Z+9.3,.03,.38,.95,0x2fb4c8,0,.2*Math.cos(i*1.5));put(-.32,14.5,Z+9.3,.09,.36,.36,0xf2cf3a)
  // ---- синий щит театра у остановки
  for(const v of [-18.6,-16.6])on(12,v,.4,.08,.08,.9,GREY,METAL);on(12,-17.6,1.75,.1,2.2,1.9,0x1d2f63);for(const s of [-1,1]){on(12+s*.06,-17.6,2.45,.02,1.6,.2,0xf0f0ee);for(let i=0;i<5;i++)on(12+s*.06,-17.3,2.05-i*.22,.02,1.2,.07,0xb9c4dc)}
  // ---- остановка «Немецкий театр»: плоский навес на парных столбах, скамья, урны
  {const z=gz(...P(17.4,-26.4));put(17.4,-26.4,z+2.72,2.5,7.4,.24,0x7d8a80,METAL);put(17.4,-26.4,z+2.86,2.3,7.2,.05,0x8b8f8a);for(const v of [-29,-23.8])for(const u of [16.75,17.15])put(u,v,z+1.3,.2,.2,2.7,GREY)
    for(const v of [-28.2,-24.8])put(16.6,v,z+.21,.4,.1,.42,BLACK,METAL);put(16.6,-26.5,z+.45,.42,4.4,.06,0x7a5a3c,WOOD);light(...P(17.2,-26.4),z+2.5,6,.95,.95,.85,0)}
  for(const [u,v] of [[16.3,-10.4],[16.3,-21.2]]){on(u,v,.36,.38,.38,.72,0x5d6063,METAL);on(u,v,.95,.46,.46,.06,0x5d6063,METAL)}
  // ---- ночь: два прожектора над вывеской и четыре над афишей видны днём (фото, панорамы 2023–2024); цвет и сила — оценка
  for(const v of [4.9,7.4])light(...P(3.25,v),Z+5.1,3.2,1,.9,.7,0)
  for(const v of [15.0,16.1])light(...P(.95,v),Z+4.9,3.6,.9,.82,.64,0)
  for(const v of [5.1,7.3])light(...P(1.5,v),Z+4.1,5.5,.95,.78,.52,.35)   // под козырьком
}
