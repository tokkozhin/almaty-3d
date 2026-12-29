// Велосипеды и самокаты с людьми: тело берётся у прохожих (folk.js) и сажается за руль, ноги велосипедиста крутит видеокарта.
// aK: краска (как у прохожих; ещё 5 рама, 6 резина, 7 металл, 8 фонарь, 9 короб курьера), часть (4 нога на педали, 5 колесо, 6 неподвижное, 7 шатун), дальше сторона или высота оси колеса, у колеса — ещё его x
import {Vector3 as V,Quaternion as Q} from 'three'
import {builder} from './shape.js'
import {person} from './folk.js'
export const BIKE={hip:[-.2,.93],hub:[-.02,.27],crank:.165,wheel:.34},KICK=.12   // те же числа в шейдере (draw.js)
export const KINDS=[{who:0},{who:1},{who:0,box:true},{who:0,kick:true},{who:1,kick:true}]
const DOWN=new V(0,0,-1)
// два звена от a до b: где сгиб, если он уходит в сторону to
function joint(a,b,l1,l2,to){const d=b.clone().sub(a),L=Math.min(d.length(),l1+l2-1e-3);d.normalize();const x=(l1*l1+L*L-l2*l2)/2/L,h=Math.sqrt(Math.max(0,l1*l1-x*x)),n=to.clone().addScaledVector(d,-to.dot(d)).normalize();return[a.clone().addScaledVector(d,x).addScaledVector(n,h),a.clone().addScaledVector(d,L)]}
const step=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)}
function rider({who,box,kick},lod){
  const o=builder(),raw=o.v.bind(o),man=who===0,sh=man?.205:.175,hipX=kick?-.03:BIKE.hip[0],hipZ=kick?.13+.9:BIKE.hip[1],lean=kick?.07:box?.3:.38
  const grip=s=>kick?new V(.3,s*.21,1.09):new V(.3,s*.25,1.04)
  const tilt=(p,a,x,z)=>{const c=Math.cos(a),s=Math.sin(a),u=p.x-x,w=p.z-z;p.x=x+u*c+w*s;p.z=z-u*s+w*c;return p},spin=(n,a)=>tilt(n,a,0,0)
  const seat=(p,n)=>{const h=step(1.46,1.58,p.z)*lean*.75;tilt(p,-h,-.012,1.5);spin(n,-h);tilt(p,lean,0,.92);spin(n,lean);p.x+=hipX;p.z+=hipZ-.92}
  // конечность из двух звеньев: q — точка стоящего тела, z0 z1 z2 — плечо, локоть, кисть
  const limbs=new Map(),limb=(key,a,b,l1,l2,to,x,y,z0,z1)=>{if(!limbs.has(key)){const [k,e]=joint(a,b,l1,l2,to);limbs.set(key,[k,e,new Q().setFromUnitVectors(DOWN,k.clone().sub(a).normalize()),new Q().setFromUnitVectors(DOWN,e.clone().sub(k).normalize())])}
    const [k,e,q1,q2]=limbs.get(key);return(p,n,foot)=>{const u=p.clone().sub(new V(x,y,z0)).applyQuaternion(q1).add(a),w=p.clone().sub(new V(x,y,z1)).applyQuaternion(q2).add(k),t=step(z1-.05,z1+.05,p.z),n1=n.clone().applyQuaternion(q1),n2=n.clone().applyQuaternion(q2);
      if(foot!=null&&p.z<foot+.04){const f=p.clone().sub(new V(x,y,foot)).add(e),g=step(foot,foot+.04,p.z);w.lerp(f,1-g);n2.lerp(n,1-g)}p.copy(w.lerp(u,t));n.copy(n2.lerp(n1,t))}}
  o.v=(P,N,u,k)=>{
    const p=new V(...P),n=new V(...N).normalize(),[c,part,s]=k
    if(part===2){const a=new V(-.012,s*sh,1.41);const m=new V();seat(a,m);limb('a'+s,a,grip(s),.29,.285,new V(-.3,s*.5,-1),-.012,s*sh,1.41,1.12)(p,n);return raw(p.toArray(),n.toArray(),u,[c,6,s,0])}
    if(part===1){if(!kick)return raw(P,N,u,[c,4,s,0]);const y=s*.088;limb('l'+s,new V(hipX,y,hipZ),new V(s>0?.13:-.17,s*.045,KICK+.03+.08),.42,.42,new V(1,s*.15,0),0,y,.92,.5)(p,n,.08);return raw(p.toArray(),n.toArray(),u,[c,6,s,0])}
    seat(p,n);return raw(p.toArray(),n.toArray(),u,[c,6,0,0])
  }
  person(who,lod,o);o.v=raw
  // ---- железо
  const M=[8,5,3][lod],bar=(a,b,r,c,part=6,kz=0,kw=0,r2=r,m=M)=>{const A=new V(...a),B=new V(...b),d=B.clone().sub(A).normalize(),x=new V(Math.abs(d.y)>.8?1:0,Math.abs(d.y)>.8?0:1,0).cross(d).normalize(),y=d.clone().cross(x),row=[[A,r],[B,r2]].map(([q,R])=>Array.from({length:m+1},(_,j)=>{const t=j/m*Math.PI*2,n=x.clone().multiplyScalar(Math.cos(t)).addScaledVector(y,Math.sin(t));return raw(q.clone().addScaledVector(n,R).toArray(),n.toArray(),[0,0],[c,part,kz,kw])}));for(let j=0;j<m;j++)o.quad(row[0][j],row[0][j+1],row[1][j+1],row[1][j])}
  const blob=(x,y,z,rx,ry,rz,c)=>{const N=[6,4,2][lod];o.sheet(N+1,M+1,(i,j)=>{const a=Math.PI*i/N,b=j/M*Math.PI*2,n=[Math.sin(a)*Math.cos(b),Math.sin(a)*Math.sin(b),Math.cos(a)];return[[x+n[0]*rx,y+n[1]*ry,z+n[2]*rz],[n[0]/rx*.1,n[1]/ry*.1,n[2]/rz*.1],[0,0],[c,6,0,0]]},false)}
  // коробка со скруглёнными рёбрами: сверхэллипсоид
  const crate=(x,y,z,a,b,h,c)=>{const N=[10,6,4][lod],K=[20,12,8][lod],e=v=>Math.sign(v)*Math.abs(v)**.28;o.sheet(N+1,K+1,(i,j)=>{const t=Math.PI*i/N,f=(j+.5)/K*Math.PI*2,n=[Math.sin(t)*Math.cos(f),Math.sin(t)*Math.sin(f),Math.cos(t)],q=[e(Math.sin(t))*e(Math.cos(f)),e(Math.sin(t))*e(Math.sin(f)),e(Math.cos(t))];return[[x+q[0]*a,y+q[1]*b,z+q[2]*h],[n[0]**3,n[1]**3,n[2]**3].map((v,k)=>v+n[k]*.12),[0,0],[c,6,0,0]]},false)}
  const wheel=(x,z,R,r,rim)=>{const N=[28,16,9][lod],m=[6,4,3][lod],ring=(R,r,c)=>o.sheet(N+1,m+1,(i,j)=>{const a=i/N*Math.PI*2,b=j/m*Math.PI*2,q=R+Math.cos(b)*r;return[[x+Math.cos(a)*q,Math.sin(b)*r,z+Math.sin(a)*q],[Math.cos(a)*Math.cos(b),Math.sin(b),Math.sin(a)*Math.cos(b)],[0,0],[c,5,z,x]]},false)
    ring(R-r,r,6);if(rim&&lod<2){ring(R-r*2.2,r*.55,7);const S=lod?7:14;for(let i=0;i<S;i++){const a=i/S*Math.PI*2;bar([x,(i%2?1:-1)*.025,z],[x+Math.cos(a)*(R-r*2),0,z+Math.sin(a)*(R-r*2)],.0035,7,5,z,x,.0035,3)}}else if(!rim)bar([x,-.02,z],[x,.02,z],R*.62,7,5,z,x)
    if(lod<2)bar([x,-.05,z],[x,.05,z],.018,7,5,z,x)}
  if(kick){
    wheel(-.44,KICK,KICK,.028,false);wheel(.45,KICK,KICK,.028,false)
    crate(-.03,0,.125,.36,.08,.028,6);if(lod<2)crate(-.42,0,.25,.1,.035,.012,6);bar([.33,0,.14],[.41,0,.28],.024,5);bar([.42,0,.24],[.31,0,1.07],.024,5);bar([.45,-.035,KICK],[.41,-.02,.3],.013,5);bar([.45,.035,KICK],[.41,.02,.3],.013,5)
    bar([.3,-.25,1.09],[.3,.25,1.09],.014,6);blob(.345,0,1.0,.022,.03,.03,8);if(lod<2)blob(-.52,0,.24,.012,.03,.015,8)
  }else{
    const {hub:[bx,bz],wheel:R}=BIKE,r=lod?.021:.02;wheel(-.5,R,R,.02,true);wheel(.57,R,R,.02,true)
    const st=[-.19,0,.8],h1=[.4,0,.84],h0=[.43,0,.66],b=[bx,0,bz];bar(b,st,r*.85,5);bar(b,h0,r*1.15,5);bar([-.17,0,.72],h1,r,5);bar([.385,0,.9],[.44,0,.62],r*1.1,5)
    for(const s of[-1,1]){bar([bx,s*.03,bz],[-.5,s*.055,R],r*.55,5);bar([-.175,s*.02,.73],[-.5,s*.055,R],r*.45,5);bar([.44,s*.045,.63],[.57,s*.05,R],r*.65,5);bar([bx,s*.07,bz],[bx+BIKE.crank*s,s*.08,bz],.011,7,7);bar([bx+BIKE.crank*s,s*.075,bz],[bx+BIKE.crank*s,s*.165,bz],.018,6,7);bar([.36,0,1.0],[.31,s*.17,1.035],.012,7);bar([.31,s*.17,1.035],[.28,s*.29,1.035],.016,6)}
    bar([.385,0,.9],[.36,0,1.0],.014,7);blob(-.23,0,.83,.13,.075,.03,6);if(lod<2){bar([bx,.045,bz],[bx,.055,bz],.085,7,7,0,0,.085,lod?8:16);blob(-.36,0,.66,.012,.022,.022,8)}
    blob(.46,0,.9,.028,.028,.028,8)
  }
  if(box){const p=new V(-.33,0,1.27);const n=new V();seat(p,n);crate(p.x,0,p.z,.18,.22,.22,9)}
  const g=o.done();g.userData.tris=o.tris;return g
}
export const rideGeometry=()=>KINDS.map(k=>[0,1,2].map(l=>rider(k,l)))
