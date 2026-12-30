// The visibility check may hide only what is inside its columns: node --test web/hull.test.mjs
import test from 'node:test'
import assert from 'node:assert/strict'
import {Hull} from './src/hull.js'
let s=5;const rnd=(a,b)=>a+(b-a)*((s=s*16807%2147483647)/2147483647)
const inside=(h,x,y,z)=>{for(let i=0;i<h.length;i+=6)if(x>=h[i]-.01&&y>=h[i+1]-.01&&z>=h[i+2]-.01&&x<=h[i+3]+.01&&y<=h[i+4]+.01&&z<=h[i+5]+.01)return true;return false}
test('Columns contain every point of triangles and quads',()=>{
  for(let k=0;k<60;k++){
    const o=[rnd(-9000,9000),rnd(-9000,9000),rnd(600,900)],p=Array.from({length:12},()=>rnd(-200,200)),h=new Hull(44).tris(p,3,[0,1,2,1,2,3],o,.5).take(),q=new Hull(44).quads(p,3,1,o,.5).take()
    for(let n=0;n<200;n++){let a=rnd(0,1),b=rnd(0,1);if(a+b>1){a=1-a;b=1-b}const v=[0,1,2].map(c=>o[c]+.5*(p[c]*(1-a-b)+p[3+c]*a+p[6+c]*b));assert.ok(inside(h,...v)&&inside(q,...v))}
  }
})
test('Columns contain turned cubes, centred and standing',()=>{
  for(let k=0;k<60;k++){
    const t=rnd(0,6.28),l=rnd(1,90),w=rnd(1,60),e=rnd(1,40),C=Math.cos(t),S=Math.sin(t),x=rnd(-900,900),y=rnd(-900,900),m=[C*l,S*l,0,0,-S*w,C*w,0,0,0,0,e,0,x,y,700,1]
    for(const flat of [false,true]){const h=new Hull(104).cubes(m,1,flat).take();for(let n=0;n<60;n++){const a=rnd(-.5,.5),b=rnd(-.5,.5),c=rnd(0,1)-(flat?0:.5);assert.ok(inside(h,x+C*l*a-S*w*b,y+S*l*a+C*w*b,700+e*c))}}
  }
})
test('Nothing in — nothing out',()=>assert.equal(new Hull(44).take(),null))
