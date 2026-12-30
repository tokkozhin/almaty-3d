// Coarse outer shape of a mesh: a grid of vertical columns, each as high as whatever stands in it. No Three.js: runs in the worker.
// cull.js asks the GPU whether any column is visible; a column must never be smaller than the geometry it stands for.
export class Hull{
  constructor(step){this.step=step;this.c=new Map()}
  // everything inside this box, in map metres
  box(x0,y0,z0,x1,y1,z1){
    const s=this.step,i1=Math.floor(x1/s),j1=Math.floor(y1/s)
    for(let i=Math.floor(x0/s);i<=i1;i++)for(let j=Math.floor(y0/s);j<=j1;j++){
      const k=(i+4096)*8192+j+4096,e=this.c.get(k);if(!e)this.c.set(k,[i,j,z0,z1]);else{if(z0<e[2])e[2]=z0;if(z1>e[3])e[3]=z1}
    }
  }
  // triangles; st — numbers per vertex, o and u — origin and size of one unit
  tris(pos,st,idx,[ox,oy,oz]=[0,0,0],u=1){
    for(let i=0;i<idx.length;i+=3)this.#span(pos,idx[i]*st,idx[i+1]*st,idx[i+2]*st,idx[i]*st,ox,oy,oz,u)
    return this
  }
  // quads whose corners lie one after another
  quads(pos,st,n,[ox,oy,oz],u){for(let i=0;i<n;i++){const a=i*4*st;this.#span(pos,a,a+st,a+2*st,a+3*st,ox,oy,oz,u)}return this}
  // instances of a unit cube, by matrix; flat — the cube stands on its origin (z from 0 to 1) instead of being centred
  cubes(m,n,flat=false){
    for(let i=0;i<n;i++){
      const o=i*16,r=k=>(Math.abs(m[o+k])+Math.abs(m[o+4+k])+Math.abs(m[o+8+k]))/2,x=m[o+12],y=m[o+13],z=m[o+14],h=r(2)
      this.box(x-r(0),y-r(1),flat?z:z-h,x+r(0),y+r(1),flat?z+h*2:z+h)
    }
    return this
  }
  #span(p,a,b,c,d,ox,oy,oz,u){
    this.box(ox+Math.min(p[a],p[b],p[c],p[d])*u,oy+Math.min(p[a+1],p[b+1],p[c+1],p[d+1])*u,oz+Math.min(p[a+2],p[b+2],p[c+2],p[d+2])*u,
      ox+Math.max(p[a],p[b],p[c],p[d])*u,oy+Math.max(p[a+1],p[b+1],p[c+1],p[d+1])*u,oz+Math.max(p[a+2],p[b+2],p[c+2],p[d+2])*u)
  }
  // x0,y0,z0,x1,y1,z1 of every column
  take(){
    const s=this.step,o=new Float32Array(this.c.size*6);let n=0
    for(const [i,j,z0,z1] of this.c.values()){o.set([i*s,j*s,z0,(i+1)*s,(j+1)*s,z1],n);n+=6}
    return n?o:null
  }
}
