// Съёмка роликов по сценарию (films/README.md). Карту открывает сама, в отдельном скрытом браузере.
//   node web/film.mjs check  films/x.json              — рывки, быстрые повороты, пролёты сквозь дома
//   node web/film.mjs sheet  films/x.json [кадров]     — лист кадров: свет и композиция, меньше минуты
//   node web/film.mjs still  films/x.json 3.5          — один кадр в полном качестве на этой секунде
//   node web/film.mjs draft  films/x.json              — черновик 1280, 30 к/с, быстро
//   node web/film.mjs render films/x.json [--prores|--x265] [--samples 32]  — финал; снимаются только куски, которых ещё нет или которые изменила правка
// --from 3 --to 5 — снять только этот отрезок ролика, секунды (draft и render).
// Итог — previews/films/<имя>/. Браузер — переменная BROWSER.
import {spawn,spawnSync} from 'child_process';import fs from 'fs';import os from 'os';import path from 'path';import http from 'http';import crypto from 'crypto';import {fileURLToPath} from 'url'
const args=process.argv.slice(2),flag=(n,has)=>{const i=args.indexOf('--'+n);if(i<0)return null;return args.splice(i,has?2:1)[has?1:0]},prores=!!flag('prores'),soft=!!flag('x265'),many=+flag('samples',true)||0,since=+flag('from',true)||0,until=+flag('to',true)||1e9,[cmd,file,extra]=args
if(!['check','sheet','still','draft','render'].includes(cmd)||!file){console.log(fs.readFileSync(fileURLToPath(import.meta.url),'utf8').split('\n').filter(l=>l.startsWith('//')).map(l=>l.slice(3)).join('\n'));process.exit(1)}
const web=path.dirname(fileURLToPath(import.meta.url)),film=JSON.parse(fs.readFileSync(file,'utf8')),name=path.basename(file,'.json'),OUT=path.join(web,'../previews/films',name);fs.mkdirSync(OUT,{recursive:true})
if(cmd==='draft'&&film.fps>30)film.fps/=2
const [W,H]=film.size||[3840,2160],small=k=>{const q=Math.min(1,k/Math.max(W,H));return[Math.round(W*q/2)*2,Math.round(H*q/2)*2]}
const [w,h]=cmd==='sheet'?small(640):cmd==='draft'?small(1280):[W,H],samples=many||(cmd==='sheet'?8:cmd==='draft'?6:film.samples||16)
// страница всегда одного размера по короткой стороне: подробности города в черновике те же, что в финале
const q=1080/Math.min(W,H),vw=Math.round(W*q),vh=Math.round(H*q)
let kid,dir,vite,server,sink=null;const enders=[]
async function close(){for(const f of enders)await f();kid?.kill();await new Promise(r=>{if(!kid||kid.exitCode!=null)return r();kid.on('exit',r);setTimeout(r,3000)});if(dir)fs.rmSync(dir,{recursive:true,force:true,maxRetries:5});server?.close();await vite?.close()}
for(const s of ['SIGINT','SIGTERM'])process.on(s,async()=>{await close();process.exit(130)})
const logs=[]
async function open(){
  // свой сервер без слежения за файлами: правки исходников не перезагрузят карту посреди съёмки
  vite=await (await import('vite')).createServer({root:web,configFile:path.join(web,'vite.config.js'),logLevel:'error',server:{port:5230,host:'localhost',hmr:false,watch:null}});await vite.listen()
  const bin=process.env.BROWSER||['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/Applications/Comet.app/Contents/MacOS/Comet'].find(f=>fs.existsSync(f));dir=fs.mkdtempSync(path.join(os.tmpdir(),'almaty-film-'))
  kid=spawn(bin,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding',`--window-size=${vw},${vh}`,'about:blank'],{stdio:['ignore','ignore','pipe']})
  const ws=await new Promise((r,no)=>{let s='';kid.stderr.on('data',d=>{s+=d;const m=s.match(/ws:\/\/\S+/);if(m)r(m[0])});kid.on('exit',c=>no(new Error('браузер закрылся: '+c)));setTimeout(()=>no(new Error('браузер не ответил')),20000)})
  const S=new WebSocket(ws);await new Promise(r=>S.onopen=r);let id=0,sid;const wait=new Map();S.onclose=()=>{for(const [,no] of wait.values())no(new Error('браузер закрылся'))}
  S.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){const p=wait.get(m.id);wait.delete(m.id);m.error?p[1](new Error(m.error.message)):p[0](m.result)}else if(m.method==='Runtime.consoleAPICalled'&&/error|warning/.test(m.params.type))logs.push(m.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));else if(m.method==='Runtime.exceptionThrown')logs.push('ошибка: '+(m.params.exceptionDetails.exception?.description||m.params.exceptionDetails.text).slice(0,400))}
  const send=(method,params={},top)=>new Promise((r,no)=>{wait.set(++id,[r,no]);S.send(JSON.stringify({id,method,params,...(sid&&!top?{sessionId:sid}:{})}))})
  const {targetId}=await send('Target.createTarget',{url:'about:blank'},true);sid=(await send('Target.attachToTarget',{targetId,flatten:true},true)).sessionId
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:vw,height:vh,deviceScaleFactor:1,mobile:false});await send('Page.navigate',{url:vite.resolvedUrls.local[0]+'?lang=ru'})
  const run=async f=>{const r=await send('Runtime.evaluate',{expression:`(async()=>{const C=window.city?.film;${f}})()`,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error((r.exceptionDetails.exception?.description||r.exceptionDetails.text).split('\n')[0]);return r.result.value}
  for(const t0=Date.now();;){await new Promise(r=>setTimeout(r,200));if(await run("return !!C&&document.body.classList.contains('ready')").catch(()=>0))break;if(Date.now()-t0>90000)throw new Error('карта не загрузилась\n'+logs.join('\n'))}
  // кадры страница отдаёт сюда целиком
  await new Promise(r=>{server=http.createServer((q,a)=>{const c=[];q.on('data',d=>c.push(d));q.on('end',async()=>{try{if(q.method==='POST'){const b=Buffer.concat(c);if(b.length!==w*h*4)throw new Error('кадр не того размера');await sink(b)}a.end()}catch{a.destroy()}})}).listen(0,'localhost',r)})
  const to=`http://localhost:${server.address().port}/`
  // кадр уходит, пока рисуется следующий; порядок держит ожидание прошлой отправки. sent — дождаться, что все кадры записаны
  const sent=()=>run('await window.filmSent;window.filmSent=null')
  return{run,sent,shoot:async(i,last=true)=>{const r=await run(`const r=await C.frame(${i}),t1=performance.now(),p=C.pixels();r.gpu=Math.round(performance.now()-t1);if(p.w!==${w}||p.h!==${h})throw new Error('Кадр '+p.w+'×'+p.h+' вместо ${w}×${h}');await window.filmSent;window.filmSent=fetch('${to}',{method:'POST',mode:'no-cors',body:p.b});window.filmSent.catch(()=>{});${last?'await window.filmSent;window.filmSent=null;':''}r.send=Math.round(performance.now()-t1-r.gpu);return r`);if(!r.ok)console.warn(`кадр ${i}: не всё успело загрузиться`);return r}}
}
const raw=(fps,out,...o)=>{const p=spawn('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r',String(fps),'-i','-','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv',...o,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',out],{stdio:['pipe','inherit','inherit']});let dead=false;const end=new Promise(r=>p.on('close',c=>{dead=true;r(c)}));p.stdin.on('error',()=>{})
  return{put:b=>new Promise((r,no)=>{if(dead)return no(new Error('ffmpeg остановился'));p.stdin.write(b,e=>e?no(e):r())}),async end(){p.stdin.end();if(await end)throw new Error('ffmpeg не записал '+out)}}}
const png=(b,out)=>{const r=spawnSync('ffmpeg',['-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-i','-','-vf','vflip','-pix_fmt','rgb24',out],{input:b});if(r.status)throw new Error(String(r.stderr))}
// H.265 пишет блок видеокарты, в 9 раз быстрее процессора; --x265 — процессором, файл вдвое меньше
const hard=!soft&&/hevc_videotoolbox/.test(spawnSync('ffmpeg',['-hide_banner','-encoders'],{encoding:'utf8'}).stdout||'')
const codec=()=>prores?['-c:v','prores_videotoolbox','-profile:v','hq','-pix_fmt','p210le']:cmd==='draft'?['-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p']:hard?['-c:v','hevc_videotoolbox','-q:v','75','-profile:v','main10','-pix_fmt','p010le','-tag:v','hvc1']:['-c:v','libx265','-crf','15','-preset','medium','-pix_fmt','yuv420p10le','-tag:v','hvc1','-x265-params','log-level=error']
const clock=s=>s<90?Math.round(s)+' с':Math.round(s/60)+' мин'
try{
  const B=await open(),info=await B.run(`return C.load(${JSON.stringify(film)})`),fps=info.fps
  const report=await B.run('return C.check()');for(const r of report){if(cmd==='check')console.log(JSON.stringify(r,null,1));else for(const n of r.замечания)console.warn(`${r.план}: ${n}`)}
  if(cmd!=='check'){
    await B.run(`await C.start({px:${w/vw},samples:${samples}})`)
    if(cmd==='still'){const i=Math.min(info.frames-1,Math.round((+extra||0)*fps)),out=path.join(OUT,`кадр-${(i/fps).toFixed(2)}.png`);sink=async b=>png(b,out);await B.shoot(i);console.log(out)}
    else if(cmd==='sheet'){
      const n=+extra||12,L=[];for(let k=0;k<n;k++){const i=Math.round((info.frames-1)*k/Math.max(1,n-1)),out=path.join(OUT,`.лист-${String(k).padStart(3,'0')}.png`);sink=async b=>png(b,out);await B.shoot(i);L.push(out);console.log(`${k+1}: ${(i/fps).toFixed(1)} с`)}
      const out=path.join(OUT,'лист.jpg'),c=W>=H?3:6,r=spawnSync('ffmpeg',['-y','-v','error','-i',path.join(OUT,'.лист-%03d.png'),'-vf',`tile=${c}x${Math.ceil(n/c)}:padding=6:margin=6`,'-frames:v','1','-q:v','3',out],{stdio:'inherit'});L.forEach(f=>fs.rmSync(f));if(r.status)throw new Error('лист не собрался');console.log(out)
    }else{
      // ролик пишется кусками по 2 секунды. Имя куска — отпечаток его кадров, качества, кода и данных карты: правка сценария переснимает только то, что изменила
      const base=crypto.createHash('md5').update(JSON.stringify([w,h,samples,codec()])),each=(d,f)=>{for(const n of fs.readdirSync(path.join(web,d),{recursive:true}).sort()){const p=path.join(web,d,n),t=fs.statSync(p);if(t.isFile())f(n,p,t)}}
      each('src',(n,p)=>{if(/\.js$/.test(n))base.update(n).update(fs.readFileSync(p))});each('public',(n,p,t)=>base.update(`${n} ${t.size} ${t.mtimeMs}`))
      const parts=path.join(OUT,'.'+cmd),ext=prores?'mov':'mp4';fs.mkdirSync(parts,{recursive:true})
      const size=fps*2,list=[],t0=Date.now(),first=Math.round(since*fps),stop=Math.min(info.frames,Math.round(until*fps)),cut=first>0||stop<info.frames;let done=0,kept=0,slow=0,draw=0,send=0
      if(first>=stop)throw new Error('пустой отрезок')
      for(let a=first;a<stop;a+=size){
        const b=Math.min(stop,a+size),part=path.join(parts,base.copy().update(await B.run(`return C.trace(${a},${b})`)).digest('hex')+'.'+ext);list.push(part);if(fs.existsSync(part)){kept++;continue}
        const tmp=path.join(parts,'пишется.'+ext),v=raw(fps,tmp,...codec());sink=x=>v.put(x)
        for(let i=a;i<b;i++){const r=await B.shoot(i,false);done++;slow+=r.wait;draw+=r.all-r.wait+r.gpu;send+=r.send}
        await B.sent();await v.end();fs.renameSync(tmp,part);const s=(Date.now()-t0)/1000;console.log(`${b-first}/${stop-first} кадров, ${(s/done).toFixed(2)} с на кадр, осталось ${clock(s/done*(stop-b))}`)
      }
      const txt=path.join(parts,'список.txt'),out=path.join(OUT,`${name}${cmd==='draft'?'-черновик':''}${cut?`-${since}-${+(stop/fps).toFixed(2)}`:''}.${ext}`);fs.writeFileSync(txt,list.map(f=>`file '${path.resolve(f).replaceAll("'","'\\''")}'`).join('\n'))
      const music=film.soundtrack==='almaty-dawn'
        ? ['-i',path.join(web,'src/film/almaty-dawn.aac'),'-af',
          `atrim=start_sample=${1024+Math.round(first*48000/fps)},asetpts=PTS-STARTPTS,apad,atrim=duration=${(stop-first)/fps}`,
          '-c:a','aac','-b:a','256k']
        : []
      const r=spawnSync('ffmpeg',['-y','-v','error','-f','concat','-safe','0','-i',txt,...music,'-c:v','copy',...(prores?[]:['-tag:v',cmd==='draft'?'avc1':'hvc1']),'-movflags','+faststart',out],{stdio:'inherit'});if(r.status)throw new Error('куски не склеились');if(!cut)for(const f of fs.readdirSync(parts))if(!list.includes(path.join(parts,f)))fs.rmSync(path.join(parts,f))   // куски прежних версий
      console.log(`${out}: ${stop-first} кадров, ${((stop-first)/fps).toFixed(1)} с, снято за ${clock((Date.now()-t0)/1000)}`+(kept?`; готовых кусков взято ${kept} из ${list.length}`:'')+(done?`; на кадр: подготовка ${(slow/done).toFixed(0)} мс, отрисовка ${(draw/done).toFixed(0)} мс, передача и запись ${(send/done).toFixed(0)} мс`:''))
    }
  }else if(report.some(r=>r.замечания.length))process.exitCode=2
}catch(e){console.error('Не снято: '+e.message);process.exitCode=1}
if(logs.length)console.warn('Консоль карты:\n'+[...new Set(logs)].slice(0,12).join('\n'))
await close();process.exit()
