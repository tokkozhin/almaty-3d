// Поиск по адресам, названиям зданий, местам и улицам; русское и казахское написание сводятся к общей основе
const DROP=/(^|\s)(улица|ул|көшесі|көш|проспект|пр|пр-т|даңғылы|микрорайон|мкр|мкрн|ықшам ауданы|ықшамауданы|переулок|пер|тұйық көшесі|имени|город|алматы)(?=\s|$)/g;
export const norm=s=>s.toLowerCase().replace(/ё/g,'е').replace(/[.,"«»()№]/g,' ').replace(DROP,' ').replace(/ә/g,'а').replace(/ғ/g,'г').replace(/қ/g,'к').replace(/ң/g,'н').replace(/ө/g,'о').replace(/[ұү]/g,'у').replace(/h|һ/g,'х').replace(/і/g,'и').replace(/\s+/g,' ').trim();
const stem=w=>w.length>4?w.replace(/(ая|ого|ой|а|я|ы|и|у)$/,''):w;
export function makeSearch(db,store){
  const S=db.str,N=S.map(norm),T=N.map(n=>n.split(' ').map(stem)),items=[],st=new Map();
  for(const l of db.labels)if(!st.has(l[0]))st.set(l[0],l);
  for(const [i,l] of st)items.push({t:S[i],sub:'Улица',w:T[i],h:'',x:l[1],y:l[2],r:3});
  for(let i=0;i<store.n;i++){const b=db.b;if(b.n[i])items.push({t:S[b.n[i]],sub:[S[b.s[i]],S[b.a[i]]].filter(Boolean).join(', ')||db.kinds[b.k[i]],w:T[b.n[i]],h:'',x:b.x[i],y:b.y[i],f:i,r:2});if(b.a[i]&&b.s[i])items.push({t:S[b.s[i]]+', '+S[b.a[i]],sub:db.kinds[b.k[i]],w:T[b.s[i]],h:N[b.a[i]],x:b.x[i],y:b.y[i],f:i,r:1})}
  for(const p of db.poi)p[1]>=0?items.push({t:S[p[0]],sub:S[p[1]],w:T[p[0]],h:'',x:p[2],y:p[3],r:2}):p[4]&&items.push({t:S[p[4]]+', '+S[p[5]],sub:'Адрес',w:T[p[4]],h:N[p[5]],x:p[2],y:p[3],r:1});
  return(q,n=8)=>{const w=norm(q).split(' ').filter(Boolean);if(!w.length||w.join('').length<2)return[];const out=[];
    for(const it of items){let ok=true,sc=it.r,used=false;for(let i=0;i<w.length;i++){const a=w[i],s=stem(a);if(it.h&&/^\d/.test(a)){if(it.h===a||it.h.replace(/\s/g,'')===a){sc+=9;used=true;continue}if(it.h.startsWith(a)&&i===w.length-1){sc+=4-Math.min(3,it.h.length-a.length);used=true;continue}}if(it.w.some(z=>z===s)){sc+=5;continue}if(it.w.some(z=>z.startsWith(s))){sc+=3;continue}ok=false;break}
      if(ok){if(it.h&&!used)sc-=4;out.push([sc-it.t.length/100,it])}}
    out.sort((a,b)=>b[0]-a[0]);const seen=new Set(),r=[];for(const [,it] of out){const k=it.t+'|'+(it.r===3?'':it.sub);if(seen.has(k))continue;seen.add(k);r.push(it);if(r.length>=n)break}return r}
}
