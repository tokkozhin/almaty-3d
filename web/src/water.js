// Вода режима «Фотореализм»: рябь, отражение неба и домов, солнечная дорожка, глубина у берега.
// Всё считается в шейдере земли для слоя 5: текстур и новой геометрии нет. Включают режимы (env.water); пока k = 0, шейдер сюда не заходит.
// Глубины съёмка не даёт: цвет дна у берега — догадка по расстоянию до края воды (слой вырезов uWet, есть только в подробных клетках).
const KEYS=['k','ripple','mirror','glint','deep','time','foam']   // порядок в uWt
const IS='uWt[0]>0.&&vLayer>4.5&&vLayer<5.5'
// siteAt, siteUv, uWet, uAO и uBox объявлены в city.js; sfOct и skyAt — в surface.js
export const WATER_HEAD=`uniform float uWt[${KEYS.length}];uniform vec3 uGround,uBed,uFrost;varying vec2 vFlow;vec2 wtG=vec2(0.);float wtRough=0.,wtWet=1.,wtDry=0.,wtIce=0.;
float wtOpen(vec2 p){vec2 s=siteAt(p);return s.x<.5?1.:s.x>254.5?0.:textureLod(uWet,vec3(fract(siteUv(p)),s.x-1.),0.).r;}
// доля воды вокруг точки: у самого берега около половины, на середине пруда 1
float wtShore(vec2 p){float s=0.;for(int i=0;i<12;i++){float a=float(i)*2.39996,r=7.*sqrt((float(i)+.7)/12.);s+=wtOpen(p+vec2(cos(a),sin(a))*r);}return s/12.;}
// трещины льда: ломаные границы случайных многоугольников. → расстояние до ближайшей границы в долях клетки
float wtCrack(vec2 p){vec2 i=floor(p),f=p-i,m=vec2(0.),o;float a=9.,e=9.;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),r=g+vec2(rh(i+g),rh(i+g+37.))-f;float d=dot(r,r);if(d<a){a=d;m=r;}}
  for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){vec2 g=vec2(x,y);o=g+vec2(rh(i+g),rh(i+g+37.))-f;if(dot(o-m,o-m)>1e-4)e=min(e,dot((m+o)*.5,normalize(o-m)));}
  return e;}
// рисунок, вытянутый вдоль течения: три пробы шума одна за другой
vec3 wtLine(vec2 p,vec2 d,float L,float fp){return fp>L*.7?vec3(0.):(sfOct(p-d*L*.7,L,fp)+sfOct(p,L,fp)+sfOct(p+d*L*.7,L,fp))*.45;}
// бегущая вода: рисунок едет вниз по руслу двумя слоями, пока один сброшен в начало, виден другой. → рисунок, наклон ряби, мелкие струи для пены
vec4 wtRun(vec2 p,vec2 d,float v,float T,float fp){
  vec3 o=vec3(0.);float s=0.;for(int i=0;i<2;i++){float h=float(i)*.5,f=fract(T/2.4+h),g=fract(T/7.+h);vec2 a=p-d*v*(f-.5)*2.4+vec2(17.3,9.1)*h,b=p-d*v*(g-.5)*7.+vec2(5.7,31.)*h;
    vec3 q=wtLine(a,d,.75,fp);s+=(1.-abs(f*2.-1.))*(q.x+wtLine(a+3.7,d,.34,fp).x*.8);o+=(1.-abs(f*2.-1.))*(q*.5+sfOct(a,.26,fp)*.3)+(1.-abs(g*2.-1.))*(wtLine(b,d,2.6,fp)*.55+wtLine(b,d,8.,fp)*.45);}
  return vec4(o,s);}
// дом на пути отражённого луча: шаги по карте высот, той же, что даёт затенение у стен
float wtHouse(vec2 p,vec3 r){
  vec2 d=normalize(r.xz*vec2(1.,-1.)+1e-6);float up=r.y/max(length(r.xz),1e-3),t=4.,hit=0.;
  for(int i=0;i<14;i++){float h=up*t;if(h>200.)break;vec2 q=(p+d*t-uBox.xy)/uBox.z+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)break;
    hit=max(hit,smoothstep(0.,1.+t*.04,textureLod(uAO,q,log2(max(t*.08/uBox.w,1.))).r*51.-h));t*=1.36;}
  return hit;}
`
export const WATER_COLOR=`
if(${IS}){
  float fp=max(sqrt(length(dFdx(vG))*length(dFdy(vG))),1e-3),T=uWt[5],wind=.55+.9*rnd3(vG/55.+T*.02).x;
  vec3 a=sfOct(vG+vec2(T*.55,T*.2),4.2,fp),b=sfOct(vG+vec2(-T*.25,T*.5),1.3,fp),c=sfOct(vG+vec2(T*.3,-T*.22),.42,fp);
  wtG=(a.yz*.010+b.yz*.016+c.yz*.018)*wind*uWt[1];
  wtRough=wind*uWt[1]*(.012+.03*smoothstep(.08,3.,fp));   // рябь мельче точки экрана размывает блик
  float sp=length(vFlow)*4.,mv=smoothstep(.2,.28,sp),foam=0.;
  if(mv>0.){vec4 r=wtRun(vG,normalize(vFlow),sp,T,fp);float fast=smoothstep(.5,3.2,sp);
    wtG=mix(wtG,wtG*.4+r.yz*(.035+.05*fast)*uWt[1],mv);wtRough=mix(wtRough,wtRough+.05*fast*uWt[1],mv);
    foam=mv*uWt[6]*(smoothstep(.62-.40*fast,1.10-.40*fast,r.x+.12)*(.25+.75*fast)*mix(smoothstep(-.10,.55,r.w),.45,smoothstep(.25,.6,fp))+.10*fast*smoothstep(.3,2.,fp));
    diffuseColor.rgb*=1.+mv*.16*r.x;}
  float open=fp<4.?mix(wtShore(vG),1.,smoothstep(2.,4.,fp)):1.,deep=1.-(1.-smoothstep(.50,.98,open))*uWt[4];
  vec3 body=mix(diffuseColor.rgb*vec3(1.55,1.35,1.02),diffuseColor.rgb*vec3(.34,.50,.47),clamp(deep,0.,1.))*(.92+.16*rnd3(vG/23.).x);
  body=mix(body,vec3(.62,.68,.68),clamp(foam,0.,.85));wtWet=1.-.7*clamp(foam,0.,1.);
  diffuseColor.rgb=mix(diffuseColor.rgb,body,uWt[0]);
}
`
// зима (uIce, режим «Снег»): реки, каналы и бассейны сухие — галька и ил, на водоёмах лёд с трещинами и пятнами снега. Работает и без «Фотореализма»
export const ICE_COLOR=`
if(uIce.x>0.&&vLayer>4.5&&vLayer<5.5){
  float fp=max(sqrt(length(dFdx(vG))*length(dFdy(vG))),1e-3),s=length(vFlow),dry=smoothstep(.012,.03,s);
  wtDry=dry*uIce.z;wtIce=(1.-dry)*uIce.w;
  if(dry>0.){
    vec2 d=vFlow/max(s,1e-4);vec3 a=wtLine(vG,d,3.4,fp),b=sfOct(vG,.7,fp),c=sfOct(vG+9.,.22,fp),e=sfOct(vG+31.,14.,fp);
    vec3 bed=uBed*(1.+a.x*.20+b.x*.16+c.x*.20+e.x*.10);bed=mix(bed,uBed*vec3(.62,.60,.56),smoothstep(.15,.7,a.x*.6+e.x*.6)*.5);
    vec2 p1=sfDot(vG,.34,fp),p2=sfDot(vG+3.,.13,fp);float silt=smoothstep(.05,.55,a.x*.7+e.x*.5+.12);bed*=1.+(1.-silt*.75)*(p1.x*.42+p2.x*.30);bed=mix(bed,uBed*vec3(1.22,1.12,.94),silt*.55);   // галька, ил и сырые полосы вдоль русла
    diffuseColor.rgb=mix(diffuseColor.rgb,bed,wtDry*uIce.x);wtG=mix(wtG,vec2(0.),wtDry*uIce.x);
  }
  if(wtIce>0.){
    float n=rnd3(vG/85.).x*.42+rnd3(vG/24.+7.).x*.34+rnd3(vG/6.5+3.).x*.24,shore=fp<4.?mix(1.-wtShore(vG),0.,smoothstep(2.,4.,fp)):0.,t=1.-uIce.y;
    float snow=uIce.y<=0.?0.:smoothstep(-.045,.06,n+shore*.30-mix(.26,.74,t));
    vec2 cq=vG+(rnd3(vG/5.).yz)*.9;float w=max(.07,fp*.8),k1=fp<1.5?wtCrack(cq/34.)*34.:9.,k2=fp<.5?wtCrack(cq/9.+5.)*9.:9.,crack=(1.-smoothstep(w*.4,w,k1))*min(1.,.5/fp)+.5*(1.-smoothstep(w*.3,w*.7,k2))*min(1.,.2/fp);
    vec3 ice=uFrost*(.86+.28*rnd3(vG/40.+2.).x+sfOct(vG,2.2,fp).x*.05);ice=mix(ice,vec3(.80,.86,.89),clamp(crack,0.,1.)*.55);ice=mix(ice,vec3(.80,.83,.87)*(1.+sfOct(vG,1.1,fp).x*.04),snow*.95);
    diffuseColor.rgb=mix(diffuseColor.rgb,ice,wtIce*uIce.x);wtG*=1.-.88*wtIce*uIce.x;wtRough=mix(wtRough,.055,wtIce*uIce.x);wtDry=max(wtDry,0.);
    wtWet=mix(wtWet,.55*(1.-snow),wtIce*uIce.x);
  }
  wtWet*=1.-wtDry*uIce.x;
}
`
export const WATER_LIGHT=`
if(${IS}){
  vec3 N=normalize(vec3(-wtG.x,1.,wtG.y)),V=normalize(cameraPosition-vW3),R=reflect(-V,N);R.y=max(R.y,.015);R=normalize(R);
  float F=min((.02+.98*pow(1.-clamp(dot(N,V),0.,1.),5.))*uWt[2],1.),sl=max(uSunDir.y,0.);
  float lit=smoothstep(.35,.9,dot(reflectedLight.directDiffuse,vec3(1.))/max(dot(diffuseColor.rgb*uSunLit,vec3(1.))*sl*.3183,1e-4))*step(.01,sl);
  vec3 env=mix(clearSky(R),uGround*.55,wtHouse(vG,R)*.9);{vec4 sr=seenAt(vW3,vec3(0.,1.,0.),R);env=mix(env,sr.rgb,sr.w);}
  float n=2./(wtRough*wtRough*4.+2e-4);   // чем грубее рябь, тем шире и бледнее дорожка
  vec3 o=outgoingLight*(1.-F)+env*F+uSunLit*lit*F*min(pow(max(dot(R,uSunDir),0.),n)*(n+8.)*.04,24.)*uWt[3];
  outgoingLight=mix(outgoingLight,o,uWt[0]*wtWet);
}
`
export function makeWater(){
  const f=new Float32Array(KEYS.length)
  return{uni:{uWt:{value:f}},set(v){KEYS.forEach((k,i)=>{f[i]=v&&v.k>0?v[k]:0})}}
}
