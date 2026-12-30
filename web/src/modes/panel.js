// Раздел «Режимы»: карточка на режим — тогл, наборы, быстрые действия и группы ползунков. Собирается по описанию режима, своего кода для панели режиму не нужно.
import {defaults,KEY} from './registry.js'
import {ico} from '../icons.js'
const E=(t,c,...k)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...k.filter(x=>x!=null));return e},B=(t,f,c='b')=>{const b=E('button',c,t);b.type='button';b.onclick=f;return b}
const tog=(name,set)=>{const i=E('input','tg');i.type='checkbox';i.setAttribute('role','switch');i.setAttribute('aria-label',name);i.onchange=()=>set(i.checked);return i}
// ромбик ключа для панели «Съёмка»: виден, только пока открыт ролик, оживляет его film/studio.js
export const mark=(k,title)=>{const b=B('',null,'kf');b.dataset.k=k;b.title='Ключ: '+title;b.setAttribute('aria-label','Поставить ключ: '+title);return b}
export function makePanel(root,modes,ctx){
  const rows=[]
  for(const q of modes.all){
    const m=q.m,def=defaults(m),mine=E('div','mpre'),body=E('div','mbody'),main=tog(m.title,on=>modes.set(q.id,on)),R=[];rows.push([q,R])
    R.push(()=>{main.checked=q.on;card.classList.toggle('off',!q.on);body.hidden=!q.on})
    const card=E('section','mode',E('label','mhead',m.icon?E('span','cico',ico(m.icon)):null,E('span','lt',m.title,E('small','',m.about||'')),main),body)
    if(m.actions)body.append(E('h4','',m.acts||'Время и ракурс'),E('div','mpre',...m.actions.map(a=>{const b=B(a.title,()=>a.run(ctx));if(a.icon)b.prepend(ico(a.icon));return b})))
    body.append(E('h4','','Наборы'),mine)
    const same=p=>{const a={...def,...p};return Object.keys(def).every(k=>a[k]===q.v[k])};let names=''
    R.push(()=>{const n=JSON.stringify(Object.keys(q.mine));if(n!==names||!mine.childNodes.length){names=n;mine.replaceChildren(...Object.keys(m.presets||{}).map(n=>Object.assign(B(n,()=>modes.preset(q.id,n)),{p:()=>m.presets[n]})),...Object.keys(q.mine).map(n=>{const x=B('×',()=>modes.drop(q.id,n),'mx');x.setAttribute('aria-label','Удалить набор '+n);return Object.assign(E('span','mown',B(n,()=>modes.preset(q.id,n)),x),{p:()=>q.mine[n]})}))}
      for(const b of mine.childNodes)(b.tagName==='BUTTON'?b:b.firstChild).setAttribute('aria-pressed',!!b.p()&&same(b.p()))})
    for(const g of m.params||[]){
      const box=E('div','mrows'),sw=g.on&&tog(g.title,v=>modes.tune(q.id,{[g.on]:v})),fold=g.items.length>0,h=E(fold?'button':'span','mfold',E('span','mgt',g.icon?ico(g.icon):null,g.title)),sec=E('div','mgr',E('div','mgh',g.on?mark(q.id+'.'+g.on,g.title):null,h,sw),box)
      if(fold){h.type='button';box.hidden=true;h.setAttribute('aria-expanded',false);h.onclick=()=>{box.hidden=!box.hidden;h.setAttribute('aria-expanded',!box.hidden)}}
      R.push(()=>{if(sw)sw.checked=q.v[g.on];sec.classList.toggle('off',!!g.on&&!q.v[g.on])})
      if(g.presets){   // the group's own presets: they change only its sliders, the rest of the frame stays
        const base=Object.fromEntries(g.items.map(i=>[i[0],i[5]])),row=E('div','mpre gpre');box.append(row)
        for(const [n,p] of Object.entries(g.presets)){const w={...base,...p},b=B(n,()=>modes.tune(q.id,{...w,...(g.on?{[g.on]:true}:{})}));row.append(b);R.push(()=>b.setAttribute('aria-pressed',(!g.on||q.v[g.on])&&Object.keys(w).every(k=>q.v[k]===w[k])))}
      }
      for(const [k,title,lo,hi,step,d,unit,hint] of g.items){
        const r=E('input','rng'),n=E('input','mnum0'),back=B('↺',()=>modes.tune(q.id,{[k]:d}),'mx'),l=E('div','msl',E('span','',mark(q.id+'.'+k,title),title,back),E('span','mval',n,unit||''),r)
        back.title='Вернуть '+d+(unit?' '+unit:'');back.setAttribute('aria-label',title+': вернуть по умолчанию');if(hint)l.title=hint
        Object.assign(r,{type:'range',min:lo,max:hi,step});Object.assign(n,{type:'number',min:lo,max:hi,step});r.setAttribute('aria-label',title);n.setAttribute('aria-label',title+', число')
        r.oninput=()=>modes.tune(q.id,{[k]:+r.value});n.onchange=()=>{if(n.value!=='')modes.tune(q.id,{[k]:+n.value});n.value=q.v[k]}
        R.push(()=>{r.value=q.v[k];if(document.activeElement!==n)n.value=q.v[k];back.style.visibility=q.v[k]===d?'hidden':''});box.append(l)
      }
      body.append(sec)
    }
    const name=E('input','t');name.placeholder='Название своего набора';name.maxLength=30;name.setAttribute('aria-label',name.placeholder)
    const said=E('div','dim');said.setAttribute('role','status')
    // без названия или с именем готового набора подбирается свободное имя
    const free=n=>{const own=!!n;n||='Мой набор';if(own&&!m.presets?.[n])return n;let i=own?2:1;while(m.presets?.[n+' '+i]||q.mine[n+' '+i])i++;return n+' '+i}
    const keep=()=>{const n=free(name.value.trim()),ok=modes.keep(q.id,n);name.value='';said.textContent=ok?`Набор «${n}» сохранён. Он вверху карточки, в разделе «Наборы».`:`Набор «${n}» останется только до перезагрузки: браузер не разрешил запись.`};name.onkeydown=e=>{if(e.key==='Enter')keep()}
    body.append(E('div','row msave',name,B('Сохранить',keep,'b fix')),said,B('Сбросить всё',()=>modes.tune(q.id,def),'b mall'));root.append(card)
  }
  const show=q=>{for(const [o,R] of rows)if(!q||o===q)R.forEach(f=>f())};modes.on(show);show();addEventListener('storage',e=>{if(e.key===KEY)modes.sync()})
}
