// Дорожная разметка по готовым линиям клетки (roads.py): сплошные, пунктиры, двойная, стоп-линии, зебры, стрелки, жёлтый зигзаг остановок. Без Three.js.
import {LAY,PAINT,FLAT} from './mesher.js'

export const WHITE=0xf4f4f0,YELLOW=0xf0a818
// код линии → ширина, штрих и просвет в метрах (нет — сплошная), сдвиги от оси, цвет. Номера и размеры — по ГОСТ Р 51256 / СТ РК 1124
export const LINES={
  0:{w:.15,dash:[3,9]},            // 1.5 на магистрали
  1:{w:.13,dash:[3,6]},            // 1.5 на городской улице
  2:{w:.13,at:[-.15,.15]},         // 1.3 двойная сплошная
  3:{w:.12,dash:[2,4]},            // 1.5 на узкой улице
  4:{w:.14},                       // 1.2 край и полоса автобусов
  5:{w:.13},                       // 1.1 сплошная перед перекрёстком
  6:{w:.13,dash:[6,2]},            // 1.6 приближение к сплошной
  7:{w:.40},                       // 1.12 стоп-линия
  8:{w:.12,c:YELLOW}               // 1.17 остановка автобуса
}
const STEP=5   // длиннее кусок не бывает: иначе прямая полоса уйдёт под изгиб рельефа
/** ломаная с путём и поперечниками. p — точки [x, y] */
export function track(p){
  const n=p.length,S=[0],D=[];for(let i=1;i<n;i++){const x=p[i][0]-p[i-1][0],y=p[i][1]-p[i-1][1],l=Math.hypot(x,y)||1e-6;S.push(S[i-1]+l);D.push([x/l,y/l])}
  const N=p.map((_,i)=>{const a=D[Math.max(0,i-1)],b=D[Math.min(n-2,i)],x=a[0]+b[0],y=a[1]+b[1],l=Math.hypot(x,y)||1,k=Math.min(1.6,2/l);return[-y/l*k,x/l*k]})   // на повороте поперечник длиннее: ширина полосы не меняется
  let j=0
  return{l:S[n-1],S,at(u){while(j<n-2&&u>S[j+1])j++;while(j>0&&u<S[j])j--;const t=(u-S[j])/(S[j+1]-S[j]||1),a=p[j],b=p[j+1];return[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,N[j][0]+(N[j+1][0]-N[j][0])*t,N[j][1]+(N[j+1][1]-N[j][1])*t]}}
}
/** отрезки пути от a до b, порезанные на вершинах и через step метров */
export function stops(T,a,b,step=STEP){
  const o=[a];for(const s of T.S)if(s>a+.05&&s<b-.05)o.push(s);o.push(b)
  const r=[a];for(let i=1;i<o.length;i++){const n=Math.ceil((o[i]-o[i-1])/step);for(let k=1;k<=n;k++)r.push(o[i-1]+(o[i]-o[i-1])*k/n)}
  return r
}
/** одна линия разметки. s0 — путь, с которого начинается кусок: штрихи продолжаются через границы клеток. put(u, v, u2, v2, ширина) рисует полосу */
export function draw(code,s0,l,put){
  const L=LINES[code];if(!L)return
  for(const v of L.at||[0]){
    if(!L.dash){put(0,l,v,L.w);continue}
    const [on,off]=L.dash,P=on+off;for(let u=-(s0%P);u<l;u+=P){const a=Math.max(0,u),b=Math.min(l,u+on);if(b-a>.25)put(a,b,v,L.w)}
  }
}
const pairs=(q,k,x,y)=>{const o=[];for(let i=k;i<q.length;i+=2)o.push([x+q[i]/100,y+q[i+1]/100]);return o}
export {pairs}
// стрелка 1.18 в осях «вперёд, влево»: четырёхугольники
const quad=(a,b,c,d)=>[a,b,c,d],bar=(x0,y0,x1,y1,w)=>{const l=Math.hypot(x1-x0,y1-y0),p=-(y1-y0)/l*w/2,q=(x1-x0)/l*w/2;return quad([x0-p,y0-q],[x1-p,y1-q],[x1+p,y1+q],[x0+p,y0+q])}
const head=(x,y,a,L,W)=>{const c=Math.cos(a),s=Math.sin(a),P=(u,v)=>[x+c*u-s*v,y+s*u+c*v];return quad(P(0,-W/2),P(L,0),P(L,0),P(0,W/2))}
function arrow(m){
  const o=[bar(-2.5,0,m&1?1:.2,0,.16)];if(m&1)o.push(head(1,0,0,1.5,.55))
  for(const [k,s] of [[2,1],[4,-1]])if(m&k){const x=m&1?-.9:.15;o.push(bar(x,0,x+.75,s*.5,.16),head(x+.65,s*.45,s*1.05,1.1,.6))}
  return o
}
/** вся краска клетки. x, y — угол клетки, z(p, h) — точка на высоте h над землёй */
export function marking(M,site,x,y,z,ROAD){
  const H=ROAD+.03,pen=c=>M.pen(c,LAY.road|FLAT|PAINT)
  for(const q of site.marks||[]){
    const T=track(pairs(q,2,x,y));if(!(T.l>.05))continue
    pen(LINES[q[0]]?.c||WHITE)
    draw(q[0],q[1],T.l,(a,b,v,w)=>{
      let P=null
      for(const u of stops(T,a,b)){const [X,Y,nx,ny]=T.at(u),r=[X+nx*(v-w/2),Y+ny*(v-w/2)],l=[X+nx*(v+w/2),Y+ny*(v+w/2)];if(P)M.quad(z(P[0],H),z(r,H),z(l,H),z(P[1],H));P=[r,l]}
    })
  }
  for(const [X,Y,w,a,two] of site.crossings){   // 1.14.1: полосы 0,5 м через 0,5 м; у школ между белыми — жёлтые
    const c=Math.cos(a),s=Math.sin(a),P=(u,v)=>[X+c*u-s*v,Y+s*u+c*v],n=Math.max(2,Math.round((w-.5)/1)),e=(w-n+.5)/2
    for(let i=0;i<n*2-1;i++){if(i%2&&!two)continue;pen(i%2?YELLOW:WHITE);const v=-w/2+e+i*.5;for(const u of [-2,0])M.quad(z(P(u,v),H),z(P(u+2,v),H),z(P(u+2,v+.5),H),z(P(u,v+.5),H))}
  }
  pen(WHITE)
  for(const [X,Y,a,m] of site.arrows||[]){const c=Math.cos(a),s=Math.sin(a);for(const q of arrow(m))M.quad(...q.map(([u,v])=>z([X+c*u*1.3-s*v*1.3,Y+s*u*1.3+c*v*1.3],H)))}
}
