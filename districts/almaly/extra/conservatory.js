// Консерватория: световые столбики вдоль тротуара и проезда, скамьи, остановка, шлагбаум, фонари аллеи и ночная подсветка фасада.
// Местные оси те же, что в models/conservatory.py: u вдоль улицы Карасай батыра на восток, v на север. Источники — ../models/conservatory.sources.json
export const rect=[7,14,1,1]
export default function({light,solid,gz,METAL,WOOD}){
  const t=5.55*Math.PI/180,P=(u,v)=>[4095.4+u*Math.cos(t)-v*Math.sin(t),5538.2+u*Math.sin(t)+v*Math.cos(t)],DARK=0x34383b,MILK=0xfffdf5,GRANITE=0x8b8782,WHITE=0xf4f4f1
  // брус в местных осях предмета: a — поворот относительно здания
  const item=(u,v,a=0)=>{const [x,y]=P(u,v),z=gz(x,y),r=t+a,c=Math.cos(r),s=Math.sin(r);return(k,m,h,w,d,e,col,mat=0)=>solid('paths',x+k*c-m*s,y+k*s+m*c,z+h,w,d,e,r,col,0,mat)}
  // ---- столбики 4 м: тёмный низ, матовая светящаяся верхняя треть (панорамы 2024)
  const post=(u,v)=>{const b=item(u,v),[x,y]=P(u,v);b(0,0,1.35,.2,.2,2.7,DARK,METAL);b(0,0,3.35,.17,.17,1.3,MILK);b(0,0,.06,.36,.36,.12,DARK,METAL);light(x,y,gz(x,y)+3.35,9,.95,.97,1,.8)}
  for(const v of [-52,-39,-27,-15,-3,9,21])post(-28.4,v)
  for(const [u,v] of [[-28.4,36.5],[-28.4,47.5],[-16,48],[-3,48.2],[10,48.5]])post(u,v)
  // ---- скамьи: гранитные тумбы и тёмная рейка
  const bench=(u,v,a)=>{const b=item(u,v,a);for(const s of [-.85,.85])b(s,0,.22,.35,.5,.44,GRANITE);for(const m of [-.16,0,.16])b(0,m,.47,2.1,.13,.06,0x5b4334,WOOD)}
  for(const [u,v] of [[-12.2,3],[-12.2,-5.5],[-12.2,-14],[-14.2,-21]])bench(u,v,Math.PI/2)
  for(const [u,v] of [[-8,33.6],[-3,33.6],[2,33.6]])bench(u,v,0)
  const urn=(u,v)=>item(u,v)(0,0,.4,.42,.42,.8,0x5a3a34);for(const [u,v] of [[-12.2,.6],[-12.2,-11],[-10.4,33.6]])urn(u,v)
  // ---- остановка: второй павильон (первый ставит карта), стекло в тёмной раме, скамья внутри
  for(const v of [-19]){const b=item(-30.2,v,Math.PI/2);for(const x of [-2.2,2.2])for(const y of [-.7,.7])b(x,y,1.2,.09,.09,2.4,DARK,METAL);b(0,0,2.45,4.9,1.8,.12,DARK,METAL);b(0,-.72,.35,4.4,.05,.08,DARK,METAL);b(0,-.72,2.1,4.4,.05,.08,DARK,METAL);b(.9,-.5,.48,2.2,.38,.06,0x4c4a45,WOOD);b(-1.4,-.7,1.35,1.2,.05,1.3,0xe9e6d8)}
  // ---- шлагбаум на въезде к залу
  {const b=item(-28,46);b(0,0,.55,.45,.45,1.1,0xa7683f);b(0,-3.2,.98,.1,6.4,.12,WHITE)}
  // ---- аллея вдоль Панфилова, восточная стена: чугунные фонари, один плафон (панорама 2023)
  for(const v of [-34,-16,2]){const b=item(79.5,v),[x,y]=P(79.5,v),z=gz(x,y);b(0,0,.25,.34,.34,.5,DARK,METAL);b(0,0,1.8,.11,.11,3.6,DARK,METAL);b(0,0,3.85,.32,.32,.5,MILK);b(0,0,4.16,.5,.5,.1,DARK,METAL);light(x,y,z+3.85,11,1,.9,.72,1)}
  // ---- подсветка 2018 года: белые прожекторы у пилястр снизу вверх, тёплые над поясом под карнизом. Осей и сил на фото не измерить — оценка
  const base=gz(...P(0,0)),COLD=[1,.98,.92],YELLOW=[1,.88,.55],up=(u,v,h,r,k,c)=>light(...P(u,v),base+h,r,...c.map(q=>q*k),0)
  const wash=(u0,v0,u1,v1,n,k=1)=>{for(let i=0;i<n;i++){const s=(i+.5)/n,u=u0+(u1-u0)*s,v=v0+(v1-v0)*s;up(u,v,.9,6,1.5*k,COLD);up(u,v,5.6,6,1*k,COLD);up(u,v,9.4,5.5,.95*k,YELLOW)}}
  wash(-8.8,31,21,31,6);wash(-12.2,28,-12.2,16,3,1.25);wash(-8.9,13,-8.9,-21,7,.9);wash(-12.2,-24,-12.2,-35.5,3,1.15)
}
