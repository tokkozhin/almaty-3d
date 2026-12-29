// Воздух стиля «Карта»: дымка на дальних планах, небо и белое солнце там, где оно стоит на самом деле.
// В остальных стилях ничего не рисуется и не считается.
import {ico} from './icons.js'
import * as T from 'three'

// Обычный (не EXP2) туман считаем по закону рассеяния: до fogNear воздух чист, дальше плотность растёт с длиной fogFar
T.ShaderChunk.fog_fragment=T.ShaderChunk.fog_fragment.replace(
  'smoothstep( fogNear, fogFar, vFogDepth )','1.0 - exp( - max( vFogDepth - fogNear, 0.0 ) / fogFar )')

// Ползунки: ключ, название, от, до, шаг, по умолчанию, единица
const TUNE=[
  ['haze','Дымка',0,100,1,8,'%'],
  ['sky','Синева неба',0,100,1,60,'%'],
  ['size','Размер солнца',1,6,.1,1.2,'×'],   // 1 — как в жизни
  ['edge','Чёткость края',0,100,1,60,'%'],
  ['glow','Ореол',0,100,1,61,'%']
]
const DEF=Object.fromEntries(TUNE.map(t=>[t[0],t[5]])),KEY='almaty.air'
const saved=()=>{
  const o={...DEF}
  try{const s=JSON.parse(localStorage.getItem(KEY))||{};for(const [k,,lo,hi] of TUNE)if(Number.isFinite(s[k]))o[k]=Math.min(hi,Math.max(lo,s[k]))}catch{}
  return o
}
const reach=h=>h>0?700000/h:1e12   // метров, на которых дымка съедает две трети цвета
const C=Object.fromEntries(Object.entries({hazeDay:'#dbe7ef',hazeLow:'#eee6dd',hazeNight:'#1b2530',zenithDay:'#4a8bca',zenithNight:'#0a111c'}).map(([k,v])=>[k,new T.Color(v)]))
const {smoothstep,degToRad}=T.MathUtils

export function makeAtmosphere(scene){
  const fog=new T.Fog(0xffffff,1e9,1e12),haze=fog.color,zenith=new T.Color(),solar=new T.Vector3(0,1,0)
  const uni={haze:{value:haze},zenith:{value:zenith},solar:{value:solar},glow:{value:1},halo:{value:0},blue:{value:0},disc:{value:new T.Vector2()}}
  const tune=saved()
  const dome=new T.Mesh(new T.SphereGeometry(1,32,20),new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,depthTest:false,uniforms:uni,
    vertexShader:`varying vec3 dir;
      void main(){dir=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position.z=0.;}`,
    fragmentShader:`varying vec3 dir;uniform vec3 haze,zenith,solar;uniform float glow,halo,blue;uniform vec2 disc;
      void main(){
        vec3 v=normalize(dir);
        vec3 c=mix(haze,zenith,1.-exp(-max(v.y,0.)*blue));
        float a=distance(v,solar);   // для малых углов это радианы
        float w=max(fwidth(a)*.75,disc.y);   // край не тоньше пикселя, чтобы не рябил
        float light=halo*(.9*exp(-a*22.)+.55*exp(-a*5.));
        c=mix(c,vec3(1.),clamp(light*glow,0.,1.));
        c=mix(c,vec3(1.),(1.-smoothstep(disc.x-w,disc.x+w,a))*step(.001,glow)*smoothstep(-.012,.004,v.y));
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
        gl_FragColor.rgb+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.;
      }`
  }))
  dome.frustumCulled=false;dome.renderOrder=-.5;dome.visible=false;scene.add(dome)
  let sun={alt:45,az:180}
  function paint(alt){
    const day=smoothstep(alt,-9,8),low=smoothstep(alt,-7,1)*(1-smoothstep(alt,3,14))
    haze.copy(C.hazeNight).lerp(C.hazeDay,day).lerp(C.hazeLow,low*.6*day)
    zenith.copy(C.zenithNight).lerp(C.zenithDay,day)
    uni.glow.value=smoothstep(alt,-6,2)
    uni.halo.value=tune.glow/100;uni.blue.value=tune.sky*.075
    const r=.00465*tune.size;uni.disc.value.set(r,r*(1-tune.edge/100)*.95)
    const h=degToRad(alt),a=degToRad(sun.az);solar.set(Math.sin(a)*Math.cos(h),Math.sin(h),-Math.cos(a)*Math.cos(h))
  }
  // раздел с ползунками: redraw — перерисовать кадр, look(азимут солнца) — повернуть карту к нему
  function panel(redraw,look){
    const box=document.createElement('div'),rows=[];box.id='air'
    box.innerHTML='<h3>Небо и воздух</h3>'
    const button=(text,icon,f)=>{const b=document.createElement('button');b.className='b';b.append(ico(icon),text);b.onclick=f;return b}
    const show=()=>rows.forEach(f=>f())
    for(const [k,title,lo,hi,step,,unit] of TUNE){
      const l=document.createElement('label'),o=document.createElement('output'),i=document.createElement('input')
      Object.assign(i,{type:'range',className:'rng',min:lo,max:hi,step})
      o.className='dim';l.append(title,o,i);box.append(l)
      rows.push(()=>{i.value=tune[k];o.textContent=String(tune[k]).replace('.',',')+(unit==='%'?' %':unit)})
      i.oninput=()=>{tune[k]=+i.value;try{localStorage.setItem(KEY,JSON.stringify(tune))}catch{};show();redraw()}
    }
    const row=document.createElement('div');row.className='row'
    row.append(button('К солнцу','sun',()=>look(sun.az)),button('Сбросить','reset',()=>{Object.assign(tune,DEF);try{localStorage.removeItem(KEY)}catch{};show();redraw()}))
    const note=document.createElement('p');note.className='dim';note.textContent='Небо видно, когда в кадре есть горизонт. Днём солнце бывает выше кадра.'
    box.append(row,note);show()
    return box
  }
  return{
    panel,fog,
    sun(p){sun=p},
    // вызывается перед каждым кадром. dist — расстояние до точки, на которую смотрят
    update({on,flat,lens,el,dist}){
      // в почти параллельной проекции горизонта нет: дымка появляется с объективом или при низком наклоне
      const wide=smoothstep(lens,4,16),k=!on||flat?0:Math.max(wide,.7*(1-smoothstep(el,10,26)))
      dome.visible=on&&k>0
      if(on)paint(sun.alt)
      scene.fog=on?fog:null
      fog.near=k>0?dist:1e9;fog.far=reach(tune.haze)/Math.max(k,.001)
    }
  }
}
