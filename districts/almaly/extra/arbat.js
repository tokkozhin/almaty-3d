// Арбат и пешеходная Панфилова: белые фонари с колокольчиками и чёрные чугунные, светлая дорожка и полосы плитки, деревянные скамьи-волны и лежаки,
// кадки, урны, приствольные решётки, столбики у переездов, струи фонтанов с голубой подсветкой. Источники — ../models/arbat.sources.json
export const rect=[6,13,3,5]
export default function({light,solid,gz,METAL,WOOD}){
  const WHITE=0xf6f5f0,DARK=0x4a5053,MILK=0xfffaf0,BROWN=0x7d736d,LATH=0x9d938c,PALE=0xc9c6bd,SLATE=0x7d7f80,GRANITE=0x9a948c,GREEN=0x6f9152,WATER=0xdff1fb
  // занятые места: чаши фонтанов, навесы метро, площадки, знаки — [x0,y0,x1,y1]; near — уже поставленные предметы
  const BUSY=[[4339.5,5370,4354,5389],[4338.5,5491.5,4347.5,5513],[4349,5555,4359,5580],[4346,5492,4356,5518],[4334,5512,4341,5520],[4325,5662,4332,5670],[4318,5753,4326,5761],[4324,5646,4336,5660],[4233,6691,4239,6699],[4262,6687,4290,6701],[4298,5981,4304,5987]]
  const near=[],free=(x,y,r=0)=>!BUSY.some(b=>x>b[0]-r&&x<b[2]+r&&y>b[1]-r&&y<b[3]+r)&&!near.some(p=>Math.hypot(p[0]-x,p[1]-y)<r+1),put=(f,r,x,y,...q)=>{if(free(x,y,r)){f(x,y,...q);near.push([x,y])}}
  // местный предмет: k вдоль, m поперёк, h от земли
  const item=(x,y,a)=>{const z=gz(x,y),c=Math.cos(a),s=Math.sin(a);return(k,m,h,w,d,e,col,mat=0,key='paths')=>solid(key,x+k*c-m*s,y+k*s+m*c,z+h,w,d,e,a,col,0,mat)}
  const flat=(x,y,a,w,d,col)=>{const c=Math.cos(a),s=Math.sin(a),r=(gz(x+c,y+s)-gz(x-c,y-s))/2||0;solid('paths',x,y,gz(x,y)+.005,w,d,.05,a,col,r)}
  // ---- ось Арбата от Абылай хана: s — метры на восток, o — на север
  const AX=Math.atan2(42.8,425),C=Math.cos(AX),S=Math.sin(AX),Q=(s,o)=>[3952+s*C-o*S,6676.8+s*S+o*C]
  // ---- ось прогулочной полосы Панфилова с юга на север
  const L=[[4358,5356],[4350,5440],[4340,5530],[4322,5705],[4321,5735],[4317,5810],[4314,5905],[4299,6015],[4293,6090],[4282,6170],[4279,6195],[4270,6299],[4262,6393],[4255,6470],[4245,6590],[4236,6700]]
  const at=y=>{let i=0;while(i<L.length-2&&L[i+1][1]<y)i++;const [a,b]=[L[i],L[i+1]],t=(y-a[1])/(b[1]-a[1]);return[a[0]+(b[0]-a[0])*t,Math.atan2(b[1]-a[1],b[0]-a[0])]}
  const N=(y,o)=>{const [x,a]=at(y);return[x+o*Math.sin(a),y-o*Math.cos(a),a]}   // o — метры на восток
  const STREETS=[[5706,5740],[5905,5937],[6084,6112],[6282,6304],[6462,6490]],open=(y,g=0)=>!STREETS.some(([a,b])=>y>a-g&&y<b+g)
  // ---- белый фонарь: фигурное основание, перекладина с завитками, два или четыре колокольчика
  const white=(x,y,a,n=2)=>{const b=item(x,y,a),z=gz(x,y)
    b(0,0,.12,.62,.62,.24,WHITE);b(0,0,.45,.4,.4,.5,WHITE);b(0,0,.95,.26,.26,.6,WHITE);b(0,0,1.3,.34,.34,.1,WHITE);b(0,0,3.3,.13,.13,4,WHITE);b(0,0,5.15,.24,.24,.12,WHITE);b(0,0,5.7,.08,.08,1.1,WHITE);b(0,0,6.3,.05,.05,.35,WHITE)
    for(const [k,m] of n>2?[[1,0],[-1,0],[0,1],[0,-1]]:[[1,0],[-1,0]]){const p=(d,h,w,e,c=WHITE,t=0)=>b(k*d,m*d,h,k?w:.05,k?.05:w,e,c,t)
      p(.45,5.55,.9,.05);p(.5,5.35,.5,.04);p(.85,5.72,.26,.05);p(.98,5.64,.05,.2);p(.72,5.64,.05,.16);p(.3,5.75,.3,.04);p(.18,5.65,.04,.22)
      b(k*.9,m*.9,5.38,.05,.05,.3,WHITE);b(k*.9,m*.9,5.2,.16,.16,.14,WHITE);b(k*.9,m*.9,5.08,.3,.3,.12,WHITE);b(k*.9,m*.9,4.98,.46,.46,.09,WHITE);b(k*.9,m*.9,4.87,.26,.26,.16,MILK)}
    light(x,y,z+4.7,15,1,.9,.72,.5)}
  // ---- чёрный чугунный: четыре плафона на дугах
  const black=(x,y,a,n=4)=>{const b=item(x,y,a),z=gz(x,y)
    b(0,0,.12,.6,.6,.24,DARK,METAL);b(0,0,.6,.36,.36,.8,DARK,METAL);b(0,0,1.15,.44,.44,.12,DARK,METAL);b(0,0,1.7,.24,.24,1.1,DARK,METAL);b(0,0,3.9,.15,.15,3.6,DARK,METAL);b(0,0,5.6,.26,.26,.14,DARK,METAL);b(0,0,6.3,.1,.1,1.4,DARK,METAL);b(0,0,7.1,.16,.16,.22,DARK,METAL)
    for(const [k,m] of n>2?[[1,0],[-1,0],[0,1],[0,-1]]:[[1,0],[-1,0]]){b(k*.45,m*.45,6.1,k?.9:.07,k?.07:.9,.07,DARK,METAL);b(k*.62,m*.62,6.3,k?.5:.05,k?.05:.5,.05,DARK,METAL);b(k*.9,m*.9,6.02,.07,.07,.5,DARK,METAL)
      b(k*.9,m*.9,5.76,.24,.24,.12,DARK,METAL);b(k*.9,m*.9,5.66,.5,.5,.1,DARK,METAL);b(k*.9,m*.9,5.52,.32,.32,.2,MILK)}
    light(x,y,z+5.3,15,1,.86,.62,.5)}
  const bench=(x,y,a,l=2.2)=>{const b=item(x,y,a);for(const k of [-l*.36,l*.36])b(k,0,.2,.1,.44,.4,0x55504c);for(let i=0;i<4;i++)b(0,-.21+i*.14,.44,l,.115,.07,LATH,WOOD)}
  // лежак с высокой изогнутой спинкой: узкие рейки
  const lounge=(x,y,a,l=3)=>{const b=item(x,y,a);for(const k of [-l/2+.05,l/2-.05]){b(k,0,.22,.08,.9,.44,0x55504c);b(k,.42,.7,.08,.12,.9,0x55504c)}
    for(let i=0;i<6;i++)b(0,-.4+i*.14,.46-(i>2?.03*(i-2):0),l,.12,.05,BROWN,WOOD);for(let i=0;i<6;i++)b(0,.4+i*.05,.5+i*.14,l,.05,.12,BROWN,WOOD)}
  // длинный деревянный борт вдоль газона: рейчатый бок и сиденье
  const wave=(P,seat=.5)=>{for(let i=0;i+1<P.length;i++){const [a,b]=[P[i],P[i+1]],r=Math.atan2(b[1]-a[1],b[0]-a[0]),l=Math.hypot(b[0]-a[0],b[1]-a[1]),t=item((a[0]+b[0])/2,(a[1]+b[1])/2,r)
    t(0,0,.22,l,.5,.44,0x66574c);t(0,0,seat,l+.04,.66,.09,LATH,WOOD);for(let j=0;j<4;j++)for(const s of [-1,1])t(0,s*.27,.08+j*.11,l,.05,.1,BROWN,WOOD)}}
  const bin=(x,y,a)=>{const b=item(x,y,a);for(const k of [-.36,.36]){b(k,0,.45,.64,.5,.9,DARK);b(k,0,1.2,.6,.46,.06,DARK);b(k-.28,0,1.04,.05,.44,.3,DARK);b(k+.28,0,1.04,.05,.44,.3,DARK)}}
  const tub=(x,y,a,l,seed)=>{const b=item(x,y,a);b(0,0,.34,l,1.3,.68,LATH,WOOD);b(0,0,.7,l-.16,1.14,.06,0x4b3b2c);for(let i=0;i<l*1.6;i++){const r=v=>Math.abs(Math.sin((seed+i)*v)*43758.5)%1;b((i+.5)/(l*1.6)*(l-.5)-(l-.5)/2,(r(12.9)-.5)*.6,.92,.55+r(7.1)*.35,.55+r(3.3)*.35,.45+r(5.7)*.35,[GREEN,0x6f8c50,0x4f6b3e][i%3],0,'green')}}
  // ==================== Арбат
  for(let s=5.25,i=0;s<426;s+=1.5,i++)if(s<80||s>115)for(let k=0;k<4;k++)flat(...Q(s,(k-1.5)*1.05),AX,1.5,1.05,(i+k)%4===0?0xb5b1a8:(i*3+k)%5===0?0xd6d3cb:PALE)                                 // светлая дорожка посередине
  for(let s=7;s<423;s+=6)if(s<78||s>117)for(const o of [-2.4,2.4])flat(...Q(s,o),AX,6,.24,SLATE)        // водосточные решётки вдоль дорожки
  for(let s=14,i=0;s<424;s+=20,i++){if(s>270&&s<296)continue;white(...Q(s,8.6),AX,i%3===1?4:2);const p=Q(s+9,-8.4);if(!(s>104&&s<140))white(...p,AX,i%3===2?4:2)}
  white(...Q(276,10.5),AX,4);white(...Q(297,9.2),AX,4);white(...Q(280,-16),AX,4);white(...Q(141,-14),AX,2);white(...Q(141,-32),AX,2)
  const run=(s0,s1,o,amp=0,seat=.5)=>{for(let u=s0;u<s1-3;u+=10){const P=[];for(let s=u;s<=Math.min(u+8,s1)+.01;s+=2)P.push(Q(s,o+amp*Math.sin((s-s0)/(s1-s0)*Math.PI*2)));wave(P,seat)}}
  run(20,52,-7.3);run(58,92,-7.3);run(38,60,6.3,.3);run(66,100,6.3,.4);run(150,186,6.4,.7);run(192,214,6.4,.4);run(222,262,6.4,.6);run(306,346,6.4,.7);run(356,392,6.4,.7);run(156,178,-7.4);run(206,238,-7.3);run(384,414,-7.3)
  for(const [s,o,r] of [[190,-7,0],[196,-7,0],[202,-7.6,0],[244,-7.4,0],[250,-7.4,0],[148,7.6,Math.PI],[218,7.4,Math.PI],[266,7.4,Math.PI],[300,-8.4,0],[352,7.6,Math.PI]]){const p=Q(s,o);put(lounge,.6,...p,AX+(o>0?0:Math.PI),3)}
  for(const [s,o] of [[34,4.4],[104,5.6],[147,-6],[188,5.4],[242,-6],[302,5.4],[350,5.5],[398,5.4]])put(bin,.3,...Q(s,o),AX)
  for(const [s,o,l] of [[8,4,3],[8,-5,3],[418,4.5,3],[418,-5,3]]){const p=Q(s,o);tub(...p,AX+Math.PI/2,l,s+o)}
  for(const s of [3.5,423.5])for(let o=-9;o<=9;o+=1.8){const b=item(...Q(s,o),AX);b(0,0,.45,.16,.16,.9,GRANITE);b(0,0,.92,.2,.2,.08,DARK,METAL)}
  // ==================== Панфилова
  for(let y=5360;y<6694;y+=7){if(!open(y,2))continue;for(const o of [-1.5,1.5,4.5]){const [x,yy,a]=N(y,o);if(free(x,yy,1))flat(x,yy,a-Math.PI/2,3,.5,SLATE)}}
  for(let y=5360;y<6696;y+=3){if(!open(y,1))continue;for(const o of [-2.9,5.9]){const [x,yy,a]=N(y,o);if(free(x,yy,1))flat(x,yy,a,3,.24,SLATE)}}
  for(let y=5366,i=0;y<6690;y+=22,i++){if(!open(y,3))continue;const [x,yy,a]=N(y,i%2?6.4:-3.7);put(black,.4,x,yy,a,i%3===2?2:4)}
  for(let y=5374,i=0;y<6688;y+=13,i++){if(!open(y,4))continue;const e=i%2,[x,yy,a]=N(y,e?5.4:-2.2);
    if(i%7===3){const [u,v,w]=N(y,-3.6);put(tub,1.6,u,v,w,4.2,y)}
    else if(i%7===5){const P=[];for(let k=0;k<4;k++){const q=N(y-3+k*2,-3.4);P.push([q[0],q[1]])}if(P.every(p=>free(...p,.6)))wave(P)}
    else put(bench,.6,x,yy,a)
    if(i%4===1){const [u,v,w]=N(y+2.6,e?5.4:-2.2);put(bin,.3,u,v,w)}}
  for(const [y0,y1] of STREETS)for(const y of [y0-1,y1+1])for(let o=-2.6;o<6;o+=1.7){const [x,yy,a]=N(y,o),b=item(x,yy,a);b(0,0,.42,.14,.14,.84,GRANITE);b(0,0,.86,.18,.18,.07,DARK,METAL)}
  // ==================== фонтаны: струи из бруска и пены, ночью голубой свет снизу
  const jet=(x,y,h,w=.16,lit=0)=>{const b=item(x,y,.4);b(0,0,h/2+.3,w*.35,w*.35,h,WATER);for(let i=0;i<9;i++){const t=i*2.4,q=w*(.3+i*.09),e=h*(.95-i*.09);b(q*Math.cos(t),q*Math.sin(t),e/2+.3,.028,.028,e,WATER)}for(let i=0;i<7;i++){const t=i*2.4;b(w*1.7*Math.cos(t),w*1.7*Math.sin(t),.36,.13,.13,.05,0xffffff)};if(lit)light(x,y,gz(x,y)+.7,lit,.12,.5,1,.35)}
  for(let i=0;i<9;i++)jet(4036.6+i*3.12,6685.9+i*.27,i%2?.9:1.35,.13,i%2?0:4.5)
  jet(4300,6707.8,1.1,.14,3.5);jet(4303,6708,1.1,.14)
  for(let i=0;i<3;i++)for(const d of [-1.6,1.6])jet(4134+i*6.55+d,6668.4+i*.56,1.1,.12,d>0?4.5:0)
  jet(4178.6,6666.2,1.9,.2,6);for(let i=0;i<4;i++)jet(4168.5+i*2.2,6672+(i%2)*1.5,.6,.1)
  for(let i=0;i<4;i++)jet(4350.9-i*.35,5375+i*3.4,1.1,.13,i%2?0:4.5);for(let i=0;i<5;i++)jet(4341.2+i*.4,5509-i*3.3,.9,.12,i%2?0:4.5)
  // круглая клумба на развороте Панфилова: кольцо кустов и ёлочка светлых цветов
  for(let i=0;i<26;i++){const a=i*Math.PI/13;item(4230+3.4*Math.cos(a),6658+3.4*Math.sin(a),a)(0,0,.3,.7,.7,.55,[GREEN,0x6f8c50][i%2],0,'green')}
  for(let i=0;i<14;i++){const a=i*2.4,r=.35+Math.sqrt(i)*.62;item(4230+r*Math.cos(a),6658+r*Math.sin(a),a)(0,0,.2,.5,.5,.3,[0xe6b8c0,0xf3efe2,0xd9727c][i%3],0,'green')}
}
