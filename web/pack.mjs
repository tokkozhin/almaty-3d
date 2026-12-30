// один автономный HTML: код + данные внутри
import {existsSync,readFileSync as r,writeFileSync as w,readdirSync} from 'fs';
const cssf=readdirSync('dist/assets').find(f=>f.endsWith('.css'));const js=readdirSync('dist/assets').find(f=>f.endsWith('.js')),b=f=>r(f).toString('base64');
const ix=JSON.parse(r('dist/detail/index.json','utf8')),det=`{"index":${JSON.stringify(ix)},${ix.items.map(i=>`"${i.id}":"${b(`dist/detail/${i.id}.gzbin`)}"`).join(',')}}`;const D=readdirSync('dist/models'),models=`{${D.map(id=>`"${id}":${r(`dist/models/${id}/index.json`,'utf8')}`).join(',')}}`;
// клетки и модели районов — отдельными текстовыми блоками: в памяти они вдвое легче, чем строки внутри кода, и достаются по одному
const parts=['cells','trees','far',...D.map(id=>'models/'+id)].flatMap(d=>readdirSync('dist/'+d).filter(f=>f.endsWith('.gzbin')).map(f=>`<script type="text/plain" id="f:${d}/${f}">${b(`dist/${d}/${f}`)}</script>`)).join('');
const life=`<script type="text/plain" id="f:life.gzbin">${b('dist/life.gzbin')}</script>`;   // дороги и дорожки для машин и людей
let h=r('dist/index.html','utf8').replace(/<script type="module"[^>]*><\/script>/,'');
h=h.replace(/<link rel="stylesheet"[^>]*>/,()=>`<style>${r('dist/assets/'+cssf,'utf8')}</style>`);const code=r('dist/assets/'+js,'utf8').replaceAll('</script','<\\/script');
h=h.replace('</body>',()=>`${parts}${life}<script>window.__SCENE={land:"${b('dist/land.gzbin')}",detail:${det},far:${r('dist/far/index.json','utf8')},overrides:${r('public/overrides.json','utf8').replaceAll('<','\\u003c')},motion:${existsSync('public/motion.json')?r('public/motion.json','utf8'):'null'},models:${models},db:"${b('dist/db.gzbin')}",relief:{"color.webp":"${b('dist/relief/color.webp')}","kind.webp":"${b('dist/relief/kind.webp')}","z.gzbin":"${b('dist/relief/z.gzbin')}"},looks:"${b('dist/looks.gzbin')}",map:"${b('dist/map.gzbin')}"}</script><script type="module">${code}</script></body>`);
w('../almaty.html',h);console.log('almaty.html',(h.length/1e6).toFixed(2),'МБ');
