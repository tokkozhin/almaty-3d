// Движение грунта по Sentinel-1 (insar_pack.py): красит землю и отвечает на вопрос «сколько мм в год в этой точке».
// Скорость относительная: ноль — медиана устойчивой застройки города.
import * as THREE from 'three';
// границы шкалы, мм/год: минус — оседает, плюс — поднимается
export const SCALE=[[-6,'#8c1d2f'],[-3,'#d9553f'],[-1.5,'#f3b28a'],[0,'#f4f2ec'],[1.5,'#9fc6e6'],[3,'#4b86c6'],[6,'#1f3f87']];
const hex=c=>{const n=parseInt(c.slice(1),16);return[n>>16,n>>8&255,n&255]},ST=SCALE.map(([v,c])=>[v,hex(c)]);
export const colorAt=v=>{if(v<=ST[0][0])return ST[0][1];for(let i=1;i<ST.length;i++)if(v<=ST[i][0]){const [a,p]=ST[i-1],[b,q]=ST[i],k=(v-a)/(b-a);return p.map((x,j)=>x+(q[j]-x)*k)}return ST.at(-1)[1]};
export function makeMotion({data,tint}){
  if(!data)return null;
  const {x0,y0,w,h,step,k}=data,D=Int8Array.from(atob(data.d),c=>c.charCodeAt(0)),NO=-128,px=new Uint8Array(w*h*4);   // строки идут с юга на север
  for(let i=0;i<w*h;i++)if(D[i]!==NO){const c=colorAt(D[i]*k);px[i*4]=c[0];px[i*4+1]=c[1];px[i*4+2]=c[2];px[i*4+3]=255}
  const T=new THREE.DataTexture(px,w,h,THREE.RGBAFormat);T.colorSpace=THREE.SRGBColorSpace;T.magFilter=T.minFilter=THREE.NearestFilter;T.needsUpdate=true;tint.uMov.value=T;tint.uMb.value.set(x0,y0,w*step,h*step);
  return{info:data,part(x){tint.uMk.value=x},at(x,y){const i=Math.floor((x-x0)/step),j=Math.floor((y-y0)/step);if(i<0||j<0||i>=w||j>=h)return null;const v=D[j*w+i];return v===NO?null:v*k}}
}
