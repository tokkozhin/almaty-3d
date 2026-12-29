// Панель «Съёмка»: ролик собирается прямо на карте. Слева — план, объектив, пометки и кнопки съёмки, внизу — шкала с точками камеры и ключами.
// Панель ничего не рисует сама: значения на секунду ролика ставит rig.live, правит сценарий edit.js, хранит и снимает сервер (web/studio.mjs).
// Правило ключей: крутить можно что угодно, в ролик попадает только то, на чём нажат ромбик (или включён «Автоключ»).
import {scorePlayer,scoreName} from './score.js'
import {encodeMP4} from './export.js'
import {cameraTime,pointTime} from './path.js'
import * as E from './edit.js'
import {fov,mm,far,flatten,CAMERA,DEFAULT} from './path.js'
import {defaults,spec} from '../modes/registry.js'
import {mark} from '../modes/panel.js'
import {SOFT} from './path.js'
import {lifeSpec,DEF as LIFE0,FLAGS} from '../life/index.js'
import {ico} from '../icons.js'
const H=(t,c,...k)=>{const e=document.createElement(t);if(c)e.className=c;e.append(...k.filter(x=>x!=null));return e}
const B=(text,f,icon,c='b')=>{const b=H('button',c,icon?ico(icon):null,text);b.type='button';b.onclick=f;return b}
const I=(icon,title,f)=>{const b=B('',f,icon,'ib');b.title=title;b.setAttribute('aria-label',title);return b}
const sec=t=>t.toFixed(1).replace('.',',')
// свои ползунки съёмки: ключ, название, от, до, шаг, единица, пояснение
const OWN=[['whiteSky','Белое небо',0,100,1,'%','Заменяет фон за горами белым'],['lens','Объектив',12,200,1,'мм','Меньше — шире. Обычный вид — 35–50 мм'],['roll','Крен',-45,45,.5,'°'],['shake','Дрожание руки',0,5,.1,''],['dof','Размытие фона',0,100,1,'%','Видно на кадре и в черновике, не на карте'],['focus','Расстояние фокуса',10,5000,10,'м','Без ключа — на точке взгляда'],['shadow','Мягкость теней',0,3,.05,'°','Видно на кадре и в черновике'],['photo','Сила «Фотореализма»',0,100,1,'%','0 — белый макет'],['grow','Рост зданий',0,1,.01,''],['iso','Изометрия',0,1,.01,'','1 — взгляд издалека без перспективы, как в обычном виде карты'],['bright','Экспозиция кадра',-6,4,.05,'EV','Действует и на белый макет. Для затемнений и вспышек']]
const SIZES={'16:9, 4K':[3840,2160],'16:9, Full HD':[1920,1080],'9:16, TikTok Full HD 1080×1920':[1080,1920],'9:16, вертикальный 4K':[2160,3840],'1:1, квадрат':[2160,2160],'2,39:1, широкий':[3840,1608]}
const EASES={soft:'мягко',gentle:'очень мягко',in:'разгон, без остановки',out:'с ходу, торможение',linear:'с ходу и без остановки'},NEXT={smooth:'плавно',linear:'ровно',hold:'скачком'}
export function makeStudio(D){
  const {film,modes,city,LAYERS,store,life}=D,gz=city.gz,photo=modes.get('photo'),S=spec(photo.m),base=Object.fromEntries(Object.entries(defaults(photo.m)).map(([k,v])=>['photo.'+k,v])),SL=lifeSpec();for(const l of LAYERS)base['layer.'+l.id]=!D.hidden.has(l.id);for(const k in LIFE0)base['life.'+k]=LIFE0[k]
  const title=new Map([['time','Время суток'],...OWN.map(o=>[o[0],o[1]]),...LAYERS.map(l=>['layer.'+l.id,'Слой: '+l.title]),...[...SL].map(([k,q])=>['life.'+k,q.title]),...photo.m.params.flatMap(g=>[...(g.on?[['photo.'+g.on,g.title]]:[]),...g.items.map(i=>['photo.'+i[0],i[1]])])]),name=k=>title.get(k)||k
  let F=null,id=null,rev=null,T=0,on=false,play=0,sel=null,bad='',back=null,past=[],next=[],auto=false,rec=null,own={},job=null,local=!!window.__SCENE,clash=null,poll=0,saving=0,drag=null,report=null,shown=0,naming=false,dirty=false,drawn=[-1,-1],redraw=0
  const bar=H('div','plate');bar.id='studio';bar.hidden=true;const frame=H('div');frame.id='gate';frame.hidden=true;frame.append(H('i'),H('i'));document.body.append(frame,bar)
  const said=H('div','fsay');said.setAttribute('role','status');let sayT=0;const say=(t,ms=3500)=>{said.textContent=t;clearTimeout(sayT);if(t)sayT=setTimeout(()=>{said.textContent=''},ms)}
  const here=()=>E.locate(F,T),size=()=>F.size||[3840,2160],aspect=()=>size()[0]/size()[1]
  // ---- рамка кадра: всё свободное место между панелью и шкалой
  function gate(){
    const l=document.getElementById('panel').hidden?16:344,r=64,t=16,b=bar.offsetHeight+28,w=Math.max(80,innerWidth-l-r),h=Math.max(60,innerHeight-t-b),a=aspect(),W=Math.min(w,h*a),q={w:W,h:W/a,x:l+(w-W)/2,y:t+(h-W/a)/2}
    document.body.style.setProperty('--bar',bar.offsetHeight+'px');Object.assign(frame.style,{left:q.x+'px',top:q.y+'px',width:q.w+'px',height:q.h+'px'});return q
  }
  // ---- что сейчас на карте и чем это отличается от ролика
  // камера без изометрии: точки и объектив в ролике хранятся обычными, а отъезд добавляет параметр iso
  function eye(){const e=D.eye();if(!F||!(own.iso>0))return e;const f=fov(E.valueAt(F,here().s,'lens',here().t,base)||35,aspect()),K=Math.tan(f*Math.PI/360)/Math.tan(flatten([0,0,1],[0,0,0],f,own.iso).fov*Math.PI/360);return{look:e.look,pos:e.look.map((v,i)=>v+(e.pos[i]-v)/K),fov:2*Math.atan(Math.tan(e.fov*Math.PI/360)*K)*180/Math.PI}}
  const lensNow=()=>{const e=eye();return mm(2*Math.atan(Math.tan(e.fov*Math.PI/360)*gate().h/innerHeight)*180/Math.PI,aspect())}
  function now(k){
    if(k.startsWith('photo.'))return photo.v[k.slice(6)];if(k.startsWith('layer.'))return LAYERS.find(l=>l.id===k.slice(6)).visible
    if(k.startsWith('life.'))return life.v[k.slice(5)];if(k==='time')return D.day.time;if(k==='photo')return photo.on?own.photo??100:0;if(k==='lens')return lensNow();return own[k]
  }
  const want=(k,q=here())=>E.valueAt(F,q.s,k,q.t,base)
  function differs(k,q){
    const a=now(k),b=want(k,q);if(a==null||b==null)return a!==b&&!(a==null);if(typeof a==='boolean')return a!==b
    if(k==='time')return Math.abs(a-b)>.51;if(k==='lens')return Math.abs(a/b-1)>.012;const p=S.get(k.slice(6)),step=k.startsWith('photo.')?p.step:k.startsWith('life.')?SL.get(k.slice(5)).step:OWN.find(o=>o[0]===k)[4];return Math.abs(a-b)>step*.51
  }
  const every=()=>[...document.querySelectorAll('.kf')].map(b=>b.dataset.k)
  const changed=()=>{const q=here();return[...new Set(['time',...OWN.map(o=>o[0]),...Object.keys(base),...E.tracksOf(q.s)])].filter(k=>differs(k,q))}
  function moved(){if(D.driven||bad)return false;const q=here(),o=shotAt(q),e=eye();const d=far(o.eye,o.look);return far(o.eye,e.pos)>d*.004||far(o.look.map((v,i)=>v-o.eye[i]).map(v=>v/d),e.look.map((v,i)=>v-e.pos[i]).map(v=>v/far(e.look,e.pos)))>.004}
  const shotAt=q=>film.film.shots[q.i].at(q.t)
  // ---- показать секунду ролика. over — что пользователь уже изменил и не хочет терять
  // панель слева привязана к плану и секунде: бегунок ушёл — перерисовать
  const follow=p=>{if(here().i===drawn[0]&&(p||T===drawn[1]))return;clearTimeout(redraw);redraw=setTimeout(()=>{if(!on||!F)return;if(drag)return follow(p);draw()},p?0:120)}
  function show(t=T,{over,still,play:p}={}){
    T=Math.min(E.total(F),Math.max(0,t));follow(p);if(bad)return head();if(!still)D.drive(tick)
    const o=film.live(T,{over,still,play:p});own={...own,...Object.fromEntries(OWN.map(x=>[x[0],o.v[x[0]]]).filter(e=>e[0]!=='lens'))};D.touch();head()
    if(!p||performance.now()-shown>120){shown=performance.now();D.day.show(F.date||'2026-06-21',o.v.time);modes.tell('photo');life.tell();D.layersSync();sliders();marks()}
  }
  let music=null
  function pausePlayback(){
    play=0
    music?.pause()
    music=null
  }
  function tick(){
    if(!play)return
    const now=performance.now()
    const t=music&&!music.ended?music.currentTime:T+Math.min(.1,(now-play)/1000)
    play=now
    if(t>=E.total(F)){pausePlayback();show(E.total(F));buttons();return}
    show(t,{play:true})
  }
  function toggle(){
    if(bad)return say(bad)
    if(play){pausePlayback();show()}
    else{
      if(T>=E.total(F)-.05)T=0
      music=F.soundtrack===scoreName?scorePlayer(T):null
      if(music){
        music.currentTime=T
        music.play().catch(e=>{
          if(e.name==='AbortError')return
          music=null
          say('Браузер не смог воспроизвести музыку')
        })
      }
      play=performance.now()
      show(T,{play:true})
    }
    buttons()
  }
  // ---- правка: снимок для отмены, проверка, запись
  const load=()=>{try{film.load(F);bad=''}catch(e){bad=e.message}}
  function edit(f,{pose=true}={}){
    const was=JSON.stringify(F),over=pose&&D.driven&&!bad?Object.fromEntries(changed().map(k=>[k,now(k)])):{};let r
    try{r=f(F)}catch(e){F=JSON.parse(was);load();say(e.message);return}
    if(JSON.stringify(F)===was)return r;past.push(was);if(past.length>200)past.shift();next=[];load();save();T=Math.min(T,E.total(F));if(pose&&D.driven&&!play){
      // После записи ключа его плавность задаёт шкала, а не прежнее положение переключателя.
      for(const k in over)if(k.startsWith('layer.')&&over[k]===want(k))delete over[k]
      show(T,{over})
    }else if(!bad)film.refreshTitles(T,own.whiteSky);draw();return r
  }
  function undo(a,b){if(!a.length)return;b.push(JSON.stringify(F));F=JSON.parse(a.pop());sel=null;load();save();draw();show()}
  const key=(k,v=now(k))=>edit(()=>{const q=here();if(v==null)throw new Error('Сначала задайте значение');first(q,k,v);E.setKey(q.s,k,q.t,v)})
  // первый ключ тогла не на нулевой секунде: до него слой остаётся прежним, а с этого ключа плавно меняется
  const first=(q,k,v)=>{if(typeof v==='boolean'&&q.t>.02&&!E.keysOf(q.s,k).length&&want(k,q)!==v)E.setKey(q.s,k,0,want(k,q))}
  function point(){
    if(bad)return say(bad);const e=eye(),up=p=>[p[0],p[1],p[2]-gz(p[0],p[1])],l=lensNow();edit(()=>{const q=here();if(q.s.camera?.move!=='path')throw new Error('Это облёт: возьмите начало и конец из вида или превратите его в точки');if(differs('lens',q)&&!E.locked(q.s,'lens'))E.setKey(q.s,'lens',q.t,l);const i=E.setPoint(q.s,cameraTime(q.s,q.t),{at:up(e.pos),look:up(e.look)});sel={kind:'point',shot:q.i,i}},{pose:false})
  }
  const all=()=>{const L=changed();if(moved()&&here().s.camera?.move==='path')point();if(L.length)edit(()=>{const q=here();for(const k of L)if(!E.locked(q.s,k)){first(q,k,now(k));E.setKey(q.s,k,q.t,now(k))}})}
  // ---- запись пролёта рукой
  function record(){
    if(rec){const L=rec.list,{i}=rec;clearInterval(rec.timer);rec=null;edit(()=>{const s=F.shots[i],q=E.flight(L);if(E.locked(s,'camera'))throw new Error('Закреплено: сначала снимите замок');s.camera={move:'path',ease:'linear',points:q.points};s.sec=q.sec;for(const k of E.tracksOf(s))s.keys[k]=s.keys[k].filter((x,n)=>x[0]<=q.sec||!n).map(x=>[Math.min(x[0],q.sec),...x.slice(1)]);if(s.notes)s.notes=s.notes.filter(n=>n.sec<=q.sec)},{pose:false});T=E.startOf(F,i);show();draw();return}
    pausePlayback();D.release();const t0=performance.now(),up=p=>[p[0],p[1],p[2]-gz(p[0],p[1])];rec={i:here().i,list:[],timer:setInterval(()=>{const e=eye(),t=(performance.now()-t0)/1000;rec.list.push({t,at:up(e.pos),look:up(e.look)});say('Идёт запись: '+sec(t)+' с. Ведите карту мышью или тачпадом',1e4);if(t>120)record()},33)};buttons()
  }
  // ---- хранение
  const bundled=Object.fromEntries(Object.entries(import.meta.glob('../../../films/*.json',{eager:true,import:'default'}))
    .map(([path,film])=>[path.split('/').pop().slice(0,-5),film]))
  const LOCAL='almaty.films',shelf=()=>{try{return JSON.parse(localStorage.getItem(LOCAL))||{}}catch{return{}}}
  async function api(p='',method='GET',body){const r=await fetch('/__films'+p.split('/').map(encodeURIComponent).join('/'),{method,headers:{'x-film':'1','content-type':'application/json'},body:body&&JSON.stringify(body)});const j=await r.json();if(!r.ok)throw Object.assign(new Error(j.error),{code:r.status});return j}
  // Каждая версия встроенного сценария получает собственную редактируемую копию.
  // Старые ключи localStorage по-прежнему открывают предыдущие монтажи.
  const morning='almaty-утро'
  const edition=morning+'-'+(bundled[morning]?.revision||'default')
  const localFilms={...bundled}
  if(bundled[morning]){
    localFilms[edition]=bundled[morning]
    delete localFilms[morning]
  }
  async function list(){
    if(!local)try{return(await api()).films}catch{local=true}
    return Object.entries({...localFilms,...shelf()}).map(([name,f])=>{
      let title=f.title||name
      if(name===edition)title+=' · '+sec(E.total(f))+' с'
      else if(name===morning||name.startsWith(morning+'-'))title+=' · сохранено · '+sec(E.total(f))+' с'
      return {name,title}
    })
  }
  let writing=null;function save(){dirty=true;clearTimeout(saving);saving=setTimeout(write,500);state('Сохраняю…')}
  async function write(){
    clearTimeout(saving);saving=0;if(clash||!F||!dirty)return;if(writing){await writing;return write()}
    const text=E.format(F)+'\n',n=id;dirty=false;if(local){try{const s=shelf();s[n]=F;localStorage.setItem(LOCAL,JSON.stringify(s));state('Сохранено в браузере')}catch{state('Браузер не дал сохранить: скачайте файл')}return}
    writing=(async()=>{try{const r=await api('/'+n,'PUT',{text,was:rev});if(n===id)rev=r.rev;state('Сохранено: films/'+n+'.json')}catch(e){dirty=true;if(e.code===409){clash=true;draw()}else state('Не сохранено: '+e.message)}})();await writing;writing=null
  }
  async function take(n){pausePlayback();const r=local?{film:shelf()[n]??localFilms[n]}:await api('/'+n);if(!r.film)throw new Error('Нет такого ролика');id=n;F=structuredClone(r.film)
    rev=r.rev??null;clash=null;sel=null;dirty=false;load()}
  // агент мог поправить файл: берём его версию, если своих несохранённых правок нет
  async function watch(){
    if(!on||exporting||local||document.hidden)return;try{const j=await api('/job!');const was=JSON.stringify(job);job=j.cmd?j:null;if(was!==JSON.stringify(job))results()
      if(!saving&&!writing&&!clash&&!drag&&!rec){const q=(await api()).films.find(f=>f.name===id);if(q&&q.rev!==rev&&!saving&&!writing){past.push(JSON.stringify(F));const t=T;await take(id);T=Math.min(t,E.total(F));draw();if(!play&&D.driven)show();say('Ролик изменился на диске: показана новая версия')}}}catch{}
  }
  const slug=t=>t.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu,'-').replace(/^-+|-+$/g,'').slice(0,50)||'ролик'
  async function create(t){
    const L=(await list()).map(f=>f.name);let n=slug(t),i=2;while(L.includes(n))n=slug(t)+'-'+i++;await write();const set={time:E.hhmm(D.day.time)};for(const k in base)if(now(k)!==base[k])set[k]=now(k)
    const e=eye(),up=p=>[p[0],p[1],p[2]-gz(p[0],p[1])];F={title:t.trim()||'Ролик',size:F?.size||[3840,2160],fps:F?.fps||30,samples:16,shutter:180,date:D.day.date,set,shots:[]};E.addShot(F,-1,{at:up(e.pos),look:up(e.look)});id=n;rev=null;clash=null;past=[];next=[];T=0;sel=null;dirty=true;load();await write();draw();show()
  }
  let exporting=false
  async function exportMovie(){
    if(exporting||rec)return say('Сначала завершите запись движения')
    if(bad)return say(bad)
    pausePlayback();exporting=true
    const stop=new AbortController(),dlg=H('dialog'),info=H('p','','Подготовка карты…'),meter=H('progress')
    const cancel=()=>{stop.abort();info.textContent='Останавливаю…'}
    dlg.onkeydown=e=>e.stopPropagation();dlg.oncancel=e=>{e.preventDefault();cancel()}
    Object.assign(dlg.style,{border:'none',borderRadius:'18px',padding:'24px',font:'16px system-ui',minWidth:'300px'})
    meter.style.width='100%'
    dlg.append(H('strong','',size().join(' × ')+' · '+(F.fps||30)+' кадров/с'),info,meter,H('p','',B('Отмена',cancel)))
    document.body.append(dlg);dlg.showModal()
    try{
      await write()
      const blob=await encodeMP4(film,D.canvas,(i,n)=>{
        meter.max=n;meter.value=i;info.textContent='Кадр '+i+' из '+n+' · '+Math.round(i/n*100)+'%'
      },stop.signal)
      const a=H('a','b go wide','Скачать готовый MP4')
      a.href=URL.createObjectURL(blob);a.download=id+'-'+size().join('x')+'.mp4'
      dlg.oncancel=null;dlg.onclose=()=>{URL.revokeObjectURL(a.href);dlg.remove()}
      dlg.replaceChildren(H('p','','Видео готово'),a,B('Закрыть',()=>dlg.close()))
    }catch(e){
      dlg.close();dlg.remove();say(stop.signal.aborted?'Экспорт отменён':e.message,12000)
    }finally{exporting=false;if(on){draw();show(T)}}
  }
  const file=()=>{const a=H('a');a.href=URL.createObjectURL(new Blob([E.format(F)+'\n'],{type:'application/json'}));a.download=id+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1e4)}
  // ---- открыть и закрыть
  async function start(){
    if(on||D.mobile||!D.ready())return;on=true;back={view:D.view.keep(),theme:D.theme,photo:photo.on,date:D.day.date,time:D.day.time,layers:Object.fromEntries(LAYERS.map(l=>[l.id,l.visible]))};own={...DEFAULT}
    D.panel.replaceChildren(H('h2','','Съёмка'),H('p','dim','Открываю ролики…'));await modes.set('photo',true);if(eye().fov<20)D.wide(33)
    const L=await list(),last=localStorage.getItem('almaty.film')
    const freshEdition=local&&localFilms[edition]&&localStorage.getItem('almaty.edition')!==edition
    const n=freshEdition?edition:L.find(f=>f.name===last)?.name||L[0]?.name
    try{
      if(n)await take(n)
      if(freshEdition){
        localStorage.setItem('almaty.film',edition)
        localStorage.setItem('almaty.edition',edition)
      }
    }catch(e){say(e.message)}
    document.body.classList.add('filming');bar.hidden=frame.hidden=false;if(!F)await create('Первый ролик');draw();D.gate(gate);show(0);poll=setInterval(watch,2000);watch()
  }
  function stop(){
    if(!on)return;on=false;pausePlayback();if(rec){clearInterval(rec.timer);rec=null}clearInterval(poll);write();document.body.classList.remove('filming');bar.hidden=frame.hidden=true;D.release();film.rest();if(!back.photo)modes.set('photo',false)
    for(const l of LAYERS)if(l.visible!==back.layers[l.id])D.setLayer(l.id,back.layers[l.id]);D.setTheme(back.theme);D.day.set(back.date,back.time);D.gate(null);D.view.back(back.view);D.touch();F=null
  }
  // ---- съёмка на сервере
  const minutes=()=>{const [w,h]=size(),n=E.total(F)*(F.fps||30)*(F.samples||16)/16*(w*h/8.3e6)*1.3;return n<90?Math.max(5,Math.round(n/5)*5)+' с':Math.round(n/60)+' мин'}
  async function run(cmd){if(bad)return say(bad);pausePlayback();buttons();try{await write();if(clash)return;await api('/'+id+'/run','POST',{cmd,sec:+T.toFixed(3)});job={name:id,cmd,run:true,line:'Открываю карту'};results()}catch(e){say(e.message)}}
  // ---- шкала
  const pc=t=>t/E.total(F)*100+'%',at=e=>{const r=bar.querySelector('.ruler').getBoundingClientRect();return Math.min(1,Math.max(0,(e.clientX-r.left)/r.width))*E.total(F)}
  function pull(e,move,done){e.preventDefault();e.stopPropagation();const m=q=>move(q),u=()=>{removeEventListener('pointermove',m);removeEventListener('pointerup',u);removeEventListener('pointercancel',u);drag=null;done?.()};drag=true;addEventListener('pointermove',m);addEventListener('pointerup',u);addEventListener('pointercancel',u)}
  const scrub=e=>{if(e.button)return;document.activeElement?.blur?.();pausePlayback();buttons();show(at(e));pull(e,q=>show(at(q)))}
  // тянуть ключ: одна отмена на весь жест
  function slide(e,s,from,pick,shift){const was=JSON.stringify(F),x=e.clientX;let go=false;sel=pick();if(!sel)return;pull(e,q=>{if(!go&&Math.abs(q.clientX-x)<4)return;go=true;try{shift(Math.round((at(q)-from)*20)/20);load()}catch(err){say(err.message);return}lanes()},()=>{if(go&&JSON.stringify(F)!==was){past.push(was);next=[];save()}T=from+selSec();draw();show()})}
  const selSec=()=>{const s=F.shots[sel.shot];return sel.kind==='key'?s.keys[sel.k][sel.i][0]:sel.kind==='point'?pointTime(s,s.camera.points[sel.i].sec??0):s.notes[sel.i].sec}
  function lanes(){
    const q=here(),K=[...new Set(F.shots.flatMap(E.tracksOf))].sort((a,b)=>name(a).localeCompare(name(b))),box=bar.querySelector('.lanes'),top=box.scrollTop,rows=[]
    const row=(label,k,fill,extra)=>{const lane=H('div','lane'),r=H('div','trow',H('div','tl',H('span','',label),extra||null),lane);let from=0;F.shots.forEach((s,i)=>{const seg=H('div','sg'+(i%2?' odd':''));Object.assign(seg.style,{left:pc(from),width:pc(s.sec)});lane.append(seg);fill(lane,s,i,from);from+=s.sec});rows.push(r);return lane}
    const lockB=k=>{const L=E.locked(q.s,k),b=I(L?'lock':'unlock',L?'Снять замок: агент и вы снова сможете менять':'Закрепить в этом плане: не изменит ни агент, ни случайная правка',()=>edit(()=>E.toggleLock(q.s,k),{pose:false}));b.classList.toggle('on',L);return b}
    const dot=(lane,c,from,t,pick,label,down)=>{const b=H('button','kd '+c);b.type='button';b.style.left=pc(from+t);b.title=label;b.setAttribute('aria-label',label);const p=pick();if(sel&&sel.kind===p.kind&&sel.shot===p.shot&&sel.i===p.i&&sel.k===p.k)b.classList.add('sel');b.onpointerdown=down;b.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();e.stopPropagation();sel=pick();T=from+t;draw();show()}};lane.append(b)}
    row('Планы','shots',(lane,s,i,from)=>{const b=H('button','clip'+(i===q.i?' cur':'')+(s.lock===true?' lk':''),s.name||'план '+(i+1));b.type='button';Object.assign(b.style,{left:pc(from),width:pc(s.sec)});b.onclick=()=>{sel=null;show(from);draw()};const g=H('i','edge');g.title='Длительность плана. С Shift ключи растягиваются вместе с ним';g.onpointerdown=e=>{const was=JSON.stringify(F),L=E.total(F),r=bar.querySelector('.ruler').getBoundingClientRect(),x=e.clientX,s0=s.sec;pull(e,m=>{F=JSON.parse(was);try{E.setLength(F.shots[i],Math.round((s0+(m.clientX-x)/r.width*L)*10)/10,m.shiftKey);load()}catch(err){say(err.message)}ruler();lanes()},()=>{if(JSON.stringify(F)!==was){past.push(was);next=[];save()}draw();show()})};b.append(g);lane.append(b)})
    row('Камера','camera',(lane,s,i,from)=>{E.pointsOf(s).forEach((p,n)=>{if(p.sec==null)return;const pick=()=>({kind:'point',shot:i,i:n});dot(lane,'pt',from,pointTime(s,p.sec),pick,'Точка камеры, '+sec(pointTime(s,p.sec))+' с',e=>slide(e,s,from,pick,t=>E.movePoint(F.shots[i],n,cameraTime(s,Math.min(s.sec,t)))))});if(!E.pointsOf(s).some(p=>p.sec!=null)){const w=H('span','whole',s.camera?.move==='orbit'?'облёт':'пролёт');Object.assign(w.style,{left:pc(from),width:pc(s.sec)});lane.append(w)}},lockB('camera'))
    for(let j=0;j<Math.max(...F.shots.map(s=>s.texts?.length||0));j++)row('3D-текст '+(j+1),'text'+j,(lane,s,i,from)=>{
      const a=s.texts?.[j];if(!a)return
      const w=H('span','whole',a.text);Object.assign(w.style,{left:pc(from+a.start),width:pc(a.end-a.start),opacity:a.hidden?.35:1,overflow:'hidden'});lane.append(w)
    })
    for(const k of K)row(name(k),k,(lane,s,i,from)=>E.keysOf(s,k).forEach((x,n)=>{const pick=()=>({kind:'key',shot:i,k,i:n});dot(lane,typeof x[2]==='string'?x[2]:'',from,x[0],pick,name(k)+': '+(typeof x[1]==='boolean'?x[1]?'включено':'выключено':x[1])+', '+sec(x[0])+' с',e=>slide(e,s,from,pick,t=>E.moveKey(F.shots[i],k,n,t)))}),lockB(k))
    if(F.shots.some(s=>s.notes?.length))row('Пометки','notes',(lane,s,i,from)=>(s.notes||[]).forEach((x,n)=>{const pick=()=>({kind:'note',shot:i,i:n});dot(lane,'nt',from,x.sec,pick,x.text,e=>{e.preventDefault();sel=pick();T=from+x.sec;draw();show()})}))
    box.replaceChildren(...rows);box.scrollTop=top;head()
  }
  function ruler(){const L=E.total(F),r=bar.querySelector('.ruler'),step=[.5,1,2,5,10,20,30,60].find(s=>L/s<=14)||120,M=[];for(let t=0;t<=L+1e-6;t+=step){const m=H('span','',String(+t.toFixed(1)).replace('.',','));m.style.left=pc(t);M.push(m)}r.replaceChildren(...M)}
  function head(){if(!F)return;const h=bar.querySelector('.head');if(!h)return;h.style.setProperty('--t',T/E.total(F));bar.querySelector('.tnow').textContent=sec(T)+' / '+sec(E.total(F))+' с'}
  function buttons(){const p=bar.querySelector('.pl');if(!p)return;p.replaceChildren(ico(play?'pause':'play'));p.title=play?'Пауза (пробел)':'Смотреть (пробел)';p.setAttribute('aria-label',p.title);const r=document.querySelector('.frec');if(r){r.replaceChildren(ico('rec'),rec?'Остановить запись':'Записать пролёт');r.classList.toggle('go',!!rec)}}
  // ромбики у всех ползунков: пусто, есть дорожка, ключ на этой секунде, значение изменено и не записано
  function marks(){
    if(!on||!F)return;const q=here();for(const b of document.querySelectorAll('.kf')){const k=b.dataset.k;b.classList.toggle('any',E.keysOf(q.s,k).length>0);b.classList.toggle('at',E.keyAt(q.s,k,q.t)>=0);b.classList.toggle('dif',differs(k,q))}
    const n=changed().length,m=moved(),a=bar.querySelector('.fall');if(a){a.disabled=!n&&!m;a.lastChild.textContent=n||m?`Записать всё изменённое (${n+(m?1:0)})`:'Записать всё изменённое'}bar.querySelector('.fpt')?.classList.toggle('go',m);const v=bar.querySelector('.fback');if(v)v.disabled=!n&&!m
  }
  function build(){
    const pl=I('play','Смотреть (пробел)',toggle);pl.classList.add('pl');const pt=B('Точка',point,'camera','b fpt');pt.title='Поставить точку камеры на этой секунде (P)';const ev=B('Записать всё изменённое',all,null,'b fall');ev.title='Точка камеры и все изменённые параметры — на эту секунду (K)';const au=H('input','tg');au.type='checkbox';au.checked=auto;au.setAttribute('role','switch');au.onchange=()=>{auto=au.checked};const bk=B('Вернуть кадр',()=>show(),null,'b fback');bk.title='Отбросить изменения, которые не записаны ключом'
    const al=H('label','fauto',au,'Автоключ');al.title='Любое изменение ползунка сразу становится ключом на этой секунде'
    const r=H('div','ruler');r.onpointerdown=scrub;const h=H('div','head',H('b'));bar.replaceChildren(H('div','tbar',I('back','В начало',()=>{pausePlayback();show(0);buttons()}),pl,H('span','tnow'),pt,ev,bk,al,said,I('undo','Отменить (⌘Z)',()=>undo(past,next)),I('redo','Вернуть (⇧⌘Z)',()=>undo(next,past)),I('close','Закрыть съёмку',()=>{D.open(null);stop()})),H('div','tl0',H('div','rwrap',r),H('div','lanes'),h))
  }
  // ---- панель слева
  const group=(t,...k)=>H('section','fgr',H('h4','',t),...k),field=(label,el)=>{el.setAttribute('aria-label',label);return H('label','ff',H('span','',label),el)}
  const input=(f,v,set,o={})=>{const i=H('input','t');Object.assign(i,{value:v},o);i.dataset.f=f;i.onchange=()=>set(i.type==='number'?+i.value:i.value);return i}
  const choose=(f,v,L,set)=>{const s=H('select','t');for(const [a,b] of L){const o=H('option','',b);o.value=a;s.append(o)}s.value=v;s.dataset.f=f;s.onchange=()=>set(s.value);return s}
  let status=H('div','dim fst'),result=H('div'),rows=[],files=[];const state=t=>{status.textContent=t}
  function sliders(){for(const f of rows)f()}
  function param([k,t,lo,hi,step,unit,hint]){
    const r=H('input','rng'),n=H('input','mnum0'),put=v=>{if(!Number.isFinite(v))return;v=Math.min(CAMERA[k][1],Math.max(CAMERA[k][0],v));if(k==='lens'){D.release();const f=2*Math.atan(Math.tan(fov(v,aspect())*Math.PI/360)*innerHeight/gate().h)*180/Math.PI;D.lens(f)}else{own[k]=v;if(!bad)film.live(T,{over:Object.fromEntries(changed().filter(x=>x!=='lens').map(x=>[x,now(x)])),still:!D.driven});D.touch()}show1();marks()}
    Object.assign(r,{type:'range',min:lo,max:hi,step});Object.assign(n,{type:'number',min:CAMERA[k][0],max:CAMERA[k][1],step});r.setAttribute('aria-label',t);n.setAttribute('aria-label',t+', число');r.oninput=()=>put(+r.value);n.onchange=()=>put(+n.value)
    const show1=()=>{const v=now(k);r.value=v??lo;if(document.activeElement!==n)n.value=v==null?'':+v.toFixed(step<1?2:0)};rows.push(show1);const l=H('div','msl',H('span','',mark(k,t),t),H('span','mval',n,unit),r);if(hint)l.title=hint;return l
  }
  function camera(q){
    const c=q.s.camera||{},g=[],up=p=>[p[0],p[1],p[2]-gz(p[0],p[1])],spot=v=>typeof v==='string'?film.find(v):[v[0],v[1],gz(v[0],v[1])+(v[2]||0)],target=()=>{if(D.picked)return D.picked;const e=eye();return up(e.look).map(v=>Math.round(v*10)/10)}
    if(c.move==='orbit'){
      const two=(k,t)=>{const v=Array.isArray(c[k])?c[k]:[c[k]??0,c[k]??0];return H('div','ftwo',H('span','',t),...[0,1].map(i=>{const x=input(k+i,v[i],z=>edit(()=>{if(E.locked(q.s,'camera'))throw new Error('Закреплено: сначала снимите замок');const n=[...v];n[i]=z;q2().camera[k]=n}),{type:'number',step:'any'});x.setAttribute('aria-label',t+(i?', конец':', начало'));return x}))}
      const q2=()=>F.shots[q.i],take=i=>()=>{const e=eye();edit(()=>E.orbitFrom(q2(),i,e.pos,e.look,spot(c.target),gz))}
      g.push(H('p','dim','Облёт цели: '+(typeof c.target==='string'?store.get(c.target)?.name||c.target:'точка на карте')+'. Найдите вид и возьмите из него начало или конец.'),H('div','row',B('Начало из вида',take(0)),B('Конец из вида',take(1))),two('radius','Расстояние, м'),two('height','Высота, м'),two('angle','Сторона, °'),two('lift','Взгляд выше, м'))
    }else g.push(H('p','dim','Встаньте на нужную секунду шкалы, найдите вид и нажмите «Точка». Или запишите пролёт рукой.'))
    g.push(H('div','fwrap',B('Записать пролёт',record,'rec','b frec'),B(D.picked?'Облёт выбранного дома':'Облёт центра кадра',()=>edit(()=>{const s=F.shots[q.i];if(E.locked(s,'camera'))throw new Error('Закреплено: сначала снимите замок');const e=eye(),t=target();s.camera={move:'orbit',target:t};const o=spot(t);E.orbitFrom(s,0,e.pos,e.look,o,gz);E.orbitFrom(s,1,e.pos,e.look,o,gz);s.camera.angle[1]=+(s.camera.angle[0]+50).toFixed(1);s.camera.ease='soft';sel=null}),'reset'),
      c.move==='orbit'||E.pointsOf(q.s).some(p=>p.sec==null||!p.look)?B('Превратить в точки',()=>edit(()=>E.toPoints(F.shots[q.i],t=>{const o=film.film.shots[q.i].at(t);return{...o,pos:o.eye}},gz)),'pin'):null))
    g.push(field('Разгон и остановка',choose('ease',typeof c.ease==='string'?c.ease:'soft',Object.entries(EASES),v=>edit(()=>{if(E.locked(q.s,'camera'))throw new Error('Закреплено: сначала снимите замок');F.shots[q.i].camera.ease=v}))))
    const brake=v=>edit(()=>{
      if(E.locked(q.s,'camera'))throw new Error('Сначала снимите замок камеры')
      c.brake=Math.min(q.s.sec,Math.max(0,v))
    })
    g.push(field('Торможение в конце, с',input('brake',c.brake||0,brake,{type:'number',min:0,max:q.s.sec,step:.5})),
      H('div','ftwo2',B('Мягкая остановка',()=>brake(3)),B('Очень плавно',()=>brake(6))))
    return g
  }
  function chosen(){
    if(!sel)return null;const s=F.shots[sel.shot];if(!s)return null
    if(sel.kind==='point'){const p=E.pointsOf(s)[sel.i];if(!p)return null;return group('Точка камеры',H('div','ftwo2',field('Секунда',input('psec',+pointTime(s,p.sec).toFixed(3),v=>edit(()=>E.movePoint(F.shots[sel.shot],sel.i,cameraTime(s,Math.min(s.sec,v)))),{type:'number',step:.05})),field('Высота, м',input('ph',p.at[2],v=>edit(()=>{if(E.locked(s,'camera'))throw new Error('Закреплено: сначала снимите замок');F.shots[sel.shot].camera.points[sel.i].at[2]=v}),{type:'number',step:1}))),B('Убрать точку',remove,'close','b wide'))}
    if(sel.kind==='note')return group('Пометка',H('p','',s.notes?.[sel.i]?.text||''),B('Убрать пометку',remove,'close','b wide'))
    const x=E.keysOf(s,sel.k)[sel.i];if(!x)return null;const set=(v,e)=>edit(()=>E.setKey(F.shots[sel.shot],sel.k,x[0],v,e)),flag=typeof x[1]==='boolean'
    return group('Ключ: '+name(sel.k),H('div','ftwo2',field('Секунда',input('ksec',x[0],v=>edit(()=>E.moveKey(F.shots[sel.shot],sel.k,sel.i,v)),{type:'number',step:.05})),field('Значение',flag?choose('kval',String(x[1]),[['true','включено'],['false','выключено']],v=>set(v==='true',x[2])):input('kval',x[1],v=>set(sel.k==='time'?v:+v,x[2]),sel.k==='time'?{type:'time'}:{type:'number',step:'any'}))),flag?sel.k.startsWith('layer.')?field('Плавность, с',input('ksoft',typeof x[2]==='number'?x[2]:x[2]==='hold'?0:SOFT,v=>set(x[1],Math.min(60,Math.max(0,v))),{type:'number',min:0,max:60,step:.1,title:'За сколько секунд слой проявится или погаснет, начиная с этого ключа. 0 — сразу'})):null:field('До следующего ключа',choose('kto',x[2]||'smooth',Object.entries(NEXT),v=>set(x[1],v))),B('Убрать ключ',remove,'close','b wide'))
  }
  function remove(){if(!sel)return;const {kind,shot,k,i}=sel;edit(()=>{const s=F.shots[shot];if(kind==='key')E.dropKey(s,k,i);else if(kind==='point')E.dropPoint(s,i);else E.setNote(s,s.notes[i].sec,'');sel=null})}
  function results(){
    if(!F)return;const L=[],j=job&&job.name===id?job:null,NAME={still:'Кадр',sheet:'Лист кадров',draft:'Черновик',render:'Финал'}
    if(report)for(const r of report)L.push(H('p',r.замечания.length?'fbad':'dim',r.план+': '+(r.замечания.length?r.замечания.join('; '):'движение ровное')))
    if(job?.run)L.push(H('p','fjob',(NAME[job.cmd])+(j?'':' ролика '+job.name)+': '+job.line),B('Остановить',()=>api('/job!','DELETE').then(watch),'close','b wide'))
    else if(j&&!j.ok)L.push(H('p','fbad',j.line))
    else if(j?.file){const u='/__films/'+[id,'out',j.file].map(encodeURIComponent).join('/'),v=H(/mp4|mov/.test(j.file)?'video':'img','fout');v.src=u+'?'+Date.now();if(v.tagName==='VIDEO')Object.assign(v,{controls:true,loop:true,muted:true,autoplay:true});else v.alt=NAME[j.cmd];const a=H('a','b wide','Открыть отдельно');a.href=u;a.target='_blank';L.push(H('p','dim',NAME[j.cmd]+' готов: previews/films/'+id+'/'+j.file),v,a)}
    result.replaceChildren(...L)
  }
  function textPanel(q){
    const s=q.s
    function modify(fn){edit(()=>{
      if(s.lock===true)throw new Error('План закреплён')
      fn(s.texts??=[])
    })}
    function add(){
      const {pos,look}=eye(),dx=look[0]-pos[0],dy=look[1]-pos[1],d=Math.hypot(dx,dy)
      const start=Math.min(q.t,s.sec-.5),end=Math.min(s.sec,start+4)
      modify(list=>list.push({text:'ALMATY',start,end,fade:Math.min(.6,(end-start)/2),
        x:Math.round(look[0]),y:Math.round(look[1]),z:Math.round(look[2]+d*.08),
        angle:Math.round(Math.atan2(dx,-dy)*180/Math.PI),width:Math.max(10,Math.round(d*.6)),
        weight:200,spacing:12,rise:Math.round(d*.04),color:'#26323e'}))
    }
    return group('3D-текст',B('Добавить слой в точке взгляда',add,'plus'),...(s.texts||[]).map((a,i)=>{
      const control=(k,label,type='number',step=1)=>field(label,input('text'+i+k,a[k],v=>modify(()=>{
        if(type==='number'&&!Number.isFinite(v))throw new Error('Нужно число')
        a[k]=v
        if(a.start<0||a.end>s.sec||a.end<=a.start||a.fade<0||a.width<=0||a.weight<100||a.weight>900||a.spacing<0)throw new Error('Проверьте интервал, ширину, толщину (100–900) и отступы')
      }),type==='number'?{type,step}:{type,maxLength:120}))
      return H('div','fgr',H('div','row',control('text','Текст','text'),
        B(a.hidden?'Показать':'Скрыть',()=>modify(()=>a.hidden=!a.hidden)),
        I('close','Удалить слой',()=>modify(list=>list.splice(i,1)))),
        H('div','ftwo2',control('start','Начало, с','number',.1),control('end','Конец, с','number',.1),
          control('fade','Плавность, с','number',.1),control('rise','Подъём, м'),
          control('width','Ширина, м'),control('angle','Поворот, °'),
          control('x','X, м'),control('y','Y, м'),control('z','Высота Z, м'),
          control('weight','Толщина','number',100),control('spacing','Интервал, %'),control('color','Цвет','color')))
    }))
  }
  async function draw(){
    if(!on||!F)return;if(!bar.childNodes.length)build();ruler();lanes();buttons()
    const q=here(),s=q.s;drawn=[q.i,T];const foc=document.activeElement?.dataset?.f,top=document.getElementById('pbody').scrollTop;rows=[];const num=(k,v,d)=>edit(()=>{if(!(v>0))throw new Error('Нужно число больше нуля');F[k]=v})
    const pick=choose('film',id,[...files.map(f=>[f.name,f.title]),...(files.some(f=>f.name===id)?[]:[[id,F.title||id]])],async n=>{try{await write();await take(n);localStorage.setItem('almaty.film',n);past=[];next=[];report=null;show(0);draw()}catch(e){say(e.message)}})
    const note=H('textarea','t');note.rows=2;note.placeholder='Например: здесь медленнее, закат эффектнее';note.dataset.f='note';note.onfocus=()=>{if(play)toggle()};note.setAttribute('aria-label','Пометка на этой секунде');const here1=s.notes?.find(n=>Math.abs(n.sec-q.t)<.02);note.value=here1?.text||'';note.onchange=()=>{const v=note.value;edit(()=>E.setNote(F.shots[q.i],q.t,v),{pose:false})}
    const flip=(k,text=name(k))=>{const i=H('input','tg');i.type='checkbox';i.setAttribute('role','switch');i.setAttribute('aria-label',name(k));i.onchange=()=>{if(k.startsWith('life.'))life.tune({[k.slice(5)]:i.checked});else D.setLayer(k.slice(6),i.checked);marks()};rows.push(()=>{i.checked=now(k)});return H('div','flay',mark(k,name(k)),H('span','',text),i)}
    const sz=Object.entries(SIZES).find(([,v])=>v.join()===size().join())?.[0]
    const lockAll=E.locked(s,'*')||s.lock===true
    D.panel.replaceChildren(...[H('div','hd',H('h2','','Съёмка'),B(naming?'Отмена':'Новый',()=>{naming=!naming;draw();if(naming)D.panel.querySelector('[data-f=new]').focus()},naming?'close':'plus')),naming?fresh():pick,status,
      clash?H('div','fbad',H('p','','Файл одновременно изменили и вы, и агент.'),H('div','row',B('Взять с диска',async()=>{past.push(JSON.stringify(F));await take(id);draw();show()}),B('Оставить мою',async()=>{const r=await api('/'+id).catch(()=>({}));rev=r.rev??null;clash=null;write();draw()}))):null,
      bad?H('p','fbad',bad):null,chosen(),
      group('План '+(q.i+1)+' из '+F.shots.length,H('div','ftwo2',field('Название',input('sname',s.name||'',v=>edit(()=>{if(s.lock===true)throw new Error('План закреплён');F.shots[q.i].name=v},{pose:false}))),field('Секунд',input('ssec',s.sec,v=>edit(()=>E.setLength(F.shots[q.i],v)),{type:'number',min:.5,step:.5}))),
        H('div','fwrap',B('План из вида',()=>{const e=eye(),up=p=>[p[0],p[1],p[2]-gz(p[0],p[1])],l=lensNow();edit(()=>{const n=E.addShot(F,q.i,{at:up(e.pos),look:up(e.look)});F.shots[n].set={...F.shots[q.i].set,lens:+l.toFixed(1)};if(s.theme)F.shots[n].theme=s.theme;T=E.startOf(F,n);sel=null},{pose:false});show()},'plus'),I('copy','Копия плана',()=>{edit(()=>{T=E.startOf(F,E.copyShot(F,q.i))},{pose:false});show()}),I('left','Переставить план раньше',()=>{edit(()=>{const n=E.shiftShot(F,q.i,-1);T=E.startOf(F,n)},{pose:false});show()}),I('right','Переставить план позже',()=>{edit(()=>{const n=E.shiftShot(F,q.i,1);T=E.startOf(F,n)},{pose:false});show()}),I(lockAll?'lock':'unlock',lockAll?'Снять замок с плана':'Закрепить весь план',()=>edit(()=>E.toggleLock(F.shots[q.i],'*'),{pose:false})),I('close','Убрать план',()=>{edit(()=>{E.dropShot(F,q.i);T=E.startOf(F,Math.min(q.i,F.shots.length-1));sel=null},{pose:false});show()}))),
      group('Движение камеры',...camera(q)),textPanel(q),
      group('Камера и картинка',...OWN.map(param),H('div','row fgo',B('Свет и цвет',()=>D.open('modes'),'palette'),B('Солнце',()=>D.open('sun'),'sun'))),
      group('Слои',H('p','dim','Ромбик ставит ключ на этой секунде. Слой проявляется и гаснет плавно, за '+SOFT+' с; длительность меняется в самом ключе.'),...LAYERS.map(l=>flip('layer.'+l.id,l.title)),B('Плотность и скорость движения',()=>D.open('layers'),'car','b wide')),
      group('Движение на улицах',...Object.entries(FLAGS).flatMap(([id,L])=>L.map(([k,t])=>flip('life.'+k,LAYERS.find(l=>l.id===id).title+': '+t.toLowerCase())))),
      group('Заготовки на весь план',H('div','mpre',...Object.keys(E.RECIPES).map(n=>B(n,()=>edit(()=>E.recipe(F.shots[q.i],n)))))),
      group('Пометка агенту на '+sec(q.t)+' с',note,local?null:B('Скопировать просьбу агенту',()=>navigator.clipboard.writeText(`Доделай ролик films/${id}.json: выполни пометки из notes, закреплённое в lock не меняй, покажи лист кадров.`).then(()=>say('Просьба скопирована: вставьте её в чат')).catch(()=>say('Браузер не дал скопировать')),'copy','b wide')),
      group('Файл ролика',field('Стиль карты',choose('theme',s.theme||F.theme||'white',[['white','Белый макет'],['map','Карта']],v=>edit(()=>{for(const x of F.shots)delete x.theme;F.theme=v}))),H('div','ftwo2',field('Кадр',choose('size',sz||'own',[...Object.keys(SIZES).map(k=>[k,k]),...(sz?[]:[['own',size().join('×')]])],v=>{if(SIZES[v]){edit(()=>{F.size=[...SIZES[v]]});D.inset();show()}})),field('Кадров в секунду',choose('fps',String(F.fps||30),[24,25,30,50,60].map(n=>[String(n),String(n)]),v=>num('fps',+v)))),H('div','ftwo2',field('Проходов на кадр',input('smp',F.samples||16,v=>num('samples',Math.round(v)),{type:'number',min:1,max:128})),field('Затвор, °',input('sht',F.shutter??180,v=>edit(()=>{if(!(v>=0&&v<=360))throw new Error('Затвор: от 0 до 360');F.shutter=v}),{type:'number',min:0,max:360})))),
      group('Экспорт в браузере',
        field('Музыка',choose('soundtrack',F.soundtrack||'',[['','Без музыки'],[scoreName,'Almaty Dawn']],v=>{
          pausePlayback()
          edit(()=>{if(v)F.soundtrack=v;else delete F.soundtrack},{pose:false})
        })),
        H('div','ftwo2',...[[1920,1080],[1080,1920]].map(([w,h])=>B(w>h?'Full HD · 30':'TikTok · 30',()=>{edit(()=>{F.size=[w,h];F.fps=30});D.inset();show()}))),
        B('Экспорт MP4 · '+size().join('×')+' · '+(F.fps||30)+' к/с',exportMovie,'film','b go wide')),
      local?group('Сценарий',B('Скачать '+id+'.json',file,'save','b wide'))
        :group('Снять',H('div','mpre',B('Проверить',()=>{if(bad)return say(bad);report=film.check();results()}),B('Кадр',()=>run('still')),B('Лист',()=>run('sheet')),B('Черновик',()=>run('draft'))),B('Снять финал, около '+minutes(),()=>run('render'),'film','b go wide'))
      ,result].filter(Boolean));results();sliders();marks();D.inset();document.getElementById('pbody').scrollTop=top;if(foc)D.panel.querySelector(`[data-f="${foc}"]`)?.focus({preventScroll:true})
  }
  function fresh(){const i=H('input','t');i.placeholder='Название нового ролика';i.maxLength=60;i.dataset.f='new';i.setAttribute('aria-label',i.placeholder);const go=()=>{naming=false;create(i.value||'Новый ролик').then(()=>{localStorage.setItem('almaty.film',id);return relist()}).catch(e=>say(e.message))};i.onkeydown=e=>{if(e.key==='Enter')go();if(e.key==='Escape'){naming=false;draw()}};return H('div','row',i,B('Создать',go,null,'b go fix'))}
  const relist=async()=>{files=await list();if(on)draw()}
  // ---- события
  document.addEventListener('click',e=>{const b=e.target.closest?.('.kf');if(!b||!on)return;e.preventDefault();e.stopPropagation();const k=b.dataset.k,q=here(),i=E.keyAt(q.s,k,q.t);if(i>=0&&!differs(k,q))edit(()=>E.dropKey(q.s,k,i));else key(k);marks()},true)
  // автоключ: изменённый ползунок записывается, когда его отпустили
  addEventListener('change',e=>{if(!on||!F)return;if(e.target.id==='date'){edit(()=>{F.date=D.day.date},{pose:false});return}if(!auto||!e.isTrusted)return;const b=e.target.closest?.('.msl,.flay')?.querySelector('.kf')||e.target.closest?.('.mgh')?.querySelector('.kf')||(e.target.closest?.('#p-sun')&&document.querySelector('.kf[data-k=time]'));if(b)setTimeout(()=>{if(on&&differs(b.dataset.k,here()))key(b.dataset.k)})})
  modes.on(()=>{if(on&&!play&&F)marks()});life.listen(()=>{if(on&&!play&&F)marks()});document.getElementById('time').addEventListener('input',()=>on&&marks())
  const loose=e=>{if(!on||!D.driven||e.target.closest?.('#studio,#side,#card,#gate'))return;pausePlayback();D.release();buttons();setTimeout(marks,50)}
  addEventListener('pointerdown',loose,true);addEventListener('wheel',loose,{capture:true,passive:true});addEventListener('input',e=>{if(on&&D.driven&&e.target.closest?.('#p-view')){pausePlayback();D.release()}},true);for(const t of ['pointerup','wheel'])addEventListener(t,()=>{if(on&&!D.driven)setTimeout(marks,120)},{passive:true})
  addEventListener('keydown',e=>{if(exporting||!on||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)&&e.target.type!=='range'&&e.target.type!=='checkbox')return;const k=e.code,cmd=e.metaKey||e.ctrlKey
    if(k==='KeyZ'&&cmd)e.shiftKey?undo(next,past):undo(past,next);else if(cmd||e.altKey)return;else if(k==='Space'&&e.target.tagName!=='BUTTON')toggle();else if(k==='KeyP')point();else if(k==='KeyK')all();else if((k==='Delete'||k==='Backspace')&&sel)remove();else if(k==='Comma'||k==='Period'){pausePlayback();show(T+(k==='Period'?1:-1)/(F.fps||30))}else{if(/^(Arrow|KeyQ|KeyE|Equal|Minus)/.test(k)&&D.driven&&e.target.type!=='range')D.release();return}e.preventDefault();e.stopImmediatePropagation()},true)
  addEventListener('resize',()=>{if(on){D.inset();if(D.driven&&!play)show()}});addEventListener('pagehide',()=>{if(on&&saving)write()})
  // панель открыли — ролик на карте; закрытие только кнопкой «×» на шкале, чтобы можно было ходить по другим разделам
  new MutationObserver(()=>{if(!D.panel.hidden&&!on)start().then(relist);else if(on)D.inset()}).observe(D.panel,{attributes:true,attributeFilter:['hidden']})
  return{start:()=>D.open('film'),stop,release(){pausePlayback();D.release();if(on)buttons()},seek:t=>show(t),get film(){return F},get time(){return T},get name(){return id}}
}
