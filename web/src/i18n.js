// Russian / Kazakh / English interface. Russian is the source language: the code keeps its Russian strings,
// and in the other languages they are replaced on screen using i18n.en.js and i18n.kk.js.
// DOM text and attributes are translated automatically; canvas text and input values need t().
// Choice: ?lang=kk|ru|en, then the saved switch, then the first browser language we know.
import {EN,PATTERNS as EN_PATTERNS} from './i18n.en.js';
import {KK,PATTERNS as KK_PATTERNS} from './i18n.kk.js';
import {nameEn,nameKk} from './i18n.names.js';

const KEY='almaty.lang',browser=typeof document!=='undefined';
function detect(){
  if(!browser)return'ru';
  const known=l=>l==='ru'||l==='kk'||l==='en';
  const q=new URLSearchParams(location.search).get('lang');if(known(q))return q;
  try{const v=localStorage.getItem(KEY);if(known(v))return v}catch{}
  for(const l of navigator.languages){const c=l.slice(0,2).toLowerCase();if(known(c))return c;if(c==='be'||c==='uk'||c==='ky')return'ru'}
  return'en';
}
export const lang=detect(),en=lang==='en';
const DICT=lang==='kk'?KK:EN,PATTERNS=lang==='kk'?KK_PATTERNS:EN_PATTERNS,NAME=lang==='kk'?nameKk:nameEn;
const LOWER=new Map([...DICT].map(([k,v])=>[k.toLowerCase(),v.toLowerCase()]));

const CYR=/[А-Яа-яЁёӘәҒғҚқҢңӨөҰұҮүІі]/,cache=new Map();
function phrase(s,depth){
  if(!CYR.test(s))return s;
  const hit=DICT.get(s)??LOWER.get(s);if(hit!=null)return hit;
  if(depth<4){
    const sub=x=>phrase(x,depth+1);
    for(const [re,to] of PATTERNS){const m=re.exec(s);if(m)return to(m,sub)}
    for(const sep of[' · ',': ',', ']){
      if(!s.includes(sep))continue;
      const parts=s.split(sep),out=parts.map(sub);
      if(out.some((p,i)=>p!==parts[i]))return out.join(sep);
    }
  }
  return NAME(s);
}
export function t(s){
  if(lang==='ru'||typeof s!=='string'||!CYR.test(s))return s;
  let r=cache.get(s);
  if(r==null){
    const [,a,body,b]=/^(\s*)([\s\S]*?)(\s*)$/.exec(s);
    r=a+phrase(body.replace(/\s+/g,m=>m.includes('\n')?' ':m),0)+b;
    if(cache.size>5000)cache.clear();
    cache.set(s,r);
  }
  return r;
}

const ATTRS=['title','aria-label','placeholder','alt'],SKIP=/^(SCRIPT|STYLE|TEXTAREA)$/;
const text=n=>{const v=t(n.data);if(v!==n.data)n.data=v};
const attr=(e,a)=>{const s=e.getAttribute(a);if(s){const v=t(s);if(v!==s)e.setAttribute(a,v)}};
function walk(n){
  if(n.nodeType===3){if(!SKIP.test(n.parentNode?.nodeName))text(n);return}
  if(n.nodeType!==1||n.nodeName==='SCRIPT'||n.nodeName==='STYLE')return;
  for(const a of ATTRS)attr(n,a);
  for(const c of n.childNodes)walk(c);
}

// switches the language: saved, then the page is loaded again
export function setLang(l){
  try{localStorage.setItem(KEY,l)}catch{}
  const u=new URL(location.href);
  if(u.searchParams.has('lang')){u.searchParams.set('lang',l);location.replace(u)}else location.reload();
}

if(browser){
  document.documentElement.lang=lang;
  if(lang!=='ru'){
    document.title=t(document.title);
    const d=document.querySelector('meta[name=description]');if(d)d.content=t(d.content);
    walk(document.body);
    new MutationObserver(list=>{for(const m of list){
      if(m.type==='attributes')attr(m.target,m.attributeName);
      else if(m.type==='characterData'){if(!SKIP.test(m.target.parentNode?.nodeName))text(m.target)}
      else for(const n of m.addedNodes)walk(n);
    }}).observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATTRS});
  }
  const pick=document.getElementById('lang');
  if(pick){pick.value=lang;pick.onchange=()=>setLang(pick.value)}
}
