// Шероховатость поверхностей домов в «Фотореализме»: мелкое зерно бетона, штукатурки, кирпича, камня и битума — чуть-чуть оттенка и чуть-чуть рельефа.
// Шум объёмный, по месту точки в городе: у углов и на круглых стенах нет ни швов, ни растяжения. Октава мельче точки экрана гаснет и не считается, поэтому издалека слой ничего не стоит и не рябит.
// Сила — env.facade.rough. У стекла, металла, композита, дерева и вывесок зерна нет.
// материал → [оттенок, рельеф, размер зерна в метрах]
const WALL={1:[.085,.065,.022],2:[.085,.055,.016],3:[.030,.018,.018],4:[.025,.015,.018],5:[.075,.070,.020],6:[.070,.060,.020],8:[.055,.045,.020]}   // тип фасада (looks.js: STYLE); 7 — профлист, 8 — стена точной модели
const SKINS={4:[.075,.050,.020],5:[.055,.045,.020],11:[.075,.040,.018],15:[.090,.065,.022],22:[.080,.050,.016],23:[.070,.060,.020]}   // материал модели (meshkit.py): камень, второй цвет, травертин, бетон, терракота, штукатурка
const ROOF=[.15,.13,.030],SLOPE=[.025,.020,.024],SHED=[.045,.035,.024]   // плоская кровля: битум и гравий; скатная: крашеный лист; склады
const v3=a=>`vec3(${a.map(x=>x.toFixed(3))})`,pick=t=>Object.entries(t).map(([k,a])=>`if(m==${k})return ${v3(a)};`).join('')
export const GRAIN_HEAD=`vec3 grG=vec3(0.);
vec3 grainOf(float kind,int m,float up){
  if(kind>3.5&&kind<4.5)return up<.975?${v3(SLOPE)}:m==7?${v3(SHED)}:${v3(ROOF)};
  if(kind>.5&&kind<1.5){${pick(WALL)}}
  else if(kind>4.5||kind>.1&&kind<.5){${pick(SKINS)}}
  return vec3(0.);
}
vec4 grP(vec4 x){return mod((34.*x+1.)*x,289.);}
// x — значение −1…1, yzw — наклон
vec4 grN(vec3 p){
  vec3 i=floor(p),f=p-i,u=f*f*(3.-2.*f),d=6.*f*(1.-f),a=mod(i,289.),b=mod(i+1.,289.);
  vec4 q=grP(grP(vec4(a.z,a.z,b.z,b.z))+vec4(a.y,b.y,a.y,b.y)),s=grP(q+a.x)/144.-1.,t=grP(q+b.x)/144.-1.;
  vec4 x=mix(s,t,u.x),e=t-s;vec2 y=mix(x.xz,x.yw,u.y),ex=mix(e.xz,e.yw,u.y),ey=x.yw-x.xz;
  return vec4(mix(y.x,y.y,u.z),d*vec3(mix(ex.x,ex.y,u.z),mix(ey.x,ey.y,u.z),y.y-y.x));
}
const mat3 grR=mat3(.36,.48,-.80,-.80,.60,0.,.48,.64,.60);   // поворот решётки: стены вдоль осей не видят клеток
vec4 grO(vec3 p,float L,float fp){float on=1.-smoothstep(L*.35,L*1.1,fp);if(on<=0.)return vec4(0.);vec4 n=grN(grR*p/L);return vec4(n.x,n.yzw*grR)*on;}
`
export const GRAIN_COLOR=`
if(uFc[0]>0.&&uFc[12]>0.&&vS.x>.1&&glassK<.99){
  float gp=max(sqrt(length(dFdx(vP))*length(dFdy(vP))),1e-3);
  if(gp<.4){vec3 gN=faceN(),gm=grainOf(vS.x,int(vS.y+.5),gN.y);
    if(gm.x>0.){   // зерно, бугорки и едва видная неровность в полметра
      vec4 n=grO(vP,gm.z,gp)*vec4(.6,vec3(.75))+grO(vP+17.3,gm.z*3.7,gp)*vec4(.32,vec3(.22))+grO(vP+41.7,gm.z*15.,gp)*vec4(.30,vec3(.05));
      float k=uFc[0]*uFc[12]*(1.-glassK);diffuseColor.rgb*=max(1.+n.x*gm.x*k,.2);grG=(n.yzw-gN*dot(n.yzw,gN))*gm.y*k;}
  }
}
`
export const GRAIN_NORMAL=`#include <normal_fragment_maps>
normal=normalize(normal-(viewMatrix*vec4(grG,0.)).xyz);`
