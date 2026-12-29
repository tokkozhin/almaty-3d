// Профиль Performance пролёта (flight.js) в отдельном скрытом браузере на Chromium с пустым профилем.
// node web/bench/run.mjs <адрес карты> <имя> [fly|layers|instancing|shots|eval 'код'|pano X,Y,h курс/наклон …] — результат в previews/bench/<имя>.json, кадры shots и pano — там же, .png; браузер — переменная BROWSER
import {spawn} from 'child_process';import fs from 'fs';import os from 'os';import path from 'path';import http from 'http'
const [url,name,what='fly',code,...views]=process.argv.slice(2),OUT='previews/bench/';fs.mkdirSync(OUT,{recursive:true})
const bin=process.env.BROWSER||['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/Applications/Comet.app/Contents/MacOS/Comet'].find(f=>fs.existsSync(f)),dir=fs.mkdtempSync(path.join(os.tmpdir(),'almaty-bench-'))
const kid=spawn(bin,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--use-angle=metal','--window-size=1280,800','--force-device-scale-factor=2','about:blank'],{stdio:['ignore','ignore','pipe']})
const ws=await new Promise((r,no)=>{let s='';kid.stderr.on('data',d=>{s+=d;const m=s.match(/ws:\/\/\S+/);if(m)r(m[0])});kid.on('exit',c=>no(new Error('браузер закрылся: '+c+s.slice(-300))));setTimeout(()=>no(new Error('нет ответа '+s.slice(-300))),20000)}).catch(e=>{kid.kill();throw e})
const S=new WebSocket(ws);await new Promise(r=>S.onopen=r);let id=0;const wait=new Map(),on=new Map(),logs=[]
S.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const w=wait.get(m.id);wait.delete(m.id);m.error?w[1](new Error(m.error.message)):w[0](m.result)}else on.get(m.method)?.(m.params)}
let sid;const send=(method,params={},top)=>new Promise((r,no)=>{wait.set(++id,[r,no]);S.send(JSON.stringify({id,method,params,...(sid&&!top?{sessionId:sid}:{})}))})
const run=async f=>{const r=await send('Runtime.evaluate',{expression:`(async()=>{const b=await import('/bench/flight.js');${f}})()`,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value}
// занятое время каждого потока вкладки: задачи верхнего уровня (RunTask) из трассы
async function profile(f){
  const ev=[];on.set('Tracing.dataCollected',p=>ev.push(...p.value));const done=new Promise(r=>on.set('Tracing.tracingComplete',r))
  await send('Tracing.start',{transferMode:'ReportEvents',traceConfig:{includedCategories:['toplevel','devtools.timeline','disabled-by-default-devtools.timeline','__metadata'],excludedCategories:['*']}},true)
  const o=await run(f);await send('Tracing.end',{},true);await done
  const T=new Map(),N=new Map();for(const e of ev){const k=e.pid+'/'+e.tid;if(e.name==='thread_name')N.set(k,e.args.name);if(e.ph==='X'&&/RunTask$/.test(e.name))(T.get(k)||T.set(k,[]).get(k)).push([e.ts,e.ts+e.dur,e.tdur])}
  const A=(o.perfA??0),R={};let lo=1e30,hi=0;for(const L of T.values())for(const [a,b] of L){lo=Math.min(lo,a);hi=Math.max(hi,b)}
  for(const [k,L] of T){L.sort((p,q)=>p[0]-q[0]);let end=0,sum=0;for(const [a,b] of L){if(b<=end)continue;sum+=b-Math.max(a,end);end=b}const n=N.get(k)||k;(R[n]??=[]).push(sum/((hi-lo)/1e6)/1e3)}
  const g=re=>+Object.entries(R).filter(([n])=>re.test(n)).flatMap(q=>q[1]).reduce((a,b)=>a+b,0).toFixed(1);const main=Math.max(0,...(R.CrRendererMain||[0]))
  return{...o,главный_мс_с:+main.toFixed(1),воркеры_мс_с:g(/DedicatedWorker/),gpu_процесс_мс_с:g(/CrGpuMain/),секунд_трассы:+((hi-lo)/1e6).toFixed(1)}
}
let out={},bad=0
try{
  const {targetId}=await send('Target.createTarget',{url:'about:blank',width:1280,height:800},true);sid=(await send('Target.attachToTarget',{targetId,flatten:true},true)).sessionId
  on.set('Runtime.consoleAPICalled',p=>{if(/error|warning/.test(p.type))logs.push(p.type+': '+p.args.map(a=>a.value??a.description).join(' ').slice(0,300))});on.set('Runtime.exceptionThrown',p=>logs.push('ошибка: '+(p.exceptionDetails.exception?.description||p.exceptionDetails.text).slice(0,400)))
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1280,height:800,deviceScaleFactor:2,mobile:false});const t0=Date.now();await send('Page.navigate',{url})
  for(;;){await new Promise(r=>setTimeout(r,150));const r=await send('Runtime.evaluate',{expression:"!!window.city&&document.body.classList.contains('ready')"}).catch(()=>null);if(r?.result?.value)break;if(Date.now()-t0>60000)throw new Error('карта не загрузилась '+logs.join('\n'))}
  out.загрузка_с=await run("return +(performance.getEntriesByName('готово')[0].startTime/1000).toFixed(2)");out.gpu=await run("const g=city._.R.getContext(),x=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(x.UNMASKED_RENDERER_WEBGL)")
  if(/shots|pano|eval/.test(what))http.createServer((q,r)=>{const n=q.url.slice(1).replace(/[^\w.-]/g,''),c=[];q.on('data',d=>c.push(d));q.on('end',()=>{if(q.method==='POST'&&n)fs.writeFileSync(OUT+n,Buffer.concat(c));r.end()})}).on('error',()=>{}).listen(5299,'localhost')   // принимает кадры от страницы
  if(what==='eval')out.итог=await run(code)
  else if(what==='pano'){   // те же виды, что в панораме: камера из pano.py fix
    await run('return b.prepare()');const c=code.split(',').map(Number);out.кадры=[]
    for(const [i,v] of views.entries()){const [h,p]=v.split('/').map(Number);await run(`return b.eye('${name}-${i+1}',${c[0]},${c[1]},${c[2]||1.9},${h+(c[3]||0)},${p})`);out.кадры.push(OUT+name+'-'+(i+1)+'.png')}
  }
  else{out.вид=await run('return b.prepare()')
    if(what==='shots')for(const v of ['top','se','nw']){await run(`return b.shot('${name}-${v}')`)}
    else if(what==='instancing'){   // одни и те же предметы: поштучно и общей геометрией
      out.мебель=await run(`return b.furniture(${JSON.stringify(process.cwd())})`);await run('await b.fly({sec:5});await b.fly({sec:5})');out.способы={}
      for(let i=0;i<2;i++)for(const k of ['нет','общая','поштучно']){const m=await run(`return b.show('${k}')`);(out.способы[k]??=[]).push({...await profile('return b.fly({sec:7})'),...m})}
    }
    else if(what==='layers'){   // слои по одному в одном сеансе, вперемежку
      await run('await b.fly({sec:5});await b.fly({sec:5})');const V={всё:'',без_листвы:"city.modes.tune('photo',{leaves:false})",без_покрытий:"city.modes.tune('photo',{ground:false})",без_мебели:"window.__p=city._.pilot.cells.get('4_4').parts.props;__p.layers.mask=0"};out.слои={}
      for(let i=0;i<2;i++)for(const [k,c] of Object.entries(V)){await run("city.modes.tune('photo',{ground:true,leaves:true});if(window.__p)__p.layers.mask=1;"+c);(out.слои[k]??=[]).push(await profile('return b.fly({sec:6})'))}
    }
    else{await run('await b.fly({sec:5});await b.fly({sec:5})');out.пролёты=[];for(let i=0;i<3;i++)out.пролёты.push(await profile('return b.fly()'));out.покой=await profile('return b.idle(5)')}}
}catch(e){out.ошибка=String(e);bad=1}
out.консоль=logs;S.close();kid.kill();await new Promise(r=>{kid.on('exit',r);setTimeout(r,3000)});fs.rmSync(dir,{recursive:true,force:true,maxRetries:5})
fs.writeFileSync(OUT+name+'.json',JSON.stringify(out,null,1));console.log(JSON.stringify(out,null,1));process.exit(bad)
