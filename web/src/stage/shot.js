// Накопление снимка: каждый кадр чуть сдвинуты сетка точек (гладкие края), место солнца на его диске (мягкие тени) и точка на объективе (глубина резкости).
// Кадры складываются в одну текстуру, на экран идёт среднее. Камера и солнце после каждого кадра возвращаются на место.
import * as T from 'three'
// N точек ровно заполняют круг (спираль подсолнуха); порядок перемешан, поэтому и начало съёмки похоже на итог, а солнце и объектив не связаны друг с другом
const gcd=(a,b)=>b?gcd(b,a%b):a,stride=(N,q)=>{let s=Math.max(1,Math.round(N*q));while(gcd(s,N)>1)s++;return s}
const disc=(i,N,q)=>{const j=i*stride(N,q)%N,r=Math.sqrt((j+.5)/N),t=j*2.399963;return[r*Math.cos(t),r*Math.sin(t)]}
export const offsets=(i,N)=>({px:[(.5+(i+1)*.7548777)%1-.5,(.5+(i+1)*.5698403)%1-.5],sun:disc(i,N,.618),lens:disc(i,N,.382)})
// pair — проходы идут зеркальными парами: сдвиги в кадре взаимно гасятся, и ролик из двух проходов на кадр не дрожит
export const shift=(i,q)=>{if(!q.pair)return offsets(i%q.n,q.n);const o=offsets((i>>1)%q.n,q.n),s=i%2?-1:1;for(const k in o)o[k]=o[k].map(v=>v*s);return o}
export function makeShot(R,cam,sun,stage){
  let one=null,sum=null,n=0,touched=false
  const quad=new T.Mesh(new T.PlaneGeometry(2,2)),flat=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1);quad.frustumCulled=false;flat.add(quad)
  const pass=(f,x)=>new T.ShaderMaterial({uniforms:{t:{value:null},k:{value:1}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t;uniform float k;void main(){vec3 c=texelFetch(t,ivec2(gl_FragCoord.xy),0).rgb;'+f+'}',depthTest:false,depthWrite:false,...x})
  // складывается свет, а не готовые цвета: размытые огни остаются яркими
  const add=pass('gl_FragColor=vec4(pow(max(c,0.),vec3(2.2)),1.);',{transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor})
  const show=pass('gl_FragColor=vec4(pow(c*k,vec3(1./2.2))+(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.,1.);')
  const draw=(m,t,to)=>{m.uniforms.t.value=t;quad.material=m;R.setRenderTarget(to);R.render(flat,ortho)}
  // память о прошлом кадре (ролики): точка находится в нём по глубине, цвет зажимается в пределы соседей нового кадра, поэтому за предметами нет шлейфа
  const past=new T.ShaderMaterial({uniforms:{t:{value:null},h:{value:null},d:{value:null},k:{value:1},a:{value:1},now:{value:new T.Matrix4()},was:{value:new T.Matrix4()}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,fragmentShader:`uniform sampler2D t,h,d;uniform float k,a;uniform mat4 now,was;
    vec3 at(ivec2 p){return pow(max(texelFetch(t,p,0).rgb*k,0.),vec3(1./2.2));}
    vec3 old(vec2 u,vec2 S){   // резкая выборка: иначе картинка мылится от кадра к кадру
      vec2 p=u*S,c=floor(p-.5)+.5,f=p-c,w0=f*(-.5+f*(1.-.5*f)),w1=1.+f*f*(-2.5+1.5*f),w2=f*(.5+f*(2.-1.5*f)),w3=f*f*(-.5+.5*f),w=w1+w2,m=(c+w2/w)/S,l=(c-1.)/S,r=(c+2.)/S;
      vec4 s=vec4(texture2D(h,vec2(m.x,l.y)).rgb,1.)*w.x*w0.y+vec4(texture2D(h,vec2(l.x,m.y)).rgb,1.)*w0.x*w.y+vec4(texture2D(h,m).rgb,1.)*w.x*w.y+vec4(texture2D(h,vec2(r.x,m.y)).rgb,1.)*w3.x*w.y+vec4(texture2D(h,vec2(m.x,r.y)).rgb,1.)*w.x*w3.y;return max(s.rgb/s.a,0.);
    }
    void main(){
      ivec2 p=ivec2(gl_FragCoord.xy),S=textureSize(t,0);vec3 c=at(p);if(a>=1.){gl_FragColor=vec4(c,1.);return;}
      vec3 m=vec3(0.),q=vec3(0.);float z=1.;ivec2 b=p;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){ivec2 e=clamp(p+ivec2(x,y),ivec2(0),S-1);vec3 s=at(e);m+=s;q+=s*s;float v=texelFetch(d,e,0).r;if(v<z){z=v;b=e;}}   // движение берётся у ближнего соседа: край дома едет вместе с домом
      m/=9.;q=sqrt(max(q/9.-m*m,0.))*1.25;
      vec4 o=vec4((vec2(b)+.5)/vec2(S)*2.-1.,z*2.-1.,1.),n=now*o,w=was*o;vec2 u=(gl_FragCoord.xy/vec2(S))+(w.xy/w.w-n.xy/n.w)*.5;
      if(w.w<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.){gl_FragColor=vec4(c,1.);return;}
      vec3 g=old(u,vec2(S))-m,r=abs(g)/max(q,1e-4);float f=max(1.,max(r.x,max(r.y,r.z)));gl_FragColor=vec4(mix(m+g/f,c,a),1.);
    }`}),trail=new T.ShaderMaterial({uniforms:{t:{value:null},d:past.uniforms.d,now:past.uniforms.now,was:past.uniforms.was,open:{value:0}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,fragmentShader:`uniform sampler2D t,d;uniform mat4 now,was;uniform float open;
    // смаз движения: каждая точка размазана вдоль своего пути за время открытого затвора. Складывается свет, как в stage
    void main(){
      vec2 S=vec2(textureSize(t,0)),u=gl_FragCoord.xy/S;float r=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);vec4 o=vec4(u*2.-1.,texelFetch(d,ivec2(gl_FragCoord.xy),0).r*2.-1.,1.),n=now*o,w=was*o;
      vec2 v=w.w>0.?(n.xy/n.w-w.xy/w.w)*.5*open:vec2(0.);float l=length(v*S);v*=min(1.,64./max(l,1e-3));vec3 c=vec3(0.);
      if(l<.5)c=texelFetch(t,ivec2(gl_FragCoord.xy),0).rgb;else{for(int i=0;i<12;i++)c+=pow(texture2D(t,u+v*((float(i)+r)/12.-.5)).rgb,vec3(2.2));c=pow(c/12.,vec3(1./2.2));}
      gl_FragColor=vec4(c+(r-.5)/255.,1.);
    }`})
  let keep=[],has=false;const seen=new T.Matrix4(),before=new T.Matrix4(),here=new T.Matrix4(),inv=new T.Matrix4()
  function fit(){
    const s=R.getDrawingBufferSize(new T.Vector2());if(one&&one.width===s.x&&one.height===s.y)return;drop()
    const mk=type=>new T.WebGLRenderTarget(s.x,s.y,{type,depthBuffer:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter});one=mk(T.HalfFloatType);sum=mk(R.extensions.has('EXT_float_blend')?T.FloatType:T.HalfFloatType)
  }
  const drop=()=>{one?.dispose();sum?.dispose();for(const t of keep)t.dispose();keep=[];has=false;one=sum=null;n=0}
  const pos=new T.Vector3(),sp=new T.Vector3(),dir=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3()
  return{
    get n(){return n},
    // вид изменился: начать заново. true — карта теней осталась от сдвинутого солнца, её надо перерисовать
    reset(){n=0;const t=touched;touched=false;return t},drop,
    // один кадр; dist — расстояние до середины экрана, м
    step(env,dist){
      fit();const q=env.shot,o=shift((q.from||0)+n,q),W=one.width,H=one.height,ac=R.autoClear,rad=sun.shadow.radius;pos.copy(cam.position);sp.copy(sun.position)
      if(sun.castShadow){
        dir.copy(sp).sub(sun.target.position);const d=dir.length(),r=Math.tan(q.sun*Math.PI/180)*d;u.set(0,1,0).cross(dir).normalize();if(u.lengthSq()<.5)u.set(1,0,0);v.copy(dir).cross(u).normalize()
        sun.position.addScaledVector(u,o.sun[0]*r).addScaledVector(v,o.sun[1]*r);sun.updateMatrixWorld();sun.shadow.radius=1;R.shadowMap.needsUpdate=touched=true
      }
      // сдвиг по объективу: плоскость фокуса остаётся на месте, остальное расходится
      const P=cam.projectionMatrix,e=P.elements,f=dist*q.focus,b=q.dof*.03,lx=o.lens[0]*b*f/e[5],ly=o.lens[1]*b*f/e[5]
      cam.updateMatrixWorld();cam.position.addScaledVector(u.setFromMatrixColumn(cam.matrixWorld,0),lx).addScaledVector(v.setFromMatrixColumn(cam.matrixWorld,1),ly)
      e[8]+=2*o.px[0]/W-e[0]*lx/f;e[9]+=2*o.px[1]/H-e[5]*ly/f;cam.projectionMatrixInverse.copy(P).invert();cam.updateMatrixWorld();seen.multiplyMatrices(P,cam.matrixWorldInverse)
      try{stage.render(cam,env,one,n+1)}finally{cam.position.copy(pos);cam.updateProjectionMatrix();cam.updateMatrixWorld();sun.position.copy(sp);sun.updateMatrixWorld();sun.shadow.radius=rad}
      const au=R.shadowMap.needsUpdate;R.shadowMap.needsUpdate=false;R.autoClear=!n;draw(add,one.texture,sum);R.autoClear=ac;n++;show.uniforms.k.value=1/n;draw(show,sum.texture,null);R.shadowMap.needsUpdate=au
    },
    // сложить с прошлым кадром: k — доля нового, open — доля кадра, пока открыт затвор. Камера стоит в середине кадра, без сдвигов; fresh — прошлого нет
    recall(k,fresh,open=0){
      const mk=()=>new T.WebGLRenderTarget(one.width,one.height,{type:T.HalfFloatType,depthBuffer:false});if(!keep.length){keep=[mk(),mk()];has=false}
      cam.updateMatrixWorld();here.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);inv.copy(seen).invert();const u=past.uniforms,au=R.shadowMap.needsUpdate,ac=R.autoClear;R.shadowMap.needsUpdate=false;R.autoClear=true
      u.now.value.multiplyMatrices(here,inv);u.was.value.multiplyMatrices(before,inv);u.k.value=1/n;u.a.value=fresh||!has?1:k;u.d.value=stage.depth;u.h.value=keep[0].texture;draw(past,sum.texture,keep[1]);keep.reverse();trail.uniforms.open.value=has?open:0;draw(trail,keep[0].texture,null)
      before.copy(here);has=true;R.shadowMap.needsUpdate=au;R.autoClear=ac
    }
  }
}
