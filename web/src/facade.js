// Фасады режима «Фотореализм»: швы панелей, кирпич, облицовка, потёки, окна дальних домов, стекло с отражением неба, свет в окнах.
// Всё рисуется в шейдере стен по месту точки на фасаде: текстур и новых файлов нет. Включают режимы (env.facade); пока k = 0, шейдер сюда не заходит.
// Тип фасада (looks.js: STYLE) подобран по назначению, высоте и этажности дома — это догадка, а не съёмка.
import * as T from 'three'
import {W,V} from './stage/scatter.js'
import {MIRROR_GLSL,mirrorUni} from './stage/mirror.js'
import {GRAIN_HEAD,GRAIN_COLOR,GRAIN_NORMAL} from './grain.js'
const KEYS=['k','seams','dirt','vary','far','mirror','wave','drapes','lit','glow','tint','signs','rough']   // порядок в uFc
// что за поверхность: vS.x — 0 без рисунка (0,25 — камень: только зерно), 1 стена, 2 окно, 3 витраж, 4 крыша; y — тип фасада; z — случайное число дома; w — доля нарисованных окон
export const FACADE_VERT=`varying vec3 vP;varying vec2 vQ;flat varying vec4 vS,vW;
vec4 surface(float mat,bool up){   // после paint(): looked — строка таблицы вида
  int fi=int(fid+.1);bool plain=fract(fid)<.2;float st=mod(looked.b,8.),pane=mod(looked.a,8.)/7.,sd=fract(float(fi)*.61803399),mall=step(8.,mod(looked.a,16.));
  if(uReal<=0.)return vec4(0.);
  if(mat<-.5){
    if(plain)return up?vec4(4.,st,sd,0.):vec4(pane>.5?2.:1.,st,sd,1.-pane);
    int m=int((fract(fid)-.25)*32.+.5);
    if(m>5)return m>11&&m<15?vec4(3.,float(m),sd,mall):vec4(5.,float(m),sd,0.);
    return m==1?vec4(3.,4.,sd,mall):m==2?vec4(2.,st,sd,0.):m==0?vec4(up?4.:1.,8.,sd,0.):m==5?vec4(5.,5.,sd,0.):m==4?vec4(.25,4.,sd,0.):vec4(0.);
  }
  return mat>4.5||mat>2.5&&mat<3.5?vec4(2.,st,sd,0.):mat>.5&&mat<1.5?vec4(4.,st,sd,0.):mat>1.5&&mat<2.5?vec4(0.):vec4(1.,st,sd,0.);
}
`
// небо по направлению — общее для стёкол и отблесков земли (surface.js)
export const SKY_GLSL=MIRROR_GLSL+`uniform float uSkyGain,uSkyG;uniform sampler2D uSkyA,uSkyB;uniform vec3 uSunDir,uSunLit;
vec3 skyAt(vec3 v){
  float el=asin(clamp(v.y,0.,1.)),cg=dot(v,uSunDir);vec2 f=normalize(v.xz+1e-5),s=normalize(uSunDir.xz+1e-5);
  vec2 q=vec2(acos(clamp(dot(f,s),-1.,1.))/3.14159265,sqrt(el/1.5707963));q=(q*vec2(${W-1}.,${V-1}.)+.5)/vec2(${W}.,${V}.);
  float ph=.1193662*(1.-uSkyG*uSkyG)*(1.+cg*cg)/((2.+uSkyG*uSkyG)*pow(max(1.+uSkyG*uSkyG-2.*uSkyG*cg,1e-3),1.5));
  return mix(uMrS.rgb,(textureLod(uSkyA,q,0.).rgb+textureLod(uSkyB,q,0.).rgb*min(ph,1.6))*uSkyGain,veilAt(v.y));
}
// то же с облаками — для гладких поверхностей: стекла и воды
vec3 clearSky(vec3 v){return cloudAt(skyAt(v),v,asin(clamp(v.y,0.,1.)));}
`
export const FACADE_FRAG=`varying vec3 vP;varying vec2 vQ;flat varying vec4 vS,vW;uniform float uFc[${KEYS.length}];uniform vec3 uGround;float roofGloss=0.;
float glassK=0.;vec2 paneId=vec2(0.);
float fh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float fn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(fh(i),fh(i+vec2(1.,0.)),f.x),mix(fh(i+vec2(0.,1.)),fh(i+vec2(1.,1.)),f.x),f.y);}
// линия шириной w с шагом p: тоньше точки экрана она бледнеет, а не рябит
float seam(float x,float p,float w,float fp){float d=abs(fract(x/p+.5)-.5)*p;return clamp(.5+(w*.5-d)/fp,0.,1.)*min(1.,w/fp)*(1.-smoothstep(p*.2,p*.5,fp));}
// доля точки экрана внутри полосы lo…hi с шагом 1
float span(float x,float lo,float hi,float w){x=fract(x);return mix(clamp((min(x+w*.5,hi)-max(x-w*.5,lo))/w,0.,1.),hi-lo,smoothstep(.4,1.,w));}
${SKY_GLSL}vec3 faceN(){return normalize((vec4(vNormal,0.)*viewMatrix).xyz);}
${GRAIN_HEAD}`
export const FACADE_COLOR=`
if(uFc[0]>0.&&vS.x>.5){
  float fk=uFc[0],fp=max(sqrt(length(dFdx(vP))*length(dFdy(vP))),1e-3);vec3 fN=faceN();vec2 ft=normalize(vec2(-fN.z,fN.x)+1e-5);
  float fu=vW.z>0.?vQ.x:dot(vP.xz,ft),fy=vQ.y,sd=vS.z,st=vS.y,bay=vW.z>0.?vW.z:3.2,fl=vW.w>0.?vW.w:3.1;vec3 fc=diffuseColor.rgb;
  if(vS.x>4.5){   // облицовка со своим цветом: швы плит, фальцы, волокна
    float wet=1.-smoothstep(.12,.45,abs(fN.y));
    if(st<6.5||st>14.5&&st<15.5||st>10.5&&st<11.5){vec2 s=st<6.5?vec2(1.5,.75):vec2(1.2,.6);fc*=1.+(fh(floor(vec2(fu,fy)/s)+sd*70.)-.5)*.11*uFc[3]*(1.-smoothstep(.3,.9,fp));fc*=1.-.30*uFc[1]*wet*max(seam(fy,s.y,.014,fp),seam(fu,s.x,.014,fp));}
    else if(st<7.5||st>15.5&&st<16.5)fc*=1.-.30*uFc[1]*wet*seam(fy,.42,.05,fp);
    else if(st<8.5){fc*=1.-.35*uFc[1]*max(seam(fu,.09,.03,fp),seam(fy,.09,.03,fp));fc*=.85+.3*fn(vec2(fu*.4,fy*2.));}
    else if(st<9.5)fc*=1.+uFc[3]*(fh(vec2(floor(fu/.14),7.))-.5)*.35*(1.-smoothstep(.1,.3,fp));
    if(st<16.5)fc*=1.+uFc[2]*((fn(vec2(fu*.9,fy*.09)+sd*40.)-.5)*.13+(fn(vec2(fu*.1,fy*.1))-.5)*.10);
  }else if(vS.x>3.5){   // крыша: издалека сплошной цвет, вблизи крапинка материала
    float a=1.-smoothstep(.03,.08,fp),b=1.-smoothstep(.09,.22,fp);
    fc*=1.+uFc[2]*((fn(vP.xz/.05)-.5)*.22*a+(fn(vP.xz/.14+sd*30.)-.5)*.14*b);roofGloss=fN.y<.975?.2:.08;
  }else if(vS.x>1.5){
    glassK=1.;paneId=vW.x>0.||vW.y>0.?vW.xy:vS.x>2.5?floor(vec2(fu/1.5,fy/3.6))+.5:floor(vec2(fu/3.2,fy/3.1));
  }else{
    bool near=vS.w<.5;float hue=fract(sd*7.31);
    if(st>1.5&&st<2.5&&hue<.45)fc=mix(fc,vec3(.42,.235,.155)*(.85+.4*hue),.85*fk);   // красный кирпич
    if(st>2.5&&st<3.5){                                                           // новый дом: вставки второго цвета по осям, тёмный первый этаж
      float ac=step(fh(vec2(floor(fu/(bay*2.)),floor(sd*991.))),.34)*step(.3,hue);fc*=mix(vec3(1.),hue<.65?vec3(.56,.50,.46):vec3(.78,.62,.50),ac*.8*fk*uFc[3]);
      fc=mix(fc,vec3(.16,.15,.145),smoothstep(fl+.05*fp,fl-.05-fp,fy)*.75*fk);
    }
    if(st>.5&&st<1.5){                                                            // панели: у каждой свой оттенок, между ними швы
      float p=fh(vec2(floor(fu/bay+.5),floor(fy/fl))+sd*300.);fc*=1.+(p-.5)*.17*uFc[3]*(1.-smoothstep(1.5,4.,fp));
      if(vW.z>0.||!near)fc*=1.-.5*uFc[1]*max(seam(fy,fl,.07,fp),seam(fu+bay*.5-bay*.5,bay,.06,fp));
    }else if(st>1.5&&st<2.5&&fp<.12){                                             // кирпич: ряды 7,7 см
      float r=floor(fy/.077),q=1.-smoothstep(.02,.1,fp);vec2 b=vec2(floor(fu/.26+mod(r,2.)*.5),r);
      fc*=1.+q*uFc[3]*(fh(b+sd*90.)-.5)*.34;fc=mix(fc,vec3(.42,.40,.37),q*.5*uFc[1]*max(seam(fy,.077,.011,fp),seam(fu/.26+mod(r,2.)*.5,1.,.045,fp/.26)));
    }else if(st>2.5&&st<4.5){                                                     // навесной фасад: плиты 1,2 × 0,6 м
      fc*=1.+(fh(floor(vec2(fu/1.2,fy/.6))+sd*70.)-.5)*.1*uFc[3]*(1.-smoothstep(.25,.7,fp));
      fc*=1.-.34*uFc[1]*max(seam(fy,.6,.016,fp),seam(fu,1.2,.016,fp));
    }else if(st>6.5&&st<7.5)fc*=1.-.28*uFc[1]*seam(fu,.35,.12,fp);                 // профлист
    if(st<7.5&&st>.5)fc=mix(fc,vec3(.23,.22,.21),smoothstep(.62+fp,.55-fp,fy)*.6*fk);      // цоколь
    // потёки сверху вниз, крупные пятна, пыль у земли
    float s1=fn(vec2(fu*1.1,fy*.07)+sd*40.),s2=fn(vec2(fu*.12,fy*.1)+sd*13.);
    fc*=1.+uFc[2]*(st>7.5?.45:1.)*((s1-.5)*.14*(1.-smoothstep(.5,2.,fp))+(s2-.5)*.07-.16*exp(-max(fy,0.)*.45));
    // окна домов, у которых ещё нет настоящих проёмов
    float want=vS.w*uFc[4];if(want>0.&&st>.5&&st<6.5&&fy>.3){
      bool of=st>3.5&&st<4.5,hs=st>4.5&&st<5.5;float hw=of?.36:hs?.19:.25;float m=span(fu/bay,.5-hw,.5+hw,fwidth(fu)/bay)*span(fy/fl,of?.2:.3,of?.86:.78,fwidth(fy)/fl);
      m*=1.-smoothstep(.12,.45,abs(fN.y));glassK=m*want*(1.-smoothstep(3.5,9.,fp)*.35);paneId=floor(vec2(fu/bay,fy/fl))+.5;
    }
  }
  if(glassK>0.){   // за стеклом темно, в части жилых окон шторы
    float r=fh(paneId*1.7+sd*210.),d=vS.x>2.5?0.:step(r,uFc[7])*(.35+.65*fract(r*37.));
    vec3 g=mix(mix(vec3(.030,.036,.040),vec3(.022,.05,.07),uFc[10]),vec3(.40,.37,.33),d*.62);if(vS.x>2.5&&st>11.5)g=st<12.5?vec3(.055,.085,.10):st<13.5?vec3(.016,.040,.045):vec3(.035,.04,.04);fc=mix(fc,g,glassK);
  }
  diffuseColor.rgb=mix(diffuseColor.rgb,max(fc,0.),fk);
}
${GRAIN_COLOR}`
export const FACADE_LIGHT=`
if(glassK>.003&&uFc[0]>0.){
  vec3 gN=faceN();float r1=fh(paneId*2.3+vS.z*77.),r2=fh(paneId*3.1+vS.z*31.+5.),r3=fh(paneId+vS.z*170.);bool wide=vS.x>2.5;
  // стёкла стоят не идеально ровно: отражение ломается от одного к другому
  vec3 gV=normalize(cameraPosition-vP),gT=normalize(vec3(-gN.z,0.,gN.x)+1e-5);gN=normalize(gN+(gT*(r1-.5)+vec3(0.,r2-.5,0.))*(wide?.022:.05)*uFc[6]);
  vec3 gR=reflect(-gV,gN);float f0=wide?(vS.y>11.5&&vS.y<12.5?.30:.15):.07,F=f0+(1.-f0)*pow(1.-clamp(dot(gN,gV),0.,1.),5.);F=min(F*uFc[5],1.);
  vec3 up=clearSky(vec3(gR.x,max(gR.y,.012),gR.z)),env=mix(up,mix(up*.30,uGround*vec3(.30,.36,.42),.6),smoothstep(.10,-.10,gR.y+(r3-.5)*.05));
  if(uMr.z>0.){   // дома напротив: сначала из кадра, за его краем — силуэт по карте высот
    vec4 sr=seenAt(vP,faceN(),gR);if(sr.w<.99){vec2 gd=normalize(gR.xz+1e-5);
#ifdef USE_FOG
      env=mix(env,uGround*.62+uSunLit*max(dot(-gd,uSunDir.xz),0.)*.07,houseAt(vP,gR)*.85*uMr.z);
#endif
    }
    env=mix(env,sr.rgb,sr.w);
  }
  float sl=max(dot(faceN(),uSunDir),0.),lit=smoothstep(.35,.9,dot(reflectedLight.directDiffuse,vec3(1.))/max(dot(diffuseColor.rgb*uSunLit,vec3(1.))*sl*.3183,1e-4))*step(.01,sl);
  float g=max(dot(gR,uSunDir),0.);env+=uSunLit*lit*(pow(g,700.)*14.+pow(g,60.)*.35);
  if(wide&&vS.y>11.5)env=mix(env,vec3(dot(env,vec3(.25,.6,.15))),.55)*vec3(.88,1.03,1.0);   // светлое стекло комплекса: отражение неба без лишней синевы
  vec3 o=outgoingLight*(1.-F)+env*F;
  // вечером в части окон горит свет
  if(uFc[8]>0.){bool shop=vS.y>13.5,low=vS.y>3.5&&vS.y<4.5&&vQ.y<4.8;bool mall=wide&&!shop&&vS.w>.5;float on=shop?1.:mall?mix(.45,1.,step(r2,.8))*min(1.,uFc[8]*7.):low?step(r2,uFc[8]*4.):step(wide?fh(vec2(floor(paneId.x/5.),paneId.y)+vS.z*50.)*.8+.2*r2:r2,uFc[8]*(.5+vS.z)*(vS.y>11.5&&!shop?.62:1.));vec3 c=mix(vec3(1.,.50,.19),vec3(.95,.83,.66),step(.68,r1)+(wide?.3:0.));float in1=.35+.65*r3;
    if(vS.y>11.5){   // видно помещение: светлый потолок, тёмный низ, мебель и шторы пятнами
      float y=fract(vQ.y/3.6),u=dot(vP.xz,normalize(vec2(-gN.z,gN.x)+1e-5));c=shop?mix(vec3(1.,.72,.42),vec3(1.,.93,.84),r1):mix(vec3(1.,.70,.42),vec3(.78,.93,1.),step(.45,r1));
      in1=(shop?2.2:.75)*(.30+.55*smoothstep(.15,.95,y)+.5*smoothstep(.90,.97,y))*(.55+.9*fn(vec2(u*1.3+r3*9.,vQ.y*.9)))*(.5+.5*r3);}
    if(mall){c=vS.y>11.5?vec3(.80,.90,1.08):vec3(1.,.68,.38);in1=(.55+.35*r3)*(.7+.45*fract(vQ.y/4.2));}else if(low)in1*=1.7;   // первые этажи торговли и офисов вечером ещё работают
    o+=on*uFc[9]*c*in1;}
  outgoingLight=mix(outgoingLight,o,glassK*uFc[0]);
}
if(roofGloss>0.&&uFc[0]>0.){
  vec3 N=normalize((vec4(normal,0.)*viewMatrix).xyz),V=normalize(cameraPosition-vP),R=reflect(-V,N);float F=.04+.96*pow(1.-clamp(dot(N,V),0.,1.),5.),sl=max(dot(N,uSunDir),0.);
  float lit=smoothstep(.35,.9,dot(reflectedLight.directDiffuse,vec3(1.))/max(dot(diffuseColor.rgb*uSunLit,vec3(1.))*sl*.3183,1e-4))*step(.01,sl);
  outgoingLight+=roofGloss*uFc[0]*(F*.6*skyAt(vec3(R.x,max(R.y,.02),R.z))+uSunLit*lit*pow(max(dot(R,uSunDir),0.),22.)*.16);
}
if(vS.x>4.5&&vS.y>16.5&&vS.y<21.5&&uFc[11]>0.)outgoingLight+=diffuseColor.rgb*uFc[11];
#include <opaque_fragment>`
export const facadeFrag=s=>s.replace('#include <opaque_fragment>',FACADE_LIGHT).replace('#include <normal_fragment_maps>',GRAIN_NORMAL)
const dark=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);dark.needsUpdate=true
export function makeFacade(){
  const f=new Float32Array(KEYS.length),uni={uFc:{value:f},uSkyA:{value:dark},uSkyB:{value:dark},uSkyGain:{value:0},uSkyG:{value:.76},uSunDir:{value:new T.Vector3(0,1,0)},uSunLit:{value:new T.Color()},uGround:{value:new T.Color()},...mirrorUni}
  return{uni,
    // env — состояние кадра, sky — таблицы неба (stage.js), solar — направление на солнце
    set(env,sky,solar){
      const e=env?.facade;KEYS.forEach((k,i)=>{f[i]=e?.k>0?e[k]:0});if(!(e?.k>0)&&!(env?.surface.k>0)&&!(env?.water.k>0))return
      const on=env.sky.k>0&&env.sky.tex;uni.uSkyA.value=on?sky.uA.value:dark;uni.uSkyB.value=on?sky.uB.value:dark;uni.uSkyGain.value=on?env.sky.gain*env.sky.k:0;uni.uSkyG.value=env.sky.glow
      uni.uSunDir.value.copy(solar);uni.uSunLit.value.copy(env.sun.c).multiplyScalar(solar.y>-.01?env.sun.i:0);uni.uGround.value.copy(env.bounce).multiplyScalar(env.amb.i/Math.PI)
    }}
}
