// Режимы — подключаемые модули. Папка modes/<имя>/index.js с описанием сама появляется в разделе «Режимы».
//
// export default {
//   id, title, about, order,                       order — порядок применения: меньшие раньше
//   params:[{title, on:'ключ', items:[[ключ, название, от, до, шаг, по умолчанию, единица, пояснение]]}],   on — тогл группы, необязателен (off:true — выключен по умолчанию)
//                                                  у группы могут быть свои presets: такой набор меняет только её ползунки
//   presets:{'Название':{ключ:значение}},          чего нет в наборе, берётся по умолчанию
//   actions:[{title, run(ctx)}], acts,            acts — заголовок кнопок, без него «Время и ракурс»
//   make(ctx) → {apply(env,v,k,ctx), stop()}       apply меняет числа env (stage/env.js); k — доля показа 0…1, при k=0 env меняться не должен
// }
import {tween} from '../fade.js'
const KEY='almaty.modes'
export const spec=m=>{const s=new Map();for(const g of m.params||[]){if(g.on)s.set(g.on,{def:!g.off,bool:true});for(const [k,,lo,hi,step,def] of g.items)s.set(k,{lo,hi,step,def})}return s}
export const defaults=m=>Object.fromEntries([...spec(m)].map(([k,p])=>[k,p.def]))
// чужое или испорченное значение не проходит: остаётся прежнее
export function clean(m,from,base=defaults(m)){const o={...base};for(const [k,p] of spec(m)){const v=from?.[k];if(p.bool){if(typeof v==='boolean')o[k]=v}else if(Number.isFinite(v))o[k]=Math.min(p.hi,Math.max(p.lo,v))}return o}

export {KEY}
export function makeModes(list,{ctx={},store=globalThis.localStorage,changed=()=>{},warm}={}){
  const read=()=>{try{return JSON.parse(store.getItem(KEY))||{}}catch{return{}}},own=(m,s)=>Object.fromEntries(Object.entries(s?.mine||{}).map(([n,v])=>[n,clean(m,v)])),saved=read()
  const all=[...list].sort((a,b)=>(a.order??50)-(b.order??50)||a.id.localeCompare(b.id)).map(m=>{const s=saved[m.id]||{};return{m,id:m.id,on:false,k:tween(0,()=>{},.6),v:clean(m,s.v),mine:own(m,s),run:null}})
  const by=new Map(all.map(q=>[q.id,q])),get=id=>{const q=by.get(id);if(!q)throw new Error('Нет режима '+id);return q}
  // пишется только изменённое поверх того, что уже лежит: другая вкладка могла сохранить свои наборы. false — браузер не дал записать
  const save=(q,edit)=>{const s=read(),mine={...s[q.id]?.mine};edit?.(mine);s[q.id]={v:q.v,mine};try{store.setItem(KEY,JSON.stringify(s));return true}catch{return false}},subs=new Set(),tell=q=>{subs.forEach(f=>f(q));changed()}
  let hidden=false
  return{
    all,get,on:f=>subs.add(f),
    async set(id,on){const q=get(id);if(q.on===on)return;q.on=on;tell(q);if(on){if(warm)await warm();if(!q.on)return;q.run??=q.m.make(ctx)}q.k.to=on&&!hidden?1:0;changed()},
    tune(id,v){const q=get(id);q.v=clean(q.m,v,q.v);q.keep||save(q);tell(q)},
    // набор: готовый или свой
    preset(id,name){const q=get(id),p=q.mine[name]||q.m.presets?.[name];if(!p)return false;q.v=clean(q.m,p);q.keep||save(q);tell(q);return true},
    keep(id,name){const q=get(id);const v=q.mine[name]={...q.v},ok=save(q,o=>{o[name]=v});tell(q);return ok},
    drop(id,name){const q=get(id);delete q.mine[name];save(q,o=>{delete o[name]});tell(q)},
    // съёмка ролика: значения и сила режима на этот кадр. До unpose ничего не сохраняется в браузере, и ползунки меняют только показ. unpose возвращает настройки пользователя
    pose(id,v,k){const q=get(id);q.keep??={v:q.v,on:q.on};q.v=clean(q.m,v);q.on=k>0;q.k.v=q.k.to=k;if(q.on)q.run??=q.m.make(ctx)},
    tell:id=>subs.forEach(f=>f(get(id))),   // обновить ползунки после pose
    unpose(){for(const q of all)if(q.keep){q.v=q.keep.v;q.on=q.keep.on;q.k.v=q.k.to=q.on&&!hidden?1:0;q.keep=null;tell(q)}},
    // наборы, сохранённые в другой вкладке
    sync(){const s=read();for(const q of all){q.mine=own(q.m,s[q.id]);tell(q)}},
    // на плоской карте режимы прячутся, но остаются включёнными
    hide(on){hidden=on;for(const q of all)if(q.run)q.k.to=q.on&&!on?1:0},
    step(dt){let a=false;for(const q of all)a=q.k.step(dt)||a;return a},
    // состояние сцены на этот кадр; null — ни одного режима нет, карта рисует сама
    frame(env){let any=false;for(const q of all){const x=q.k.v;if(!q.run||x<=0)continue;if(!any)env=env();any=true;q.run.apply(env,q.v,x*x*(3-2*x),ctx)}for(const q of all)if(q.run&&!q.on&&q.k.v<=0){q.run.stop?.();q.run=null}return any?env:null}
  }
}
