// Ночной свет фонарей: ложится на готовый кадр по его глубине, поэтому освещает землю, кроны, стены и мебель сразу. Геометрия и материалы о нём не знают.
// Места фонарей отдают клетки (cellbuild.js: site-фонари и light() из extra): [x, y, z лампы, радиус, r, g, b, размер самой лампы, 0 — не видна, меньше нуля — видна и вне подробных клеток] в метрах карты.
import * as T from 'three'
import {IN_SITE} from '../city.js'
import {TINT} from '../streetlights.js'
import {HOUSE} from '../nightlights.js'
import {SMOG_GLSL,smogUni} from './smog.js'
export const STRIDE=8
const DIM='1.3'   // как быстро тускнеет лампа меньше точки экрана: 1 — город вдали сливается в пятно, 2 — почти гаснет
const NEAR=.8,FAR=1.6,MAX=6000   // м/пиксель: до NEAR фонари освещают землю и стены в полную силу, после FAR видны только огоньки. Мерить метрами до камеры нельзя: при слабой перспективе она и вблизи стоит в километрах
export function makeLamps(scene){
  const cells=new Map(),a=new Float32Array(MAX*4),c=new Float32Array(MAX*3),A=new T.InstancedBufferAttribute(a,4).setUsage(T.DynamicDrawUsage),C=new T.InstancedBufferAttribute(c,3).setUsage(T.DynamicDrawUsage)
  const ball=new T.IcosahedronGeometry(1.26,1),g=new T.InstancedBufferGeometry();g.setAttribute('position',ball.attributes.position);g.setAttribute('aL',A);g.setAttribute('aC',C);g.instanceCount=0
  const uni={tD:{value:null},I:{value:new T.Matrix4()},uK:{value:1},uR:{value:1},uPx:{value:new T.Vector2()}}
  const m=new T.ShaderMaterial({uniforms:uni,side:T.BackSide,depthTest:false,depthWrite:false,transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,
    vertexShader:'attribute vec4 aL;attribute vec3 aC;uniform float uR;flat varying vec4 vL;flat varying vec3 vC;void main(){vL=vec4(aL.xyz,aL.w*uR);vC=aC;gl_Position=projectionMatrix*viewMatrix*vec4(aL.xyz+position*vL.w,1.);}',
    fragmentShader:`uniform sampler2D tD;uniform mat4 I;uniform vec2 uPx;uniform float uK;flat varying vec4 vL;flat varying vec3 vC;
      vec3 at(vec2 u){vec4 p=I*vec4(vec3(u,textureLod(tD,u,0.).r)*2.-1.,1.);return p.xyz/p.w;}
      void main(){vec2 u=gl_FragCoord.xy*uPx;if(textureLod(tD,u,0.).r>=1.)discard;vec3 p=at(u),d=vL.xyz-p;float l=length(d);if(l>vL.w)discard;
        vec3 r=at(u+vec2(uPx.x,0.))-p,s=p-at(u-vec2(uPx.x,0.)),t=at(u+vec2(0.,uPx.y))-p,b=p-at(u-vec2(0.,uPx.y));
        vec3 n=normalize(cross(dot(r,r)<dot(s,s)?r:s,dot(t,t)<dot(b,b)?t:b));float q=1.-l*l/(vL.w*vL.w);
        if(max(max(dot(r,r),dot(s,s)),max(dot(t,t),dot(b,b)))>1e6)q*=.12;   // край на фоне неба: цвет точки смешан с небом, полный свет дал бы искры
        q*=1.-smoothstep(.5,2.5,p.y-vL.y)*smoothstep(.3,.8,n.y);   // лампа ниже крыши её не освещает: теней у фонарей нет
        gl_FragColor=vec4(vC*uK*q*q*(.25+.75*max(dot(n,d/l),0.))/(1.+l*l*.022),1.);}`})
  const mesh=new T.Mesh(g,m);mesh.frustumCulled=false;const only=new T.Scene();only.add(mesh)
  // сами лампы: точки в общей сцене, их закрывают дома и кроны. Два набора с общим видом: фонари клеток (вместе со штучными огнями) и огни всего города.
  // Какой из них горит, решает маска клеток uSite: пока клетка проявляется, один плавно сменяет другой.
  // Лампа меньше точки экрана тускнеет (DIM), поэтому сошедшиеся вдали огни не сливаются в пятно, а у горизонта, где огни стоят теснее, — ещё и по наклону взгляда
  const site={uZones:{value:0},uSite:{value:null}},size={value:1}
  const points=(data,far)=>{
    const o=new T.Points(new T.BufferGeometry(),new T.ShaderMaterial({uniforms:{uK:uni.uK,uH:size,...site,...smogUni},transparent:true,depthWrite:false,blending:T.AdditiveBlending,
      vertexShader:IN_SITE+SMOG_GLSL+data+`uniform float uH;varying vec3 vC;void main(){lamp();float q=siteAt(vec2(position.x,-position.z)).y;if(w<0.){w=-w;q=1.;}vC*=${far?'1.-q':'q'};
        gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);float s=.62*w*projectionMatrix[1][1]*uH/gl_Position.w,l=min(1.,s/1.6);gl_PointSize=clamp(s,1.6,60.);vC*=pow(l,${DIM})*mix(clamp(normalize(cameraPosition-position).y*2.,.06,1.),1.,l);if(uSmog[0].x>0.){vec3 r=position-cameraPosition,t;float L=length(r);smogAt(cameraPosition,r/L,L,t);vC*=t;}if(dot(vC,vC)<1e-9)gl_Position=vec4(2.,2.,2.,1.);}`,
      fragmentShader:'varying vec3 vC;uniform float uK;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vC*min(uK,9.)*(1.-smoothstep(.35,1.,d)),1.);}'}))
    o.frustumCulled=false;o.visible=false;o.renderOrder=5;scene.add(o);return o
  }
  const rgb=c=>`vec3(${c.map(v=>(v*9).toFixed(2))})`
  const dots=points('attribute vec3 aC;attribute float aW;float w;\n#define lamp() vC=aC;w=aW\n',false),pg=dots.geometry
  const town=points(`attribute float aW;float w;\n#define lamp() vC=(aW>1.5?${rgb(TINT.sodium)}*(1.+.6*(aW-2.)):mix(${rgb(TINT.street)},${rgb(TINT.road)},aW))*(.55+.8*fract(sin(dot(floor(position.xz),vec2(12.99,78.23)))*43758.5));w=1.\n`,true)
  let ask=null,wake=null   // огни города считаются в фоне, когда ночь включили первый раз
  const light=async()=>{
    const f=ask;ask=null
    try{const b=new T.InterleavedBuffer(await f(),4);town.geometry.setAttribute('position',new T.InterleavedBufferAttribute(b,3,0));town.geometry.setAttribute('aW',new T.InterleavedBufferAttribute(b,1,3));town.userData.ready=true;wake()}
    catch(e){console.warn('огни города не построились',e)}
  }
  let list=new Float32Array(0),stale=false,house=1
  const seen=new T.Matrix4(),view=new T.Matrix4(),frustum=new T.Frustum(),ball3=new T.Sphere()
  function gather(){   // все фонари загруженных клеток подряд
    let n=0;for(const d of cells.values())n+=d.length
    list=new Float32Array(n);n=0;for(const d of cells.values()){list.set(d,n);n+=d.length}
    for(let i=0;i<list.length;i+=STRIDE)if(list[i+7]>=HOUSE){list[i+7]=house>0?list[i+7]-HOUSE:0;for(let q=4;q<7;q++)list[i+q]*=house}
    const p=[],k=[],w=[];for(let i=0;i<list.length;i+=STRIDE)if(list[i+7]){p.push(list[i],list[i+2],-list[i+1]);k.push(list[i+4]*9,list[i+5]*9,list[i+6]*9);w.push(list[i+7])}
    pg.dispose();pg.setAttribute('position',new T.Float32BufferAttribute(p,3));pg.setAttribute('aC',new T.Float32BufferAttribute(k,3));pg.setAttribute('aW',new T.Float32BufferAttribute(w,1))
  }
  return{
    set(key,data){if(data?.length)cells.set(key,data);else if(!cells.delete(key))return;stale=true},
    town(u,get,kick){site.uZones=u.uZones;site.uSite=u.uSite;for(const o of[dots,town])Object.assign(o.material.uniforms,site);ask=get;wake=kick},
    show(on,h=1){size.value=h*.5;dots.visible=on;town.visible=on&&!!town.userData.ready;if(on&&ask)light()},
    before(cam,h,grow=1,own=1){   // какие фонари освещают кадр: заново, когда клетки сменились или камера двинулась. h — высота кадра в точках страницы
      if(own!==house){house=own;stale=true}
      cam.updateMatrixWorld();view.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);if(!stale&&view.equals(seen))return
      if(stale)gather();stale=false;seen.copy(view);frustum.setFromProjectionMatrix(view)
      const e=view.elements,k=2/(cam.projectionMatrix.elements[5]*h),near=[]
      for(let i=0;i<list.length;i+=STRIDE){
        const x=list[i],y=list[i+2],z=-list[i+1],m=(e[3]*x+e[7]*y+e[11]*z+e[15])*k;if(m>FAR*Math.max(1,list[i+3]/20))continue
        ball3.center.set(x,y,z);ball3.radius=list[i+3]*grow;if(frustum.intersectsSphere(ball3))near.push([list[i+3]/Math.max(m,.01),i,m])
      }
      if(near.length>MAX)near.sort((p,q)=>q[0]-p[0]).length=MAX   // не поместились — уходят самые мелкие на экране
      near.forEach(([,i,m],n)=>{const f=1-T.MathUtils.smoothstep(m/Math.max(1,list[i+3]/20),NEAR,FAR);a.set([list[i],list[i+2],-list[i+1],list[i+3]],n*4);c.set([list[i+4]*f,list[i+5]*f,list[i+6]*f],n*3)});g.instanceCount=near.length;A.needsUpdate=C.needsUpdate=true
    },
    draw(R,cam,depth,inv,to,k,size){uni.tD.value=depth;uni.I.value.copy(cam.matrixWorld).multiply(inv);uni.uK.value=k;uni.uR.value=size;uni.uPx.value.set(1/to.width,1/to.height);R.setRenderTarget(to);R.setClearColor(0,0);R.clear();R.render(only,cam)},
    power(k){uni.uK.value=k},get n(){return g.instanceCount}
  }
}
