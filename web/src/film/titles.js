import * as T from 'three'

// Плоскости в координатах карты. Глубину пишут горы и здания, но не прозрачные буквы.
export function makeTitles(scene){
  const plane=new T.PlaneGeometry(1,1),layers=[]
  const sky=new T.Mesh(plane,new T.ShaderMaterial({
    transparent:true,depthWrite:false,uniforms:{amount:{value:0}},
    vertexShader:'void main(){gl_Position=vec4(position.xy*2.,1.,1.);}',
    fragmentShader:'uniform float amount;void main(){gl_FragColor=vec4(vec3(1.),amount);}'
  }))
  sky.renderOrder=-5;sky.frustumCulled=false;sky.visible=false;scene.add(sky)
  function make(a){
    const c=document.createElement('canvas'),ctx=c.getContext('2d')
    c.width=4096;c.height=1024
    ctx.font=a.weight+' 600px "Helvetica Neue", Helvetica, Arial, sans-serif'
    const letters=Array.from(a.text),gap=a.spacing*6,widths=letters.map(l=>ctx.measureText(l).width)
    const w=widths.reduce((n,v)=>n+v+gap,0)-gap,scale=Math.min(1,4000/Math.max(1,w))
    ctx.translate(2048,512);ctx.scale(scale,scale);ctx.fillStyle='white'
    const m=ctx.measureText(a.text),base=(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2
    let x=-w/2
    letters.forEach((l,i)=>{ctx.fillText(l,x,base);x+=widths[i]+gap})
    const map=new T.CanvasTexture(c),mesh=new T.Mesh(plane,new T.MeshBasicMaterial({
      color:a.color,map,transparent:true,depthWrite:false,side:T.DoubleSide,toneMapped:false
    }))
    mesh.material.forceSinglePass=true
    mesh.userData.factor=4096/Math.max(w*scale,1)
    scene.add(mesh);return mesh
  }
  function clear(){
    sky.visible=false
    for(const m of layers){scene.remove(m);m.material.map.dispose();m.material.dispose()}
    layers.length=0
  }
  const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)}
  function pose(texts,t,white){
    sky.visible=white>0;sky.material.uniforms.amount.value=white/100
    for(const m of layers)m.visible=false
    texts.forEach((a,i)=>{
      if(a.hidden||t<a.start||t>=a.end)return
      let m=layers.find(m=>m.userData.source===a)
      if(!m){m=make(a);m.userData.source=a;layers.push(m)}
      const enter=a.fade?smooth((t-a.start)/a.fade):1,exit=a.fade?smooth((a.end-t)/a.fade):1
      const w=a.width*m.userData.factor
      m.visible=true;m.renderOrder=10+i;m.material.opacity=enter*exit
      m.position.set(a.x,a.z-a.rise*(1-enter),-a.y)
      m.rotation.y=-a.angle*Math.PI/180;m.scale.set(w,w/4,1)
    })
  }
  return {pose,clear}
}
