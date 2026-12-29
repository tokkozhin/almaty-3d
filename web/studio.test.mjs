import test from 'node:test';import assert from 'node:assert/strict';import fs from 'fs';import os from 'os';import path from 'path';import http from 'http';import {studio} from './studio.mjs'
test('сценарии: запись, спор версий, чужие запросы, съёмка',async()=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'films-')),films=path.join(dir,'films'),out=path.join(dir,'out'),tool=path.join(dir,'tool.mjs')
  fs.writeFileSync(tool,`import fs from 'fs';const [cmd,f]=process.argv.slice(2);if(cmd==='render'){console.log('1/9 кадров');setInterval(()=>{},1e3)}else{const o=${JSON.stringify(out)}+'/проба';fs.mkdirSync(o,{recursive:true});fs.writeFileSync(o+'/лист.jpg','0123456789');console.log(o+'/лист.jpg')}`)
  const S=studio({films,out,tool}),srv=http.createServer((q,a)=>S.handle(q,a));await new Promise(r=>srv.listen(0,'127.0.0.1',r));const base=`http://127.0.0.1:${srv.address().port}/__films`
  const go=async(p,method='GET',body,h={'x-film':'1'})=>{const r=await fetch(base+encodeURI(p),{method,headers:h,body:body&&JSON.stringify(body)});return[r.status,await r.json()]},text='{"title":"Т","shots":[]}'
  try{
    assert.deepEqual(await go(''),[200,{films:[]}]);const [c,r]=await go('/проба','PUT',{text,was:null});assert.equal(c,200);assert.equal((await go('/проба'))[1].film.title,'Т')
    assert.equal((await go('/проба','PUT',{text,was:null}))[0],409);fs.writeFileSync(path.join(films,'проба.json'),'{"shots":[1]}');assert.equal((await go('/проба','PUT',{text,was:r.rev}))[0],409)
    assert.equal((await go('/проба','PUT',{text,was:r.rev},{}))[0],403);assert.equal((await go('','GET',null,{origin:'https://evil.example'}))[0],403)
    for(const p of ['/..%2fx','/a.b','/проба/out/..%2f..%2ftool.mjs'])assert.ok((await fetch(base+p)).status>=400);assert.equal((await go('/проба/run','POST',{cmd:'check; rm'}))[0],400)
    const end=async()=>{for(let i=0;i<80;i++){const j=(await go('/job!'))[1];if(!j.run)return j;await new Promise(r=>setTimeout(r,50))}throw new Error('не кончилось')}
    assert.equal((await go('/проба/run','POST',{cmd:'sheet'}))[0],200);const j=await end();assert.equal(j.ok,true);assert.equal(j.file,'лист.jpg')
    const q=await fetch(base+encodeURI('/проба/out/лист.jpg'),{headers:{range:'bytes=2-4'}});assert.equal(q.status,206);assert.equal(await q.text(),'234')
    await go('/проба/run','POST',{cmd:'render'});assert.equal((await go('/проба/run','POST',{cmd:'sheet'}))[0],409);await go('/job!','DELETE');const k=await end();assert.equal(k.ok,false);assert.equal(k.line,'Остановлено')
  }finally{srv.close();srv.closeAllConnections();fs.rmSync(dir,{recursive:true,force:true})}})
