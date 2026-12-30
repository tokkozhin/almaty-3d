// Экран телебашни Кок-Тобе: 112 вертикальных нитей светодиодных модулей вокруг ствола от 44 до 160 м и пояса нижней чаши. Вечером по нему идёт «видео» —
// холст 112 × 314 точек, один в один с диодами, который перерисовывается 24 раза в секунду. Прожекторы на площадках окрашивают верх, антенну и низ в цвет картинки.
// Число нитей и шаг 368 мм — чертёж АЛ.2696.КМ; сюжеты — по ролику подрядчика, рисунок свой. Источники: districts/medeu/extra/kok_tobe.sources.json
import {SMOG_GLSL,smogUni} from './stage/smog.js'
import * as T from 'three'
import {LIFE} from './life/draw.js'
const W=112,H=314,PITCH=.368,LOW=44.6,X=6842,Y=3012,SEC=11,TAU=Math.PI*2
const RS=z=>{const A=[0,8,39,44,161,171,181,240],R=[9.6,9.3,8.7,6.85,6.7,6.6,5.05,4.95];let i=1;while(i<7&&A[i]<z)i++;return R[i-1]+(R[i]-R[i-1])*Math.min(1,Math.max(0,(z-A[i-1])/(A[i]-A[i-1])))}   // ствол, как в landmarks.py
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},rnd=(i,k=0)=>{const s=Math.sin(i*127.1+k*311.7)*43758.5453;return s-Math.floor(s)}
// ---- сюжеты. g — холст, t — секунды сюжета. По кругу картинка замкнута: всё рисуется с повтором через край
function show(g){
  const wrap=f=>{for(const x of[-W,0,W]){g.save();g.translate(x,0);f();g.restore()}},rep=(n,f)=>wrap(()=>{for(let i=0;i<n;i++){g.save();g.translate(W/n*(i+.5),0);f(i);g.restore()}})
  const fill=(...c)=>{const q=g.createLinearGradient(0,0,0,H);c.forEach((v,i)=>q.addColorStop(i/(c.length-1),v));g.fillStyle=q;g.fillRect(0,0,W,H)}
  const disc=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,TAU);g.fill()},poly=(P,c)=>{g.fillStyle=c;g.beginPath();P.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill()}
  const flake=(x,y,r,a,c)=>{g.save();g.translate(x,y);g.rotate(a);g.strokeStyle=c;g.lineCap='round';g.lineWidth=Math.max(1.1,r*.15);g.beginPath();for(let k=0;k<6;k++){const p=(d,o=0)=>[Math.cos(k*TAU/6+o)*d,Math.sin(k*TAU/6+o)*d];g.moveTo(0,0);g.lineTo(...p(r));for(const s of[-1,1]){g.moveTo(...p(r*.52));g.lineTo(...p(r*.82,s*.36));g.moveTo(...p(r*.26));g.lineTo(...p(r*.48,s*.5))}}g.stroke();g.restore()}
  // қошқар мүйіз — «бараний рог»: два завитка на стебле
  const horn=(x,y,s,c,w=1)=>{g.save();g.translate(x,y);g.strokeStyle=c;g.lineCap='round';g.lineJoin='round';for(const m of[-1,1]){g.save();g.scale(m,1);g.lineWidth=s*.17*w;g.beginPath();g.moveTo(0,s*.95);g.bezierCurveTo(s*.05,s*.1,s*.2,-s*.72,s*.6,-s*.7);g.bezierCurveTo(s*1.02,-s*.68,s*1.,-s*.02,s*.62,-s*.05);g.bezierCurveTo(s*.38,-s*.08,s*.42,-s*.4,s*.62,-s*.36);g.stroke();g.lineWidth=s*.13*w;g.beginPath();g.moveTo(s*.04,s*.55);g.quadraticCurveTo(s*.5,s*.62,s*.62,s*.28);g.stroke();g.restore()}g.restore()}
  const rhomb=(x,y,r,c)=>poly([[x,y-r],[x+r,y],[x,y+r],[x-r,y]],c)
  const belt=(y,h,a,b)=>{g.fillStyle=a;g.fillRect(0,y,W,h);rep(8,()=>horn(0,y+h*.52,h*.36,b,1.1))}
  const ridge=(y,h,c,k,sh=0)=>{g.fillStyle=c;g.beginPath();g.moveTo(-1,H);for(let x=-1;x<=W+1;x++){const u=(x+sh)/W*TAU;g.lineTo(x,y-h*(.5+.24*Math.sin(u*2+k)+.17*Math.sin(u*5+k*2.3)+.09*Math.abs(Math.sin(u*9+k))*2-.1))}g.lineTo(W+1,H);g.fill()}
  const eagle=(x,y,s,f,c)=>{g.save();g.translate(x,y);g.fillStyle=c;const w=Math.sin(f)*.35;for(const m of[-1,1]){g.save();g.scale(m,1);g.beginPath();g.moveTo(0,-s*.12);g.quadraticCurveTo(s*.45,-s*(.42+w),s,-s*(.12+w*1.3));for(let k=0;k<5;k++)g.lineTo(s*(.92-k*.17),s*(.16+k*.03-w*(1.1-k*.24))),g.lineTo(s*(.83-k*.16),s*(.03-w*(.95-k*.2)));g.lineTo(0,s*.2);g.fill();g.restore()}poly([[-s*.1,-s*.1],[0,-s*.3],[s*.1,-s*.1],[s*.09,s*.25],[s*.2,s*.52],[-s*.2,s*.52],[-s*.09,s*.25]],c);g.restore()}
  const yurt=(x,y,s)=>{poly([[x-s,y],[x-s,y-s*.55],[x-s*.55,y-s*1.02],[x-s*.18,y-s*1.2],[x+s*.18,y-s*1.2],[x+s*.55,y-s*1.02],[x+s,y-s*.55],[x+s,y]],'#fff1d2');g.fillStyle='#b01e14';g.fillRect(x-s,y-s*.6,s*2,s*.16);poly([[x-s*.62,y-s*.98],[x-s*.18,y-s*1.2],[x+s*.18,y-s*1.2],[x+s*.62,y-s*.98]],'#d43a1c');g.fillStyle='#7b1210';g.fillRect(x-s*.2,y-s*.44,s*.4,s*.44)}
  const apple=(x,y,r,a)=>{g.save();g.translate(x,y);g.rotate(a);const q=g.createRadialGradient(-r*.35,-r*.35,r*.1,0,0,r*1.1);q.addColorStop(0,'#ff8a5a');q.addColorStop(.35,'#f0201c');q.addColorStop(1,'#a00612');g.fillStyle=q;g.beginPath();g.moveTo(0,-r*.62);g.bezierCurveTo(r*.45,-r*1.12,r*1.2,-r*.7,r*.98,r*.1);g.bezierCurveTo(r*.82,r*.82,r*.35,r*1.08,0,r*.86);g.bezierCurveTo(-r*.35,r*1.08,-r*.82,r*.82,-r*.98,r*.1);g.bezierCurveTo(-r*1.2,-r*.7,-r*.45,-r*1.12,0,-r*.62);g.fill();g.strokeStyle='#4a2408';g.lineWidth=r*.14;g.beginPath();g.moveTo(0,-r*.6);g.quadraticCurveTo(r*.04,-r,r*.2,-r*1.2);g.stroke();g.fillStyle='#4fd02e';g.beginPath();g.ellipse(r*.52,-r*1.08,r*.4,r*.18,-.45,0,TAU);g.fill();g.restore()}
  const word=(s,Y,size,c,edge)=>rep(3,()=>{g.font=`900 ${size}px Arial,Helvetica,sans-serif`;g.textAlign='center';g.textBaseline='middle';[...s].forEach((l,i)=>{if(edge){g.strokeStyle=edge;g.lineWidth=3;g.lineJoin='round';g.strokeText(l,0,Y[i])}g.fillStyle=c;g.fillText(l,0,Y[i])})})
  const down=(i,v,t,m=30)=>((rnd(i,1)*(H+2*m)+t*v)%(H+2*m)+H+2*m)%(H+2*m)-m
  return[
    // зима: синий фон, круги света, снежинки
    {flood:[.26,.08,1.],draw(t){fill('#0a46d8','#1677f0','#0c3fd0','#0a2fb4');for(let i=0;i<26;i++){const r=4+rnd(i,2)*9,y=down(i,-(4+rnd(i,4)*9),t),a=.10+.28*(.5+.5*Math.sin(t*.9+i*2.1));wrap(()=>disc(rnd(i,3)*W,y,r,`rgba(${i%3?'120,205,255':'235,250,255'},${a})`))}
      for(let i=0;i<15;i++){const y=down(i+50,13+rnd(i,6)*12,t),x=rnd(i,7)*W+Math.sin(t*.8+i)*4;wrap(()=>flake(x,y,5+rnd(i,8)*9,t*(rnd(i,9)-.5)*1.4+i,'#f4fcff'))}}},
    // мятный: крупные снежинки и ёлочные шары
    {flood:[1.,.08,.42],draw(t){fill('#7fe0bd','#49c7a2','#8fe8c8','#3fb898');for(let i=0;i<9;i++){const y=down(i+80,10+rnd(i,6)*7,t,24),x=(i*37+rnd(i,7)*18)%W;wrap(()=>flake(x,y,10+rnd(i,8)*8,t*.35*(i%2?1:-1)+i,'#ffffff'))}
      rep(3,i=>{const x=Math.sin(t*1.1+i*2)*3,y=168+Math.sin(t*.7+i)*8;g.strokeStyle='#fff6d0';g.lineWidth=1.2;g.beginPath();g.moveTo(0,0);g.lineTo(x,y-22);g.stroke();const q=g.createRadialGradient(x-7,y-8,2,x,y,21);q.addColorStop(0,'#ffe79a');q.addColorStop(.4,'#ff9420');q.addColorStop(1,'#d24a08');disc(x,y,20,q);g.fillStyle='#ffe9a8';g.fillRect(x-4,y-25,8,6);horn(x,y+2,10,'#fff3cf',1)})}},
    // ковёр: орнамент плывёт вверх
    {flood:[1.,.09,.02],draw(t){fill('#ff7a14','#f4420f','#ff8a1c','#ee3a0c');const s=56,o=(t*13)%s;for(let y=-s;y<H+s;y+=s){const q=y-o+s;wrap(()=>{for(let i=0;i<4;i++){const x=(i+.5)*28;horn(x,q,11.5,'#fff0b8',1.05);g.save();g.translate(x,q+28);g.scale(1,-1);horn(0,0,8.5,'#a50f12',1.1);g.restore();rhomb(x+14,q,5.5,'#c4161a');rhomb(x+14,q,2.6,'#ffd34a');rhomb(x+14,q+28,4,'#ffe48a')}})}
      wrap(()=>{for(let x=0;x<W;x+=28){g.fillStyle=`rgba(255,240,170,${.10+.10*Math.sin(t*2+x)})`;g.fillRect(x-1,0,2,H)}});const y=H-((t*34)%(H+80));const q=g.createLinearGradient(0,y-30,0,y+30);q.addColorStop(0,'rgba(255,255,220,0)');q.addColorStop(.5,'rgba(255,255,220,.45)');q.addColorStop(1,'rgba(255,255,220,0)');g.fillStyle=q;g.fillRect(0,y-30,W,60)}},
    // степь: солнце, орёл, горы и юрты
    {flood:[1.,.07,.10],draw(t){fill('#7a0f5a','#d8203a','#ff6a1a','#ffc24a','#ffdf86');rep(3,()=>{const y=150-smooth(0,8,t)*52;g.save();g.translate(0,y);g.rotate(t*.12);for(let k=0;k<20;k++){g.rotate(TAU/20);poly([[-1.7,-20],[1.7,-20],[0,-29-2*Math.sin(t*2+k)]],'#ffe27a')}g.restore();disc(0,y,17,'#fff0a0')});ridge(226,58,'#8b1d56',.6);ridge(250,44,'#5e1346',2.1,t*1.2);ridge(276,24,'#3a7d2a',4);rep(4,i=>yurt(0,302-(i%2)*7,11-(i%2)*2));rep(3,i=>eagle(Math.sin(t*.5+i*3)*8,50+Math.sin(t*.8+i*2)*14,21,t*3.2+i,'#2a0a26'));belt(H-12,12,'#c2161a','#ffe08a');belt(0,14,'#c2161a','#ffe08a')}},
    // город: белый фон, растущие дома, башня и слово
    {flood:[.80,.05,.90],draw(t){fill('#fffaf0','#ffffff','#fff3df');ridge(262,46,'#cfe0ee',1.2);ridge(278,36,'#a9c6de',3.4);for(let i=0;i<22;i++){const w=4+rnd(i,2)*5,h=(14+rnd(i,3)*48)*smooth(i*.09,i*.09+1.6,t),x=i*W/22;wrap(()=>{g.fillStyle=['#ff7a1c','#f2481c','#ffa032','#d8341c'][i%4];g.fillRect(x,H-h,w,h);g.fillStyle='#ffe9b0';for(let y=H-h+3;y<H-2;y+=4)for(let q=1;q<w-1;q+=2)if(rnd(i*31+y,q)>.45)g.fillRect(x+q,y,1,2)})}
      rep(2,()=>{g.save();g.translate(28,0);const h=98*smooth(.6,3,t);g.fillStyle='#c0201c';g.fillRect(-1.5,H-h,3,h);if(h>60){g.fillRect(-5,H-h*.62,10,5);g.fillRect(-3.5,H-h*.8,7,4)}g.restore()});const n=Math.min(6,Math.floor(t*1.5));word('АЛМАТЫ'.slice(0,n),[28,60,112,142,172,202],30,'#e2231c');rep(3,()=>{const y=234,k=(1+.10*Math.sin(t*5))*9,a=smooth(4,5,t);g.globalAlpha=a;g.fillStyle='#ff1838';g.beginPath();g.moveTo(0,y+k);g.bezierCurveTo(-k*1.7,y-k*.2,-k*.9,y-k*1.4,0,y-k*.45);g.bezierCurveTo(k*.9,y-k*1.4,k*1.7,y-k*.2,0,y+k);g.fill();g.globalAlpha=1})}},
    // краски: оранжевые и красные потоки
    {flood:[1.,.10,.22],draw(t){fill('#ffd25a','#ffa62a','#ffe08a','#ff8a1e');for(let k=0;k<4;k++){const c=[['#e8260f','#ff6a3a'],['#ff5a14','#ffb04a'],['#2f7dff','#9ad0ff'],['#c81234','#ff5a6a']][k],P=[];for(let y=-20;y<=H+20;y+=5)P.push([(k*29+t*(k%2?6:-5)+17*Math.sin(y*.021+t*.7+k*1.7)+8*Math.sin(y*.047-t*.9+k))%W,y]);for(const [w,col] of[[k===2?9:19,c[0]],[k===2?3:7,c[1]]])for(const o of[-W,0,W,2*W]){g.strokeStyle=col;g.lineWidth=w;g.lineJoin='round';g.beginPath();let px=null;for(const [x,y] of P){const X=x+o;px!=null&&Math.abs(X-px)<W/2?g.lineTo(X,y):g.moveTo(X,y);px=X}g.stroke()}}
      for(let i=0;i<12;i++){const y=down(i+120,-16-rnd(i,3)*16,t);wrap(()=>disc(rnd(i,5)*W,y,2+rnd(i,6)*4,i%2?'#fff2b0':'#ff3a1a'))}}},
    // флаг: бирюза, солнце с лучами, орёл, полоса орнамента; по полотну идут волны
    {flood:[.0,.50,.85],draw(t){fill('#00afca','#00a4c4','#00b8d4','#009fbe');rep(2,()=>{const y=128;g.save();g.translate(0,y);g.rotate(t*.1);for(let k=0;k<32;k++){g.rotate(TAU/32);poly([[-1,-18],[1,-18],[.6,-26],[0,-28],[-.6,-26]],'#ffe000')}g.restore();disc(0,y,16,'#ffe000');eagle(0,y+36,25,Math.sin(t*.8)*.5,'#ffe000')});rep(2,()=>{g.save();g.translate(28,0);for(let y=8-(t*6)%18;y<H+18;y+=18)horn(0,y,6.2,'#ffe000',1.15);g.restore()});for(let y=0;y<H;y+=2){const s=Math.sin(y*.05-t*2.2)+.5*Math.sin(y*.11-t*3.1);g.fillStyle=s>0?`rgba(255,255,255,${s*.10})`:`rgba(0,20,60,${-s*.17})`;g.fillRect(0,y,W,2)}}},
    // алматинский апорт
    {flood:[.12,.80,.10],draw(t){fill('#c8f060','#6fd63a','#2fae3c','#8fe04a');for(let i=0;i<20;i++){const y=down(i+200,9+rnd(i,2)*8,t),x=rnd(i,3)*W+Math.sin(t+i)*5;wrap(()=>{g.save();g.translate(x,y);g.rotate(t*.8+i);g.fillStyle=i%3?'#fff4f8':'#ffc4dc';g.beginPath();g.ellipse(0,0,3.6,2,0,0,TAU);g.fill();g.restore()})}for(let i=0;i<8;i++){const y=down(i*1.7+260,20+rnd(i,4)*9,t,26),x=(i*41+9)%W;wrap(()=>apple(x,y,10+rnd(i,5)*6,Math.sin(t*1.2+i*1.9)*.5))}}}
  ]
}
export function makeLed(city){
  const {gz,uni}=city,root=new T.Group();root.name='led';root.visible=false;let c,g,list,tex,frame=-1
  const own={uTex:{value:null},uOn:{value:0},uFlood:{value:0},uTone:{value:new T.Color()},uReal:uni.uReal,...smogUni}
  const mesh=(build,fragment)=>{const P=[],U=[],I=[];build((a,b,cc,d)=>{const s=P.length/3;for(const [p,u] of[a,b,cc,d]){P.push(...p);U.push(...u)}I.push(s,s+1,s+2,s,s+2,s+3)});const q=new T.BufferGeometry();q.setAttribute('position',new T.Float32BufferAttribute(P,3));q.setAttribute('aU',new T.Float32BufferAttribute(U,3));q.setIndex(I)
    const m=new T.Mesh(q,new T.ShaderMaterial({uniforms:own,transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,vertexShader:'attribute vec3 aU;varying vec3 vU,vW3;void main(){vU=aU;vec4 w=modelMatrix*vec4(position,1.);vW3=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:SMOG_GLSL+`uniform sampler2D uTex;uniform float uOn,uFlood,uReal;uniform vec3 uTone;varying vec3 vU,vW3;void main(){${fragment}\nif(uSmog[0].x>0.){vec3 r=vW3-cameraPosition,t;float l=length(r);smogAt(cameraPosition,r/l,l,t);gl_FragColor.rgb*=t;}\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`}));m.layers.set(LIFE);m.renderOrder=6;m.matrixAutoUpdate=false;root.add(m);return m}
  const ring=(quad,n,R0,z0,R1,z1,k)=>{const p=(r,i,z)=>[r*Math.cos(i*TAU/n),r*Math.sin(i*TAU/n),z];for(let i=0;i<n;i++)quad([p(R0,i,z0),[i/n,z0,k]],[p(R0,i+1,z0),[(i+1)/n,z0,k]],[p(R1,i+1,z1),[(i+1)/n,z1,k]],[p(R1,i,z1),[i/n,z1,k]])}
  // экран: вблизи отдельные диоды, между ними виден ствол; издали — сплошная картинка
  mesh(q=>{for(const [a,b] of[[45.4,126.1],[130.1,160.4]])ring(q,16,RS(a)+.32,a,RS(b)+.32,b,0);ring(q,12,13.72,173.05,13.72,174.65,1);ring(q,12,14.07,177.25,14.07,178.65,1)},`
if(uOn<=0.)discard;float pod=step(.5,vU.z);vec2 n=vec2(${W}.,${H}.);float row=(vU.y-${LOW}-pod*22.)/${PITCH};vec2 cell=vec2(vU.x*n.x*(1.+pod),row),uv=vec2(vU.x,row/n.y);
vec2 fw=max(fwidth(cell),1e-4);float fp=max(fw.x,fw.y);vec2 mid=vec2((floor(uv.x*n.x)+.5)/n.x,(floor(row)+.5)/n.y);
vec3 c=mix(textureLod(uTex,mid,0.).rgb,texture2D(uTex,uv).rgb,smoothstep(.35,.9,fp));
float d=length(fract(cell)-.5),led=smoothstep(.34,.20,d)*3.4+.55*exp(-d*d*14.);c*=mix(led,1.,smoothstep(.22,.62,fp));
gl_FragColor=vec4(c*uOn*uReal*1.55,1.);`)
  // заливка прожекторами: снизу вверх от каждой площадки, у самой площадки видны отдельные лучи
  mesh(q=>{const S=(n,z0,z1,o,k,r=RS)=>{const m=Math.max(1,Math.ceil((z1-z0)/6));for(let i=0;i<m;i++){const a=z0+(z1-z0)*i/m,b=z0+(z1-z0)*(i+1)/m;ring(q,n,r(a)+o,a,r(b)+o,b,k)}};S(16,8.5,38.8,.24,0);S(16,161.6,171,.24,1);S(16,181.3,214.4,.24,2);S(16,215,230.4,.24,3);S(16,231,239.8,.24,4);ring(q,12,6.75,165.7,13.4,172.9,1);ring(q,12,5.2,236.,10.1,240.6,4)
    for(const [a,b,r,k] of[[253.2,286.5,2.05,5],[287,313.1,1.6,6],[313.6,342.6,1.12,7],[343.1,364.4,.62,8]])S(20,a,b,.1,k,()=>r)},`
if(uFlood<=0.)discard;float z=vU.y,f=0.,n=32.;int k=int(vU.z+.5);float s=0.;
if(k==0){s=38.9-z;f=.06+.95*exp(-s/9.);}else if(k==1){s=z-161.4;f=.75*exp(-s/9.);n=16.;}else if(k==2){s=z-181.1;f=.07+1.0*exp(-s/12.);}else if(k==3){s=z-214.7;f=.07+.8*exp(-s/8.);}else if(k==4){s=z-230.7;f=.85*exp(-s/8.);n=16.;}
else if(k==5){s=z-253.;f=.14+1.1*exp(-s/12.);n=12.;}else if(k==6){s=z-286.8;f=.12+1.2*exp(-s/11.);n=10.;}else if(k==7){s=z-286.8;f=.10+.5*exp(-s/30.);}else f=.10;
float ray=.5+.5*cos(vU.x*6.2831853*n);f*=mix(1.,.35+1.3*ray*ray,exp(-s/7.)*step(s,40.));
vec3 a=vec3(.8);if(k>=5){float z0=k==5?253.:k==6?286.77:k==7?313.3:342.8,z1=k==5?286.77:k==6?313.3:k==7?342.8:364.6,m=max(3.,floor((z1-z0)/5.6+.5)),i=floor((z-z0)/(z1-z0)*m);float t=mod(i+(k==5?0.:k==6?6.:k==7?11.:16.),2.);a=t<.5?vec3(.62,.13,.09):vec3(.85);}
else{float e=abs(fract(vU.x*16.+.5)-.5)*16.;a*=mix(.72,1.,smoothstep(.0,.45,e/16.*8.));}
gl_FragColor=vec4(uTone*a*f*uFlood*uReal*.95,1.);`)
  root.position.set(X,Y,gz(X,Y));root.updateMatrixWorld(true)
  function start(){c=document.createElement('canvas');c.width=W;c.height=H;g=c.getContext('2d');list=show(g);tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=T.RepeatWrapping;tex.wrapT=T.ClampToEdgeWrapping;tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;own.uTex.value=tex}
  const a=new T.Color(),b=new T.Color();let live=false
  function draw(t){
    const n=list.length,i=Math.floor(t/SEC)%n,s=t%SEC,k=smooth(SEC-1.3,SEC,s),A=list[i],B=list[(i+1)%n],q=x=>{g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;x.draw(x===A?s+1.3:s-SEC+1.3)}
    g.save();q(A);if(k>0){const y=H*(1-k);g.save();g.beginPath();g.rect(0,y,W,H);g.clip();B.draw(s-SEC+1.3);g.restore();g.fillStyle='#ffffff';g.fillRect(0,y-1,W,2.5)}g.restore();tex.needsUpdate=true
    a.setRGB(...A.flood);b.setRGB(...B.flood);own.uTone.value.copy(a).lerp(b,k)
  }
  return{root,ready:()=>false,names:SEC,
    // t — секунды показа, alt — высота солнца, time — минуты суток. С 2 до 5 часов ночи экран погашен, остаются прожекторы; под утро гаснут и они
    paint(t,alt,time,px,part=1){
      const dusk=1-smooth(-3,3,alt),h=((time%1440)+1440)%1440,led=h>=120&&h<720?0:1,flood=h>=300&&h<720?0:1,see=part>0&&dusk>0&&flood>0&&uni.uReal.value>0&&px(X,Y,root.position.z+185,371,190)>14&&this.ready();root.visible=see;live=see
      if(!see)return false;if(!c)start();own.uOn.value=dusk*led*part;own.uFlood.value=dusk*flood*part;const f=Math.floor(t*24);if(f!==frame){frame=f;draw(Math.max(0,f/24))}return true},
    get busy(){return live},get picture(){return c}
  }
}
