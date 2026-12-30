// Объёмные облака: луч идёт сквозь слой, в каждой точке берётся густота из объёмного шума и свет, дошедший туда от солнца.
// Из той же густоты считается карта теней: облако в небе и его тень на городе — одно и то же облако.
// Шум (128³) рисует видеокарта при первом включении, файлов нет. Высоты — в метрах от нуля карты, вдали слой загибается вместе с Землёй.
import * as T from 'three'
import {mirrorUni} from './mirror.js'
import {SMOG_GLSL,smogUni} from './smog.js'
export const SHADE=30000                  // сторона карты теней, м
const NOISE=128,MAP=768
// карта теней стоит в общих uniform тумана (stage.js). Они копируются на каждый материал, а текстура должна остаться одной
export const shadeRT=new T.WebGLRenderTarget(MAP,MAP,{depthBuffer:false});shadeRT.texture.isRenderTargetTexture=false;shadeRT.texture.clone=()=>shadeRT.texture
const noiseF=`uniform float z;
  vec3 h3(vec3 p,float n){p=mod(p,n);vec3 q=fract(p*vec3(.1031,.1030,.0973));q+=dot(q,q.yxz+33.33);return fract((q.xxy+q.yxx)*q.zyx);}
  float wor(vec3 p,float n){p*=n;vec3 i=floor(p),f=p-i;float d=1.;for(int x=-1;x<2;x++)for(int y=-1;y<2;y++)for(int w=-1;w<2;w++){vec3 o=vec3(x,y,w),r=o+h3(i+o,n)-f;d=min(d,dot(r,r));}return 1.-sqrt(d);}
  float gr(vec3 i,vec3 f,vec3 o,float n){return dot(h3(i+o,n)*2.-1.,f-o);}
  float per(vec3 p,float n){p*=n;vec3 i=floor(p),f=p-i,u=f*f*f*(f*(f*6.-15.)+10.);const vec2 e=vec2(0.,1.);
    return mix(mix(mix(gr(i,f,e.xxx,n),gr(i,f,e.yxx,n),u.x),mix(gr(i,f,e.xyx,n),gr(i,f,e.yyx,n),u.x),u.y),mix(mix(gr(i,f,e.xxy,n),gr(i,f,e.yxy,n),u.x),mix(gr(i,f,e.xyy,n),gr(i,f,e.yyy,n),u.x),u.y),u.z);}
  void main(){vec3 p=vec3(uv0,z);float w4=wor(p,4.),w8=wor(p,8.),w16=wor(p,16.),w32=wor(p,32.),f=per(p,4.)*.55+per(p,8.)*.28+per(p,16.)*.14;
    float base=clamp(f*1.1+.5,0.,1.),w=w4*.625+w8*.25+w16*.125;
    gl_FragColor=vec4(clamp((base-(w-1.))/(2.-w),0.,1.),w8*.625+w16*.25+w32*.125,w16*.65+w32*.35,clamp(f*1.7+.5,0.,1.));}`
// uC1: доля неба, низ слоя, толщина, размер; uC2: рыхлость, вытянутость, сдвиг, —
const FIELD=`uniform highp sampler3D tN;uniform vec4 uC1,uC2;
  float weather(vec2 p){vec2 q=p/uC1.w;float f=textureLod(tN,vec3(q/23000.,.13),0.).a*.62+textureLod(tN,vec3(q/8300.+.37,.61),0.).a*.38;return clamp((f-.80+.66*uC1.x)/.24,0.,1.);}
  // h — высота над низом слоя, м; fine — доля мелких клочьев
  float dens(vec3 p,float h,float fine){
    p.x+=uC2.z;p.z=(p.z+uC2.z*.3)*(1.+uC2.y*2.);vec2 b0=textureLod(tN,vec3(p.x,h*1.6,p.z)/(5200.*uC1.w),0.).gb-.45;float c=weather(p.xz+b0*vec2(650.,-650.)*uC1.w);if(c<=0.)return 0.;
    float y=h/(uC1.z*(.35+.65*c));if(y<=0.||y>=1.)return 0.;
    float prof=smoothstep(0.,.10,y)*(1.-smoothstep(.45,1.,y)),b=textureLod(tN,vec3(p.x,h*1.15,p.z)/(4700.*uC1.w),0.).r*prof,k=.38+.56*c;
    float d=clamp((b-(1.-k))/k,0.,1.);if(d<=0.)return 0.;
    float m=(1.-textureLod(tN,vec3(p.x,h,p.z+h*.3)/(2300.*uC1.w),0.).g)*.62;d=clamp((d-m*(1.-d*.45))/(1.-m),0.,1.);if(d<=0.)return 0.;   // клубы в сотни метров
    if(fine>0.){vec2 g=textureLod(tN,vec3(p.x+h*.25,h,p.z)/(1050.*uC1.w),0.).gb,s=textureLod(tN,vec3(p.x,h-p.x*.2,p.z)/(310.*uC1.w),0.).gb;float e=mix(1.-(g.x*.6+g.y*.15+s.x*.25),g.x*.6+g.y*.4,clamp(y*3.,0.,1.)*.25)*.60*fine;d=clamp((d-e*(1.-d*.6))/(1.-e),0.,1.);}
    return smoothstep(0.,.18,uC1.x)*min(d*4.,1.)*mix(1.,.30,uC2.x);
  }
  const float SIG=.034;`
export function makeClouds(R,pass,draw){
  const grey=new T.Color();let noise=null,low=null,mixed=null,key='',pano=null,seen='';const uC1={value:new T.Vector4()},uC2={value:new T.Vector4()},tN={value:null},sun={value:new T.Vector3(0,1,0)}
  const u={tN,uC1,uC2,uSun:sun,tD:{value:null},I:{value:new T.Matrix4()},M:{value:new T.Matrix4()},uEye:{value:new T.Vector3()},uLit:{value:new T.Color()},uAmb:{value:new T.Color()},uFar:{value:6e4},uOver:{value:0},uSeed:{value:0}}
  const marchF=FIELD+`uniform sampler2D tD;uniform mat4 I,M;uniform vec3 uSun,uEye,uLit,uAmb;uniform float uFar,uOver,uSeed;
    float hg(float c,float g){return(1.-g*g)/pow(max(1.+g*g-2.*g*c,1e-3),1.5);}
    // где луч входит на высоту H над нулём с поправкой на кривизну Земли: меньший и больший корни
    vec2 cut(float y,float vy,float H){float a=(1.-vy*vy)/12742000.,c=y-H,D=vy*vy-4.*a*c;if(D<0.)return vec2(-1.);float q=-.5*(vy+(vy<0.?-1.:1.)*sqrt(D)),r=abs(a)>1e-12?q/a:1e9,s=abs(q)>1e-6?c/q:0.;return vec2(min(r,s),max(r,s));}
    void main(){
#ifdef PANO
      float z=1.,far=1e9,az=(uv0.x-.5)*6.2831853,el=uv0.y*uv0.y*1.5707963;vec3 v=vec3(cos(az)*cos(el),sin(el),sin(az)*cos(el));
#else
      float z=textureLod(tD,uv0,0.).r;vec4 q=I*vec4(vec3(uv0,z<1.?z:.5)*2.-1.,1.);vec3 v=q.xyz/q.w;float far=z<1.?length(v):1e9;v=normalize(mat3(M)*v);
#endif
      float B=uC1.y,H=uC1.z;vec2 lo=cut(uEye.y,v.y,B),hi=cut(uEye.y,v.y,B+H);float a,b;
      if(uEye.y<B){a=lo.y;b=hi.y;}else if(uEye.y>B+H){if(hi.y<=0.||hi.x<0.){gl_FragColor=vec4(0.,0.,0.,1.);return;}a=hi.x;b=lo.x>0.?lo.x:hi.y;}else{a=0.;b=lo.x>0.?lo.x:hi.y;}
      a=max(a,0.);b=min(min(b,a+26000.),far);
      float seen=z<1.?mix(1.,uOver,smoothstep(B-500.,B,uEye.y)):1.;
      if(b<=a||a>150000.||seen<=0.){gl_FragColor=vec4(0.,0.,0.,1.);return;}
      float cg=dot(v,uSun),N=clamp((b-a)/42.,28.,84.),dt=(b-a)/N,t=a+dt*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+uSeed);
      vec3 ph=vec3(mix(hg(cg,.78),hg(cg,-.22),.42),mix(hg(cg,.42),hg(cg,-.12),.42),1.)*vec3(1.,.52,.27);
      vec3 L=vec3(0.);float Tr=1.,wt=0.,wd=0.;
      for(int i=0;i<84;i++){
        if(float(i)>=N||Tr<.015)break;
        vec3 p=uEye+v*t;float h=p.y+t*t*(1.-v.y*v.y)/12742000.-B,d=dens(p,h,1.-smoothstep(14000.,45000.,t)*.8)*smoothstep(150.,1400.,t);
        if(d>.002){
          float tau=0.,s=28.;for(int j=0;j<5;j++){vec3 o=uSun*s;tau+=dens(p+o,h+o.y,j<2?.7:0.)*s*.72;s*=1.95;}   // сколько облака на пути света
          tau*=SIG;float ex=d*SIG*dt,k=1.-exp(-ex),y=clamp(h/H,0.,1.);
          // свет рассеивается много раз: поздние отскоки проникают глубже и идут во все стороны
          vec3 S=uLit*(ph.x*exp(-tau)+ph.y*exp(-tau*.38)+ph.z*exp(-tau*.13))*mix(1.,1.-exp(-d*9.),.35)+uAmb*mix(.42,1.05,sqrt(y));
          L+=S*k*Tr;wt+=k*Tr;wd+=k*Tr*t;Tr*=1.-k;
        }
        t+=dt;
      }
      float air=wt>0.?exp(-wd/wt/uFar):1.;gl_FragColor=vec4(L*air*seen,1.-(1.-Tr)*air*seen);   // дальние облака тонут в воздухе
    }`,march=pass(u,marchF),panoM=pass({...u,uEye:{value:new T.Vector3()}},marchF,{defines:{PANO:1}})
  // тень: сколько солнца проходит сквозь слой в точку его нижней границы
  const shadeM=pass({tN,uC1,uC2,uSun:sun,uAt:{value:new T.Vector2()}},FIELD+`uniform vec3 uSun;uniform vec2 uAt;void main(){vec2 c=uAt+(uv0-.5)*${SHADE.toFixed(1)};float y=max(uSun.y,.06),tau=0.,dh=uC1.z/18.;
    for(int i=0;i<18;i++){float h=(float(i)+.5)*dh;tau+=dens(vec3(c.x+uSun.x/y*h,0.,c.y+uSun.z/y*h),h,.5)*dh/y;}gl_FragColor=vec4(vec3(.06+.94*exp(-tau*SIG*.55)),1.);}`)
  // мелкая картинка облаков на полном кадре: небо и дома не подмешиваются друг к другу через край
  const joinM=pass({t:{value:null},tC:{value:null},tD:{value:null},px:{value:new T.Vector2()},I:u.I,M:u.M,uEye:u.uEye,uC1,...smogUni},SMOG_GLSL+`uniform mat4 I,M;uniform vec3 uEye;uniform vec4 uC1;uniform sampler2D t,tC,tD;uniform vec2 px;void main(){
    vec4 c=texture2D(t,uv0);bool sky=textureLod(tD,uv0,0.).r>=1.;vec4 s=vec4(0.);float k=0.;vec2 g=uv0/px-.5,i=floor(g),f=g-i;
    for(int y=-1;y<3;y++)for(int x=-1;x<3;x++){vec2 o=vec2(x,y),a=(i+o+.5)*px,e=abs(o-f);float w=max(0.,2.-e.x)*max(0.,2.-e.y)*((textureLod(tD,a,0.).r>=1.)==sky?1.:1e-4);s+=texture2D(tC,a)*w;k+=w;}
    s/=k;
    if(uSmog[0].x>0.&&uEye.y<uC1.y){vec4 q=I*vec4(uv0*2.-1.,0.,1.);vec3 v=normalize(mat3(M)*(q.xyz/q.w)),T,S=smogAt(uEye,v,min(v.y>1e-4?(uC1.y-uEye.y)/v.y:2e5,2e5),T);gl_FragColor=vec4(max(S+T*s.rgb+s.a*(c.rgb-S),0.),c.a);return;}   // clouds seen from inside or through the smog
    gl_FragColor=vec4(c.rgb*s.a+s.rgb,c.a);}`)
  function bake(){
    noise=new T.WebGL3DRenderTarget(NOISE,NOISE,NOISE,{depthBuffer:false});const x=noise.texture;x.wrapS=x.wrapT=x.wrapR=T.RepeatWrapping;x.minFilter=x.magFilter=T.LinearFilter;x.generateMipmaps=false
    const m=pass({z:{value:0}},noiseF);for(let i=0;i<NOISE;i++){m.uniforms.z.value=(i+.5)/NOISE;draw(m,noise,i)}m.dispose();tN.value=x}
  const quiet=f=>{const au=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;f();R.shadowMap.needsUpdate=au}
  return{
    // настройки кадра и карта теней. Возвращает восемь чисел для общего uAir: где лежит тень и насколько она сильна
    put(C,solar,at,mirror,air){
      if(!(C.cover>0)){key='';return null}
      uC1.value.set(C.cover,C.height*1000,C.thick*1000,C.size);uC2.value.set(C.soft,C.stretch,C.shift*1000,0);sun.value.copy(solar);u.uLit.value.copy(C.c);{const y=C.amb.r*.21+C.amb.g*.72+C.amb.b*.07;u.uAmb.value.copy(C.amb).lerp(grey.setRGB(y*1.04,y,y*.94),.45)}u.uOver.value=C.over
      if(!noise)quiet(bake)
      const y=Math.max(solar.y,.06),sx=solar.x/y,sz=solar.z/y,B=C.height*1000,q=n=>Math.round(n/1000)*1000,cx=q(at.x+sx*B),cz=q(at.z+sz*B),k=C.shade*Math.min(1,Math.max(0,(solar.y-.01)/.04))
      if(k>0){const id=[...uC1.value.toArray(),...uC2.value.toArray(),...solar.toArray().map(v=>v.toFixed(4)),cx,cz].join();if(id!==key){key=id;shadeM.uniforms.uAt.value.set(cx,cz);quiet(()=>draw(shadeM,shadeRT))}}
      // панорама неба для отражений: с уровня города, заново — когда сменились облака, свет или место
      if(mirror){const ex=Math.round(at.x/400)*400,ez=Math.round(at.z/400)*400,id=[...uC1.value.toArray(),...uC2.value.toArray(),...[...solar.toArray(),...C.c.toArray(),...u.uAmb.value.toArray()].map(v=>v.toFixed(3)),ex,ez].join()
        if(id!==seen){seen=id;pano??=new T.WebGLRenderTarget(640,192,{type:T.HalfFloatType,depthBuffer:false,wrapS:T.RepeatWrapping});panoM.uniforms.uEye.value.set(ex,60,ez);u.uFar.value=1/(air*.45+7e-6);quiet(()=>draw(panoM,pano));mirrorUni.uSkyC.value=pano.texture}}
      return[k,B,1/SHADE,1-C.cover*.45,cx,cz,sx,sz]
    },
    render(cam,main,w,h,air,seed){
      const a=Math.ceil(w/3),b=Math.ceil(h/3);if(!low||low.width!==a||low.height!==b||mixed.width!==w||mixed.height!==h){low?.dispose();mixed?.dispose();const o={type:T.HalfFloatType,depthBuffer:false};low=new T.WebGLRenderTarget(a,b,o);mixed=new T.WebGLRenderTarget(w,h,o)}
      u.tD.value=main.depthTexture;u.I.value.copy(cam.projectionMatrixInverse);u.M.value.copy(cam.matrixWorld);u.uEye.value.setFromMatrixPosition(cam.matrixWorld);u.uFar.value=1/(air*.45+7e-6);u.uSeed.value=seed*.61803399%1
      quiet(()=>{draw(march,low);const j=joinM.uniforms;j.t.value=main.texture;j.tC.value=low.texture;j.tD.value=main.depthTexture;j.px.value.set(1/a,1/b);draw(joinM,mixed)});return mixed
    },
    rest(){noise?.dispose();low?.dispose();mixed?.dispose();pano?.dispose();noise=low=mixed=pano=null;key=seen=''}
  }
}
