import {segments,along} from './groundwork.js'
import {METAL,WOOD,PLAY,JET} from './mesher.js'

// Парки и скверы: скамьи, урны, столы, навесы, игровые комплексы, памятники, фонтаны, живые изгороди (zone_ground.py → props, rims, hedges).
// Местные оси предмета: u вдоль, v к дорожке. Всё из брусков solid, поэтому клетка добавляет не больше трёх вызовов.
const GREY=0xdfe1e2,DARK=0xc9cdcf,WHITE=0xffffff
const MAKE={
  bench(b){for(const v of [-.16,0,.16])b(0,v,.44,1.7,.13,.05);for(const z of [.62,.78])b(0,-.27,z,1.7,.05,.12);for(const u of [-.7,.7]){b(u,0,.22,.07,.45,.42,GREY);b(u,-.27,.6,.07,.06,.5,GREY)}},
  bin(b){b(0,0,.42,.4,.4,.7,GREY);b(0,0,.82,.46,.46,.08)},
  table(b){b(0,0,.74,1.7,.75,.06);for(const v of [-.72,.72])b(0,v,.44,1.7,.28,.05);for(const u of [-.6,.6]){b(u,0,.36,.08,.6,.72,GREY);b(u,0,.4,.06,1.5,.06,GREY)}},
  shelter(b){b(0,0,2.55,4.2,1.9,.12);b(0,-.85,1.3,4,.06,2.2,GREY);for(const u of [-1.95,1.95])for(const v of [-.8,.8])b(u,v,1.27,.09,.09,2.5,GREY);b(0,-.45,.45,3,.4,.06)},
  tap(b){b(0,0,.5,.3,.3,1);b(0,.2,.95,.22,.35,.08,GREY)},
  statue(b){b(0,0,.2,2.4,2.4,.4);b(0,0,1.1,1.2,1.2,1.5,GREY);b(0,0,2.45,.62,.45,1.2);b(0,0,3.3,.8,.4,.6);b(0,0,3.8,.32,.32,.4)},
  gym(b){for(const u of [-1.6,0,1.6])b(u,0,1.25,.1,.1,2.5,GREY);b(0,0,2.45,3.3,.07,.07);b(-.8,0,1.6,1.6,.06,.06);b(2.6,.4,.5,.5,1.4,.1);b(2.6,.4,.25,.1,.1,.5,GREY)},
  // башенка с горкой: v — направление спуска
  slide(b){for(const u of [-.65,.65])for(const v of [-.65,.65])b(u,v,1.45,.1,.1,2.9,GREY);b(0,0,1.3,1.4,1.4,.1);b(0,0,2.95,1.8,1.8,.14);b(0,0,3.12,1.1,1.1,.22);for(const u of [-.7,.7])b(u,0,1.75,.05,1.3,.5);for(let i=0;i<7;i++)b(0,.85+i*.36,1.25-i*.185,.62,.4,.07);for(let i=0;i<5;i++)b(0,-.85-i*.24,1.1-i*.25,.8,.24,.06,GREY)},
  swing(b){for(const u of [-1.7,1.7])for(const v of [-.6,.6])b(u,v,1.1,.09,.09,2.2,GREY);b(0,0,2.25,3.6,.1,.1);for(const u of [-1.7,1.7])b(u,0,2.15,.08,1.3,.08,GREY);for(const u of [-.75,.75]){b(u,0,.5,.5,.24,.05);for(const d of [-.22,.22])b(u+d,0,1.36,.025,.025,1.7,DARK)}},
  climb(b){for(let i=0;i<7;i++){const t=Math.PI*i/6,u=-1.5*Math.cos(t),z=.1+1.7*Math.sin(t);for(const v of [-.6,.6])b(u,v,z,.16,.08,.45,GREY);b(u,0,z+.1,.07,1.2,.07)}},
  spring(b){for(const u of [-1,1]){b(u,0,.25,.14,.14,.5,DARK);b(u,0,.6,.75,.24,.26);b(u+.3,0,.85,.12,.4,.3)}},
  bump(b,s){for(let i=0;i<5;i++)b(0,0,.06+i*.13,s*(1.5-i*.22),2.4*(1.1-i*.16),.14)}
}
// из чего светлые части предмета и из чего серые (GREY, DARK)
const OF={bench:[WOOD,METAL],table:[WOOD,METAL],bin:[METAL,METAL],shelter:[METAL,METAL],tap:[0,METAL],gym:[METAL,METAL],slide:[PLAY,METAL],swing:[PLAY,METAL],climb:[PLAY,PLAY],spring:[PLAY,METAL]}
export function furnish(site,solid,gz,rise){
  for(const [kind,x,y,a,s] of site.props||[]){
    const c=Math.cos(a),n=Math.sin(a),z=gz(x,y),k=/slide|swing|climb|spring|gym/.test(kind)?'pitches':'paths'
    MAKE[kind]?.((u,v,h,w,d,t,color=WHITE)=>solid(k,x+c*u-n*v,y+n*u+c*v,z+h,w,d,t,a,color,0,OF[kind]?.[color===WHITE?0:1]||0),s)
  }
  for(const p of site.hedges||[])along(p,1.5,(at,a)=>{const q=at();solid('green',...q,gz(...q)+.45,1.55,.8,.9,a,WHITE,rise(q,a))})
  for(const p of site.rims||[]){   // фонтан: каменный борт и струи
    segments(p,(at,l,a)=>{const q=at(l/2);solid('paths',...q,gz(...q)+.18,l+.3,.4,.55,a)})
    const X=p.map(q=>q[0]),Y=p.map(q=>q[1]),x=(Math.min(...X)+Math.max(...X))/2,y=(Math.min(...Y)+Math.max(...Y))/2,r=Math.min(Math.max(...X)-Math.min(...X),Math.max(...Y)-Math.min(...Y))/2
    if(r<1.2)continue
    const h=Math.min(5,1+r*.45),n=Math.min(12,Math.round(r*2)),z=gz(x,y);solid('water',x,y,z+h/2-.3,.14,.14,h,0,WHITE,0,JET)
    for(let i=0;i<n;i++){const t=i/n*Math.PI*2;solid('paths',x+Math.cos(t)*r*.55,y+Math.sin(t)*r*.55,z+h*.25-.3,.09,.09,h*.5,t,WHITE,0,JET)}
  }
}
