// Полотно дороги: чем улицы отличаются друг от друга и как они изношены. Тонкая плёнка поверх асфальта и краски, которая умножает их цвет:
// тон покрытия, колеи, швы полос, заплатки, трещины, пыль у бордюра, люки; на грунте — накатанные колеи. Света и своей геометрии у неё нет.
// Включает «Фотореализм» (env.surface: tone, patch, paint); пока k = 0, плёнка не рисуется.
import {track,stops,pairs} from './marking.js'

/** копилка полос: место, путь вдоль дороги, место поперёк, ширина, близость к концу; вид, номер улицы, возраст, полосы */
export class Cloth{
  constructor(o){this.o=o;this.P=[];this.A=[];this.B=[];this.I=[]}
  /** S — поперечники [{x, y, z, nx, ny, u, w, e}], z(x, y) — высота точки или нет: полотно плоское поперёк */
  strip(S,kind,seed,age,n,z){
    const [ox,oy,oz]=this.o,wide=Math.max(...S.map(s=>s.w)),c=z?Math.max(1,Math.ceil(wide/5)):1;let prev=0
    S.forEach((s,i)=>{
      const at=this.P.length/3
      for(let k=0;k<=c;k++){const v=(k/c-.5)*s.w,x=s.x+s.nx*v,y=s.y+s.ny*v;this.P.push(x-ox,y-oy,(z?z(x,y):s.z)-oz);this.A.push(s.u,v,s.w,s.e);this.B.push(kind,seed,age*25,n)}
      if(i)for(let k=0;k<c;k++)this.I.push(prev+k,at+k,at+k+1,prev+k,at+k+1,prev+k+1)
      prev=at
    })
  }
  /** полотна клетки: [вид, ширина в начале и в конце ×10, улица, возраст, полос, путь, до начала и до конца ×10, точки] */
  lay(list,x,y,z){
    for(const q of list||[]){
      const T=track(pairs(q,9,x,y)),[k,w0,w1,sd,age,n,s0,e0,e1]=q;if(!(T.l>.3))continue
      this.strip(stops(T,0,T.l).map(u=>{const [X,Y,nx,ny]=T.at(u);return{x:X,y:Y,nx,ny,u:s0+u,w:(w0+(w1-w0)*u/T.l)/10,e:Math.min(e0/10+u,e1/10+T.l-u)}}),k,sd,age,n,z)
    }
  }
  take(){
    if(!this.I.length)return null
    const n=this.P.length/3,p=new Float32Array(this.P),lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(let i=0;i<p.length;i++){const k=i%3;if(p[i]<lo[k])lo[k]=p[i];if(p[i]>hi[k])hi[k]=p[i]}
    return{pos:p,a:new Float32Array(this.A),b:new Uint8Array(this.B),idx:n<65536?new Uint16Array(this.I):new Uint32Array(this.I),bs:[0,1,2].map(k=>(lo[k]+hi[k])/2).concat(Math.hypot(hi[0]-lo[0],hi[1]-lo[1],hi[2]-lo[2])/2)}
  }
}
const NOISE=`float wH(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float wN(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(wH(i),wH(i+vec2(1.,0.)),f.x),mix(wH(i+vec2(0.,1.)),wH(i+vec2(1.,1.)),f.x),f.y);}
`
// потёртость краски: uWr = [доля, краска, тон, заплатки]. Стёртое место показывает асфальт под собой
export const PAINT_HEAD=`varying vec3 vWp;uniform vec4 uWr;uniform vec3 uRoad;\n${NOISE}`
export const PAINT_COLOR=`
if(vPt>.5&&uWr.x>0.){
  float fp=max(sqrt(length(dFdx(vWp))*length(dFdy(vWp))),1e-3),near=1.-smoothstep(.02,.09,fp);
  float old=wN(vWp.xz/47.)*.55+wN(vWp.xz/6.3+9.)*.45,n=mix(.5,wN(vWp.xz*9.)*.55+wN(vWp.xz*31.+5.)*.45,near);   // где стёрто сильнее, и крошка
  float gone=clamp((old-.22)*1.15*uWr.y,0.,.93),keep=mix(1.-gone,smoothstep(gone-.13,gone+.13,n*1.15-.08),near);
  diffuseColor.rgb=mix(diffuseColor.rgb,mix(uRoad,diffuseColor.rgb*(.92-.16*old*uWr.y),keep),uWr.x);
}`
export const WEAR_VERT=`attribute vec4 aa,bb;varying vec4 vA;varying vec4 vB;varying vec2 vM;varying float vF;\n`
export const WEAR_FRAG=`varying vec4 vA;varying vec4 vB;varying vec2 vM;varying float vF;uniform vec4 uWr;uniform vec3 uSunDir;\n${NOISE}
float ln(float d,float w,float fp){return clamp(.5+(w*.5-abs(d))/fp,0.,1.)*min(1.,w/fp*1.5);}
void main(){
  float u=vA.x,v=vA.y,w=vA.z,sd=floor(vB.y+.5),age=vB.z/225.,n=max(1.,floor(vB.w+.5)),kind=vB.x;
  vec2 d1=dFdx(vM),d2=dFdy(vM);float fp=max(sqrt(length(d1)*length(d2)),1e-3),edge=w*.5-abs(v),big=wN(vM/23.+sd),mid=wN(vM/3.1+sd);
  float ends=smoothstep(0.,5.,vA.w)*smoothstep(-.05,.5,edge);vec3 c=vec3(1.);
  if(kind>.5&&kind<1.5){            // грунт: две накатанные колеи, трава или щебень между ними
    float t=abs(abs(v+(big-.5)*.5)-.82),rut=1.-smoothstep(.16,.42,t+(mid-.5)*.22);
    c*=mix(vec3(.93,.92,.88),vec3(1.16,1.14,1.09),rut);c*=mix(vec3(1.),vec3(.78,.90,.62),smoothstep(.50,.72,mid)*(1.-rut)*(1.-smoothstep(.2,.55,abs(v)))*.8);
    c*=1.-.16*smoothstep(.62,.8,wN(vM/1.3+7.));
    gl_FragColor=vec4(mix(vec3(1.),c,uWr.x*uWr.z*ends*vF),1.);return;
  }
  // тон: старый асфальт выцветает в тёплый серый, свежий тёмный и холодный. Участки ремонта — кусками по 60–180 м с поперечным швом
  float L=70.+110.*wH(vec2(sd,3.)),k=u/L+wH(vec2(sd,7.)),q=floor(k),j=(k-q)*L,a=clamp(age+(wH(vec2(q,sd))-.5)*.42,0.,1.);
  vec3 tone=mix(vec3(.70,.72,.77),vec3(1.30,1.24,1.14),a)*(1.+(big-.5)*.12+(mid-.5)*.06*a);
  if(kind>1.5)tone=vec3(1.75,1.72,1.62)*(1.+(wH(vec2(floor(u/5.),sd))-.5)*.10);      // бетонные плиты по 5 м
  c*=mix(vec3(1.),tone,uWr.z*ends);
  // колеи: накатанные полосы светлее и глаже, посередине полосы — след масла
  float x=(v/w+.5)*n,f=fract(x),lw=w/n,r=min(abs(f-.5-.85/lw*.95),abs(f-.5+.85/lw*.95))*lw;
  c*=1.+uWr.z*ends*(.10*(1.-smoothstep(.15,.55,r))*(.6+.8*mid)-.10*(1.-smoothstep(.1,.6,abs(f-.5)*lw))*(.4+a)*(.5+big));
  float P=uWr.w*ends;
  if(P>0.){
    float dark=0.;vec2 e=vec2(0.);
    if(kind>1.5){float g=abs(fract(u/5.+.5)-.5)*5.;dark+=.5*ln(g,.025,fp)+.4*ln(edge*0.+min(f,1.-f)*lw,.02,fp);}
    else{
      dark+=.35*ln(min(j,L-j),.05,fp)*step(4.,L);                                    // стык участков
      if(n>1.5&&a>.35){float g=min(f,1.-f)*lw+(wN(vec2(u*.7,sd))-.5)*.05;dark+=.45*a*ln(g-.24,.022,fp)*smoothstep(.35,.6,wN(vec2(u/9.,sd+4.)));}   // шов укладки рядом с линией
      // поперечные трещины: тонкие или залитые битумом
      float cr=9.+7.*wH(vec2(sd,11.)),i=floor(u/cr),h=wH(vec2(i,sd+2.)),z=(i+.2+.6*h)*cr+(wN(vec2(v*1.1,i+sd))-.5)*1.1+(wN(vec2(v*5.,i))-.5)*.16;
      if(wH(vec2(i,sd+5.))<a*.85){float seal=step(.55,wH(vec2(i,sd+8.)));dark+=mix(.62,.50,seal)*ln(u-z,mix(.018,.085,seal),fp)*step(wH(vec2(i,sd+1.))*.6*w,v+w*.5);}
      // заплатки: прямоугольники с кромкой, стёртые штрихи под ними не видны
      vec2 gd=vec2(u/13.,x),id=floor(gd);float hp=wH(id+sd*1.7);
      if(hp<a*a*.42){vec2 s=vec2(1.2+4.2*wH(id+11.),min(lw*.92,.7+lw*wH(id+23.))),o=vec2((id.x+.5)*13.+(wH(id+31.)-.5)*6.,(id.y+.5+(wH(id+41.)-.5)*(1.-s.y/lw))*lw),p=vec2(u,x*lw)-o,b=s*.5-abs(p)+(wN(vM*4.)-.5)*.05;float m=min(b.x,b.y),in_=clamp(.5+m/fp,0.,1.);
        c*=mix(1.,mix(.66,.90,wH(id+53.)),in_*P);dark+=.45*ln(m,.03,fp);e=(b.x<b.y?vec2(sign(p.x),0.):vec2(0.,sign(p.y)))*ln(m-.03,.06,fp);}
      // люки
      vec2 hd=vec2(u/38.,n),hi=vec2(floor(hd.x),sd);if(wH(hi+61.)<.5){vec2 p=vec2(u-(hi.x+.2+.6*wH(hi+67.))*38.,x*lw-(floor(wH(hi+71.)*n)+.5+(wH(hi+73.)-.5)*.4)*lw);float R=length(p);
        if(R<.9+fp){float disk=clamp(.5+(.34-R)/fp,0.,1.);c*=mix(1.,.55+.25*step(.5,fract(R*14.))*(1.-smoothstep(.01,.05,fp)),disk*P);dark+=.5*ln(R-.35,.03,fp);c*=1.-.10*P*clamp(.5+(.62-R)/fp,0.,1.);}}
    }
    c*=1.-min(dark,.8)*P;
    // кромка заплатки приподнята: сторона к солнцу светлее
    if(e!=vec2(0.)){vec2 t=normalize(vec2(dFdx(u)*d2.y-dFdy(u)*d1.y,dFdy(u)*d1.x-dFdx(u)*d2.x)*sign(d1.x*d2.y-d1.y*d2.x)+1e-6),g=t*e.x+vec2(-t.y,t.x)*e.y;c*=1.+.35*P*dot(g,normalize(vec2(uSunDir.x,-uSunDir.z)+1e-5));}
  }
  // пыль и песок у бордюра
  float dust=(1.-smoothstep(.05,.75+.5*big,edge))*(.35+.65*mid);c*=mix(vec3(1.),vec3(1.34,1.25,1.08),dust*uWr.z*smoothstep(0.,5.,vA.w)*.75);
  gl_FragColor=vec4(mix(vec3(1.),c,uWr.x*vF),1.);
}`
