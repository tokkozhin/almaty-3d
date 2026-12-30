// Отражения в стекле и воде. Что видно на экране (дома, деревья, горы), берётся из прошлого кадра: луч идёт по его глубине.
// Чего в кадре нет, приближённо заменяет карта высот домов (houseAt в skylight.js), облака — своя маленькая панорама неба (clouds.js).
// Прошлый кадр хранится вместе со своей камерой, поэтому и в движении отражение стоит на месте; кадр покоя рисуется дважды и сходится сам.
import * as T from 'three'
const blank=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);blank.needsUpdate=true
// uMr: x — сила отражений кадра, y — облаков, z — домов из карты высот
export const mirrorUni={uMr:{value:new T.Vector3()},uMrT:{value:blank},uMrM:{value:new T.Matrix4()},uSkyC:{value:blank},uMrS:{value:new T.Vector4()}}
export const MIRROR_GLSL=`uniform vec3 uMr;uniform sampler2D uMrT,uSkyC;uniform mat4 uMrM;uniform vec4 uMrS;   // uMrS: smog over the reflected sky — colour and thickness (smog.js)
float veilAt(float y){return uMrS.w>0.?exp(-uMrS.w/max(y,.04)):1.;}
// облака поверх неба c в направлении v; el — высота над горизонтом
vec3 cloudAt(vec3 c,vec3 v,float el){if(uMr.y<=0.)return c;vec4 q=textureLod(uSkyC,vec2(atan(v.z,v.x)/6.2831853+.5,sqrt(el/1.5707963)),0.);float k=veilAt(v.y);vec3 g=uMrS.rgb*(1.-k);return mix(c,g+(c-g)*q.a+q.rgb*k,uMr.y);}
// xyz — цвет того, что видно по лучу из точки p, w — насколько ему верить
vec4 seenAt(vec3 p,vec3 N,vec3 R){
  if(uMr.x<=0.)return vec4(0.);float w0=(uMrM*vec4(p,1.)).w,t=max(2.5,w0*.004),pt=0.;p+=N*max(.4,w0*.0006);ivec2 S=textureSize(uMrT,0);
  for(int i=0;i<22;i++){
    vec4 q=uMrM*vec4(p+R*t,1.);vec2 u=q.xy/q.w*.5+.5;if(q.w<.5||u.x<=0.||u.y<=0.||u.x>=1.||u.y>=1.)break;
    float d=q.w-texelFetch(uMrT,ivec2(u*vec2(S)),0).a;
    if(d>.2+q.w*.0008&&d<max(3.,(t-pt)*1.4)){
      float a=pt,b=t;for(int j=0;j<4;j++){float m=(a+b)*.5;vec4 k=uMrM*vec4(p+R*m,1.);vec2 e=k.xy/k.w*.5+.5;if(k.w>texelFetch(uMrT,ivec2(e*vec2(S)),0).a+.1)b=m;else a=m;}
      q=uMrM*vec4(p+R*b,1.);u=q.xy/q.w*.5+.5;vec2 e=min(u,1.-u);return vec4(min(textureLod(uMrT,u,0.).rgb,vec3(6.)),smoothstep(0.,.07,min(e.x,e.y))*(1.-smoothstep(300.,600.,b))*uMr.x);
    }
    pt=t;t*=1.28;
  }
  return vec4(0.);
}
`
export function makeMirror(pass,draw){
  let last=null
  const copy=pass({t:{value:null},tD:{value:null},I:{value:new T.Matrix4()}},`uniform sampler2D t,tD;uniform mat4 I;void main(){float z=textureLod(tD,uv0,0.).r;vec4 v=I*vec4(vec3(uv0,z)*2.-1.,1.);vec3 c=texture2D(t,uv0).rgb;if(!(c.r+c.g+c.b<1e4&&c.r+c.g+c.b>=0.))c=vec3(0.);gl_FragColor=vec4(c,z>=1.?6e4:min(-v.z/v.w,6e4));}`)
  return{
    // far — расстояние камеры до середины вида: издалека глубина слишком груба, и отражения кадра гаснут
    put(M,far){const near=1-Math.min(1,Math.max(0,(far-3500)/4500));mirrorUni.uMr.value.set(last?M.k*M.scene*near:0,M.k*M.clouds,M.k*M.scene)},
    keep(cam,pic,depth,w,h){
      const a=w+1>>1,b=h+1>>1;if(!last||last.width!==a||last.height!==b){last?.dispose();last=new T.WebGLRenderTarget(a,b,{type:T.HalfFloatType,depthBuffer:false})}
      copy.uniforms.t.value=pic;copy.uniforms.tD.value=depth;copy.uniforms.I.value.copy(cam.projectionMatrixInverse);draw(copy,last);mirrorUni.uMrT.value=last.texture;mirrorUni.uMrM.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
    },
    rest(){last?.dispose();last=null;mirrorUni.uMrT.value=mirrorUni.uSkyC.value=blank;mirrorUni.uMr.value.set(0,0,0);mirrorUni.uMrS.value.set(0,0,0,0)}
  }
}
