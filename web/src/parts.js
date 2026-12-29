// Доля показа каждого слоя, 0…1: тогл в панели ведёт её плавно, ролик ставит сам на каждый кадр (film/path.js: fades).
// Пока доля больше нуля, слой ещё рисуется. Точные модели домов растворяются по одной своими часами (fade.js), здесь у них только «включено».
import {tween} from './fade.js'
export const MODELS=new Set(['detailed','district'])
export function makeParts(layers,apply){
  const P={},tw=new Map(),pin=new Set();let seen=''
  for(const l of layers){P[l.id]=l.visible?1:0;tw.set(l.id,tween(P[l.id],x=>{P[l.id]=x}))}
  const shown=id=>{const l=layers.find(l=>l.id===id);return MODELS.has(id)?l.visible:l.visible||P[id]>0}
  // true — сменился состав того, что рисуется
  function push(){apply(P);const k=layers.map(l=>+shown(l.id)).join('');if(k===seen)return false;seen=k;return true}
  return{P,shown,push,
    // шаг обычной карты: 0 — стоит, 1 — слой проявляется, 2 — сменился состав
    step(dt){let a=false;for(const l of layers){if(pin.has(l.id))continue;const t=tw.get(l.id);t.to=l.visible?1:0;if(MODELS.has(l.id)){if(t.v!==t.to){t.jump();a=true}}else a=t.step(dt)||a}return a?push()?2:1:0},
    // ролик: доли всех слоёв на этот кадр
    pose(Q){for(const l of layers){const x=Q[l.id]??(l.visible?1:0);P[l.id]=x;pin.add(l.id)}return push()},
    // тогл тронули рукой: слой снова идёт сам, с того места, где стоит
    free(id){if(!pin.delete(id))return;const t=tw.get(id);t.v=t.to=P[id]},
    rest(){for(const l of layers){pin.delete(l.id);const t=tw.get(l.id);t.v=t.to=P[l.id]=l.visible?1:0}return push()}
  }
}
