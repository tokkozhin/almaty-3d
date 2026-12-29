// Подробная земля вне застройки: цвет со снимка, нормали по полному рельефу, вблизи — кроны, камень, снег. Данные готовит relief.py.
// Форма сетки не меняется: дома и дороги стоят, где стояли. Включают режимы (env.relief); пока выключено, файлы не загружаются.
import * as T from 'three'
const KEYS=['k','bright','sat','bump','fir','rock','cave','snow']   // порядок в uMt
export const RELIEF_HEAD=`uniform sampler2D uRelC,uRelK,uRelN;uniform vec4 uRelB;uniform float uMt[${KEYS.length}];float relW=0.;vec3 relN=vec3(0.,0.,1.);
float rh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
// шум и его наклон
vec3 rnd3(vec2 p){vec2 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.),d=30.*f*f*(f*(f-2.)+1.);float a=rh(i),b=rh(i+vec2(1.,0.)),c=rh(i+vec2(0.,1.)),e=rh(i+vec2(1.,1.));return vec3(a+(b-a)*u.x+(c-a)*u.y+(a-b-c+e)*u.x*u.y,d*(vec2(b-a,c-a)+(a-b-c+e)*u.yx));}
`
// fp — метров земли в точке экрана: мелочь, которой меньше четырёх точек, гаснет до среднего
export const RELIEF_COLOR=`
if(uMt[0]>0.){
  vec2 ru=vec2((vG.x-uRelB.x)*uRelB.z,(uRelB.y-vG.y)*uRelB.w);
  vec2 gx=dFdx(vG),gy2=dFdy(vG),ux=gx*vec2(uRelB.z,-uRelB.w),uy=gy2*vec2(uRelB.z,-uRelB.w);float fp=sqrt(max(length(gx)*length(gy2),1e-6));
  vec4 kd=textureLod(uRelK,ru,log2(max(fp/25.,1.)));   // в застройке на этом всё и кончается: остальное считается только вне её
  relW=(vLayer<1.5||vLayer>7.5&&vLayer<9.5)&&ru.x>0.&&ru.y>0.&&ru.x<1.&&ru.y<1.?uMt[0]*kd.r:0.;
  if(relW>.004){
    vec3 rc=textureGrad(uRelC,ru,ux,uy).rgb;vec4 nm=textureGrad(uRelN,ru,ux,uy);vec3 n=vec3(nm.rg*2.-1.,0.);n.xy*=1.004;n.z=sqrt(max(1.-dot(n.xy,n.xy),.02));
    float steep=1.-n.z,fir=kd.g*step(.001,uMt[4]),hill=smoothstep(.02,.2,steep),rk=max(kd.b*hill,smoothstep(.2,.4,steep))*(1.-fir),alt=nm.a*5000.;vec2 sl=-n.xy/max(n.z,.25)*mix(1.,1.25,uMt[3]*.5);
    // камень и трава: гребни от 120 до 3 м
    float L=120.,tone=0.,amp=1.;vec2 g=vec2(0.);mat2 R=mat2(.8,.6,-.6,.8);vec2 p=vG/L+(vec2(rnd3(vG/190.).x,rnd3(vG/190.+31.).x)-.5)*.9;
    for(int i=0;i<6;i++){
      float on=1.-smoothstep(L*.12,L*.3,fp);if(on<=0.)break;
      vec3 q=rnd3(p+7.7*float(i));float r=2.*q.x-1.,a=sqrt(r*r+.04),s=r/a,ridge=1.-a;
      vec2 dr=-2.*s*q.yz,dn=q.yz*2.;for(int j=0;j<i;j++){dr=dr*R;dn=dn*R;}
      g+=mix(dn*.09,dr*.3,rk)*on;tone+=mix(r*.4,ridge-.5,rk)*amp*on;amp*=.78;p=R*p*2.1+(q.yz)*.18;L/=2.1;
    }
    sl+=g*uMt[3]*(1.-fir*.7)*hill;
    rc*=1.+tone*(.24+.26*rk*uMt[5])*(1.-fir)*mix(.15,1.,hill);
    // ельник: вблизи отдельные кроны, дальше пятнистость
    if(fir>.02){
      float near=1.-smoothstep(1.4,4.2,fp),shade=.86+.28*rnd3(vG/38.).x;
      if(near>0.){
        vec2 c=vG/7.5,i0=floor(c);float d1=9.;vec2 dv=vec2(0.);float id=0.;
        for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 i=i0+vec2(x,y),o=i+.5+(vec2(rh(i),rh(i+31.7))-.5)*.8-c;float w=dot(o,o)*(1.25-.5*rh(i+9.1));if(w<d1){d1=w;dv=o;id=rh(i+3.3);}}
        float e=sqrt(d1);sl+=-dv/max(length(dv),.05)*.95*smoothstep(.75,.2,e)*near*fir*uMt[4];
        shade*=mix(1.,mix(1.9,.36,smoothstep(.05,.72,e))*(.8+.4*id),near*uMt[4]);
      }
      rc*=mix(1.,shade,fir);
    }
    // впадины темнее, гребни светлее
    rc*=mix(1.,clamp(nm.b*2.,.35,1.5),uMt[6]);
    float gy=dot(rc,vec3(.3,.6,.1));rc=max(mix(vec3(gy),rc,uMt[2]),0.)*uMt[1];
    if(alt>uMt[7]-420.){float sn=smoothstep(-160.,160.,alt-uMt[7]+(rnd3(vG/310.).x-.5)*340.+(rnd3(vG/47.).x-.5)*150.-smoothstep(.25,.5,steep)*420.+n.y*170.)*(1.-fir*.45);
    rc=mix(rc,vec3(.80,.84,.90)*mix(1.,clamp(nm.b*2.,.6,1.15),uMt[6]),sn);sl*=mix(1.,.8,sn);}
    relN=normalize(vec3(sl,1.));relN.xy*=-1.;
    diffuseColor.rgb=mix(diffuseColor.rgb,rc,relW);
  }
}
`
export const RELIEF_NORMAL=`#include <normal_fragment_begin>
if(relW>.004)normal=normalize(mix(normal,(viewMatrix*vec4(relN.x,relN.z,-relN.y,0.)).xyz,relW));`
// высоты → RGBA: нормаль (x, y), открытость места, высота над уровнем моря / 5000
export function shape(raw,z0){
  const l=new DataView(raw).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,l))),{w,h:H,q,lo}=h,n=w*H,a=new Uint8Array(raw,4+l,n),b=new Uint8Array(raw,4+l+n,n),Z=new Float32Array(n)
  for(let j=0,i=0;j<H;j++){let run=0;for(let k=0;k<w;k++,i++){run+=(a[i]|b[i]<<8)<<16>>16;Z[i]=run+(j?Z[i-w]:0)}}
  for(let i=0;i<n;i++)Z[i]=(Z[i]+lo)*q
  // среднее по окну: суммами вдоль строк и столбцов
  const blur=(S,r)=>{const B=new Float32Array(n),O=new Float32Array(n),m=2*r+1;for(let j=0;j<H;j++){const o=j*w;let s=0;for(let k=-r;k<=r;k++)s+=S[o+Math.max(0,k)];for(let k=0;k<w;k++){B[o+k]=s/m;s+=S[o+Math.min(w-1,k+r+1)]-S[o+Math.max(0,k-r)]}}
    const s=new Float64Array(w);for(let j=-r;j<=r;j++){const o=Math.max(0,j)*w;for(let k=0;k<w;k++)s[k]+=B[o+k]}for(let j=0;j<H;j++){const o=j*w,u=Math.min(H-1,j+r+1)*w,d=Math.max(0,j-r)*w;for(let k=0;k<w;k++){O[o+k]=s[k]/m;s[k]+=B[u+k]-B[d+k]}}return O}
  const A=blur(Z,2),C=blur(Z,9),D=new Uint8Array(n*4),dx=(h.x1-h.x0)/w*2,dy=(h.y1-h.y0)/H*2
  for(let j=0,i=0;j<H;j++)for(let k=0;k<w;k++,i++){
    const gx=(Z[k<w-1?i+1:i]-Z[k?i-1:i])/dx,gy=(Z[j?i-w:i]-Z[j<H-1?i+w:i])/dy,m=127.5/Math.sqrt(1+gx*gx+gy*gy),o=i*4
    D[o]=127.5-gx*m+.5;D[o+1]=127.5-gy*m+.5;D[o+2]=Math.max(0,Math.min(255,128+(Z[i]-A[i])*4.5+(Z[i]-C[i])*.9));D[o+3]=Math.max(0,Math.min(255,(Z[i]+z0)/5000*255))
  }
  return{h,D}
}
export function makeRelief(gu,z0,small){
  const S=window.__SCENE?.relief,get=async f=>S?new Blob([Uint8Array.from(atob(S[f]),c=>c.charCodeAt(0))]):(await fetch('relief/'+f).then(r=>{if(!r.ok)throw new Error('нет relief/'+f);return r})).blob()
  const none=new T.DataTexture(new Uint8Array([0,0,0,0]),1,1);none.needsUpdate=true;const mt=new Float32Array(KEYS.length);let job=null,ready=false
  Object.assign(gu,{uRelC:{value:none},uRelK:{value:none},uRelN:{value:none},uRelB:{value:new T.Vector4()},uMt:{value:mt}})
  const tune=t=>{t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.anisotropy=small?1:4;t.flipY=false;t.needsUpdate=true;return t}
  const pic=async(f,srgb)=>{const b=(await get(f)).slice(0,undefined,'image/webp'),o={colorSpaceConversion:'none',premultiplyAlpha:'none'};if(small)Object.assign(o,{resizeWidth:srgb?2048:1024,resizeQuality:'high'});const t=tune(new T.Texture(await createImageBitmap(b,o)));if(srgb)t.colorSpace=T.SRGBColorSpace;return t}
  return{
    // загрузить один раз; без файлов карта остаётся прежней
    load:R=>job??=(async()=>{const [c,k,z]=await Promise.all([pic('color.webp',true),pic('kind.webp',false),get('z.gzbin').then(b=>new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())]),{h,D}=shape(z,z0),n=tune(new T.DataTexture(D,h.w,h.h));
      for(const t of[c,k,n])R.initTexture(t);gu.uRelC.value=c;gu.uRelK.value=k;gu.uRelN.value=n;gu.uRelB.value.set(h.x0,h.y1,1/(h.x1-h.x0),1/(h.y1-h.y0));ready=true})().catch(e=>console.warn('Подробная земля не загружена:',e.message)),
    set(v){KEYS.forEach((k,i)=>{mt[i]=ready&&v?v[k]:0})},get ready(){return ready}
  }
}
