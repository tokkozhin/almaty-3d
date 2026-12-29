// Слой «Цвета»: из чего сделан дом. Номера цветов крыши и стен на каждый дом готовит looks.py, здесь — таблица для шейдера, палитры и общая функция paint().
// Таблица отдельна от uState: состояние дома (подсветка, ручной цвет, раскраска по данным) остаётся главнее вида.
import {now as clockMs} from './time.js'
import * as T from 'three'
// тип фасада для рисунка (facade.js) — догадка по назначению, высоте и этажности: 1 панель, 2 кирпич, 3 новый дом, 4 офис и торговля, 5 частный, 6 общественный, 7 склад
const STYLE=(kind,h,lv,r)=>kind==='Частный дом'||kind==='Здание'&&h<8?5:/^(Производство|Склад|Гаражи|Навес|Служебное|Стройка)$/.test(kind)?7:/^(Жилой дом|Общежитие)$/.test(kind)?(lv||h/3)<=5.5?r<9?2:1:(lv||h/3)<=9.5?r<4?2:1:3:/^(Торговля|Коммерция|Офисы|Гостиница|Транспорт)$/.test(kind)?4:6
const COLORS=40,WALLS=511,PANES=7,GLOW=.3   // место в палитрах: крыши — uniform, стены — последняя строка uLook (номер — девять бит: старший лежит в старшем бите номера крыши); ступеней «стена → стекло»; за сколько секунд стена становится стеклом
// материал четырёхугольника у стен (mesher.js: MAT) лежит в дробной части номера дома, шаг 1/32
// облицовка моделей со своим цветом, номера с 6 (meshkit.py: WHITE…LIGHT), линейный цвет. С 12 по 14 — стекло, с 17 — светящееся
export const SKIN=[[.70,.70,.675],[.37,.38,.385],[.36,.25,.085],[.30,.135,.065],[.016,.017,.019],[.41,.36,.29],[.10,.16,.19],[.035,.085,.095],[.06,.07,.07],[.40,.40,.385],[.10,.105,.115],[.80,.80,.78],[.80,.25,.03],[.04,.22,.66],[.62,.035,.03],[.78,.79,.80],[.235,.11,.072],[.50,.485,.44]]
export const PAINT=`uniform highp sampler2D uLook;uniform vec3 uRoofs[${COLORS}];uniform float uReal;
vec3 wallAt(float i){vec3 s=texelFetch(uLook,ivec2(int(min(i,${WALLS-1}.)),textureSize(uLook,0).y-1),0).rgb;return mix(s/12.92,pow((s+.055)/1.055,vec3(2.4)),step(vec3(.04045),s));}
const vec3 SKIN[${SKIN.length}]=vec3[${SKIN.length}](${SKIN.map(c=>`vec3(${c.map(x=>x.toFixed(3))})`)});
const vec3 PANE=vec3(.085,.125,.155),FRAME=vec3(.72,.71,.68);
// state — цвет состояния (линейный), own — насколько он главнее вида; up — смотрит вверх; mat: −1 обычный объём или модель, 0 стена, 1 крыша, 2 рама, 3 стекло
vec4 looked=vec4(0.);
vec3 paint(vec3 state,float own,bool up,float mat){
  if(uReal<=0.)return state;
  int fi=int(fid+.1);bool plain=fract(fid)<.2;
  vec4 k=floor(texelFetch(uLook,ivec2(fi%WIDTH,fi/WIDTH),0)*255.+.5);float shift=floor(k.a/16.)/15.-.5,pane=mod(k.a,8.)/${PANES}.,wn=k.g+256.*step(128.,k.r);k.r=mod(k.r,128.);
  looked=k;int made=plain?0:int((fract(fid)-.25)*32.+.5);if(mat>-.5)made=0;
  bool free=fi>=HOUSES;   // сооружение без своего дома: обе краски — из палитры стен
  vec3 c;
  if(made>5)c=SKIN[min(made-6,${SKIN.length-1})];
  else if(made==1||made==2||mat>2.5&&mat<3.5||mat>4.5)c=PANE*(1.+shift*.5);
  else if(made==3)c=vec3(.36,.37,.38);else if(made==4)c=vec3(.17,.165,.16);else if(made==5)c=wallAt(wn+1.);   // второй цвет дома: в палитре следом за первым
  else if(mat>1.5&&mat<2.5)c=FRAME;
  else if(mat>.5&&mat<1.5||mat<-.5&&up)c=(free?wallAt(k.r):uRoofs[int(k.r)])*(1.+shift*.16);
  else{c=wallAt(wn)*(1.+shift*vec3(.22,.18,.10));if(mat<-.5&&plain)c=mix(c,PANE*(1.+shift*.5),pane);}
  if(made<17||made>21)c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,made>5?.9:.84);   // выгоревшая краска, а не игрушечная
  return mix(state,c,uReal*(1.-own));
}
`
export function makeLooks(raw,H,un16,store){
  const n=store.n,W=store.W,rows=store.H+1,data=new Uint8Array(W*rows*4),roof=Array.from({length:COLORS},()=>new T.Color(1,1,1));data.fill(255,W*store.H*4)
  const {k:bk,h:bh,l:bl}=store.db.b,kinds=store.db.kinds;let objects={}
  if(raw){
    const l=new DataView(raw).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,l))),S=['ik','i0','i1','i2'].map(k=>un16(k));let sum=0
    for(let m=0;m<4;m++)for(let i=0,a=S[m];i<a.length;i++)sum=sum+Math.imul(Math.imul(i,2654435761)+m*2+1,a[i])|0
    if(h.v===1&&h.n===n&&h.sum===sum>>>0){
      objects=h.objects||{};const a=new Uint8Array(raw,4+l);h.roof.forEach((c,i)=>roof[i].set(c));h.wall.forEach((c,i)=>{const v=parseInt(c.slice(1),16),o=(W*store.H+i)*4;data[o]=v>>16;data[o+1]=v>>8&255;data[o+2]=v&255})
      for(let i=0;i<n;i++){   // оттенок — от id, а не от места в списке: при пересборке карты он не меняется
        let q=S[1][i]*31^S[2][i]*17^S[3][i];q=Math.imul(q^q>>>15,2654435761);const o=i*4
        data[o]=a[i];data[o+1]=a[n+i];data[o+3]=(q>>>28)<<4|(/^(Торговля|Коммерция)$/.test(kinds[bk[i]])&&bh[i]<350?8:0)   // 8 — торговля: вечером стекло светится изнутри
        const h=bh[i]/10,p=bl[i]?h/bl[i]:3.05;data[o+2]=STYLE(kinds[bk[i]],h,bl[i],q>>>24&15)|Math.round((Math.min(4.6,Math.max(2.6,p))-2.5)/.07)<<3
      }
    }else console.warn('looks.gzbin не от этой карты: дома останутся белыми. Запустите looks.py')
  }
  const tex=new T.DataTexture(data,W,rows,T.RGBAFormat);tex.needsUpdate=true;let sent=false;tex.onUpdate=()=>{sent=true}
  const live=new Map();let at=0   // группа домов (клетка) → {list, q: 0…1, to}
  const put=(g,v)=>{if(v===g.v)return false;g.v=v;const rows=new Set();for(const f of g.list){const o=f*4+3;data[o]=data[o]&248|v;rows.add(f/W|0)}if(sent)for(const r of rows)tex.addUpdateRange(r*W*4,W*4);tex.needsUpdate=true;return true}
  return{
    uni:{uLook:{value:tex},uRoofs:{value:roof},uReal:{value:0}},fade:GLOW,data,
    // строка таблицы для модели без своего дома (districts/<район>/objects.json); f — свободный номер после домов
    extra(f,id){const c=objects[id]||[0,0],o=f*4;if(o+4>W*store.H*4)throw new Error('looks: кончились строки для сооружений, увеличьте запас в store.js');data[o]=c[0];data[o+1]=c[1];data[o+2]=6;data[o+3]=8<<4;tex.needsUpdate=true},
    // обычная стена этих домов — стекло, пока перед ней стоят проёмы. now — сразу, без перехода
    glass(key,list,on,now){let g=live.get(key);if(!g){if(!on)return;live.set(key,g={list,q:0,to:0,v:0})}g.to=on?1:0;if(now){g.q=g.to;put(g,g.to*PANES);if(!g.to)live.delete(key)}},
    paned:key=>(live.get(key)?.q??0)>0,
    step(){const t=clockMs(),dt=Math.min(.05,(t-at)/1000);at=t;let any=false;for(const [k,g] of live){if(g.q===g.to){if(!g.to)live.delete(k);continue}g.q=g.to>g.q?Math.min(1,g.q+dt/GLOW):Math.max(0,g.q-dt/GLOW);any=put(g,Math.round(g.q*PANES))||any}return any&&this.uni.uReal.value>0}
  }
}
