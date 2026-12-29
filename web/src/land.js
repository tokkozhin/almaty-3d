// Единый рельеф: одна поверхность на город и горы. Дерево прямоугольных треугольников, по нему же режутся дороги и ставятся дома.
export function parseLand(raw){
  const h=new DataView(raw).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,h))),B=4+h,{n,nv,N,g,x0,y0}=H,pb=new Uint8Array(raw,B+H.o.st),res=new Int16Array(raw,B+H.o.z,nv);
  const st=new Uint8Array(n),tri=new Int32Array(n*3),ch=new Int32Array(n),vx=new Float32Array(nv),vy=new Float32Array(nv),zi=new Int32Array(nv),gi=new Int32Array(nv*2),id=new Int32Array(N*N);
  for(let i=0;i<n;i++)st[i]=pb[i>>2]>>(6-2*(i&3))&3;
  [[0,0],[N-1,N-1],[N-1,0],[0,N-1]].forEach(([a,b],i)=>{gi[i*2]=a;gi[i*2+1]=b;zi[i]=res[i];id[b*N+a]=i+1});tri.set([0,1,2,1,0,3]);let nx=4,tail=2;
  for(let i=0;i<n;i++)if(st[i]===1){const a=tri[i*3],b=tri[i*3+1],c=tri[i*3+2],mx=(gi[a*2]+gi[b*2])>>1,my=(gi[a*2+1]+gi[b*2+1])>>1,k=my*N+mx;let m=id[k]-1;if(m<0){m=nx++;id[k]=m+1;gi[m*2]=mx;gi[m*2+1]=my;zi[m]=((zi[a]+zi[b])>>1)+res[m]}ch[i]=tail;tri[tail*3]=c;tri[tail*3+1]=a;tri[tail*3+2]=m;tri[tail*3+3]=b;tri[tail*3+4]=c;tri[tail*3+5]=m;tail+=2}
  const vz=new Float32Array(nv),nn=new Float32Array(nv*3);for(let i=0;i<nv;i++){vx[i]=x0+gi[i*2]*g;vy[i]=y0+gi[i*2+1]*g;vz[i]=zi[i]/10}
  for(let i=0;i<n;i++)if(st[i]>1){const a=tri[i*3],b=tri[i*3+2],c=tri[i*3+1],ux=vx[b]-vx[a],uy=vy[b]-vy[a],uz=vz[b]-vz[a],wx=vx[c]-vx[a],wy=vy[c]-vy[a],wz=vz[c]-vz[a],p=uy*wz-uz*wy,q=uz*wx-ux*wz,r=ux*wy-uy*wx;for(const v of[a,b,c]){nn[v*3]+=p;nn[v*3+1]+=q;nn[v*3+2]+=r}}
  for(let i=0;i<nv;i++){const l=Math.hypot(nn[i*3],nn[i*3+1],nn[i*3+2])||1;nn[i*3]/=l;nn[i*3+1]/=l;nn[i*3+2]/=l}
  const ed=new Int32Array(raw,B+H.o.ed,H.ne*6),el=new Uint32Array(raw,B+H.o.el,H.ne),rm=new Int32Array(raw,B+H.o.rim,H.nr*2),E=Float32Array.from(ed,(v,i)=>v/10+(i&1?y0:x0)),R=Float32Array.from(rm,(v,i)=>v/10+(i&1?y0:x0));
  return{H,core:{x0,y0,st,tri,ch,vx,vy,vz,nn},edge:E,edgeLeaf:el.slice(),rim:R}
}
export class Land{
  constructor(c){Object.assign(this,c)}
  leaf(x,y){const {st,tri,ch,vx,vy}=this;let k=x-this.x0>=y-this.y0?0:1;while(st[k]===1){const a=tri[k*3],b=tri[k*3+1],mx=(vx[a]+vx[b])/2,my=(vy[a]+vy[b])/2;k=ch[k]+((x-mx)*(vx[a]-mx)+(y-my)*(vy[a]-my)<0?1:0)}return k}
  bary(k,x,y){const {tri,vx,vy}=this,a=tri[k*3],b=tri[k*3+1],c=tri[k*3+2],px=x-vx[c],py=y-vy[c],ux=vx[a]-vx[c],uy=vy[a]-vy[c],wx=vx[b]-vx[c],wy=vy[b]-vy[c],L=ux*ux+uy*uy;return[a,b,c,(px*ux+py*uy)/L,(px*wx+py*wy)/L]}
  gz(x,y){const [a,b,c,i,j]=this.bary(this.leaf(x,y),x,y),z=this.vz;return z[c]+i*(z[a]-z[c])+j*(z[b]-z[c])}
}
