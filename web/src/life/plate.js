// Экономный показ движения: пока камера стоит, город нарисован один раз в отдельную картинку с глубиной, и каждый кадр поверх неё рисуются только машины и люди.
// Любая перемена карты или камеры (drop) — и следующий кадр снова полный.
import * as T from 'three'
import {LIFE} from './draw.js'
export function makePlate(R,scene,cam){
  let A=null,ok=false,kind='';const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{t:{value:null},d:{value:null}},depthFunc:T.AlwaysDepth,
    vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'uniform sampler2D t,d;void main(){ivec2 p=ivec2(gl_FragCoord.xy);gl_FragColor=vec4(texelFetch(t,p,0).rgb,1.);gl_FragDepth=texelFetch(d,p,0).r;\n#include <colorspace_fragment>\n}'}))
  quad.frustumCulled=false;const flat=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1);flat.add(quad)
  const free=()=>{A?.depthTexture.dispose();A?.dispose();A=null;ok=false}
  function keep(hdr){   // город без движущегося
    const to=R.getRenderTarget(),s=to?new T.Vector2(to.width,to.height):R.getDrawingBufferSize(new T.Vector2()),k=[s.x,s.y,hdr].join();if(k!==kind||!A){free();kind=k;A=new T.WebGLRenderTarget(s.x,s.y,{samples:R.getPixelRatio()>=1.75?2:4,type:hdr?T.HalfFloatType:T.UnsignedByteType,colorSpace:hdr?T.NoColorSpace:T.SRGBColorSpace,minFilter:T.NearestFilter,magFilter:T.NearestFilter,depthTexture:new T.DepthTexture(s.x,s.y,T.UnsignedIntType)})}
    cam.layers.disable(LIFE);R.setRenderTarget(A);R.render(scene,cam);cam.layers.enable(LIFE);R.setRenderTarget(to);ok=true
  }
  return{
    drop(){ok=false},free,get ready(){return ok},
    // нарисовать картинку и движущееся поверх неё туда, куда сейчас рисует карта
    show(hdr){
      if(!ok)keep(hdr);const u=quad.material.uniforms,m=cam.layers.mask,bg=scene.background,ac=R.autoClear;u.t.value=A.texture;u.d.value=A.depthTexture
      R.render(flat,ortho);R.autoClear=false;scene.background=null;cam.layers.set(LIFE);R.render(scene,cam);cam.layers.mask=m;scene.background=bg;R.autoClear=ac
    }
  }
}
