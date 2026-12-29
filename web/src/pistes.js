// Горнолыжные трассы: мачты освещения, их свет и лыжники. Данные — districts/<район>/pistes.json (готовит pistes.py). Мачты стоят в общей картинке карты, лыжники едут в слое LIFE поверх неё.
// Место лыжника зависит только от времени, поэтому ролики снимаются одинаково с любого кадра.
import * as T from 'three'
import {LIFE} from './life/draw.js'
import {shapes,skier} from './ropeway.js'
const read=Object.values(import.meta.glob('../../districts/*/pistes.json',{eager:true,import:'default'})),MAST=17,PER=26   // высота мачты; метров трассы на одного лыжника
const JACKETS=['#c8371f','#1f62b4','#e0a21c','#2c2f34','#d8dadb','#2f8a55','#8c2f86','#e4682a','#16a3b8'],hash=n=>{const s=Math.sin(n*127.1+11.7)*43758.5453;return s-Math.floor(s)}
function masts(list,gz,mat){
  const P=[],N=[],box=(x,y,z,w,d,h,a,tilt=0)=>{const c=Math.cos(a),s=Math.sin(a),ct=Math.cos(tilt),st=Math.sin(tilt),v=(i,j,l,k=1)=>{const X=i*w/2,Z=l*h/2,q=X*ct+Z*st,r=-X*st+Z*ct,e=j*d/2;return[q*c-e*s+x*k,q*s+e*c+y*k,r+z*k]}
    for(const [f,n] of[[[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],[0,0,2]],[[[-1,1,-1],[1,1,-1],[1,-1,-1],[-1,-1,-1]],[0,0,-2]],[[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1]],[0,-2,0]],[[[1,1,-1],[-1,1,-1],[-1,1,1],[1,1,1]],[0,2,0]],[[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]],[2,0,0]],[[[-1,1,-1],[-1,-1,-1],[-1,-1,1],[-1,1,1]],[-2,0,0]]]){const o=v(...n,0),l=Math.hypot(...o);for(const i of[0,1,2,0,2,3]){P.push(...v(...f[i]));N.push(...o.map(q=>q/l))}}}
  const pole=(x,y,z0,z1,r0,r1,n=10)=>{for(let i=0;i<n;i++){const a=i/n*Math.PI*2,b=(i+1)/n*Math.PI*2,p=(t,r,z)=>[x+Math.cos(t)*r,y+Math.sin(t)*r,z],q=t=>[Math.cos(t),Math.sin(t),0],[A,B,C,D]=[p(a,r0,z0),p(b,r0,z0),p(b,r1,z1),p(a,r1,z1)];P.push(...A,...B,...C,...A,...C,...D);N.push(...q(a),...q(b),...q(b),...q(a),...q(b),...q(a))}}
  for(const [x,y,a] of list){const z=gz(x,y),c=Math.cos(a),s=Math.sin(a);box(x,y,z,.9,.9,1,a);pole(x,y,z,z+MAST,.2,.11);box(x,y,z+MAST,.16,2.6,.14,a);for(const v of[-1,-.33,.33,1])box(x+c*.22-s*v,y+s*.22+c*v,z+MAST+.18,.16,.46,.4,a,.7)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.computeBoundingSphere();const m=new T.Mesh(g,mat);m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;return m
}
// трасса: путь с длинами; at(s) → точка и направление
function track(r,gz){
  const p=r.pts,c=[0];for(let i=1;i<p.length;i++)c.push(c[i-1]+Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]));const L=c.at(-1)
  const spot=s=>{let i=1;while(i<c.length-1&&c[i]<s)i++;const t=(s-c[i-1])/(c[i]-c[i-1]||1);return[p[i-1][0]+(p[i][0]-p[i-1][0])*t,p[i-1][1]+(p[i][1]-p[i-1][1])*t]}
  const easy=/novice|easy/.test(r.level),n=Math.max(2,Math.round(L/PER))
  // дуги: лыжник уходит вбок по синусу, ширина и длина дуги свои у каждого
  const men=Array.from({length:n*3},(_,i)=>{const h=k=>hash(r.id%9973+i*17+k);return{v:(easy?4.2:8.5)*(.7+.6*h(1)),w:r.w*.36*(.35+.65*h(2)),l:(easy?20:34)*(.75+.6*h(3)),o:(h(4)-.5)*r.w*.3,t:h(5),f:h(6),j:Math.floor(h(7)*JACKETS.length),z:.95+.12*h(8),k:i%2}})
  const pos=(m,s)=>{const a=spot(Math.max(0,s-3)),b=spot(Math.min(L,s+3)),d=Math.atan2(b[1]-a[1],b[0]-a[0]),q=spot(s),e=m.o+m.w*Math.sin(s/m.l*Math.PI*2);return[q[0]-Math.sin(d)*e,q[1]+Math.cos(d)*e]}
  return{...r,L,men,n,pos}
}
export function makePistes(city,mat,skin){
  const {gz}=city,root=new T.Group(),runs=read.flatMap(d=>d.runs.map(r=>track(r,gz))),poles=read.flatMap(d=>d.masts);root.name='pistes'
  const still=poles.length?[masts(poles,gz,mat)]:[],bodies=[0,1].map(i=>{const o=shapes();skier(o,0,0,0,i*2,1,true);return o.geo()}),MAX=1400
  const sets=bodies.map(g=>{const m=new T.InstancedMesh(g,skin,MAX);m.frustumCulled=false;m.renderOrder=3;m.receiveShadow=true;m.layers.set(LIFE);m.setColorAt(0,new T.Color());m.count=0;root.add(m);return m})
  const M=new T.Matrix4(),E=new T.Euler(0,0,0,'ZYX'),Q=new T.Quaternion(),V=new T.Vector3(),S=new T.Vector3(),paint=JACKETS.map(c=>new T.Color(c));let busy=false,way=0,last=0
  return{root,still,runs,
    get busy(){return busy},
    // свет мачт для stage/lamps.js: широкое пятно на склоне и сама лампа. Отрицательный размер — лампа видна и там, где нет подробных клеток
    lamps(k=1){const L=[];if(k>0)for(const [x,y,a] of poles){const z=gz(x,y)+MAST+.1,c=Math.cos(a),s=Math.sin(a);L.push(x+c*7,y+s*7,z-1.5,62,8.6*k,8.9*k,9.4*k,0);for(const v of[-1,1])L.push(x+c*.4-s*v*.7,y+s*.4+c*v*.7,z,.1,1.5*k,1.55*k,1.65*k,-1.7)}return new Float32Array(L)},
    // o — env.snow; t — секунды показа. Путь копится по скорости, чтобы ползунок не бросал лыжников с места на место
    paint(t,part,night,px,o){
      busy=false;root.visible=part>0&&!!o&&o.ski>0;const dt=t-last;last=t;way=dt<0||dt>1?t*(o?.pace??1):way+dt*(o?.pace??1);if(!root.visible){for(const m of sets)m.count=0;return}
      const n=[0,0]
      for(const r of runs){
        if(night>.5&&!r.lit)continue
        const want=Math.min(r.men.length,Math.round(r.n*o.ski));for(let i=0;i<want;i++){
          const m=r.men[i],s=((way*m.v/r.L+m.t)%1)*r.L,[x,y]=r.pos(m,s);if(n[m.k]>=MAX)continue;const z=gz(x,y),p=px(x,y,z,1.8,6);if(p<1.7)continue
          const [X,Y]=r.pos(m,Math.min(r.L,s+1.2)),l=Math.hypot(X-x,Y-y)||1,yaw=Math.atan2(Y-y,X-x),c=(X-x)/l,q=(Y-y)/l,up=(gz(x+c,y+q)-gz(x-c,y-q))/2,ph=s/m.l*Math.PI*2
          const f=Math.min(1,s/12,(r.L-s)/12);E.set(-Math.sin(ph)*.38,-Math.atan(up),yaw);Q.setFromEuler(E);M.compose(V.set(x,y,z+.04),Q,S.setScalar(m.z*Math.max(.01,f)));sets[m.k].setMatrixAt(n[m.k],M);sets[m.k].setColorAt(n[m.k]++,paint[m.j])
        }}
      sets.forEach((m,i)=>{m.count=n[i];if(n[i]){m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true;busy=true}})
    }}
}
