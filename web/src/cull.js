// What stands entirely behind other houses is not drawn. After the city is drawn, the GPU counts visible pixels of coarse columns (hull.js)
// against its depth. The answer comes a few frames late, so every doubt means "draw it":
// columns are widened by what the camera could have uncovered meanwhile, an old answer does not count, and a mesh is hidden only after two empty answers.
// A hidden mesh is skipped by the camera only: it still casts a shadow and takes part in everything else.
import * as T from 'three'
import {still} from './still.js'
const LATE=6      // an answer is asked with room for this many frames of the current camera speed; after a longer way it is void
const EVERY=8     // a visible mesh is asked again once in this many frames
const FAST=.06    // widening per metre of distance above which nothing is hidden: with .3 a flight at 10 m/s lost 18% of its frames to the check itself
export function makeCull({R,scene,cam,world,gz}){
  const gl=R.getContext(),A=gl.ANY_SAMPLES_PASSED,items=new Set(),byMesh=new WeakMap(),frustum=new T.Frustum(),matrix=new T.Matrix4(),old=new T.Matrix4(),proj=new T.Matrix4()
  const root=new T.Group();root.name='Проверка видимости';world.add(still(root))
  const uCam={value:new T.Vector3()},uPad={value:new T.Vector2()}
  const mat=new T.ShaderMaterial({uniforms:{uCam,uPad},transparent:true,colorWrite:false,depthWrite:false,
    // a column crossing the near plane is pressed against it instead of being cut open
    vertexShader:'uniform vec3 uCam;uniform vec2 uPad;attribute vec3 out3;void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position+out3*(uPad.x+uPad.y*distance(position,uCam)),1.);gl_Position.z=max(gl_Position.z,-gl_Position.w);}',
    fragmentShader:'void main(){gl_FragColor=vec4(0.);}'})
  // Outer faces only: a side covered by a neighbouring column stays inside it after widening. Fewer layers on screen is what makes the check cheap
  const SIDE=[[0,-1,0,0,1,0],[1,0,1,0,1,1],[0,1,1,1,0,1],[-1,0,0,1,0,0]]   // neighbour, then the two bottom corners in counter-clockwise order
  function shell(h){
    const at=new Map(),w=h[3]-h[0],d=h[4]-h[1],key=(x,y)=>Math.round(x/w)*16384+Math.round(y/d),P=[],D=[],I=[]
    for(let i=0;i<h.length;i+=6)at.set(key(h[i],h[i+1]),i)
    const put=(i,L)=>{const v=P.length/3;for(const [a,b,c] of L){P.push(h[i+a*3],h[i+1+b*3],h[i+2+c*3]);D.push(a*2-1,b*2-1,c*2-1,0)}I.push(v,v+1,v+2,v,v+2,v+3)}
    for(let i=0;i<h.length;i+=6){
      put(i,[[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
      for(const [nx,ny,a,b,c,e] of SIDE){const j=at.get(key(h[i]+nx*w,h[i+1]+ny*d));if(j===undefined||h[j+2]>h[i+2]||h[j+5]<h[i+5])put(i,[[a,b,0],[c,e,0],[c,e,1],[a,b,1]])}
    }
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('out3',new T.Int8BufferAttribute(D,4));g.setIndex(I);return g
  }
  let n=0,way=0,reach=0,on=true,hiddenNow=[],asked=[],jump=new Array(LATE+1).fill(0),turned=-99,wake=false,waiting=[],stat={}
  const eye=new T.Vector3(),was=new T.Vector3(),fwd=new T.Vector3(),step=new T.Vector3()
  function add(meshes,hull){
    meshes=meshes.filter(Boolean);if(!hull||!meshes.length)return
    const g=shell(hull)
    const box=new T.Box3();for(let i=0;i<hull.length;i+=6){box.min.min(step.set(hull[i],hull[i+1],hull[i+2]));box.max.max(step.set(hull[i+3],hull[i+4],hull[i+5]))}
    const ball=box.getBoundingSphere(new T.Sphere());ball.center.set(ball.center.x,ball.center.z,-ball.center.y)
    const m=new T.Mesh(g,mat);m.frustumCulled=false;m.matrixAutoUpdate=false;m.visible=false;m.renderOrder=1e6;root.add(m)
    const it={meshes,hull,box,ball,probe:m,q:null,busy:false,from:0,reach:0,till:-1,born:0,at:0,empty:0,phase:items.size%EVERY,drop:false}
    m.onBeforeRender=()=>{it.q??=gl.createQuery();gl.beginQuery(A,it.q)};m.onAfterRender=()=>{gl.endQuery(A);it.busy=true;it.from=way;it.born=n;it.reach=reach;waiting.push(it)}
    items.add(it);for(const q of meshes)byMesh.set(q,it)
  }
  function remove(it){items.delete(it);it.probe.removeFromParent();it.probe.geometry.dispose();if(it.busy)it.drop=true;else if(it.q)gl.deleteQuery(it.q)}
  // answers that have arrived; true — something hidden turned out to be visible, one more frame is needed
  function poll(){
    let k=0
    for(;k<waiting.length;k++){
      const it=waiting[k];if(!gl.getQueryParameter(it.q,gl.QUERY_RESULT_AVAILABLE))break
      const seen=gl.getQueryParameter(it.q,gl.QUERY_RESULT);it.busy=false
      if(it.drop){gl.deleteQuery(it.q);continue}
      it.till=it.from+it.reach;it.at=it.born;if(seen){if(it.off)wake=true;it.empty=0}else it.empty++
    }
    if(k)waiting.splice(0,k)
    const w=wake;wake=false;return w
  }
  // the camera stands in one of the widened columns: seen from inside, the shell has no faces and would look hidden
  const inside=(it,r0,k)=>{
    const x=eye.x,y=-eye.z,z=eye.y,b=it.box,h=it.hull,R=r0+k*(eye.distanceTo(it.ball.center)+it.ball.radius)
    if(x<b.min.x-R||x>b.max.x+R||y<b.min.y-R||y>b.max.y+R||z<b.min.z-R||z>b.max.z+R)return false
    for(let i=0;i<h.length;i+=6){
      const X=Math.max(x-h[i],h[i+3]-x),Y=Math.max(y-h[i+1],h[i+4]-y),Z=Math.max(z-h[i+2],h[i+5]-z),r=r0+k*Math.hypot(X,Y,Z)   // widening of the farthest corner
      if(x>h[i]-r&&x<h[i+3]+r&&y>h[i+1]-r&&y<h[i+4]+r&&z>h[i+2]-r&&z<h[i+5]+r)return true
    }
    return false
  }
  function begin(camera){
    restore();if(camera!==cam||!cam.layers.isEnabled(0))return
    if(!on){for(const it of items)it.empty=0;turned=n;return}
    n++;poll();eye.setFromMatrixPosition(cam.matrixWorld);cam.getWorldDirection(fwd);step.subVectors(eye,was);was.copy(eye)
    const ahead=step.dot(fwd),side=Math.sqrt(Math.max(0,step.lengthSq()-ahead*ahead));
    // new things enter through the frame edges when the camera turns, zooms or moves sideways, not when it flies ahead
    proj.copy(cam.projectionMatrix);const e=cam.matrixWorld.elements,f=old.elements;let d=0;for(const i of [0,1,2,4,5,6,8,9,10])d=Math.max(d,Math.abs(e[i]-f[i]));for(let i=0;i<16;i++)if(lens[i]!==proj.elements[i])d=1
    lens.set(proj.elements);old.copy(cam.matrixWorld);way+=jump[n%jump.length]=step.length()
    if(d>1e-5||ahead<-1e-3||side>1e-3)turned=n
    const ground=gz(eye.x,-eye.z),near=Math.max(10,eye.y-ground-150),px=2*Math.tan(cam.fov*Math.PI/360)/innerHeight
    reach=Math.max(near*.006,Math.max(...jump)*LATE)
    uCam.value.set(eye.x,-eye.z,eye.y);uPad.value.set(2,2*px+reach/near)
    frustum.setFromProjectionMatrix(matrix.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
    const fast=uPad.value.y>FAST   // at this speed anything may come out from behind a house
    let hid=0,ask=0   // edge: the answer is older than the last turn, and part of the mesh was outside the frame then
    for(const it of items){
      it.off=false;if(!it.meshes[0].parent&&it.meshes.every(m=>!m.parent)){remove(it);continue}
      if(!it.meshes.some(m=>m.visible&&m.parent?.visible)||!frustum.intersectsSphere(it.ball)){it.empty=0;continue}
      if(fast||inside(it,uPad.value.x+cam.near,uPad.value.y)){it.empty=0;continue}
      const stale=way>it.till,edge=it.at<=turned&&frustum.planes.some((p,i)=>i<4&&p.distanceToPoint(it.ball.center)<it.ball.radius)
      if(stale&&it.empty>1)it.empty=1
      if(it.empty>1&&!edge){it.off=true;hid++;for(const m of it.meshes)if(m.visible){m.visible=false;hiddenNow.push(m)}}
      if(!it.busy&&(it.empty===1||(n+it.phase)%(it.empty?step.lengthSq()>1e-8?2:4:EVERY)===0)){it.probe.visible=true;asked.push(it.probe);ask++}
    }
    stat={скрыто:hid,проверок:ask,предметов:items.size}
  }
  const lens=new Float64Array(16)
  // by now the list of the camera is ready: everything goes back in place before shadows are drawn
  function restore(){for(const m of hiddenNow)m.visible=true;for(const m of asked)m.visible=false;hiddenNow=[];asked=[]}
  scene.onBeforeRender=(r,s,camera)=>begin(camera)
  const shadows=R.shadowMap.render;R.shadowMap.render=function(...a){restore();return shadows.apply(this,a)}
  return{add,poll,hidden:m=>!!byMesh.get(m)?.off,get on(){return on},set on(v){on=v},stats:()=>stat}
}
