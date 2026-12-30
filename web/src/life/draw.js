// Рисование машин и людей: по одному вызову на форму и уровень подробности, место каждого — строка чисел в общем буфере. Тени и пятна фар — один прямоугольник на предмет.
// В карту теней города движение не попадает: она большая и пересчитывается только по делу. Тень машины считается в её прямоугольнике точно по лучу солнца, а под тенью дома гаснет.
import * as T from 'three'
import {carGeometry,carMask,MODELS} from './cars.js'
import {folkGeometry,TALL} from './folk.js'
import {rideGeometry,BIKE} from './bikes.js'
export const LIFE=5   // слой сцены для движущегося: остальная карта может стоять готовой картинкой (plate.js)
const S=12            // чисел на предмет: x y z курс | наклон руль колёса показ | краска тормоз случайное размер
const lin=h=>{const c=new T.Color(h);return`vec3(${c.r.toFixed(4)},${c.g.toFixed(4)},${c.b.toFixed(4)})`},pal=(n,L)=>`const vec3 ${n}[${L.length}]=vec3[${L.length}](${L.map(lin)});\n`
const PAINTS=['#eef0ef','#121417','#5a5f63','#b3b7ba','#1b2d4c','#8f1a1e','#b8aa90','#22372c','#4c1721','#2a62a5','#f0b01a','#48382d','#4b9c46','#2c6eb2','#e6e9e8']
const TOPS=['#23262b','#e9e7e1','#39465a','#7c2b2f','#8b8f94','#c9b48f','#2f5d50','#4f6fa3','#d98f3b','#2b2d31','#a9c0d3','#5b4636','#d9d3c5','#b0475a','#3f4a3a','#e2b9bd'],LOWS=['#22314a','#16181b','#3c4048','#6d6a62','#2b3b57','#a99b82','#4a4440','#101a2c'],SHOES=['#17171a','#e8e8e6','#4a352a','#2a2c30'],HAIRS=['#17120f','#0f0e0e','#2b1d15','#3f2b1e','#6d6a66','#201813'],SKINS=['#d9a57f','#c98f68','#e6b795','#b87c57'],FRAMES=['#1b1d20','#e6e7e6','#2f6fb0','#c23a34','#3f8f6a','#e08a2c','#8f969c','#2b3d5c'],BAGS=['#f2c21a','#1fa7a0','#2c2f33','#e5632d']
const HEAD=`attribute vec4 aP,aQ,aC;attribute vec4 aK;uniform vec3 uCam;uniform float uK;varying vec3 vL,vD,vWN;varying vec4 vM;varying float vA;varying vec3 vTone;
vec2 turn2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(p.x*c-p.y*s,p.x*s+p.y*c);}
vec3 pose(vec3 p){p.xz=turn2(p.xz,aQ.x);p.xy=turn2(p.xy,aP.w);return p;}\n`
// общий свет: небо и земля в отражении — те же огни сцены, поэтому подходит к любому часу и любой теме
const SKY=`vec3 skyIn(vec3 r){
#if NUM_HEMI_LIGHTS>0
  vec3 up=hemisphereLights[0].skyColor*.3183,lo=hemisphereLights[0].groundColor*.10;
#else
  vec3 up=vec3(.6),lo=vec3(.1);
#endif
  vec3 hz=up*1.15;
#ifdef USE_FOG
  if(uAir[0].x>0.)hz=mix(hz,ringAt(dot(normalize(r.xz+1e-5),uAir[1].xz)),.7);
#endif
  float w=.05*sin(r.x*19.)*sin(r.z*17.);   // неровный край отражённой улицы
  return mix(lo,mix(hz,up*.8,smoothstep(.05,.8,r.y)),smoothstep(-.02,.16,r.y+w-.06));}\n`
export function makeDraw(city){
  const {uni,DITHER}=city,mask=carMask(),own={uMask:{value:mask},uNight:{value:0},uLamps:{value:0},uSun3:{value:new T.Vector3(0,0,1)}},shared={uSpin:uni.uSpin,uCam:uni.uCam,uK:uni.uK,uReal:uni.uReal,uHue:uni.uHue,...own}
  const root=new T.Group();root.name='life'
  // ---- краски и свет машин
  const car=new T.MeshLambertMaterial(),man=new T.MeshLambertMaterial()
  car.onBeforeCompile=s=>{Object.assign(s.uniforms,shared)
    s.vertexShader=HEAD+pal('PAINTS',PAINTS)+`uniform float uHue;uniform float uReal;varying vec2 vU;varying float vKind,vStop,vBus;\n`+s.vertexShader.replace('#include <beginnormal_vertex>',`
vec3 q=position,qn=normal;vU=uv;vKind=aK.x;vStop=aC.y;vBus=aC.w;
if(aK.x>.5&&aK.x<2.5){q-=vec3(aK.y,0.,aK.w);q.xz=turn2(q.xz,-aQ.z);qn.xz=turn2(qn.xz,-aQ.z);if(aK.x<1.5){q.y-=aK.z;q.xy=turn2(q.xy,aQ.y);qn.xy=turn2(qn.xy,aQ.y);q.y+=aK.z;}q+=vec3(aK.y,0.,aK.w);}
vL=q;vec3 objectNormal=pose(qn);vWN=normalize(mat3(modelMatrix)*objectNormal);vA=aQ.w;
vec3 paint=PAINTS[int(aC.x+.5)];float lum=dot(paint,vec3(.2126,.7152,.0722));vTone=mix(mix(vec3(.42+.5*sqrt(lum)),mix(vec3(lum),paint,.8)*.72+.2,uHue),paint*(.9+.2*aC.z),uReal);`)
      .replace('#include <begin_vertex>','vec3 transformed=pose(q)+aP.xyz;vD=(modelMatrix*vec4(transformed,1.)).xyz;')
    s.fragmentShader=DITHER+`uniform sampler2D uMask;uniform float uNight,uReal,uHue;varying vec3 vL,vD,vWN,vTone;varying vec4 vM;varying float vA,vKind,vStop,vBus;varying vec2 vU;float gGl,gSh;\n`+s.fragmentShader.replace('#include <lights_lambert_pars_fragment>','#include <lights_lambert_pars_fragment>\n'+SKY)
      .replace('#include <color_fragment>',`if(vA<.999&&dither()>=vA)discard;
vec4 m=texture2D(uMask,vU);bool wheel=vKind>.5&&vKind<2.5;vec3 c=wheel?mix(vec3(.62),vec3(.42,.43,.45),uReal):vTone;
vec3 rub=mix(mix(vec3(.40),vec3(.20),uHue),vec3(.021),uReal),gls=mix(mix(vec3(.36,.37,.38),vec3(.19,.23,.27),uHue),vec3(.017,.021,.024),uReal);
c=mix(c,rub,m.g);c=mix(c,gls,m.r);c=mix(c,vL.x>0.?vec3(.72,.74,.76):mix(vec3(.6),vec3(.42,.02,.018),max(uReal,uHue*.8)),m.b);
if(vKind>2.5)c=rub*.5;gGl=m.r;gSh=(1.-m.g)*(wheel?.35:1.)*(vKind>2.5?0.:1.);
diffuseColor.rgb=c;`)
      .replace('#include <opaque_fragment>',`
{float low=mix(.45,1.,smoothstep(.05,.75,vL.z));if(vKind>.5)low*=.75;outgoingLight*=mix(1.,low,.8);
vec3 n=normalize(vWN),v=normalize(cameraPosition-vD);if(dot(n,v)<0.)n=normalize(n-1.02*dot(n,v)*v);vec3 r=reflect(-v,n);
float f=pow(1.-clamp(dot(n,v),0.,1.),5.),k=mix(.035+.55*f,.07+.8*f,gGl)*gSh*mix(.55,1.,max(uReal,uHue*.4));outgoingLight+=skyIn(r)*k;
#if NUM_DIR_LIGHTS>0
{vec3 L=inverseTransformDirection(directionalLights[0].direction,viewMatrix),h=normalize(L+v);float s=pow(max(dot(n,h),0.),mix(260.,900.,gGl)),lit=clamp(dot(reflectedLight.directDiffuse,vec3(1.))/max(dot(directionalLights[0].color*diffuseColor.rgb*RECIPROCAL_PI*max(dot(n,L),.02),vec3(1.)),1e-4),0.,1.);outgoingLight+=directionalLights[0].color*s*lit*gSh*mix(1.1,2.2,gGl)*mix(.35,1.,uReal);}
#endif
float lamp=smoothstep(.3,.8,m.b)*step(-.5,vStop);outgoingLight+=vBus*gGl*uNight*vec3(1.,.84,.6)*(.16+.3*smoothstep(1.,2.6,vL.z));if(vL.x>0.)outgoingLight+=lamp*uNight*vec3(3.2,3.,2.6);else outgoingLight+=lamp*(uNight*.55+vStop*(1.2+uNight))*vec3(1.6,.05,.03);
}
#include <opaque_fragment>`)}
  // ---- люди: шаг, одежда
  man.onBeforeCompile=s=>{Object.assign(s.uniforms,shared)
    s.vertexShader=HEAD+pal('TOPS',TOPS)+pal('LOWS',LOWS)+pal('SHOES',SHOES)+pal('HAIRS',HAIRS)+pal('SKINS',SKINS)+pal('FRAMES',FRAMES)+pal('BAGS',BAGS)+`const vec2 HIP=vec2(${BIKE.hip.map(v=>v.toFixed(3))}),HUB=vec2(${BIKE.hub.map(v=>v.toFixed(3))});varying float vGlow;uniform float uHue,uReal;float hsh(float k){return fract(sin(aC.z*91.7+k*37.3)*4375.85);}\n`+s.vertexShader.replace('#include <beginnormal_vertex>',`
vec3 q=position,qn=normal;float g=aQ.y,ph=aQ.z,sw=sin(ph)*aK.z;vL=q;
if(aK.y>.5&&aK.y<1.5){float a=.4*sw*g,b=g*(.1+.62*max(0.,cos(ph)*aK.z))*smoothstep(.58,.42,q.z);q.z-=.5;q.xz=turn2(q.xz,-b);qn.xz=turn2(qn.xz,-b);q.z+=.5-.92;q.xz=turn2(q.xz,a);qn.xz=turn2(qn.xz,a);q.z+=.92;}
else if(aK.y>1.5&&aK.y<2.5){float a=-.34*sw*g+.03,b=(.14+.24*g)*smoothstep(1.2,1.04,q.z);q.z-=1.12;q.xz=turn2(q.xz,b);qn.xz=turn2(qn.xz,b);q.z+=1.12-1.42;q.xz=turn2(q.xz,a);qn.xz=turn2(qn.xz,a);q.z+=1.42;}
else if(aK.y>2.5&&aK.y<3.5){float h=smoothstep(.95,.5,q.z);q.x*=1.+h*g*.75*abs(sin(ph));q.x+=h*g*.03;}
else if(aK.y>3.5&&aK.y<4.5){   // нога на педали: бедро и голень сгибаются в колене, ступня ровная; на стоянке одна нога на земле
  float s=aK.z,o=(1.-g)*step(s,0.);vec2 P=HUB+.165*vec2(cos(ph),-sin(ph))*s+vec2(-.05,.1),A=mix(P,vec2(-.12,.08),o),d=A-HIP;float l=min(length(d),.838),h=sqrt(max(.42*.42-l*l*.25,0.));d=normalize(d);A=HIP+d*l;vec2 K=HIP+d*l*.5+vec2(-d.y,d.x)*h;
  vec2 u=normalize(K-HIP),w=normalize(A-K);float a=atan(u.x,-u.y),b=atan(w.x,-w.y);vec2 r=vec2(q.x,q.z);
  #define SWING(v,t) vec2(v.x*cos(t)-v.y*sin(t),v.x*sin(t)+v.y*cos(t))
  vec2 t1=r-vec2(0.,.92),t2=r-vec2(0.,.5);t1=SWING(t1,a)+HIP;t2=SWING(t2,b)+K;float f=smoothstep(.12,.08,r.y),k=smoothstep(.45,.55,r.y);t2=mix(t2,r-vec2(0.,.08)+A,f);q.xz=mix(t2,t1,k);q.y+=s*(.02+.07*o)*(1.-k);
  vec2 n0=qn.xz,n1=SWING(n0,a),n2=SWING(n0,b);qn.xz=mix(mix(n2,n0,f),n1,k);}
else if(aK.y>4.5&&aK.y<5.5){vec2 c=vec2(aK.w,aK.z);q.xz=turn2(q.xz-c,-aC.x)+c;qn.xz=turn2(qn.xz,-aC.x);}
else if(aK.y>6.5){q.xz=turn2(q.xz-HUB,-ph)+HUB;qn.xz=turn2(qn.xz,-ph);}
if(aK.y<3.5){if(aK.y<.5||aK.y>1.5)q.x+=(q.z-.9)*.05*g;q.z-=.022*g*(.5-.5*cos(2.*ph));}
q*=aC.w;{float c=cos(aC.y),s=sin(aC.y);q.yz=vec2(q.y*c-q.z*s,q.y*s+q.z*c);qn.yz=vec2(qn.y*c-qn.z*s,qn.y*s+qn.z*c);}vGlow=abs(aK.x-8.)<.5?(q.x>0.?1.:-1.):0.;
vec3 objectNormal=pose(qn);vWN=normalize(mat3(modelMatrix)*objectNormal);vA=aQ.w;
vec3 cl=aK.x<.5?SKINS[int(hsh(1.)*3.99)]:aK.x<1.5?TOPS[int(hsh(2.)*15.99)]:aK.x<2.5?LOWS[int(hsh(3.)*7.99)]:aK.x<3.5?SHOES[int(hsh(4.)*3.99)]:aK.x<4.5?HAIRS[int(hsh(5.)*5.99)]:aK.x<5.5?FRAMES[int(hsh(6.)*7.99)]:aK.x<6.5?vec3(.025):aK.x<7.5?vec3(.42,.43,.45):aK.x<8.5?(position.x>0.?vec3(.75):vec3(.42,.02,.018)):BAGS[int(hsh(7.)*3.99)];
float lum=dot(cl,vec3(.2126,.7152,.0722));vTone=mix(mix(vec3(.36+.5*sqrt(lum)),mix(vec3(lum),cl,.8)*.75+.15,uHue),cl,uReal);`)
      .replace('#include <begin_vertex>','vec3 transformed=pose(q)+aP.xyz;vD=(modelMatrix*vec4(transformed,1.)).xyz;')
    s.fragmentShader=DITHER+`varying vec3 vL,vD,vWN,vTone;varying vec4 vM;varying float vA,vGlow;uniform float uLamps;\n`+s.fragmentShader.replace('#include <color_fragment>','if(vA<.999&&dither()>=vA)discard;diffuseColor.rgb=vTone;').replace('#include <opaque_fragment>','outgoingLight*=mix(.62,1.,smoothstep(0.,1.1,vL.z));{vec3 v=normalize(cameraPosition-vD);outgoingLight*=1.+.25*pow(1.-clamp(dot(normalize(vWN),v),0.,1.),3.);outgoingLight+=uLamps*(vGlow>.5?vec3(3.2,3.,2.6):vGlow<-.5?vec3(1.6,.05,.03):vec3(0.));}\n#include <opaque_fragment>')}
  // ---- тени и свет фар на земле. aC: половина длины, половина ширины, высота, сдвиг середины; ширина < 0 — человек (длиннее .5 — на колёсах)
  const pool=new T.MeshLambertMaterial({blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.ZeroFactor,blendDstAlpha:T.OneFactor,depthWrite:false,side:T.DoubleSide})
  pool.onBeforeCompile=s=>{Object.assign(s.uniforms,shared)
    s.vertexShader=`attribute vec4 aP,aQ,aC;uniform vec3 uSun3;uniform float uNight;varying vec2 vG;flat varying vec4 vB;flat varying vec4 vS;varying float vA;\n`+s.vertexShader.replace('#include <beginnormal_vertex>',`vec3 objectNormal=vec3(0.,0.,1.);float c=cos(aP.w),n=sin(aP.w);
vec2 d=vec2(uSun3.x*c+uSun3.y*n,-uSun3.x*n+uSun3.y*c);bool man=aC.y<0.;float hw=abs(aC.y),L=min(1./max(uSun3.z,.02),7.)*step(.01,uSun3.z);vec2 off=-d*L*aC.z;vec2 lo=vec2(aC.w-aC.x,-hw),hi=vec2(aC.w+aC.x,hw);
float pd=man?.25:.45;vec2 A=min(lo,lo+off)-pd,B=max(hi,hi+off)+pd;float beam=man?0.:uNight*aQ.y;if(beam>.01){B.x=max(B.x,hi.x+19.);A.y=min(A.y,-4.2);B.y=max(B.y,4.2);A.x=min(A.x,lo.x-2.6);}
vG=mix(A,B,position.xy+.5);vB=vec4(aC.x,aC.y,aC.z,aC.w);vS=vec4(off,beam,aQ.z);vA=aQ.w;`)
      .replace('#include <begin_vertex>','vec3 transformed=vec3(vG.x*c-vG.y*n,vG.x*n+vG.y*c,vG.x*tan(aQ.x)+.03)+aP.xyz;')
      // в глубине тень чуть ближе к камере: бордюр и лёгкий наклон земли её не прячут; пятно фар длиннее, ему запас больше
      .replace('#include <project_vertex>',`#include <project_vertex>
{vec4 e=projectionMatrix*(mvPosition-vec4(normalize(mvPosition.xyz)*(isOrthographic?0.:min(beam>.01?1.2:.35,-mvPosition.z*.2)),0.));gl_Position.z=e.z/e.w*gl_Position.w;}`)
    s.fragmentShader=`varying vec2 vG;flat varying vec4 vB,vS;varying float vA;\n`+s.fragmentShader.replace('#include <opaque_fragment>',`
vec2 g=vG-vec2(vB.w,0.);float sh=0.,ao=0.;vec3 glow=vec3(0.);
if(vB.y<0.){g.x-=clamp(g.x,-max(vB.x-.2,0.),max(vB.x-.2,0.));vec2 e=vS.xy;float t=clamp(dot(g,e)/max(dot(e,e),1e-4),0.,1.);sh=smoothstep(.2+.05*t,.1-.04*t,length(g-e*t))*step(1e-4,dot(e,e));ao=.5*smoothstep(.42,.05,length(g*vec2(.9,1.2)));}
else{vec2 h=vB.xy;float r=min(.32,h.y*.4);bool box=vB.z>2.2;
  for(int i=0;i<10;i++){float t=(float(i)+.6)/10.;vec2 b=box||t<.62?h:h*vec2(.5,.86);vec2 q=abs(g-vS.xy*t-(t<.62||box?vec2(0.):vec2(-h.x*.08,0.)))-b+r;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-r,w=max(.05+.12*t*min(length(vS.xy)*.5,1.),length(vS.xy)*.045);sh=max(sh,smoothstep(w,-w,d));}
  sh*=step(1e-4,dot(vS.xy,vS.xy));vec2 q=abs(g)-h+r;float d=length(max(q,0.))+min(max(q.x,q.y),0.)-r;ao=.78*smoothstep(.38,-.3,d);
  if(vS.z>.01){float x=g.x-h.x;if(x>-.2){float w=.55+x*.16,l=0.;for(int k=0;k<2;k++){float y=g.y+(k==0?-1.:1.)*h.y*.68;l+=exp(-y*y/(w*w));}glow+=vec3(1.,.95,.84)*.09*l*smoothstep(0.,2.5,x)*exp(-x*.13)*smoothstep(18.5,9.,x);}
    glow*=smoothstep(4.2,2.4,abs(g.y));float bx=-h.x-g.x;if(bx>-.5)glow+=vec3(1.,.05,.03)*(.03+.05*vS.w)*smoothstep(-.5,.5,bx)*exp(-max(bx,0.)*1.5)*exp(-g.y*g.y/(h.y*h.y*.7))*smoothstep(2.5,1.4,bx);glow*=vS.z;}}
float Dl=dot(reflectedLight.directDiffuse,vec3(.333)),Al=dot(reflectedLight.indirectDiffuse,vec3(.333)),k=(Al*(1.-ao)+Dl*(1.-sh)*(1.-ao*.8))/max(Al+Dl,1e-4);
k=mix(1.,k,vA);outgoingLight=glow*vA;
#ifdef USE_FOG
{float fade=exp(-uAir[0].x*max(length(vAir)-uAir[0].z,0.)*.7);if(uSmog[0].x>0.){vec3 t;float l=length(vAir);smogAt(cameraPosition,vAir/max(l,1e-3),l,t);fade*=t.g;}k=mix(1.,k,fade);}
#endif
diffuseColor.a=1.-linearToOutputTexel(vec4(vec3(k),1.)).r;
gl_FragColor=vec4(outgoingLight,diffuseColor.a);`).replace('#include <fog_fragment>','').replace('#include <tonemapping_fragment>','')}
  // ---- наборы сеток: стоящее (в общей картинке) и движущееся (слой LIFE)
  const shapes={car:carGeometry(),man:folkGeometry(),ride:rideGeometry()},flat=new T.PlaneGeometry(1,1),tris=[]
  function bucket(geo,mat,order,layer){
    let a=new Float32Array(S*64),b=new T.InstancedInterleavedBuffer(a,S).setUsage(T.DynamicDrawUsage);const g=new T.InstancedBufferGeometry();for(const k in geo.attributes)g.setAttribute(k,geo.attributes[k]);g.setIndex(geo.index)
    const bind=()=>['aP','aQ','aC'].forEach((k,i)=>g.setAttribute(k,new T.InterleavedBufferAttribute(b,4,i*4)));bind()
    const m=new T.Mesh(g,mat);m.frustumCulled=false;m.renderOrder=order;m.receiveShadow=true;m.visible=false;m.layers.set(layer);root.add(m)
    return{m,n:0,tris:geo.index.count/3,put(...v){if(this.n*S+S>a.length){const o=a;a=new Float32Array(o.length*2);a.set(o);g.dispose();b=new T.InstancedInterleavedBuffer(a,S).setUsage(T.DynamicDrawUsage);bind()}a.set(v,this.n++*S)},
      end(){g.instanceCount=this.n;m.visible=this.n>0;if(this.n){b.clearUpdateRanges();b.addUpdateRange(0,this.n*S);b.needsUpdate=true}}}
  }
  function set(layer){
    const cars=shapes.car.map(L=>L.map(g=>bucket(g,car,3,layer))),men=layer===LIFE?shapes.man.map(L=>L.map(g=>bucket(g,man,3,layer))):[],rides=layer===LIFE?shapes.ride.map(L=>L.map(g=>bucket(g,man,3,layer))):[],pools=bucket(flat,pool,2,layer),all=[...cars.flat(),...men.flat(),...rides.flat(),pools]
    return{all,begin(){for(const b of all)b.n=0},end(){for(const b of all)b.end()},
      // px — размер на экране, точек. x, y — от начала root
      car(type,x,y,z,yaw,pitch,steer,spin,fade,color,stop,seed,px,on){const m=MODELS[type];cars[type][px>230?0:px>60?1:2].put(x,y,z,yaw,pitch,steer,spin,fade,color,on?stop:-1,seed,type===5&&on?1:0);if(px>14)pools.put(x,y,z,yaw,pitch,on,stop,fade,m.L/2,m.W/2,m.H*.96,m.nose-m.L/2)},
      man(kind,x,y,z,yaw,gait,phase,fade,seed,size,px){men[kind][px>130?0:px>38?1:2].put(x,y,z,yaw,0,gait,phase,fade,0,0,seed,size);if(px>9)pools.put(x,y,z,yaw,0,0,0,fade,.17,-.2,TALL*size,0)},
      ride(kind,x,y,z,yaw,pitch,gait,phase,fade,spin,roll,seed,size,px){rides[kind][px>140?0:px>45?1:2].put(x,y,z,yaw,pitch,gait,phase,fade,spin,roll,seed,size);if(px>9)pools.put(x,y,z,yaw,pitch,0,0,fade,kind>2?.58:.85,-.2,1.5*size,0)}}
  }
  const still=set(0),moving=set(LIFE)
  return{root,still,moving,night:own.uNight,lamps:own.uLamps,sun:own.uSun3,materials:[car,man,pool],stats(){let n=0,t=0,c=0;for(const b of[...still.all,...moving.all])if(b.n){c++;n+=b.n;t+=b.n*b.tris}return{вызовов:c,предметов:n,треугольников:Math.round(t)}}}
}
