// Часть сервера разработки для панели «Съёмка»: хранит сценарии в films/, замечает правки агента, запускает web/film.mjs и отдаёт готовое из previews/films/.
// В сборку almaty.html не входит. Отвечает только своей странице на этом компьютере: чужой сайт не пройдёт ни по адресу, ни по заголовку X-Film.
import fs from 'fs';import path from 'path';import crypto from 'crypto';import {spawn} from 'child_process';import {fileURLToPath} from 'url'
const web=path.dirname(fileURLToPath(import.meta.url)),HOME=/^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/,NAME=/^[\p{L}\p{N}_-]{1,60}$/u,FILE=/^[\p{L}\p{N}_.-]{1,90}\.(png|jpg|mp4|mov)$/u,TYPE={png:'image/png',jpg:'image/jpeg',mp4:'video/mp4',mov:'video/quicktime'}
const rev=t=>crypto.createHash('md5').update(t).digest('hex').slice(0,12),CMD={still:1,sheet:1,draft:1,render:1}
export function studio({films=path.join(web,'../films'),out=path.join(web,'../previews/films'),tool=path.join(web,'film.mjs')}={}){
  let job=null;const stop=()=>{if(job?.kid){job.stopped=true;job.kid.kill('SIGTERM')}}
  const body=q=>new Promise((r,no)=>{let n=0;const c=[];q.on('data',d=>{n+=d.length;if(n>2e6){no(Object.assign(new Error('слишком большой файл'),{code:413}));q.destroy()}else c.push(d)});q.on('end',()=>{try{r(JSON.parse(Buffer.concat(c).toString()||'{}'))}catch{no(Object.assign(new Error('не JSON'),{code:400}))}})})
  const read=n=>{const f=path.join(films,n+'.json');if(!fs.existsSync(f))return null;const text=fs.readFileSync(f,'utf8');return{text,rev:rev(text)}}
  const fail=(code,m)=>{throw Object.assign(new Error(m),{code})}
  async function answer(q,a){
    const [,,...P]=decodeURIComponent(new URL(q.url,'http://x').pathname).split('/'),[n,what,file]=P,m=q.method;if(!HOME.test(q.headers.host||''))fail(403,'только с этого компьютера')
    const origin=q.headers.origin;if(origin&&new URL(origin).host!==q.headers.host)fail(403,'чужая страница');if(m!=='GET'&&q.headers['x-film']!=='1')fail(403,'нет заголовка')
    if(!n)return{films:fs.existsSync(films)?fs.readdirSync(films).filter(f=>f.endsWith('.json')).map(f=>f.slice(0,-5)).filter(f=>NAME.test(f)).sort().map(name=>{const t=read(name);let title=name;try{title=JSON.parse(t.text).title||name}catch{}return{name,title,rev:t.rev}}):[]}
    if(n==='job!'){if(m==='DELETE')stop();return job?{name:job.name,cmd:job.cmd,line:job.line,run:!!job.kid,ok:job.ok,file:job.file}:{}}
    if(!NAME.test(n))fail(400,'Имя ролика: буквы, цифры, дефис')
    if(!what){
      if(m==='GET'){const t=read(n);if(!t)fail(404,'нет такого ролика');try{return{film:JSON.parse(t.text),rev:t.rev}}catch(e){fail(422,'Файл испорчен: '+e.message)}}
      // was — какую версию правили; если файл с тех пор изменил агент, запись не проходит
      if(m==='PUT'){const {text,was}=await body(q),old=read(n);if(typeof text!=='string')fail(400,'нет текста');const f=JSON.parse(text);if(!Array.isArray(f.shots))fail(400,'нет планов');if((old?.rev??null)!==(was??null))fail(409,old?'Файл изменился на диске':'Файла больше нет');fs.mkdirSync(films,{recursive:true});const to=path.join(films,n+'.json'),tmp=path.join(films,'.'+n+'.tmp');fs.writeFileSync(tmp,text);fs.renameSync(tmp,to);return{rev:rev(text)}}
    }
    if(what==='run'&&m==='POST'){
      const {cmd,sec}=await body(q);if(!CMD[cmd])fail(400,'неизвестная команда');if(job?.kid)fail(409,'Уже идёт съёмка');if(!read(n))fail(404,'нет такого ролика')
      const kid=spawn(process.execPath,[tool,cmd,path.join(films,n+'.json'),...(cmd==='still'&&Number.isFinite(sec)?[String(sec)]:[])],{stdio:['ignore','pipe','pipe']}),j=job={name:n,cmd,kid,line:'Открываю карту',ok:null,file:null};let bad=''
      const eat=(s,err)=>{for(const l of String(s).split('\n').map(l=>l.trim()).filter(Boolean)){if(/^Не снято/.test(l))bad=l;const f=l.match(/([^/]+\.(?:png|jpg|mp4|mov))(?::|$)/);if(!err&&f&&l.includes(path.sep+n+path.sep))j.file=f[1];if(!err)j.line=f?l.slice(l.indexOf(f[1])+f[1].length+2)||'Готово':l}}
      kid.stdout.on('data',s=>eat(s));kid.stderr.on('data',s=>eat(s,true));kid.on('close',(c,sig)=>{j.kid=null;j.ok=c===0;if(c!==0){j.file=null;j.line=j.stopped?'Остановлено':bad||(c===130||sig?'Остановлено':'Съёмка прервалась')}});return{ok:true}
    }
    if(what==='out'&&m==='GET'&&FILE.test(file||'')){
      const f=path.join(out,n,file);if(!fs.existsSync(f))fail(404,'нет файла');const size=fs.statSync(f).size,g=/^bytes=(\d+)-(\d*)$/.exec(q.headers.range||''),x=g?+g[1]:0,y=g&&g[2]?Math.min(+g[2],size-1):size-1;if(x>y)fail(416,'нет такого места')
      a.writeHead(g?206:200,{'content-type':TYPE[file.split('.').pop()],'content-length':y-x+1,'accept-ranges':'bytes','cache-control':'no-store',...(g?{'content-range':`bytes ${x}-${y}/${size}`}:{})});fs.createReadStream(f,{start:x,end:y}).pipe(a);return null
    }
    fail(404,'нет такого адреса')
  }
  const handle=async(q,a)=>{let r,code=200;try{r=await answer(q,a);if(r===null)return}catch(e){code=e.code>=400&&e.code<600?e.code:e instanceof SyntaxError?400:500;r={error:e.message}}a.writeHead(code,{'content-type':'application/json; charset=utf-8','cache-control':'no-store'});a.end(JSON.stringify(r))}
  // сценарии встроены в карту для готовой сборки: без hotUpdate каждый записанный ключ перезагружал бы страницу
  return{name:'almaty-studio',apply:'serve',handle,hotUpdate({file}){if(/\/films\/[^/]+\.json$/.test(file))return[]},configureServer(s){s.middlewares.use((q,a,next)=>/^\/__films(\/|$|\?)/.test(q.url)?handle(q,a):next());s.httpServer?.on('close',stop)}}
}
