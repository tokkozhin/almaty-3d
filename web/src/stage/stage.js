// Сцена для режимов: небо, облака (clouds.js), дымка, затенение углов, ореол и цветокоррекция. Все числа приходят готовыми в env (env.js).
// Когда режимов нет, stage.js не вызывается и карта рисуется прямо на экран, как раньше.
import * as T from 'three'
import {gain} from '../time.js'
import {W,V} from './scatter.js'
import {makeLamps} from './lamps.js'
import {makeClouds,shadeRT} from './clouds.js'
import {SKYLIGHT,heightRT} from './skylight.js'
import {makeMirror} from './mirror.js'
import {SMOG,SMOG_GLSL,smogUni,putSmog} from './smog.js'

// Дымка общая для всех материалов с туманом. Float32Array при копировании uniform остаётся тем же массивом, поэтому хватает одной записи на всю карту.
// air[0]: плотность, 1/высота слоя, начало пути, —; air[1]: направление на солнце по земле (x, z); air[2…6]: цвет у горизонта; air[7…8]: тень облаков — сила, низ слоя, 1/сторона карты, свет за её краем; середина карты, наклон луча солнца; air[9…10]: свет в тени (skylight.js)
const AIR=new Float32Array(44)
for(const s of Object.values(T.ShaderLib))if(s.uniforms?.fogColor)Object.assign(s.uniforms,{uAir:{value:AIR},uCloudT:{value:shadeRT.texture},uTops:{value:heightRT.texture},...smogUni})
T.ShaderChunk.fog_pars_vertex=T.ShaderChunk.fog_pars_vertex.replace('varying float vFogDepth;','varying float vFogDepth;varying vec3 vAir;')
T.ShaderChunk.fog_vertex=T.ShaderChunk.fog_vertex.replace('vFogDepth = - mvPosition.z;','vFogDepth = - mvPosition.z;vAir=mvPosition.xyz*mat3(viewMatrix);')
const RING='vec3 ringAt(float c){float a=acos(clamp(c,-1.,1.))/3.14159265*4.;return a<1.?mix(uAir[2].rgb,uAir[3].rgb,a):a<2.?mix(uAir[3].rgb,uAir[4].rgb,a-1.):a<3.?mix(uAir[4].rgb,uAir[5].rgb,a-2.):mix(uAir[5].rgb,uAir[6].rgb,a-3.);}\n'
const CLOUD='float cloudSun(){vec3 p=cameraPosition+vAir;float sg=smogSun(p);if(uAir[7].x<=0.)return sg;float h=uAir[7].y-p.y;vec2 q=(p.xz+uAir[8].zw*h-uAir[8].xy)*uAir[7].z,e=abs(q);return sg*mix(1.,mix(uAir[7].w,textureLod(uCloudT,q+.5,0.).r,smoothstep(.5,.42,max(e.x,e.y))),uAir[7].x*smoothstep(-300.,200.,h));}\n'
T.ShaderChunk.fog_pars_fragment=T.ShaderChunk.fog_pars_fragment.replace('varying float vFogDepth;','varying float vFogDepth;varying vec3 vAir;uniform vec4 uAir[11];uniform sampler2D uCloudT;\n'+SMOG_GLSL+RING+CLOUD+SKYLIGHT)
// доля солнца, дошедшая сквозь облака: точка сдвигается вдоль луча до низа слоя. Вершины выше облаков остаются на свету
{const a='vDirectionalShadowCoord[ i ] ) : 1.0;',L=T.ShaderChunk.lights_fragment_begin;if(!L.includes(a))throw new Error('three.js изменил код теней: облакам негде добавить свою');T.ShaderChunk.lights_fragment_begin=L.replace(a,a+'\n#ifdef USE_FOG\ndirectLight.color*=cloudSun();\n#endif')}
// толщина дымки вдоль луча: плотность падает с высотой по экспоненте
T.ShaderChunk.fog_fragment=T.ShaderChunk.fog_fragment.replace(/#endif\s*$/,`if(uAir[0].x>0.){
  float l=length(vAir),q=uAir[0].y,dy=vAir.y*q,h=max(cameraPosition.y-uAir[0].w,0.)*q;
  float od=uAir[0].x*max(l-uAir[0].z,0.)*exp(-h)*(abs(dy)>1e-3?(1.-exp(-clamp(dy,-60.,60.)))/dy:1.);
  gl_FragColor.rgb=mix(ringAt(dot(normalize(vAir.xz+1e-5),uAir[1].xz)),gl_FragColor.rgb,exp(-od));
}
if(uSmog[0].x>0.){float l=length(vAir);gl_FragColor.rgb=smogOn(gl_FragColor.rgb,cameraPosition,vAir/max(l,1e-3),l);}
#endif`)

const quadV='varying vec2 uv0;void main(){uv0=uv;gl_Position=vec4(position.xy,0.,1.);}'
const pass=(uniforms,fragmentShader,x={})=>new T.ShaderMaterial({uniforms,fragmentShader:'varying vec2 uv0;\n'+fragmentShader,vertexShader:quadV,depthTest:false,depthWrite:false,...x})
const half=(w,h,o={})=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,depthBuffer:false,...o}),LEVELS=5

export function makeStage(R,scene){
  // ---- небо: рисуется внутри сцены после домов, поэтому края домов на его фоне чистые, а считаются только видимые точки
  const grid=()=>{const t=new T.DataTexture(new Uint16Array(W*V*4),W,V,T.RGBAFormat,T.HalfFloatType);t.minFilter=t.magFilter=T.LinearFilter;return t},A=grid(),B=grid()
  const su={uA:{value:A},uB:{value:B},uK:{value:0},uSun:{value:new T.Vector3(0,1,0)},uDisc:{value:new T.Color()},uSize:{value:.00465},uG:{value:.76},uGain:{value:1},...smogUni}
  const dome=new T.Mesh(new T.SphereGeometry(1,32,20),new T.ShaderMaterial({side:T.BackSide,transparent:true,depthWrite:false,uniforms:su,
    vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position.z=gl_Position.w*.9999999;}',
    fragmentShader:SMOG_GLSL+`varying vec3 dir;uniform sampler2D uA,uB;uniform float uK,uSize,uG,uGain;uniform vec3 uSun,uDisc;
      void main(){
        vec3 v=normalize(dir);float y=max(v.y,0.),el=asin(min(y,1.)),cg=dot(v,uSun);
        vec2 f=normalize(v.xz+1e-6),s=normalize(uSun.xz+1e-6);
        vec2 q=vec2(acos(clamp(dot(f,s),-1.,1.))/3.14159265,sqrt(el/1.5707963));q=(q*vec2(${W-1}.,${V-1}.)+.5)/vec2(${W}.,${V}.);
        float ph=.1193662*(1.-uG*uG)*(1.+cg*cg)/((2.+uG*uG)*pow(max(1.+uG*uG-2.*uG*cg,1e-4),1.5));
        vec3 dust=texture2D(uB,q).rgb,c=(texture2D(uA,q).rgb+dust*ph)*uGain;
        float a=distance(v,uSun),w=max(fwidth(a),uSize*.06);
        c+=uDisc*(1.-smoothstep(uSize-w,uSize+w,a))*smoothstep(-.003,.003,v.y);
        gl_FragColor=vec4(uSmog[0].x>0.?smogOn(c,cameraPosition,v,2e5):c,uK);
      }`}))
  dome.frustumCulled=false;dome.renderOrder=-10;dome.visible=false;scene.add(dome)
  // ---- проходы по готовому кадру
  const lamps=makeLamps(scene);let w=0,h=0,main,ao1,ao2,lit,chain=[];const cam2=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2)),flat=new T.Scene();quad.frustumCulled=false;flat.add(quad)
  const white=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;const black=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);black.needsUpdate=true
  const draw=(m,to,layer=0)=>{quad.material=m;R.setRenderTarget(to,layer);R.render(flat,cam2)}
  const clouds=makeClouds(R,pass,draw),mirror=makeMirror(pass,draw);let cloudy=false
  const P={value:new T.Matrix4()},I={value:new T.Matrix4()},px={value:new T.Vector2()}
  // the place is taken at the centre of the depth texel: half-size passes sample exactly between texels, and depth of one with the place of another drew stripes on flat roofs
  const VIEW='uniform sampler2D tD;uniform mat4 I;vec3 at(vec2 u){vec2 z=vec2(textureSize(tD,0));u=(clamp(floor(u*z),vec2(0.),z-1.)+.5)/z;vec4 p=I*vec4(vec3(u,textureLod(tD,u,0.).r)*2.-1.,1.);return p.xyz/p.w;}\n'
  const aoM=pass({tD:{value:null},P,I,px,uR:{value:8}},VIEW+`uniform mat4 P;uniform vec2 px;uniform float uR;
    void main(){
      if(textureLod(tD,uv0,0.).r>=1.){gl_FragColor=vec4(1.,1e6,0.,1.);return;}
      vec3 o=at(uv0),r=at(uv0+vec2(px.x,0.))-o,l=o-at(uv0-vec2(px.x,0.)),u=at(uv0+vec2(0.,px.y))-o,d=o-at(uv0-vec2(0.,px.y));
      vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(u.z)<abs(d.z)?u:d));
      float s=uR*P[1][1]/-o.z*.5,on=smoothstep(2.,7.,s/px.y);          // дальше, где радиус меньше пары точек, эффекта нет
      s=min(s,.09);float occ=0.,k=0.;vec2 g=mod(gl_FragCoord.xy,4.);float t0=(g.x+g.y*4.)*.3927;
      if(on>0.)for(int i=0;i<12;i++){
        float f=(float(i)+.5)/12.,a=t0+float(i)*2.39996;vec2 q=uv0+vec2(cos(a)*P[0][0]/P[1][1],sin(a))*s*sqrt(f);
        if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)continue;
        vec3 v=at(q)-o;float L=length(v);occ+=max(dot(v,n)/max(L,1e-4)-.12,0.)*(1.-smoothstep(uR*.6,uR*1.5,L));k+=1.;
      }
      gl_FragColor=vec4(1.-clamp(occ/max(k,1.)*2.2,0.,1.)*on,-o.z,0.,1.);
    }`)
  const aoB=pass({t:{value:null},px},`uniform sampler2D t;uniform vec2 px;void main(){float z=texture2D(t,uv0).g,s=0.,k=0.;for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 a=texture2D(t,uv0+(vec2(x,y)+.5)*px).rg;float e=max(0.,1.-abs(a.g-z)/(z*.012+.4))+1e-4;s+=a.r*e;k+=e;}gl_FragColor=vec4(s/k,z,0.,1.);}`)
  const downM=pass({t:{value:null},px:{value:new T.Vector2()},first:{value:0}},`uniform sampler2D t;uniform vec2 px;uniform float first;vec3 s(float x,float y){vec3 c=texture2D(t,uv0+vec2(x,y)*px).rgb;if(!(c.r+c.g+c.b<1e4&&c.r+c.g+c.b>=0.))c=vec3(0.);c=min(c,vec3(24.));return first>.5?c*smoothstep(.8,2.2,max(c.r,max(c.g,c.b))):c;}
    void main(){gl_FragColor=vec4(s(0.,0.)*.25+(s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))*.125+(s(-2.,0.)+s(2.,0.)+s(0.,-2.)+s(0.,2.))*.0625,1.);}`)
  const upM=pass({t:{value:null},px:{value:new T.Vector2()}},'uniform sampler2D t;uniform vec2 px;vec3 s(float x,float y){return texture2D(t,uv0+vec2(x,y)*px).rgb;}void main(){gl_FragColor=vec4((s(0.,0.)*4.+(s(-1.,0.)+s(1.,0.)+s(0.,-1.)+s(0.,1.))*2.+s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.))/16.,1.);}',{blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,transparent:true})
  const outM=pass({t:{value:null},tAo:{value:white},tB:{value:black},tL:{value:black},uLamp:{value:0},uAo:{value:0},uBloom:{value:0},uTone:{value:0},uEv:{value:1},uPunch:{value:0},tE:{value:null},uAuto:{value:new T.Vector2()},uGrade:{value:new T.Vector4(0,1,1,0)},toneMappingExposure:{value:1},tD:{value:null},I,uM:{value:new T.Matrix4()},...smogUni},SMOG_GLSL+VIEW+`uniform mat4 uM;uniform sampler2D t,tAo,tB,tL;uniform float uLamp,uAo,uBloom,uTone,uPunch,uEv;uniform sampler2D tE;uniform vec2 uAuto;uniform vec4 uGrade;
    #include <tonemapping_pars_fragment>
    void main(){
      vec3 c=texture2D(t,uv0).rgb;if(!(c.r+c.g+c.b<1e4&&c.r+c.g+c.b>=0.))c=vec3(0.);   // у вырожденных граней нормали нет и цвет не число
      float ao=texture2D(tAo,uv0).r,clear=1.;vec3 lamp=uLamp>0.?texture2D(tL,uv0).rgb:vec3(0.);if(uSmog[0].x>0.&&(ao*uAo<uAo-.01||lamp.r+lamp.g+lamp.b>.002)&&textureLod(tD,uv0,0.).r<1.){vec3 r=mat3(uM)*at(uv0),t;float l=length(r);smogAt(uM[3].xyz,r/l,l,t);clear=t.g;}   // corners and lamp light far away in smog are hidden with everything else
      float o=mix(1.,ao,uAo*clear);c*=mix(vec3(o),vec3(1.),.25*(1.-o));
      if(uLamp>0.){vec3 a=c*lamp*clear/(1.+dot(c,vec3(1.2)));c+=a/(1.+2.6*dot(a,vec3(.2126,.7152,.0722)));}   // сколько бы ламп ни сошлось, поверхность не белеет; свет фонарей умножает собственный цвет поверхности, горящие окна почти не меняет
      c+=texture2D(tB,uv0).rgb*uBloom;
      c*=mix(vec3(1.),vec3(1.+uGrade.x*.35,1.+uGrade.x*.04,1.-uGrade.x*.35),step(1e-4,abs(uGrade.x)));
      if(uAuto.x>0.){vec2 e=textureLod(tE,vec2(.5),6.).rg;c*=exp2(clamp((log2(uAuto.y)-e.x/max(e.y,1e-3))*uAuto.x,-1.4,1.4));}
      c*=uEv;
      if(uTone>0.){   // AgX: яркие места плавно уходят в белое и не меняют оттенок; сочность возвращает теням глубину
        vec3 f=AgXToneMapping(c*1.6);f=pow(max(f,0.),vec3(1.+.6*uPunch));f=max(mix(vec3(dot(f,vec3(.2126,.7152,.0722))),f,1.+.22*uPunch),0.);
        c=mix(clamp(c,0.,1.),f,uTone);
      }
      c=clamp(c,0.,1.);c=sRGBTransferOETF(vec4(c,1.)).rgb;
      float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,uGrade.z);c=(c-.46)*uGrade.y+.46;
      vec2 e=uv0-.5;c*=1.-uGrade.w*smoothstep(.12,.62,dot(e,e)*1.25);
      gl_FragColor=vec4(c+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.,1.);
    }`)
  // замер яркости: 64×64 точки, дальше их усредняют уменьшенные копии текстуры. Небо весит впятеро меньше города
  const meterM=pass({t:{value:null},tD:{value:null}},`uniform sampler2D t,tD;void main(){vec2 s=vec2(0.);for(int i=0;i<4;i++){vec2 u=uv0+(vec2(float(i&1),float(i>>1))-.5)/128.;vec3 c=texture2D(t,u).rgb;float l=dot(c,vec3(.2126,.7152,.0722));if(!(l<1e4&&l>=0.))continue;
    vec2 e=u-.5;float w=(textureLod(tD,u,0.).r>=1.?.2:1.)*(1.-dot(e,e));s+=vec2(log2(clamp(l,.004,8.))*w,w);}gl_FragColor=vec4(s*.25,0.,1.);}`)
  let eye=null
  function fit(smooth=true,k=1){   // k: share of the canvas size
    // на плотном экране точки вдвое мельче: сглаживания ×2 хватает, а кадр заметно дешевле. Когда кадры складываются (shot.js), края гладкие и без него
    const n=!smooth?0:R.getPixelRatio()>=1.75&&k>.6?2:4;if(main&&main.samples!==n){main.samples=n;main.dispose()}
    const s=R.getDrawingBufferSize(new T.Vector2()).multiplyScalar(k).round();if(s.x===w&&s.y===h)return;w=s.x;h=s.y;for(const t of[main,ao1,ao2,lit,...chain])t?.dispose()
    main=half(w,h,{samples:n,depthBuffer:true,depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType)})
    const a=w+1>>1,b=h+1>>1;ao1=half(a,b);ao2=half(a,b);lit=half(a,b);px.value.set(1/a,1/b);chain=Array.from({length:LEVELS},(_,i)=>half(Math.max(1,w>>i+2),Math.max(1,h>>i+2)))
  }
  let skyOf=null
  function put(env,o){
    const S=env.sky,C=env.clouds,H=env.haze;dome.visible=S.k>0&&!!S.tex
    su.uK.value=S.k;su.uSun.value.copy(o.solar);su.uDisc.value.copy(S.sun);su.uSize.value=.00465*S.size;su.uG.value=S.glow;su.uGain.value=S.gain
    if(S.tex&&S.tex!==skyOf){skyOf=S.tex;for(const [t,d] of[[A,S.tex.A],[B,S.tex.B]]){for(let i=0;i<d.length;i++)t.image.data[i]=T.DataUtils.toHalfFloat(d[i]);t.needsUpdate=true}}
    AIR.set(clouds.put(C,o.solar,o.at,env.mirror.k*env.mirror.clouds>0,H.density)||[0,0,0,1,0,0,0,0],28);cloudy=C.cover>0;mirror.put(cloudy?env.mirror:{...env.mirror,clouds:0},o.far)
    putSmog(env.smog,{solar:o.solar,sea:o.sea,floor:o.floor,start:o.start});const L=env.skylight,b=o.box;AIR.set([L.k,1/b.z,b.w,L.back,b.x,-b.y,0,0],36)
    // при почти параллельной проекции камера стоит в десятках километров: путь по воздуху считается от места, а не от неё
    const u=Math.hypot(o.solar.x,o.solar.z)||1;AIR.set([H.density,1/H.height,o.start,o.base,o.solar.x/u,0,o.solar.z/u,0]);H.ring.forEach((c,i)=>AIR.set([c.r,c.g,c.b,1],8+i*4))
  }
  const api={scale:1,   // less than 1 while the camera moves and frames fall behind (main.js)
    sky:su,put,lamps,get depth(){return main?.depthTexture},   // небо нужно и стеклу домов (facade.js)
    // собрать программы заранее, чтобы первое включение не дало рывка
    async warm(cam){fit();const v=dome.visible;dome.visible=true;R.setRenderTarget(main);const p=R.compileAsync(scene,cam);R.setRenderTarget(null);dome.visible=v;await p},
    // body — чем нарисовать саму сцену: по умолчанию вся карта (life/plate.js рисует готовую картинку и движущееся)
    render(cam,env,to=null,seed=0,body=null){
      const k=to?1:api.scale;fit(!to||env.shot.msaa,k);const lamp=env.lamps.k>0;lamps.show(lamp,h);if(lamp){lamps.before(cam,h/R.getPixelRatio()/k,env.lamps.size,env.lamps.house);lamps.power(env.lamps.k)}R.setRenderTarget(main);body?body():R.render(scene,cam)
      if(lamp){const au=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;lamps.draw(R,cam,main.depthTexture,cam.projectionMatrixInverse,lit,env.lamps.k,env.lamps.size);R.shadowMap.needsUpdate=au}
      const seen=env.ao.k>0;if(seen){P.value.copy(cam.projectionMatrix);I.value.copy(cam.projectionMatrixInverse);aoM.uniforms.tD.value=main.depthTexture;aoM.uniforms.uR.value=env.ao.r;const au=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;draw(aoM,ao1);aoB.uniforms.t.value=ao1.texture;draw(aoB,ao2);R.shadowMap.needsUpdate=au}
      const pic=cloudy?clouds.render(cam,main,w,h,env.haze.density,seed):main
      if(env.mirror.k*env.mirror.scene>0){const au=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;mirror.keep(cam,pic.texture,main.depthTexture,w,h);R.shadowMap.needsUpdate=au}
      if(env.bloom>0){
        let src=pic;for(let i=0;i<LEVELS;i++){downM.uniforms.t.value=src.texture;downM.uniforms.px.value.set(1/src.width,1/src.height);downM.uniforms.first.value=i?0:1;draw(downM,chain[i]);src=chain[i]}
        const ac=R.autoClear;R.autoClear=false;for(let i=LEVELS-1;i>0;i--){upM.uniforms.t.value=chain[i].texture;upM.uniforms.px.value.set(1/chain[i].width,1/chain[i].height);draw(upM,chain[i-1])}R.autoClear=ac
      }
      const auto=env.auto.k>0;if(auto){eye??=half(64,64,{generateMipmaps:true,minFilter:T.LinearMipmapNearestFilter});meterM.uniforms.t.value=pic.texture;meterM.uniforms.tD.value=main.depthTexture;draw(meterM,eye)}
      const u=outM.uniforms,g=env.grade;I.value.copy(cam.projectionMatrixInverse);u.tD.value=main.depthTexture;u.uM.value.copy(cam.matrixWorld);u.tE.value=auto?eye.texture:black;u.uAuto.value.set(env.auto.k,env.auto.key);u.uPunch.value=env.punch;u.t.value=pic.texture;u.tAo.value=seen?ao2.texture:white;u.tB.value=env.bloom>0?chain[0].texture:black;u.tL.value=lamp?lit.texture:black;u.uLamp.value=lamp?1:0;u.uAo.value=env.ao.k;u.uBloom.value=env.bloom*.35;u.uTone.value=env.tone;u.uEv.value=2**gain.ev;u.uGrade.value.set(g.warm,g.contrast,g.sat,g.vignette);draw(outM,to)
    },
    // режимы выключены: убрать небо, выключить дымку, отдать память видеокарты
    rest(){dome.visible=false;lamps.show(false);AIR.fill(0);SMOG.fill(0);clouds.rest();mirror.rest();cloudy=false;for(const t of[main,ao1,ao2,lit,...chain])t?.dispose();main?.depthTexture?.dispose();eye?.dispose();w=h=0;eye=main=ao1=ao2=lit=null;chain=[]}
  }
  return api
}
