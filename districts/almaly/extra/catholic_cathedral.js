// Католический собор, Тлендиева, 9: кованая ограда с пиками, красный забор корпусов, щит с расписанием, скамьи, грот Девы Марии,
// можжевельник в цветниках, цветные витражи, свет. Оси — как в models/catholic_cathedral.py. Источники — ../models/catholic_cathedral.sources.json
export const rect=[-10,15,1,2]
export default function({light,solid,gz,METAL,WOOD}){
  const t=16.8*Math.PI/180,C=Math.cos(t),S=Math.sin(t),P=(u,v)=>[-1744.3+u*C-v*S,6100.95+u*S+v*C]
  const BLACK=0x33363a,RED=0x85484a,BRICK=0x957a72,WHITE=0xf0eee8,ROCK=0x8f8b84,BENCH=0x8c6a50,GREEN=0x5f7c4a
  const put=(u,v,z,w,d,h,col,mat=0,a=0,key='paths')=>{const [x,y]=P(u,v);solid(key,x,y,z,w,d,h,t+a,col,0,mat)}
  const on=(u,v,h,w,d,e,col,mat,a,key)=>put(u,v,gz(...P(u,v))+h,w,d,e,col,mat,a,key)
  const Z=gz(...P(-10,0)),rnd=i=>Math.abs(Math.sin(i*12.9898)*43758.5)%1
  const line=(a,b,bay,f)=>{const L=Math.hypot(b[0]-a[0],b[1]-a[1]),r=Math.atan2(b[1]-a[1],b[0]-a[0]),n=Math.max(1,Math.round(L/bay)),at=s=>[a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s];f({L,r,n,l:L/n,at})}
  // ---- кованая ограда: бетонный борт, стойки с шарами, пролёты дугой, пики
  const iron=(a,b)=>line(a,b,2.5,({r,n,l,at})=>{
    for(let i=0;i<=n;i++){const p=at(i/n);on(...p,.85,.08,.08,1.7,BLACK,METAL,r);on(...p,1.75,.12,.12,.12,BLACK,METAL,r)}
    for(let i=0;i<n;i++){const m=at((i+.5)/n),z=gz(...P(...m));put(...m,z+.12,l,.2,.3,0x77787a,0,r);put(...m,z+.42,l,.035,.035,BLACK,METAL,r)
      for(let j=0;j<14;j++){const k=(j+.5)/14;put(...at((i+k)/n),z+1.2+.3*Math.sin(Math.PI*k),l/14+.02,.035,.03+.06*Math.abs(Math.cos(Math.PI*k)),BLACK,METAL,r)}
      const q=11;for(let j=1;j<q;j++){const k=j/q,h=1.45+.3*Math.sin(Math.PI*k),p=at((i+k)/n);put(...p,z+h/2+.12,.022,.022,h-.1,BLACK,METAL,r);put(...p,z+h+.1,.075,.03,.04,BLACK,METAL,r);put(...p,z+h+.16,.05,.03,.09,BLACK,METAL,r);put(...p,z+h+.24,.022,.022,.09,BLACK,METAL,r)}
      for(const [d,h,w,e] of [[.05,.95,.11,.02],[-.05,.95,.11,.02],[.1,.86,.02,.2],[-.1,.86,.02,.2],[.05,.77,.11,.02],[-.05,.77,.11,.02],[0,.68,.07,.07]])put(...at((i+.5+d/l)/n),z+h,w,.02,e,BLACK,METAL,r)}})
  iron([-26,-22.6],[7.6,-22.6]);iron([12.8,-22.6],[14.8,-20.6]);iron([14.8,-20.6],[14.8,-3.2]);iron([14.8,-.6],[14.8,3.6]);iron([14.8,6.2],[14.8,19.5])
  iron([13,-22.6],[12.4,-18.2]);iron([-29.6,-22.6],[-26.8,-22.6]);iron([-29.7,-22.4],[-29.7,2])
  // ---- красный забор с кирпичными столбами вдоль корпусов, ворота на Бородина
  const brick=(a,b)=>line(a,b,3.6,({r,n,l,at})=>{for(let i=0;i<=n;i++){const p=at(i/n);on(...p,1,.5,.5,2.1,BRICK,0,r);on(...p,2.1,.62,.62,.12,0x74483f,0,r)}
    for(let i=0;i<n;i++){const m=at((i+.5)/n),z=gz(...P(...m));put(...m,z+.95,l-.5,.07,1.75,RED,0,r);for(let j=1;j<12;j++)put(...at((i+j/12)/n),z+1.95,.03,.03,.3,RED,METAL,r)}})
  brick([-64.6,-22.6],[-29.9,-22.6]);brick([-64.6,-22.6],[-64.6,19]);brick([-64.6,19],[-39,19]);on(-26.4,-22.6,.95,.6,.6,2,BRICK);on(-26.4,-22.6,2,.72,.72,.14,0x74483f)
  // ---- щит с расписанием месс у входа во двор
  {const u=9.4,v=-15.2,a=-.9,z=gz(...P(u,v)),c=Math.cos(a),s=Math.sin(a),B=(du,dv,h,w,d,e,col,m)=>put(u+du*c-dv*s,v+du*s+dv*c,z+h,w,d,e,col,m,a)
    B(0,0,.12,1.5,1,.24,0x7a4440);B(0,0,1.1,.9,.3,2,WHITE);B(0,0,3.05,2.9,.14,2.1,WHITE)
    for(const f of [-1,1]){B(0,f*.09,3.85,2.4,.02,.1,0x35383c);for(let i=0;i<6;i++)B(.65*f,f*.09,3.5-i*.24,i%2?.8:1.15,.02,.06,0x55595e);B(-.75*f,f*.09,3,.16,.02,1.25,0x3f4246);B(-.75*f,f*.09,3.2,.8,.02,.16,0x3f4246)}}
  // ---- скамьи и урны вдоль южной стены
  for(const u of [-19,-11,-8.2,-4.2,-1.6]){for(const k of [-.7,.7])on(u+k,-14.9,.21,.1,.42,.42,0x55433b);for(const d of [-.14,.06])on(u,-14.9+d,.45,1.8,.16,.05,BENCH,WOOD);on(u,-14.62,.75,1.8,.05,.3,BENCH,WOOD)}
  for(const u of [-12.6,-6.2])on(u,-14.8,.35,.36,.36,.7,0x4a4c4e,METAL)
  // ---- грот из дикого камня со статуей Девы Марии в глубине двора
  {const u0=-26.4,v0=15.1,z=gz(...P(u0,v0))
    const stone=i=>[ROCK,0x8a8681,0xa39f97,0x75716b,0x989288][i%5]
    for(let l=0;l<6;l++)for(let i=0;i<17;i++){const k=l*17+i,a=Math.PI*i/16,r=1.6+rnd(k)*.16;put(u0+r*Math.cos(a),v0+l*.33,z+.3+Math.sin(a)*2.2,.34+rnd(k+3)*.16,.36,.3+rnd(k+5)*.16,stone(k*7+l),0,rnd(k+9)*.9)}
    for(let l=0;l<8;l++)for(let i=0;i<9;i++){const k=200+l*9+i,x=-1.5+i*.375;if(Math.hypot(x/1.7,(l*.31)/2.4)>1)continue;put(u0+x,v0+2,z+.18+l*.31,.42,.34,.34,stone(k*3+l),0,rnd(k)*.5)}
    for(const d of [-1.75,1.75])for(let i=0;i<8;i++)put(u0+d+rnd(i+60)*.4-.2,v0-.2-rnd(i+30)*.6,z+.12+rnd(i+20)*.35,.4,.36,.3,stone(i),0,rnd(i)*2)
    put(u0,v0+.7,z+.35,1.1,.9,.7,ROCK);put(u0,v0+.7,z+1.1,.42,.36,.8,WHITE);put(u0,v0+.7,z+1.6,.36,.3,.3,WHITE);put(u0,v0+.7,z+1.85,.18,.18,.22,WHITE);put(u0,v0+.7,z+1.92,.26,.14,.26,WHITE)
    for(let i=0;i<8;i++)put(u0-.5+i*.14,v0+.12,z+.12+rnd(i)*.1,.09,.09,.1,[0xc94f5c,0xe8c04a,0xf1f0ea][i%3]);for(const d of [-1.7,1.7]){on(u0+d,v0-2.4,.44,.42,1.7,.07,BENCH,WOOD);on(u0+d,v0-2.4,.2,.3,1.4,.4,ROCK)}
    light(...P(u0,v0-.4),z+1.8,3.5,.5,.42,.3,0)}
  // ---- можжевельник и кусты в цветниках паперти
  for(let i=0;i<34;i++){const n=i%2,u=8.9+rnd(i)*4.2,v=n?7+rnd(i+70)*5:-12.2+rnd(i+70)*8.2;put(u,v,Z+1.38+rnd(i+5)*.12,.8+rnd(i+3)*.7,.7+rnd(i+6)*.5,.4,[GREEN,0x74905a,0x557044][i%3],0,rnd(i+8)*3,'buildings')}
  // ---- витражи: цветные стёкла в окнах длинных стен (рисунок — оценка по цвету на панораме)
  const G=[0x2f8f8a,0x4fa6a0,0x2d5f9a,0x7fb7a8,0xc9b04a,0xa8443c,0x3b7a56]
  ;[-3.3,-7.35,-11.4,-15.45,-19.35].forEach((u,w)=>{for(const s of [-1,1]){if(s<0&&w===3)continue
    for(let i=0;i<4;i++)for(let j=0;j<7;j++){const e=rnd(w*97+i*13+j*31+s*7);if(e<.3)continue;put(u-.68+i*.45,s*8.38,Z+1.95+j*.46,.36,.03,.36,G[(e*70|0)%7])}}})
  // ---- ночь: ночных снимков нет. Свет — только у входов, где он нужен; сила и цвет — оценка
  light(...P(4.1,0),Z+4.6,5.5,.95,.76,.5,.3);light(...P(-15.45,-10.6),Z+4,4.5,.9,.72,.48,.25)
}
