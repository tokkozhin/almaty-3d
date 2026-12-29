// Фактура земли режима «Фотореализм»: асфальт, плитка, трава, грунт, щебень — цвет, неровности и отблеск неба и солнца.
// Всё считается в шейдере земли по месту точки: текстур и новой геометрии нет. Включают режимы (env.surface); пока k = 0, шейдер сюда не заходит.
// Слой (vLayer): 0 земля, 1 зелень, 2 стоянка, 3 дорожки, 4 площадки, 5 вода, 6 улицы, 7 дороги, 8 снег, 9 камни, 10 рельсы.
import {Vector4} from 'three'
import {SKY_GLSL} from './facade.js'
const KEYS=['k','grain','bump','gloss','wild']   // порядок в uSf
export const SURF_HEAD=`varying vec3 vW3;uniform float uSf[${KEYS.length}];uniform vec3 uPal0;vec2 sfG=vec2(0.);float sfGloss=0.,sfPow=40.;
${SKY_GLSL}
// октава шума длиной L метров: значение −1…1 и наклон; мельче точки экрана гаснет
vec3 sfOct(vec2 p,float L,float fp){float on=1.-smoothstep(L*.25,L*.7,fp);if(on<=0.)return vec3(0.);vec3 q=rnd3(mat2(.8,.6,-.6,.8)*p/L+L*7.3);return vec3(q.x*2.-1.,(mat2(.8,-.6,.6,.8)*q.yz)*2.)*on;}
// камешки: у каждой ячейки свой бугорок и оттенок. x — оттенок 0…1, yz — наклон, w — доля щели
vec4 sfStone(vec2 p,float L){vec2 c=p/L,i0=floor(c),dv=vec2(0.);float d1=9.,d2=9.,id=0.;
  for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 i=i0+vec2(x,y),o=i+.5+(vec2(rh(i),rh(i+31.7))-.5)*.9-c;float d=length(o);if(d<d1){d2=d1;d1=d;dv=o;id=rh(i+3.3);}else if(d<d2)d2=d;}
  return vec4(id,-dv*1.6,1.-smoothstep(.02,.14,d2-d1));}
// крапинка: у каждого зерна размером L свой оттенок (x: −0,5…0,5) и случайное число (y); мельче точки экрана — ровный цвет
vec2 sfDot(vec2 p,float L,float fp){float on=1.-smoothstep(L*.6,L*1.5,fp);if(on<=0.)return vec2(0.);vec2 c=mat2(.8,.6,-.6,.8)*p/L,i=floor(c),f=fract(c);f=smoothstep(.2,.8,f);
  float v=mix(mix(rh(i),rh(i+vec2(1.,0.)),f.x),mix(rh(i+vec2(0.,1.)),rh(i+vec2(1.,1.)),f.x),f.y);return vec2((v-.5)*on,rh(i+41.));}
// плитка a×b со швами вразбежку: x — оттенок, yz — фаска у шва, w — доля шва
vec4 sfTile(vec2 p,vec2 s,float fp){float r=floor(p.y/s.y);p.x+=s.x*.5*mod(r,2.);vec2 i=floor(p/s),f=(fract(p/s)-.5)*s,e=s*.5-abs(f);float w=max(.012,fp);
  vec2 b=vec2(1.-smoothstep(0.,w*2.,e.x),1.-smoothstep(0.,w*2.,e.y))*sign(f)*min(1.,.03/fp);return vec4(rh(i+vec2(17.,3.)),b,max(abs(b.x),abs(b.y)));}
`
export const SURF_COLOR=`
if(uSf[0]>0.&&!(vLayer>4.5&&vLayer<5.5)){
  float fp=max(sqrt(length(dFdx(vG))*length(dFdy(vG))),1e-3),k=uSf[0]*(1.-relW*smoothstep(.02,.2,1.-relN.z)),tone=0.;vec2 g=vec2(0.);vec3 hue=vec3(1.),c=diffuseColor.rgb;int l=int(vLayer+.5);
  float near=1.-smoothstep(.03,.12,fp);
  // дорога без асфальта: доля грунта — в дробной части слоя 6. На переходе щебень выходит на асфальт языками, край асфальта рваный
  float soil=vLayer>5.5&&vLayer<6.?clamp((6.-vLayer)/.45,0.,1.):0.,raw=0.;
  if(soil>0.){float m=sfOct(vG+5.,2.6,fp).x*.30+sfOct(vG+23.,.7,fp).x*.16+sfOct(vG,.16,fp).x*.10;raw=smoothstep(.42,.58,soil+m*(1.-abs(soil*2.-1.))*1.5);if(soil>.99)raw=1.;}
  if(raw>0.){
    vec2 a=sfDot(vG,.04,fp),b=sfDot(vG,.13,fp);vec4 st=near>0.?sfStone(vG,.085):vec4(0.);float peb=step(.68,st.x)*(1.-st.w)*near;
    c=mix(c,uPal0*vec3(1.06,1.03,.97),raw);tone=mix((sfDot(vG,.035,fp).x*.34+sfDot(vG,.09,fp).x*.22),a.x*.30+b.x*.22+.28*peb+sfOct(vG,5.,fp).x*.05,raw);g=st.yz*.25*peb*raw;sfGloss=.2*(1.-raw);sfPow=22.;
  }else if(l==2||l==6||l==7){   // асфальт: ровный, в крапинку из щебня — светлые и тёмные зёрна в битуме
    vec2 a=sfDot(vG,.035,fp),b=sfDot(vG,.09,fp);
    tone=a.x*.34+b.x*.22+step(.93,a.y)*.55*a.x*a.x+sfOct(vG,7.,fp).x*.025;
    sfGloss=.2;sfPow=22.;
  }else if(l==3){         // тротуар: брусчатка с тонкими швами и зерном
    vec4 t=sfTile(vG,vec2(.4,.2),fp);float q=1.-smoothstep(.05,.2,fp);
    tone=(t.x-.5)*.1*q-t.w*.16+sfDot(vG,.03,fp).x*.2;g=t.yz*.1*q;sfGloss=.14;sfPow=18.;
  }else if(l==1||l==4){   // трава: крапинка травинок разных оттенков, без бугров
    vec2 a=sfDot(vG,.05,fp),b=sfDot(vG,.16,fp);float m=l==4?.35:1.,e=sfOct(vG,6.,fp).x;
    tone=(a.x*.5+b.x*.32+e*.05)*m;hue=mix(vec3(1.),vec3(1.2,1.06,.72),step(.72,b.y)*m*(1.-smoothstep(.08,.3,fp))*.8+smoothstep(.1,.8,e)*m*.3);
  }else if(l==8){         // снег
    tone=sfDot(vG,.05,fp).x*.06;sfGloss=.3;sfPow=14.;
  }else{                  // грунт и щебень: мелкая крошка, редкие камешки
    bool hard=l==9||l==10;vec2 a=sfDot(vG,.04,fp),b=sfDot(vG,.13,fp);
    tone=a.x*.3+b.x*.2+sfOct(vG,5.,fp).x*.035;
    if(near>0.){vec4 st=sfStone(vG,hard?.2:.09);float m=hard?1.:step(.82,st.x)*(1.-st.w);
      tone+=(hard?(st.x-.5)*.5-st.w*.3:.3*m)*near;g+=st.yz*(hard?.3:.25*m)*near;}
  }
  if(uSf[4]>0.){   // живость: пятна в метры и десятки метров, видны и с высоты
    float wk=uSf[4]*k,a=sfOct(vG,61.,fp).x,b=sfOct(vG+37.,17.,fp).x,d=sfOct(vG+91.,4.6,fp).x,m=a*.55+b*.42+d*.28;vec3 q=vec3(1.);
    if(l==0){             // пустырь: сухая трава островами, голая светлая пыль, протоптанные тропы
      float weed=smoothstep(.02,.42,m),dust=smoothstep(.12,.55,-m);
      q=mix(vec3(.90),vec3(.66,.80,.44)*(1.+d*.22),weed*.85);q=mix(q,vec3(1.10,1.05,.97),dust*.6);
      vec3 z=rnd3(vG/83.+vec2(5.3,1.7));float far=abs(z.x-.5)*83./max(length(z.yz),.25),trail=(1.-smoothstep(.45,1.0+fp,far))*min(1.,1.6/max(fp,.4))*smoothstep(-.35,.15,b+.2);
      q=mix(q,vec3(1.16,1.09,.98),trail*.85);
    }else if(l==1){       // газон: выгоревшие места и густая зелень
      q=mix(vec3(1.),vec3(1.34,1.12,.80),smoothstep(.10,.55,m)*.6);q=mix(q,vec3(.80,.90,.78),smoothstep(.10,.6,-m)*.6);
    }else if((l==2||l==6||l==7)&&raw<.5){   // асфальт: выцветшие и тёмные участки, свежие заплатки, трещины
      q*=1.+a*.10+b*.09;float patch0=smoothstep(.56,.64+fp*.05,sfOct(vG+13.,9.,fp).x+d*.22);q*=1.-.13*patch0;
      if(fp<.09&&l==2){vec2 v=vG+d*.8;vec4 st=sfStone(v,3.4);vec2 c0=v/3.4;q*=1.-.25*smoothstep(.55,.0,abs(st.w-.55)/.45)*step(.55,st.x)*(1.-smoothstep(.03,.09,fp));}
    }
    c*=mix(vec3(1.),q,wk);
  }
  diffuseColor.rgb=max(c*mix(vec3(1.),hue,k)*(1.+tone*uSf[1]*k),0.);sfG=g*uSf[2]*k;sfGloss*=uSf[3]*k;
}
`
export const SURF_NORMAL=`
if(uSf[0]>0.)normal=normalize(normal-(viewMatrix*vec4(sfG.x,0.,-sfG.y,0.)).xyz);`
// отблеск: небо под скользящим углом и солнечная дорожка, рассеянная шероховатостью
export const SURF_LIGHT=`
if(sfGloss>.003){
  vec3 N=normalize((vec4(normal,0.)*viewMatrix).xyz),V=normalize(cameraPosition-vW3),R=reflect(-V,N);float F=.02+.98*pow(1.-clamp(dot(N,V),0.,1.),5.);
  float sl=max(dot(N,uSunDir),0.),lit=smoothstep(.35,.9,dot(reflectedLight.directDiffuse,vec3(1.))/max(dot(diffuseColor.rgb*uSunLit,vec3(1.))*sl*.3183,1e-4))*step(.01,sl);
  outgoingLight+=sfGloss*(F*.55*skyAt(vec3(R.x,max(R.y,.03),R.z))+uSunLit*lit*pow(max(dot(R,uSunDir),0.),sfPow)*(.05+F*.9));
}
#include <opaque_fragment>`
export function makeSurface(){
  const f=new Float32Array(KEYS.length),wear={value:new Vector4()},films=[]   // wear и films — износ полотна (wear.js)
  return{uni:{uSf:{value:f}},wear,films,set(v){KEYS.forEach((k,i)=>{f[i]=v&&v.k>0?v[k]:0});const on=!!v&&v.k>0;wear.value.set(on?v.k:0,on?v.paint:0,on?v.tone:0,on?v.patch:0);for(const m of films)m.visible=on&&(v.tone>0||v.patch>0)}}
}
