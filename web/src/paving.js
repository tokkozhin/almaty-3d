// Покрытия вблизи: плиты и пояса, зерно асфальта, трава, грунт. Рисует шейдер земли по месту точки, без текстур и новой геометрии.
// Где: запись paving в districts/<район>/district.json — {x, y, half, angle, step, phase, long}: квадрат со стороной 2·half м, поворот раскладки (градусы), шаг и сдвиг светлых поясов, long — два продольных пояса, м.
// Включают режимы (env.ground); пока k = 0, шейдер сюда не заходит.
import * as T from 'three'
export const PAVE_HEAD=n=>n?`uniform vec4 uPvS[${n}],uPvA[${n}];uniform vec2 uPvB[${n}];uniform float uPv[3];
float pvH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float pvN(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(pvH(i),pvH(i+vec2(1.,0.)),f.x),mix(pvH(i+vec2(0.,1.)),pvH(i+vec2(1.,1.)),f.x),f.y);}
float pvL(float x,float p,float w,float fp){float d=abs(fract(x/p+.5)-.5)*p;return clamp(.5+(w*.5-d)/fp,0.,1.)*min(1.,w/fp);}
`:''
export const PAVE_COLOR=n=>n?`
if(uPv[0]>0.&&vLayer<7.5)for(int i=0;i<${n};i++){
  vec2 q=vG-uPvS[i].xy;float e=uPvS[i].z-max(abs(q.x),abs(q.y));if(e<=0.)continue;
  float fp=max(sqrt(length(dFdx(vG))*length(dFdy(vG))),1e-3),k=uPv[0]*smoothstep(0.,1.5,e),c=1.;vec4 a=uPvA[i];
  if(vLayer>2.5&&vLayer<3.5){                       // тёмный гранит: ряды 0,56 и 0,31 м, плиты разной длины, светлые пояса поперёк и вдоль
    vec2 u=vec2(q.x*a.x+q.y*a.y,-q.x*a.y+q.y*a.x);float t=(u.x-a.w)/a.z,b0=floor(t);t=(t-b0)*a.z;
    float band=clamp(.5+(.17-abs(t-.17))/fp,0.,1.)*min(1.,.34/fp);for(int j=0;j<2;j++)band=max(band,clamp(.5+(.17-abs(u.y-uPvB[i][j]))/fp,0.,1.)*min(1.,.34/fp));
    float s=max(t-.34,0.)/.87,n=floor(s),w=(s-n)*.87,big=step(w,.56),rd=min(min(w,abs(w-.56)),.87-w),row=b0*8.+n*2.+big,len=mix(.75,1.05,pvH(vec2(row,3.))),x=u.y/len+pvH(vec2(row,9.))*7.,id=floor(x);
    float far=1.-smoothstep(.15,.5,fp),r1=pvH(vec2(id,row)),r2=pvH(vec2(id+31.,row)),cd=(.5-abs(fract(x)-.5))*len,grain=(pvN(vG*46.)-.5)*(1.-smoothstep(.015,.06,fp));
    vec3 g=mix(vec3(.150,.157,.172),vec3(.178,.170,.156),r2*far)*(1.+uPv[2]*((r1-.5)*.42*far+grain*.35+(pvN(vG*.22)-.5)*.16));
    g*=1.-.55*uPv[1]*clamp(.5+(.008-min(rd,cd))/fp,0.,1.)*min(1.,.02/fp)*far;g=mix(g,vec3(.27,.272,.275)*(1.+uPv[2]*(grain*.4+(pvH(vec2(floor(u.y/.9),b0))-.5)*.14*far)),band);
    diffuseColor.rgb=mix(diffuseColor.rgb,g,k);
  }else if(vLayer>5.5&&vLayer<7.5||vLayer>1.5&&vLayer<2.5)c=1.+uPv[2]*(pvN(vG*.3)-.5)*.2;
  else if(vLayer<1.5)c=1.+uPv[2]*((pvN(vG*.5)-.5)*.26+(pvN(vG*3.1)-.5)*.34*(1.-smoothstep(.1,.35,fp)));
  diffuseColor.rgb*=mix(1.,c,k);
}
`:''
export function makePaving(gu,districts){
  const L=districts.flatMap(d=>d.paving||[]),on=new Float32Array(3)
  if(L.length)Object.assign(gu,{uPv:{value:on},uPvS:{value:L.map(p=>new T.Vector4(p.x,p.y,p.half,0))},uPvA:{value:L.map(p=>new T.Vector4(Math.cos(p.angle*Math.PI/180),Math.sin(p.angle*Math.PI/180),p.step,p.phase))},uPvB:{value:L.map(p=>new T.Vector2(...(p.long||[1e6,1e6])))}})
  return{n:L.length,set(v){on[0]=v?v.k:0;if(v){on[1]=v.seams;on[2]=v.vary}}}
}
