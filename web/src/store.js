// Загрузка набора данных и хранилище объектов. Каждый объект (здание, дорога, место) имеет постоянный id и свойства;
// вид объекта на карте (цвет, скрыт, подсвечен) хранится отдельно и меняется без перестройки геометрии.
import * as THREE from 'three';import {parseLand} from './land.js';import {clock,STATE} from './fade.js';
export async function load(){
  const e=window.__SCENE,get=async(k,f)=>new Response((e?new Blob([Uint8Array.from(atob(e[k]),c=>c.charCodeAt(0))]).stream():(await fetch(f)).body).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const [land,raw,db,ov,motion,looks]=await Promise.all([get('land','land.gzbin').then(parseLand),get('map','map.gzbin'),get('db','db.gzbin').then(b=>JSON.parse(new TextDecoder().decode(b))),e?e.overrides||{}:fetch('overrides.json').then(r=>r.ok?r.json():{}).catch(()=>({})),e?e.motion||null:fetch('motion.json').then(r=>r.ok?r.json():null).catch(()=>null),get('looks','looks.gzbin').catch(()=>null)]);
  // потоки чисел: сначала все младшие байты, потом все старшие
  const hl=new DataView(raw).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,hl))),B=4+hl,un16=(k,sum)=>{const [o,n]=H.o[k],a=new Uint8Array(raw,B+o,n),b=new Uint8Array(raw,B+o+n,n),r=sum?new Int16Array(n):new Uint16Array(n);let s=0;for(let i=0;i<n;i++){const v=a[i]|b[i]<<8;r[i]=sum?s=(s+v)<<16>>16:v}return r};
  const n=H.n,N=n+db.ex.length,ik=un16('ik'),i0=un16('i0'),i1=un16('i1'),i2=un16('i2'),n0=un16('n0'),n1=un16('n1'),a0=un16('a0'),a1=un16('a1'),b=db.b={id:new Array(N),k:un16('k'),s:un16('s'),l:un16('lv'),q:un16('q'),h:un16('h'),n:new Uint32Array(N),a:new Uint32Array(N),ar:new Float32Array(N),x:new Float32Array(N),y:new Float32Array(N)};
  for(let i=0;i<N;i++){b.id[i]=ik[i]===3?db.ex[i-n][0]:ik[i]===2?'m'+(i2[i]*4294967296+i1[i]*65536+i0[i]).toString(16).padStart(12,'0'):['w','r','','','p'][ik[i]]+(i2[i]*4294967296+i1[i]*65536+i0[i]);b.n[i]=n0[i]|n1[i]<<16;b.a[i]=a0[i]|a1[i]<<16}
  return{land,pack:{H,un16},db,overrides:ov,motion,looks};
}
export class FeatureStore{
  constructor(db,overrides={}){
    this.db=db;db.b.h0=db.b.h.slice();this.n=db.b.id.length;this.W=1024;this.H=Math.ceil((this.n+256)/this.W)   /* хвост — строки моделей без своего дома (looks.js: extra) */;this.index=new Map(db.b.id.map((k,i)=>[k,i]));this.listeners=new Set();this.par=new Map(db.par);this.kids=new Map();for(const [a,b] of db.par)this.kids.has(b)?this.kids.get(b).push(a):this.kids.set(b,[a]);
    this.data=new Uint8Array(this.W*this.H*4).fill(255);                      // rgb — цвет, a: старшие 4 бита — виден обычный объём, младшие — видна детальная модель
    this.tex=new THREE.DataTexture(this.data,this.W,this.H,THREE.RGBAFormat);this.tex.needsUpdate=true;
    this.base=new Uint8Array(this.n*3).fill(255);this.own=new Map();this.hidden=new Set();this.repl=new Set();this.hot=new Map();this.mask=new Uint8Array(this.n);
    this.patch=new Map(Object.entries(overrides.buildings||{}));for(const [k,p] of this.patch){const i=this.index.get(k);if(i===undefined)continue;if(p.height!=null){db.b.h[i]=Math.round(p.height*10);db.b.q[i]=3}if(p.hidden)this.hidden.add(i);if(p.color)this.own.set(i,rgb(p.color))}
    for(let i=0;i<this.n;i++)this.#write(i);
    // прежний вид: шейдер плавно переходит от него к новому (uMix)
    this.was=this.data.slice();this.prev=this.data.slice();this.texPrev=new THREE.DataTexture(this.prev,this.W,this.H,THREE.RGBAFormat);this.texPrev.needsUpdate=true;for(const t of [this.tex,this.texPrev])t.onUpdate=()=>{t.sent=true};this.uMix={value:1};this.t0=-1e9;
    this.dirty=new Set();this.stale=new Set();                       // строки таблицы: dirty — изменились с прошлого раза, stale — в прежнем виде ещё не совпадают с нынешним
    this.shape=false;                                                             // последняя перемена затронула видимость, а не только цвет: тогда нужны новые тени
  }
  get(ref){const i=typeof ref==='number'?ref:this.index.get(ref);if(i===undefined||i<0||i>=this.n)return null;const b=this.db.b,D=this.db,p=this.patch.get(b.id[i])||{};
    return{index:i,id:b.id[i],kind:D.kinds[b.k[i]],name:p.name??D.str[b.n[i]],street:D.str[b.s[i]],house:D.str[b.a[i]],address:p.address??[D.str[b.s[i]],D.str[b.a[i]]].filter(Boolean).join(', '),
      height:b.h[i]/10,levels:b.l[i]||null,confidence:D.quality[b.q[i]],sources:this.source(i),area:b.ar[i]+(this.kids.get(i)||[]).reduce((s,k)=>s+b.ar[k],0),x:b.x[i],y:b.y[i],lon:D.o[0]+b.x[i]/D.o[2],lat:D.o[1]+b.y[i]/D.o[3],hidden:this.hidden.has(i),...(p.props||{})}}
  source(i){const m=this.db.m[i],b=this.db.b;return typeof m==='string'?m:m===1?`OSM высота: ${b.h[i]/10} м`:b.q[i]===1?`OSM этажность: ${b.l[i]}`:''}
  *all(){for(let i=0;i<this.n;i++)yield this.get(i)}
  query(f){const r=[];for(let i=0;i<this.n;i++)if(f(this.get(i)))r.push(i);return r}
  setBase(fn){for(let i=0;i<this.n;i++){const c=fn?fn(i):null;this.base.set(c||[255,255,255],i*3);this.#write(i)}this.#push()}
  setFilter(fn){for(let i=0;i<this.n;i++){this.mask[i]=fn&&!fn(i)?1:0;this.#write(i)}this.#push()}
  setState(ref,s){for(const q of [].concat(ref)){const i0=typeof q==='number'?q:this.index.get(q);if(i0===undefined)continue;for(const i of[i0,...(this.kids.get(i0)||[])]){
      if('hidden'in s)s.hidden?this.hidden.add(i):this.hidden.delete(i);if('color'in s)s.color?this.own.set(i,rgb(s.color)):this.own.delete(i);if('highlight'in s)s.highlight?this.hot.set(i,rgb(s.highlight===true?'#ff7a1a':s.highlight)):this.hot.delete(i);this.#write(i)}}this.#push()}
  clear(what='highlight'){const m=what==='highlight'?this.hot:what==='color'?this.own:this.hidden,k=[...(m.keys?.()??m)];m.clear();k.forEach(i=>this.#write(i));this.#push()}
  #write(i){const c=this.hot.get(i)||this.own.get(i)||this.base.subarray(i*3,i*3+3),o=i*4;this.data[o]=c[0];this.data[o+1]=c[1];this.data[o+2]=c[2];this.data[o+3]=this.hidden.has(i)||this.mask[i]?0:this.repl.has(i)?15:255;this.dirty?.add(i>>10)}
  // дома, вместо которых сейчас стоит детальная модель: меняется без перестройки, геометрия участка не трогается
  setReplaced(s){const o=this.repl;let c=false;this.repl=s;for(const i of new Set([...o,...s]))if(o.has(i)!==s.has(i)){this.#write(i);c=true}if(c)this.#push();return c}
  // доля перехода к новому виду; true — переход ещё идёт
  step(){const q=Math.min(1,(clock()-this.t0)/STATE),o=this.uMix.value;this.uMix.value=q*q*(3-2*q);return o<1}
  // новый вид становится целью перехода, прежним считается то, что видно сейчас. Трогаются только строки, где что-то поменялось
  #push(){this.step();const m=this.uMix.value,p=this.prev,w=this.was,d=this.data,R=this.W*4,old=this.stale,rows=new Set([...old,...this.dirty]),part=(t,a)=>{if(t.sent)t.addUpdateRange(a,R)};   // первый раз таблица уходит целиком
    this.shape=false;
    for(const r of rows){const a=r*R,z=a+R;
      if(old.has(r)){if(m>=1)p.set(w.subarray(a,z),a);else for(let i=a;i<z;i++)if(p[i]!==w[i])p[i]=(i&3)===3?Math.round((p[i]>>4)+((w[i]>>4)-(p[i]>>4))*m)<<4|Math.round((p[i]&15)+((w[i]&15)-(p[i]&15))*m):p[i]+(w[i]-p[i])*m;part(this.texPrev,a)}
      if(!this.shape)for(let i=a+3;i<z;i+=4)if(p[i]!==d[i]){this.shape=true;break}
      if(this.dirty.has(r)){w.set(d.subarray(a,z),a);part(this.tex,a)}}
    this.stale=m>=1?this.dirty:rows;this.dirty=new Set();this.t0=clock();this.uMix.value=0;this.texPrev.needsUpdate=this.tex.needsUpdate=true;this.listeners.forEach(f=>f())}
  on(f){this.listeners.add(f);return()=>this.listeners.delete(f)}
}
export const rgb=c=>{if(Array.isArray(c))return c;const k=new THREE.Color(c).getHex(THREE.SRGBColorSpace);return[k>>16,k>>8&255,k&255]};
