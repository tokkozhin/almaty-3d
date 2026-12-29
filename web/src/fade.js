// Плавное появление и исчезновение: предмет растворяется точками, ничего не растёт из-под земли. У каждой сетки есть время старта (атрибут aF),
// долю показа 0..1 считает шейдер, поэтому тысячи сеток не стоят процессору ничего. Старое и новое дополняют друг друга точка в точку: дыр при замене нет.
import * as THREE from 'three';import {now} from './time.js';
// часы анимации идут не быстрее 50 мс за кадр: если кадр задержался, показ продолжится с того же места, а не проскочит
let T=10,at=0,rate=1;export const clock=()=>T,beat=()=>{const n=now();T+=Math.min(.05,(n-at)/1000)*rate;at=n;return T};
// во сколько раз быстрее или медленнее идёт растворение: в ролике у каждого ключа своя плавность
export const pace=k=>{rate=k};
const calm=globalThis.matchMedia?.('(prefers-reduced-motion:reduce)').matches;
export const D=calm?.001:.45,WAIT=D*.7,STATE=calm?.001:.45;   // полное появление, задержка при подмене одной сетки другой, смена вида здания; секунды
export const uNow={value:clock()};
export const ease=q=>q*q*(3-2*q);
// riseAt(t): 0 — показано всегда, 1…2 — постоянная доля t−1 (часы начинаются с 10, поэтому это не время), больше — старт появления, <0 — старт исчезновения
export const RISE=`uniform float uNow;float riseAt(float t){if(t==0.)return 1.;if(t>=1.&&t<=2.)return t-1.;float q=clamp((uNow-abs(t))/${D.toFixed(3)},0.,1.);if(t<0.)q=1.-q;return q*q*(3.-2.*q);}\n`,GLSL=`attribute float aF;${RISE}float rise(){return riseAt(aF);}\n`;
// узор растворения: значение 0..1 для точки экрана. В ролике кадр складывается из нескольких проходов: uSpin сдвигает узор в каждом, и вместо сетки точек получается ровная полупрозрачность
export const uSpin={value:0};
export const DITHER='uniform float uSpin;float dither(){return fract(uSpin+52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));}\n';
// число, которое идёт к цели с постоянной скоростью
export const tween=(v,set,dur=.45)=>({v,to:v,step(dt){if(this.v===this.to)return false;const d=calm?1:dt/dur;this.v=this.v<this.to?Math.min(this.to,this.v+d):Math.max(this.to,this.v-d);set(ease(this.v));return true},jump(){if(this.v!==this.to){this.v=this.to;set(this.v)}}});
export function makeFader(){
  const live=new Set(),dim=new Set();let hold=true;
  const prog=f=>{const q=Math.max(0,Math.min(1,(clock()-f.s)/D));return f.on?q:1-q},put=f=>{f.a.array[0]=f.k<1?1+f.k*ease(prog(f)):f.on?f.s:-f.s;f.a.needsUpdate=true};
  return{
    // один экземпляр на всю сетку: шаг атрибута больше любого числа предметов
    add(m,geos=[m.geometry]){const a=new THREE.InstancedBufferAttribute(new Float32Array([-.001]),1,false,1<<24);for(const g of geos)g.setAttribute('aF',a);m.userData.f={on:false,s:.001,a,half:false,k:1}},
    // доля показа всего слоя поверх собственного растворения сетки
    scale(m,k){const f=m?.userData.f;if(!f||f.k===k)return;f.k=k;k<1?dim.add(m):dim.delete(m);put(f)},
    // показать или убрать. wait — отложить старт, now — сразу (сетка вне кадра или карта ещё на экране загрузки)
    aim(m,on,wait=0,now=false){const f=m.userData.f;now||=hold;if(f.on===on&&!(now&&live.has(m)))return;const p=prog(f),t=clock();f.on=on;
      if(now||!on&&p===0)f.s=t-D-1;else f.s=t-(on?p:1-p)*D+(p===0||p===1?wait:0);
      if(on)m.visible=true;put(f);live.add(m);m.userData.start?.()},
    shown:m=>prog(m.userData.f),start(){hold=false},
    // 0 — всё стоит, 1 — что-то растворяется, 2 — предмет перешёл половину показа: тени пора обновить
    step(){const t=uNow.value=T;let r=0;for(const m of dim)m.parent?put(m.userData.f):dim.delete(m);for(const m of live){const f=m.userData.f;if(!m.parent){live.delete(m);continue}r||=1;const h=prog(f)>=.5;if(h!==f.half){f.half=h;r=2}if(t>=f.s+D){live.delete(m);if(!f.on)m.visible=false;m.userData.done?.()}}return r}}
}
