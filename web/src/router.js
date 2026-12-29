// Маршруты по графу OSM: A* по рёбрам, чтобы соблюдать запреты поворотов и одностороннее движение.
export class Router{
  constructor(g){Object.assign(this,g);const n=g.x.length,m=g.a.length;this.n=n;this.m=m;this.adj=Array.from({length:n},()=>[]);
    this.pt=new Int32Array(m+1);for(let i=0;i<m;i++)this.pt[i+1]=this.pt[i]+g.c[i];
    for(let i=0;i<m;i++){this.adj[g.a[i]].push(i*2);this.adj[g.b[i]].push(i*2+1)}
    this.no=new Set();this.only=new Map();for(const [i,v,j,o] of g.ban){const k=i+':'+v;if(o)(this.only.get(k)||this.only.set(k,new Set()).get(k)).add(j);else this.no.add(k+':'+j)}
    this.grid=new Map();for(let i=0;i<m;i++){const p=this.line(i);for(let k=1;k<p.length;k++){const A=p[k-1],B=p[k],s=Math.ceil(Math.hypot(B[0]-A[0],B[1]-A[1])/60)||1;let l='';for(let q=0;q<=s;q++){const c=Math.floor((A[0]+(B[0]-A[0])*q/s)/100)+','+Math.floor((A[1]+(B[1]-A[1])*q/s)/100);if(c!==l){l=c;const a=this.grid.get(c);a?a[a.length-1]!==i&&a.push(i):this.grid.set(c,[i])}}}}}
  line(i){const r=[[this.x[this.a[i]]/10,this.y[this.a[i]]/10]];for(let k=this.pt[i];k<this.pt[i+1];k++)r.push([this.px[k]/10,this.py[k]/10]);r.push([this.x[this.b[i]]/10,this.y[this.b[i]]/10]);return r}
  // flags: 1 авто вперёд, 2 авто назад, 4 пешком, 8 лестница, 16 авто в связной сети, 32 пешком в связной сети, 64 кольцо
  snap(x,y,mode){const need=mode==='car'?16:32,cx=Math.floor(x/100),cy=Math.floor(y/100);let best=null;
    for(let R=0;R<=12&&!(best&&best.d<(R-1)*100);R++)for(let i=-R;i<=R;i++)for(let j=-R;j<=R;j++){if(Math.max(Math.abs(i),Math.abs(j))!==R)continue;for(const e of this.grid.get((cx+i)+','+(cy+j))||[]){if(!(this.f[e]&need))continue;const p=this.line(e);let s=0;for(let k=1;k<p.length;k++){const A=p[k-1],B=p[k],dx=B[0]-A[0],dy=B[1]-A[1],l=Math.hypot(dx,dy),t=l?Math.max(0,Math.min(1,((x-A[0])*dx+(y-A[1])*dy)/(l*l))):0,qx=A[0]+dx*t,qy=A[1]+dy*t,d=Math.hypot(x-qx,y-qy);if(!best||d<best.d)best={d,e,s:s+l*t,x:qx,y:qy,seg:k-1};s+=l}}}
    return best}
  time(e,rev,mode){const L=this.L[e]/10;return mode==='car'?L/(this.v[e]/3.6*.72):L/((this.f[e]&8)?.7:1.3)}
  ok(h,mode){const e=h>>1,r=h&1;return mode==='car'?!!(this.f[e]&(r?2:1)):!!(this.f[e]&4)}
  route(A,B,mode='car'){const s=this.snap(...A,mode),t=this.snap(...B,mode);if(!s||!t)return null;const vm=mode==='car'?90/3.6*.72:1.3,tx=t.x,ty=t.y,N=this.m*2,G=new Float64Array(N).fill(Infinity),from=new Int32Array(N).fill(-1),done=new Uint8Array(N),H=new Heap(),L=e=>this.L[e]/10;
    const end=h=>(h&1)?this.a[h>>1]:this.b[h>>1],hf=v=>Math.hypot(this.x[v]/10-tx,this.y[v]/10-ty)/vm;let best=Infinity,bh=-1,direct=false;
    const part=(h,k)=>{const l=L(h>>1);return l?this.time(h>>1,0,mode)*k/l:0};
    for(const r of[0,1]){const h=s.e*2+r;if(!this.ok(h,mode))continue;if(s.e===t.e&&(r?t.s<=s.s:t.s>=s.s)){const c=part(h,Math.abs(t.s-s.s));if(c<best){best=c;bh=h;direct=true}}G[h]=part(h,r?s.s:L(s.e)-s.s);H.push(G[h]+hf(end(h)),h)}
    while(H.size){const [f,h]=H.pop();if(f>=best)break;if(done[h])continue;done[h]=1;const v=end(h),e=h>>1,key=e+':'+v,only=mode==='car'?this.only.get(key):null;
      for(const o of this.adj[v]){const j=o>>1;if(!this.ok(o,mode)||(o===(h^1)&&this.adj[v].length>1))continue;if(mode==='car'&&((only&&!only.has(j))||this.no.has(key+':'+j)))continue;
        const turn=mode==='car'?(this.sg[v]?9:0)+this.turnCost(h,o):this.sg[v]?8:0;
        if(j===t.e){const c=G[h]+turn+part(o,(o&1)?L(j)-t.s:t.s);if(c<best){best=c;bh=h;direct=false;this._last=o}}
        const g=G[h]+turn+this.time(j,0,mode);if(g<G[o]){G[o]=g;from[o]=h;H.push(g+hf(end(o)),o)}}}
    if(bh<0)return null;let hs=[];if(direct)hs=[bh];else{for(let h=bh;h>=0;h=from[h])hs.push(h);hs.reverse();hs.push(this._last)}
    return this.build(hs,s,t,best,direct,mode)}
  dir(h,atEnd){const p=this.line(h>>1);if(h&1)p.reverse();const [A,B]=atEnd?[p[Math.max(0,p.length-2)],p[p.length-1]]:[p[0],p[1]];return Math.atan2(B[1]-A[1],B[0]-A[0])}
  angle(h,o){let d=(this.dir(h,true)-this.dir(o,false))*180/Math.PI;return((d+540)%360)-180} // + направо, - налево
  turnCost(h,o){const a=this.angle(h,o),k=Math.abs(a);return k<35?0:k>150?25:a>0?2:6}
  build(hs,s,t,time,direct,mode){const pts=[],steps=[];let dist=0;const at=(e,k)=>{const p=this.line(e);let a=0;for(let i=1;i<p.length;i++){const l=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);if(a+l>=k-1e-6)return{i,p:[p[i-1][0]+(p[i][0]-p[i-1][0])*(l?(k-a)/l:0),p[i-1][1]+(p[i][1]-p[i-1][1])*(l?(k-a)/l:0)]};a+=l}return{i:p.length-1,p:p[p.length-1]}};
    hs.forEach((h,q)=>{const e=h>>1,r=h&1,l=this.L[e]/10;let k0=r?l:0,k1=r?0:l;if(q===0)k0=s.s;if(q===hs.length-1)k1=t.s;const A=at(e,k0),B=at(e,k1),p=this.line(e);let c=[A.p];if(k0<=k1)for(let i=A.i;i<B.i;i++)c.push(p[i]);else for(let i=A.i-1;i>=B.i;i--)c.push(p[i]);c.push(B.p);const d=Math.abs(k1-k0),nm=this.names[this.nm[e]]||'',ring=!!(this.f[e]&64);
      const a=q?this.angle(hs[q-1],h):0,last=steps[steps.length-1],split=q&&this.adj[(hs[q-1]&1)?this.a[hs[q-1]>>1]:this.b[hs[q-1]>>1]].length>2;
      if(!q)steps.push({type:'start',name:nm,dist:0,at:A.p});else if(ring&&!last.ring)steps.push({type:'ring',name:nm,dist:0,at:A.p,ring:true});else if(!ring&&last.ring)steps.push({type:'exit',name:nm,dist:0,at:A.p});
      else if(!ring&&split&&Math.abs(a)>=35)steps.push({type:Math.abs(a)>150?'back':a>0?(a<65?'sright':'right'):(a>-65?'sleft':'left'),name:nm,dist:0,at:A.p});else if(!ring&&nm&&nm!==last.name){if(!last.name)last.name=nm;else if(d>25)steps.push({type:'cont',name:nm,dist:0,at:A.p})}
      steps[steps.length-1].dist+=d;dist+=d;if(!pts.length)pts.push(...c);else pts.push(...c.slice(1))});
    const S=[];for(const x of steps){const l=S[S.length-1];if(l&&x.dist<12&&S.length>0&&x.type!=='exit'){l.dist+=x.dist;continue}if(l&&x.type==='cont'&&x.name===l.name){l.dist+=x.dist;continue}S.push(x)}S.push({type:'finish',name:'',dist:0,at:[t.x,t.y]});
    return{points:pts,dist,time,steps:S,mode,edges:hs.map(h=>h>>1)}}
}
class Heap{constructor(){this.a=[]}get size(){return this.a.length}push(k,v){const a=this.a;a.push([k,v]);let i=a.length-1;while(i){const p=(i-1)>>1;if(a[p][0]<=a[i][0])break;[a[p],a[i]]=[a[i],a[p]];i=p}}pop(){const a=this.a,r=a[0],l=a.pop();if(a.length){a[0]=l;let i=0;for(;;){let c=2*i+1;if(c>=a.length)break;if(c+1<a.length&&a[c+1][0]<a[c][0])c++;if(a[i][0]<=a[c][0])break;[a[c],a[i]]=[a[i],a[c]];i=c}}return r}}
