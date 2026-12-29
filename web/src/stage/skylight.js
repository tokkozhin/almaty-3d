// Свет в тени: сколько неба видно из точки между домами и сколько света возвращают стены, на которые светит солнце.
// Источник — карта высот домов вокруг вида (city.js: shade). Код встроен в общий рассеянный свет three.js, поэтому действует на дома, землю и деревья сразу.
import * as T from 'three'
// r — высота дома над землёй / 51 м, g — есть ли дом, b — высота крыши от нуля карты × g: уменьшенные копии остаются верными средними
export const heightRT=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter})
heightRT.texture.isRenderTargetTexture=false;heightRT.texture.clone=()=>heightRT.texture   // общая текстура не должна размножаться по материалам
// uAir[9]: сила, 1/сторона карты, размер точки карты, сила отсветов; uAir[10].xy — середина карты
export const SKYLIGHT=`uniform sampler2D uTops;
// дом на пути луча r из точки p, 0…1; начало луча отодвинуто, чтобы дом не отражал сам себя
float houseAt(vec3 p,vec3 r){
  if(uAir[9].y<=0.)return 0.;float hit=0.,t=7.;for(int i=0;i<9;i++){vec3 s=p+r*t;vec2 c=(s.xz-uAir[10].xy)*uAir[9].y;if(max(abs(c.x),abs(c.y))>.49)break;vec3 h=textureLod(uTops,vec2(c.x,-c.y)+.5,log2(max(t*.06/uAir[9].z,1.))).rgb;
    hit=max(hit,smoothstep(.25,.75,h.g)*smoothstep(0.,1.+t*.05,h.b/max(h.g,.02)-s.y));t*=1.5;}
  return hit*(1.-smoothstep(5.,12.,uAir[9].z));
}
// xyz — отражённый стенами свет, w — видимая доля неба
vec4 skyLight(vec3 N,vec3 sunDir,vec3 sunCol,vec3 sky){
  vec3 p=cameraPosition+vAir;vec2 c=(p.xz-uAir[10].xy)*uAir[9].y,e=abs(c);float on=smoothstep(.5,.44,max(e.x,e.y))*(1.-smoothstep(5.,12.,uAir[9].z));if(on<=0.)return vec4(0.,0.,0.,1.);
  float seen=0.,all=0.;vec3 back=vec3(0.);vec2 s=normalize(sunDir.xz+1e-5);float low=length(sunDir.xz);
  for(int i=0;i<6;i++){
    float a=float(i)*1.0471976+.35;vec2 d=vec2(cos(a),sin(a));float w=max(dot(N.xz,d)+max(N.y,0.)*.75+.12,0.);if(w<=0.)continue;
    float hide=0.,r=5.;
    for(int j=0;j<3;j++){   // три расстояния: 5, 17, 58 м; чем дальше, тем крупнее точка карты
      float t=max(r*.42,uAir[9].z);vec2 q=c+(N.xz*t*1.1+d*(r+uAir[9].z))*uAir[9].y;vec3 h=textureLod(uTops,vec2(q.x,-q.y)+.5,log2(t/uAir[9].z)).rgb;
      float up=h.b/max(h.g,.02)-p.y-1.2;if(up>0.){float g=up/(r+uAir[9].z);hide=max(hide,smoothstep(.05,.7,h.g)*g*g/(1.+g*g));}
      r*=3.4;
    }
    seen+=w*(1.-hide);all+=w;
    back+=w*hide*(sunCol*max(dot(s,-d),0.)*low*.5+sky*.42)*vec3(.40,.36,.31);   // стена напротив: солнце на ней и её доля неба
  }
  all=max(all,1e-3);return vec4(back/all*uAir[9].w,mix(1.,seen/all,on*uAir[9].x))*vec4(vec3(on*uAir[9].x),1.);
}
`
const at='#if defined( RE_IndirectDiffuse )',M=T.ShaderChunk.lights_fragment_maps
if(!M.includes(at))throw new Error('three.js изменил код рассеянного света: свету в тени негде встроиться')
T.ShaderChunk.lights_fragment_maps=M.replace(at,`#if defined( RE_IndirectDiffuse ) && defined( USE_FOG ) && NUM_DIR_LIGHTS > 0
if(uAir[9].x>0.){vec4 sl=skyLight(normalize((vec4(geometryNormal,0.)*viewMatrix).xyz),normalize((vec4(directionalLights[0].direction,0.)*viewMatrix).xyz),directionalLights[0].color*cloudSun(),irradiance);irradiance=irradiance*sl.w+sl.xyz;}
#endif
`+at)
