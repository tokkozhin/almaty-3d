// Панель слоёв: секции → группы → пункты. У каждой группы общий тогл: включено всё, часть или ничего.
// Состояние панель не хранит: спрашивает у пунктов через get() и меняет через set(), поэтому не расходится с картой.
import {P} from './icons.js';
const E=(t,c,...k)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...k.filter(x=>x!=null));return e};
const icon=(n,c='')=>{const s=E('span','li '+c);s.innerHTML=`<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="${P[n]||P.other}"/></svg>`;return s};
export function makeLayers(root,sections){
  const rows=[];                                                                // все строки с тоглами, их обновляет sync
  const leaves=n=>n.kids?n.kids.flatMap(leaves):[n];
  const check=(n,fn)=>{const i=E('input','tg');i.type='checkbox';i.setAttribute('aria-label',n.title);i.onchange=()=>{fn(i.checked);sync()};return i};
  function leaf(n){const i=check(n,v=>n.set(v)),l=E('label','ly',n.icon?icon(n.icon):null,E('span','lt',n.title),n.count!=null?E('span','ln',n.count.toLocaleString('ru')):null,i);i.setAttribute('role','switch');rows.push(()=>{i.checked=n.get();l.classList.toggle('off',!i.checked)});return l}
  // общий тогл: если включено не всё — включает всё, иначе всё выключает
  function group(n,deep){const L=n.master?[n.master]:leaves(n),sub=E('small'),body=E('div','lk',...n.kids.map(k=>k.kids?group(k,true):leaf(k)),n.extra),b=E('button','lh',icon(n.icon),E('span','lt',n.title,sub),icon('chev','cv')),i=check(n,()=>{const on=!L.every(l=>l.get());for(const l of L)if(l.get()!==on)l.set(on)}),g=E('div',deep?'lg2':'lg1',E('div','lr',b,i),body);
    b.type='button';body.hidden=true;b.setAttribute('aria-expanded',false);b.onclick=()=>{body.hidden=!body.hidden;b.setAttribute('aria-expanded',!body.hidden)};
    rows.push(()=>{const c=L.filter(l=>l.get()).length;i.checked=c===L.length;i.indeterminate=c>0&&c<L.length;g.classList.toggle('off',!c);const t=!c?'Выключено':c<L.length?`Включено ${c} из ${L.length}`:n.sub||'Всё включено',x=c&&n.note?.();sub.textContent=x?t+', '+x:t});return g}
  root.replaceChildren(...sections.map(s=>E('section','ls',E('h3','',s.title),E('div','lb',...s.kids.map(k=>group(k))))));
  function sync(){rows.forEach(f=>f())}
  sync();return{sync}
}
