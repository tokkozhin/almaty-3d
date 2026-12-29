// Проверка районов и клеток: node --test web/cells.test.mjs. Новые районы, места и модели подхватываются сами.
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const at=p=>new URL(p,import.meta.url),json=p=>JSON.parse(readFileSync(at(p),'utf8'))
const S=352,GX=1506,GY=476,sheets=json('../districts/sheets.json'),grid=json('./src/cells.json')
const districts=readdirSync(at('../districts')).filter(d=>existsSync(at(`../districts/${d}/district.json`))).map(d=>({...json(`../districts/${d}/district.json`),dir:d}))
const area=r=>Math.abs(r.reduce((s,[x,y],i)=>{const [u,v]=r[(i+1)%r.length];return s+x*v-u*y},0))/2
const owner=(i,j)=>{const c=grid.rows[j-grid.j]?.[i-grid.i];return c===undefined||c==='.'?null:grid.districts[+c]}
const cellOf=(x,y)=>[Math.floor((x-GX)/S),Math.floor((y-GY)/S)]
const files=readdirSync(at('./public/cells')).filter(f=>f.endsWith('.gzbin'))
test('Листы съёмки лежат на сетке, не пересекаются и покрывают ровно клетки карты',()=>{
  const all=Object.entries(sheets);let n=0
  all.forEach(([id,{rect:a}],i)=>{
    assert.ok(a.length===4&&a.every(Number.isInteger)&&a[2]>0&&a[3]>0,id);n+=a[2]*a[3]
    for(const [q,{rect:b}] of all.slice(i+1))assert.ok(!(a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3]),`${id} и ${q}`)
    for(let x=0;x<a[2];x++)for(let y=0;y<a[3];y++)assert.ok(owner(a[0]+x,a[1]+y),`${id}: клетка без района`)
  })
  assert.equal(grid.rows.join('').replaceAll('.','').length,n);assert.equal(files.length,n)
})
// горные станции и их ракурсы стоят за краем подробных клеток, но не дальше 8 клеток (то же правило — near в district.py)
const near=([i,j],k=8)=>{for(let a=-k;a<=k;a++)for(let b=-k;b<=k;b++)if(owner(i+a,j+b))return true;return false}
test('Районы: модели, места и ракурсы',()=>{
  assert.deepEqual(districts.map(d=>d.dir),[...grid.districts].sort());const seen=new Map(),views=new Set()
  for(const d of districts){
    assert.equal(d.id,d.dir);const items=json(`./public/models/${d.id}/index.json`).items,ids=new Set(items.map(l=>l.id))
    for(const l of items){
      assert.ok(!seen.has(l.id),`${l.id}: ${seen.get(l.id)} и ${d.id}`);seen.set(l.id,d.id)
      assert.ok(readFileSync(at(`./public/models/${d.id}/${l.id}.gzbin`)).length>200);assert.ok(near(cellOf(l.x,l.y)),l.name)
      assert.ok(existsSync(at(`../districts/${d.id}/models/${l.src}.py`)),`${l.name}: нет исходника ${l.src}`)
    }
    assert.equal(readdirSync(at(`./public/models/${d.id}`)).length,items.length+1,`${d.id}: лишние файлы моделей`)
    for(const id in d.places)assert.ok(ids.has(id),`место без модели: ${id}`)
    for(const v of d.views){assert.ok(!views.has(v.id)&&!grid.links[v.id],v.id);views.add(v.id);assert.ok(v.span>0&&near(cellOf(v.x,v.y)),v.id)}
  }
  for(const id in sheets)assert.ok(views.has(id)||grid.links[id],`ссылка #${id} никуда не ведёт`)
})
const cells=new Map(),load=k=>JSON.parse(gunzipSync(readFileSync(at(`./public/cells/${k}.gzbin`))))
test('Клетки: земля, дома, рампы',()=>{
  const seen=new Map(),roofed=new Set(),lines=new Map(),drawn=new Map()
  for(const f of files){
    const k=f.slice(0,-6),c=load(k),[i,j]=k.split('_').map(Number),x=GX+i*S,y=GY+j*S;let sum=0
    for(const id of c.buildings){assert.ok(!seen.has(id),`${id}: ${seen.get(id)} и ${k}`);seen.set(id,k);assert.ok(id[0]!=='m'||id.length===13)}
    for(const polys of [...Object.values(c.ground),...c.beds])for(const [outer,...holes] of polys){
      sum+=area(outer)-holes.reduce((s,h)=>s+area(h),0)
      for(const [u,v] of outer)if(!(u>x-.1&&u<x+S+.1&&v>y-.1&&v<y+S+.1))assert.fail(`земля вне клетки ${k}`)
    }
    // под домами и рампами земля вырезана, поэтому меньше 100%, но больше быть не может
    assert.ok(sum/S/S>.35&&sum/S/S<1.003,`клетка ${k}: ${sum/S/S}`)
    for(const [width,drop,a,covered,b] of c.tunnels){assert.ok(width>0&&drop>0);assert.deepEqual(a[0],covered[0]);assert.deepEqual(b[0],covered.at(-1))}
    // дороги соседей: только у края и с шириной
    for(const [w,p] of c.around)for(const [u,v] of p)if(!(w>0&&u>x-14.1-w/2&&u<x+S+14.1+w/2&&v>y-14.1-w/2&&v<y+S+14.1+w/2))assert.fail(`${k}: дорога соседа далеко`)
    for(const v of c.viaducts){
      const id=JSON.stringify(v);lines.set(id,v);const s=drawn.get(id)||drawn.set(id,new Set()).get(id)
      v[3].slice(1).forEach((b,n)=>{const a=v[3][n],[p,q]=cellOf((a[0]+b[0])/2,(a[1]+b[1])/2);if(p===i&&q===j){assert.ok(!s.has(n));s.add(n)}})
      for(const [n,t] of v[4])assert.ok(n>0&&n<v[3].length&&t>=0&&t<=1)
    }
  }
  for(const [id,v] of lines)v[3].slice(1).forEach((b,n)=>{const a=v[3][n];if(owner(...cellOf((a[0]+b[0])/2,(a[1]+b[1])/2)))assert.ok(drawn.get(id).has(n),'кусок эстакады не рисует ни одна клетка')})
})
test('Серийные пятиэтажки: список разложен по клеткам, шаблон строится у каждого вида дома',async()=>{
  const list=json('../districts/series.json'),seen=new Set(),{Mesher}=await import('./src/mesher.js'),{series}=await import('./src/series.js'),{segments}=await import('./src/groundwork.js')
  for(const f of files){const c=load(f.slice(0,-6));for(const [id,v] of Object.entries(c.series||{})){assert.ok(c.buildings.includes(id),id);assert.deepEqual(v,list[id]);seen.add(id)}}
  assert.ok(seen.size>Object.keys(list).length*.97,`в клетках ${seen.size}`)
  const slab=(l,w)=>[[0,0],[l,0],[l,w],[0,w]],corner=[[0,0],[60,0],[60,50],[48,50],[48,12],[0,12]]
  for(const ring of [slab(36,12),slab(72,13),slab(120,14),corner])for(const floors of [4,5])for(const pitched of ring===corner?[0]:[0,1])for(const yard of ring===corner?[null]:[90,-90]){
    const M=new Mesher([30,6,0],true),F=new Mesher([30,6,0],true);series({f:1,id:'w1',ring,holes:[],height:floors*3.3+1,z:0,series:[floors,pitched,yard]},M,F,segments)
    assert.ok(M.P.subarray(0,M.n*12).every(Number.isFinite)&&M.lo[2]===-3&&M.hi[2]>floors*3.3+1,'геометрия')
    const n=(M.n+F.n)*2;assert.ok(n>800&&n<20000,`${n} треугольников`)
  }
})
test('Деревья: каждый файл цел, все клетки на своих местах',()=>{
  const list=json('./src/woods.json'),names=readdirSync(at('./public/trees')).filter(f=>f.endsWith('.gzbin'));let trees=0
  assert.deepEqual(list.map(([a,b])=>`${a}_${b}.gzbin`).sort(),names.sort())
  for(const [a,b] of list){
    const f=gunzipSync(readFileSync(at(`./public/trees/${a}_${b}.gzbin`))),n=f.readUInt32LE(0),head=JSON.parse(f.subarray(4,4+n)).cells,m=head.length*576,c=4+n,s=c+2*m
    let all=0
    for(const [h,[i,j,q]] of head.entries()){
      assert.ok(Math.floor(i/8)===a&&Math.floor(j/8)===b,`${a}_${b}: чужая клетка`);let sum=0
      for(let r=0;r<576;r++){const w=f[c+h*576+r]|f[c+h*576+r+m]<<8;sum+=w}
      assert.equal(sum,q);all+=q
    }
    assert.equal(f.length,s+all*4)
    for(let q=0;q<all;q++){const h=f[s+all*2+q]/10,w=f[s+all*3+q]/40;if(!(h>=1&&h<=25.5&&w>.4))assert.fail(`${a}_${b}: дерево ${h} ${w}`)}
    trees+=all
  }
  assert.ok(trees>5e6)
})
test('Дороги: разметка и полотно на месте, спуск плавный',async()=>{
  const {LINES,draw,track}=await import('./src/marking.js'),{dip,flare}=await import('./src/underpasses.js');let marks=0,wear=0,soil=0
  for(const f of files){
    const c=load(f.slice(0,-6)),ok=(q,k)=>{assert.ok((q.length-k)%2===0&&q.length>=k+4,f);for(let i=k;i<q.length;i++)if(!(q[i]>=-2&&q[i]<=S*100+2))assert.fail(`${f}: линия вне клетки`)}
    for(const q of c.marks){assert.ok(LINES[q[0]],`${f}: код ${q[0]}`);ok(q,2);marks++}
    for(const [i,a] of c.crossings.entries())for(const b of c.crossings.slice(i+1))assert.ok(Math.hypot(a[0]-b[0],a[1]-b[1])>1.5,`${f}: переход на переходе`)
    for(const q of c.wear){assert.ok(q[0]<3&&q[1]>0&&q[2]>0&&q[4]<=9&&q[5]>0,f);ok(q,9);wear++}
    if(c.ground[11]?.length)soil++
    for(const [w,,,,,lanes,,m] of c.tunnels)assert.ok(lanes.length===4&&m.every(v=>v>=w*.7&&v<=w*1.51),f)
  }
  assert.ok(marks>22000&&wear>100000&&soil>100,`${marks} ${wear} ${soil}`)
  assert.equal(dip(0),0);assert.ok(Math.abs(dip(1)-1)<1e-9);let p=0
  for(let t=.01;t<1;t+=.01){const d=dip(t)-p;assert.ok(d>0&&d<.0133,'излом спуска');p=dip(t)}
  assert.ok(dip(.01)<.001);assert.equal(flare(9,11,0,60),11);assert.equal(flare(9,11,30,60),9)
  const on=[];draw(1,4,20,(a,b)=>on.push([a,b]));assert.deepEqual(on,[[5,8],[14,17]]);assert.equal(track([[0,0],[3,4]]).l,5)
})
