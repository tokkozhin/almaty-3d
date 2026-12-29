// Метро: оси путей и входы из OSM (data/metro/osm.json), глубины и размеры станций — таблица ниже, земля — та же, что на карте.
// Результат: src/metro.json. Запуск: node web/metro.build.mjs (после terrain.py, чтобы глубина считалась от текущего рельефа).
import {readFileSync as r,writeFileSync} from 'fs';import {gunzipSync} from 'zlib';import {parseLand,Land} from './src/land.js';
const at=p=>new URL(p,import.meta.url),b=gunzipSync(r(at('public/land.gzbin'))),P=parseLand(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),land=new Land(P.core),gz=(x,y)=>land.gz(x,y);
// Те же числа, что db.o: начало координат и метров в градусе
const LAT0=43.2016,LON0=76.892,KX=111320*Math.cos(LAT0*Math.PI/180),KY=111100,xy=(la,lo)=>[(lo-LON0)*KX,(la-LAT0)*KY];
const E=JSON.parse(r(at('../data/metro/osm.json'))).elements,way=id=>{const w=E.find(e=>e.type==='way'&&e.id===id);if(!w)throw Error('нет линии '+id);return w.geometry.map(g=>xy(g.lat,g.lon))};
// depth — от земли до головки рельса, м; W — ширина платформы; gap — между осями путей; lift — высота эскалатора.
// type: vault — один свод, sides — один свод и боковые платформы, columns — мелкая колонная, deepcol — глубокая колонная, pylon — глубокая пилонная
const S=[
  ['Райымбек батыра','Райымбек батыр',{type:'vault',depth:9,W:10,open:'1 декабря 2011'}],
  ['Жибек Жолы','Жібек Жолы',{type:'pylon',depth:30,W:19.8,lift:28.5,open:'1 декабря 2011',note:'30 м, в одном из источников 35 м'}],
  ['Алмалы','Алмалы',{type:'pylon',depth:30,W:19.8,lift:29,open:'1 декабря 2011'}],
  ['Абая','Абай',{type:'deepcol',depth:55,W:15.2,lift:46,open:'1 декабря 2011',note:'55 м, часть источников пишет 78 м'}],
  ['Байконур','Байқоңыр',{type:'deepcol',depth:20,W:15.2,open:'1 декабря 2011'}],
  ['Театр имени Мухтара Ауэзова','Мұхтар Әуезов атындағы театры',{type:'deepcol',depth:30,W:15.2,lift:27,open:'1 декабря 2011'}],
  ['Алатау','Алатау',{type:'sides',depth:10.5,W:5.4,open:'1 декабря 2011',note:'5 м до свода, до рельсов около 10,5 м'}],
  ['Сайран','Сайран',{type:'columns',depth:11,W:15,balcony:1,open:'18 апреля 2015'}],
  ['Москва','Мәскеу',{type:'columns',depth:11,W:15,balcony:1,open:'18 апреля 2015'}],
  ['Сарыарка','Сарыарқа',{type:'pylon',depth:32.6,W:19.8,open:'30 мая 2022'}],
  ['Бауржан Момышулы','Бауыржан Момышұлы',{type:'columns',depth:16.2,W:15.2,open:'30 мая 2022'}],
  ['Калкаман','Қалқаман',{type:'columns',depth:18,W:15.2,L:93,open:'1 декабря 2026'}]];
const EDGE=1.45;                                                                   // от края платформы до оси пути
const len=T=>T.reduce((s,p,i)=>i?s+Math.hypot(p[0]-T[i-1][0],p[1]-T[i-1][1]):0,0);
const near=(T,p)=>{let s=0,o={d:1e9};for(let i=1;i<T.length;i++){const [a,c]=T[i-1],dx=T[i][0]-a,dy=T[i][1]-c,l=Math.hypot(dx,dy);if(!l)continue;const t=Math.max(0,Math.min(1,((p[0]-a)*dx+(p[1]-c)*dy)/l/l)),q=[a+dx*t,c+dy*t],d=Math.hypot(p[0]-q[0],p[1]-q[1]);if(d<o.d)o={d,s:s+t*l,q};s+=l}return o};
const along=(T,s)=>{for(let i=1;i<T.length;i++){const l=Math.hypot(T[i][0]-T[i-1][0],T[i][1]-T[i-1][1]);if(s<=l||i===T.length-1){const t=l?s/l:0;return[T[i-1][0]+(T[i][0]-T[i-1][0])*t,T[i-1][1]+(T[i][1]-T[i-1][1])*t]}s-=l}};
const sm=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)},mix=(a,b,k)=>a+(b-a)*k;
const blur=(a,sig,step)=>{const m=Math.ceil(sig*3/step),w=Array.from({length:2*m+1},(_,i)=>Math.exp(-.5*((i-m)*step/sig)**2));return a.map((_,i)=>{const h=Math.min(m,i,a.length-1-i);let s=0,q=0;for(let k=-h;k<=h;k++){s+=a[i+k]*w[k+m];q+=w[k+m]}return s/q})};
// ---- ось: середина между путями OSM; дальше Момышулы второй путь в OSM не нарисован, ось проходит через точку станции
const A=[...way(778021842),...way(1282958801).slice(1)],B=[...way(766312158),...way(244967942).slice(1)].reverse(),LA=len(A),sB=near(A,B.at(-1)).s,ST=4;
const node=n=>{const e=E.find(e=>e.type==='node'&&e.tags?.station==='subway'&&e.tags['name:ru']===n);if(!e)throw Error('нет станции '+n);return xy(e.lat,e.lon)};
const last=near(A,node('Калкаман')),lo=node('Калкаман').map((v,i)=>v-last.q[i]);
let ax=[],half=[];for(let s=0;s<=LA;s+=ST){const p=along(A,s);if(s<sB-30){const q=near(B,p);ax.push([(p[0]+q.q[0])/2,(p[1]+q.q[1])/2]);half.push(Math.max(4.6,q.d/2))}else{ax.push([p[0]+lo[0],p[1]+lo[1]]);half.push(5.2)}}
const extend=(p,q,d)=>{const l=Math.hypot(p[0]-q[0],p[1]-q[1]);return[p[0]+(p[0]-q[0])/l*d,p[1]+(p[1]-q[1])/l*d]};
for(let k=0;k<17;k++){ax.push(extend(ax.at(-1),ax.at(-6),ST));half.push(5.2);ax.unshift(extend(ax[0],ax[5],ST));half.unshift(half[0])}
{const X=blur(ax.map(p=>p[0]),45,ST),Y=blur(ax.map(p=>p[1]),45,ST);ax=X.map((x,i)=>[x,Y[i]]);half=blur(half,20,ST)}
// равный шаг после сглаживания
{const n=Math.floor(len(ax)/ST),q=ax,h=half,L=len(ax);half=[];ax=[];for(let i=0;i<=n;i++){const s=L*i/n;ax.push(along(q,s));half.push(h[Math.min(h.length-1,Math.round(s/L*(h.length-1)))])}}
const step=len(ax)/(ax.length-1),raw=ax.map(p=>[...p]);
const stations=S.map(([name,kk,o])=>{const p=node(name),n=near(raw,p),s=n.s,a=along(raw,Math.max(0,s-55)),c=along(raw,Math.min(len(raw),s+55)),l=Math.hypot(c[0]-a[0],c[1]-a[1]),L=o.L||104,gap=o.type==='sides'?4:o.W+2*EDGE;
  return{name,kk,...o,L,gap,x:p[0],y:p[1],dx:(c[0]-a[0])/l,dy:(c[1]-a[1])/l,s,ground:gz(...p),z:gz(...p)-o.depth,shift:n.d}});
// платформенный участок прямой и проходит точно через точку станции, на 120 м по обе стороны ось плавно возвращается к OSM
const ON=62,OUT=180;ax=ax.map((p,i)=>{const s=i*step;let q=[...p];for(const t of stations){const d=s-t.s,k=1-sm((Math.abs(d)-ON)/(OUT-ON));if(k>0){q=[mix(q[0],t.x+t.dx*d,k),mix(q[1],t.y+t.dy*d,k)];half[i]=mix(half[i],t.gap/2,k)}}return q});
// ---- профиль: на станции ровно, между станциями один уклон; под низинами опускается, чтобы над тоннелем оставалось не меньше 3,5 м земли
const zz=ax.map((_,i)=>{const s=i*step;let a=stations[0],c=stations.at(-1);for(const t of stations){if(t.s<=s)a=t;if(t.s>=s){c=t;break}}if(s<=stations[0].s)return stations[0].z;if(a===c||s>=stations.at(-1).s)return a.z;return mix(a.z,c.z,Math.max(0,Math.min(1,(s-a.s-ON-14)/(c.s-a.s-2*ON-28))))});
const TOP=8,g=ax.map(p=>gz(...p)),drop=zz.map((z,i)=>Math.max(0,z-(g[i]-TOP)));
for(const t of stations)for(let i=0;i<ax.length;i++)if(Math.abs(i*step-t.s)<ON)drop[i]=0;
// опускание расходится в стороны с уклоном не круче 3 %
for(let i=1;i<drop.length;i++)drop[i]=Math.max(drop[i],drop[i-1]-.03*step);for(let i=drop.length-2;i>=0;i--)drop[i]=Math.max(drop[i],drop[i+1]-.03*step);
for(const t of stations)for(let i=0;i<ax.length;i++){const d=Math.abs(i*step-t.s);drop[i]=Math.min(drop[i],Math.max(0,(d-ON)*.03))}
let z=blur(zz.map((v,i)=>v-drop[i]),10,step);
// ---- выезд в депо: два тоннеля от Райымбек батыра до портала
const R0=ax[0],portal=[1013088219,311370588].map(id=>{let w=way(id);const h=node('Райымбек батыра'),f=Math.hypot(w[0][0]-h[0],w[0][1]-h[1])>Math.hypot(w.at(-1)[0]-h[0],w.at(-1)[1]-h[1]);if(f)w=w.reverse();return w});
const spur=portal.map(w=>{const n=near(w,R0),a=[ax[0][0]-ax[1][0],ax[0][1]-ax[1][1]],l=Math.hypot(...a),nx=-a[1]/l,ny=a[0]/l,sd=Math.sign((n.q[0]-R0[0])*nx+(n.q[1]-R0[1])*ny)||1,p0=[R0[0]+nx*sd*half[0],R0[1]+ny*sd*half[0]],L=len(w)-n.s,m=Math.round(L/6),o=[],ze=gz(...w.at(-1))-.6;
  for(let i=0;i<=m;i++){const q=along(w,n.s+L*i/m),k=1-sm(i/m*L/160),c=[p0[0]+a[0]/l*L*i/m,p0[1]+a[1]/l*L*i/m];o.push([mix(q[0],c[0],k),mix(q[1],c[1],k),mix(z[0],ze,Math.min(1,Math.max(0,i/m)))])}return o});
if(Math.sign((spur[0][0][0]-R0[0]))===Math.sign(spur[1][0][0]-R0[0]))throw Error('оба пути депо с одной стороны');
// ---- съезды за Момышулы: перекрёстный съезд из OSM
const cross=[1374689028,1374689029].map(id=>{const w=way(id);return[near(ax,w[0]).s,near(ax,w.at(-1)).s]}),x0=Math.min(...cross.flat()),x1=Math.max(...cross.flat());
// ---- входы: каждый относится к ближайшей станции
for(const t of stations)t.in=[];
for(const e of E)if(e.type==='node'&&e.tags?.railway==='subway_entrance'){const p=xy(e.lat,e.lon),t=stations.reduce((a,c)=>Math.hypot(c.x-p[0],c.y-p[1])<Math.hypot(a.x-p[0],a.y-p[1])?c:a);if(Math.hypot(t.x-p[0],t.y-p[1])<450&&!t.in.some(q=>Math.hypot(q[0]-p[0],q[1]-p[1])<8))t.in.push([p[0],p[1],gz(...p),e.tags.ref||''])}
const f=(v,n=2)=>+v.toFixed(n),out={src:'Оси путей, станции и входы © участники OpenStreetMap',step:f(step,5),axis:ax.map((p,i)=>[f(p[0]),f(p[1]),f(z[i]),f(half[i]),f(gz(...p),1)]),spur:spur.map(s=>s.map(p=>p.map(v=>f(v)))),cross:[f(x0),f(x1)],stations:stations.map(({shift,...t})=>({...t,x:f(t.x),y:f(t.y),dx:f(t.dx,5),dy:f(t.dy,5),s:f(t.s),ground:f(t.ground),z:f(t.z),gap:f(t.gap),in:t.in.map(e=>[f(e[0]),f(e[1]),f(e[2]),e[3]])}))};
writeFileSync(at('src/metro.json'),JSON.stringify(out));
// ---- отчёт
let gm=0,cm=1e9,ci=0,off=0;for(let i=1;i<ax.length;i++){gm=Math.max(gm,Math.abs(z[i]-z[i-1])/step*1000);const c=gz(...ax[i])-z[i];if(c<cm){cm=c;ci=i}off=Math.max(off,near(raw,ax[i]).d)}
let rm=1e9;for(let i=10;i<ax.length-10;i++){const [a,b2,c]=[ax[i-10],ax[i],ax[i+10]],q=Math.abs((b2[0]-a[0])*(c[1]-a[1])-(b2[1]-a[1])*(c[0]-a[0])),d=(p,o)=>Math.hypot(p[0]-o[0],p[1]-o[1]);rm=Math.min(rm,d(a,b2)*d(b2,c)*d(a,c)/(2*q||1e-9))}
console.log(`метро: ${stations.length} станций, ось ${(len(ax)/1000).toFixed(2)} км, наибольший уклон ${gm.toFixed(1)}‰, рельсы не ближе ${cm.toFixed(1)} м к поверхности (км ${(ci*step/1000).toFixed(1)}), отход оси от OSM до ${off.toFixed(1)} м, наименьший радиус ${rm.toFixed(0)} м`);
for(const t of stations)console.log(t.name.padEnd(28),`глубина ${(t.ground-t.z).toFixed(1)}`,`поправка места ${t.shift.toFixed(1)} м`,`входов ${t.in.length}`);
for(const s of spur)console.log('депо: длина',len(s).toFixed(0),'уклон ‰',((s.at(-1)[2]-s[0][2])/len(s)*1000).toFixed(1));
