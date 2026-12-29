// Рассеяние света в атмосфере: из него берутся и цвет неба, и цвет солнца, и свет на домах, поэтому они всегда согласованы.
// Однократное рассеяние Рэлея и Ми с озоном, многократное — приближённо. Яркость солнца за пределами атмосферы принята за 1. Расстояния в километрах.
const R=6360,TOP=6460,H0=.9,HR=8,HM=1.2,BR=[.005802,.013558,.0331],BO=[.00065,.001881,.000085],BM=.003996
const NH=24,NM=96,STEPS=18
export const W=33,V=28   // сетка неба: азимут от солнца 0…180°, высота 0…90° (у горизонта чаще)
export const phaseM=(c,g)=>3/(8*Math.PI)*(1-g*g)*(1+c*c)/((2+g*g)*Math.pow(1+g*g-2*g*c,1.5))
const phaseR=c=>3/(16*Math.PI)*(1+c*c),rad=Math.PI/180
const toTop=(r,m)=>-r*m+Math.sqrt(Math.max(0,r*r*(m*m-1)+TOP*TOP)),hits=(r,m)=>m<0&&r*r*(m*m-1)+R*R>=0
// dust — запылённость (1 — чистый воздух), blue — доля молекулярного рассеяния и озона
export function makeAir(dust=1,blue=1){
  const T=new Float32Array(NH*NM*3),br=BR.map(v=>v*blue),bo=BO.map(v=>v*blue),bm=BM*dust,be=bm*1.1
  const at=h=>[Math.exp(-h/HR),Math.exp(-h/HM),Math.max(0,1-Math.abs(h-25)/15)]
  const hOf=i=>(i/(NH-1))**2*(TOP-R),mOf=j=>{const x=j/(NM-1)*2-1;return Math.sign(x)*x*x}
  for(let i=0;i<NH;i++)for(let j=0;j<NM;j++){
    const r=R+hOf(i),m=mOf(j),o=(i*NM+j)*3;if(hits(r,m))continue
    const d=toTop(r,m)/40;let a=0,b=0,c=0;for(let s=0;s<40;s++){const t=(s+.5)*d,q=at(Math.sqrt(r*r+t*t+2*r*m*t)-R);a+=q[0]*d;b+=q[1]*d;c+=q[2]*d}
    for(let k=0;k<3;k++)T[o+k]=Math.exp(-(br[k]*a+be*b+bo[k]*c))
  }
  // какая доля солнечного света доходит до высоты h, если синус высоты солнца равен m
  function sunlight(h,m,out=[0,0,0]){
    const u=Math.sqrt(Math.max(0,h)/(TOP-R))*(NH-1),v=(Math.sign(m)*Math.sqrt(Math.abs(m))+1)/2*(NM-1),i=Math.min(NH-2,u|0),j=Math.min(NM-2,v|0),p=Math.min(1,u-i),q=v-j,A=(i*NM+j)*3,B=A+NM*3
    for(let k=0;k<3;k++)out[k]=(T[A+k]*(1-q)+T[A+3+k]*q)*(1-p)+(T[B+k]*(1-q)+T[B+3+k]*q)*p
    return out
  }
  // свет неба с направления: smooth — плавная часть, mie — пыль без множителя phaseM, он острый и считается на месте
  function look(el,az,alt){
    const m=Math.sin(el),ce=Math.cos(el),sa=Math.sin(alt),cg=m*sa+ce*Math.cos(alt)*Math.cos(az),r=R+H0,L=toTop(r,m),smooth=[0,0,0],mie=[0,0,0],od=[0,0,0],S=[0,0,0];let t0=0
    for(let s=0;s<STEPS;s++){
      const t1=L*((s+1)/STEPS)**2,d=t1-t0,t=(t0+t1)/2,q=Math.sqrt(r*r+t*t+2*r*m*t),n=at(q-R)
      sunlight(q-R,Math.max(-1,Math.min(1,(r*sa+t*cg)/q)),S)
      for(let k=0;k<3;k++){
        const e=br[k]*n[0]+be*n[1]+bo[k]*n[2],tr=Math.exp(-od[k]-e*d/2),a=br[k]*n[0]*tr*d,b=bm*n[1]*tr*d
        // вторая часть — многократное рассеяние: оно доходит и там, где прямой луч уже ослаб, поэтому горизонт светлый, а не жёлтый
        smooth[k]+=a*S[k]*phaseR(cg)+(br[k]*n[0]+bm*n[1])*d*Math.exp(-(od[k]+e*d/2)*.45)*Math.pow(S[k],.65)*.045;mie[k]+=b*S[k];od[k]+=e*d
      }
      t0=t1
    }
    return{smooth,mie,cg}
  }
  const elOf=j=>(j/(V-1))**2*Math.PI/2
  // небо целиком при высоте солнца alt (градусы): две сетки, освещённость земли от неба и цвет горизонта
  function sky(alt,g=.76){
    const a=alt*rad,A=new Float32Array(W*V*4),B=new Float32Array(W*V*4),E=[0,0,0],ring=[]
    for(let j=0;j<V;j++)for(let i=0;i<W;i++){
      const el=elOf(j),az=i/(W-1)*Math.PI,q=look(el,az,a),o=(j*W+i)*4,p=phaseM(q.cg,g)
      const lo=elOf(Math.max(0,j-.5)),hi=elOf(Math.min(V-1,j+.5)),w=(Math.sin(hi)**2-Math.sin(lo)**2)/2*Math.PI*2*(i%(W-1)?1:.5)/(W-1)
      for(let k=0;k<3;k++){A[o+k]=q.smooth[k];B[o+k]=q.mie[k];E[k]+=(q.smooth[k]+q.mie[k]*p)*w}
      A[o+3]=B[o+3]=1
    }
    for(let i=0;i<5;i++){const q=look(.035,i/4*Math.PI,a),p=phaseM(Math.min(q.cg,.93),g);ring.push(q.smooth.map((v,k)=>v+q.mie[k]*p))}
    return{A,B,E,ring,sun:sunlight(H0,Math.sin(a))}
  }
  return{sunlight,look,sky}
}
