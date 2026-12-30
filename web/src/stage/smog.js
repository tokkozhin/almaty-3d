// Smog: a flat layer trapped under a temperature inversion. Air below the top is dirty, air above it is clean, so mountains and tall hills stand out of it.
// The amount of dirt along a ray is computed exactly, without marching: the density profile (a smooth step in height) has a closed-form integral.
// The same function dims buildings, terrain and water (fog of all materials), the sky dome, clouds and street lamps, so the layer is one and the same everywhere.
// Reference: photos of Almaty from Kok-Tobe and from the streets — sharp even top, dark grey-brown bottom, light towards the sun.
import * as T from 'three'
import {mirrorUni} from './mirror.js'
const N=8
// uSmog: [0] density 1/m, top (map height), edge softness, extra density near the ground; [1] top and softness of the near-ground part, waves of the top in metres, patchiness;
// [2] 1/patch size, shift x, z, start of the path; [3] direction to the sun, how much the direct sun is dimmed; [4] colour lit by the sky, how dark it gets at depth;
// [5] colour lit by the sun, forward scattering; [6] night glow of the city, height of the city floor; [7] —
export const SMOG=new Float32Array(N*4),smogUni={uSmog:{value:SMOG}}
export const SMOG_GLSL=`uniform vec4 uSmog[${N}];
// pattern of patches and waves, -1…1: a few bent sines. It runs in every pixel of every material, so no hash noise here, and no texture: the facade materials have only one free slot of 16
float sgN(vec2 p){p=p*uSmog[2].x+uSmog[2].yz;p+=vec2(sin(p.y*1.7+1.3),sin(p.x*1.5+4.1))*.7;return sin(p.x*2.1)*sin(p.y*1.9+.7)*.62+sin(p.x*4.3+p.y*2.7+2.)*.25+sin(p.y*8.9-p.x*5.3)*.13;}
// dirt above height y, in metres of full density
float sgUp(float y,float top,float w){float a=(top-y)/w;return a>8.?top-y:a<-8.?0.:w*log(1.+exp(a));}   // the logarithm is needed only near the edge
float sgAbove(float y,float dh){return sgUp(y,uSmog[0].y+dh,uSmog[0].z)+uSmog[0].w*sgUp(y,uSmog[1].x+dh,uSmog[1].y);}
float sgHere(float y,float dh){return 1./(1.+exp(clamp((y-uSmog[0].y-dh)/uSmog[0].z,-40.,40.)))+uSmog[0].w/(1.+exp(clamp((y-uSmog[1].x-dh)/uSmog[1].y,-40.,40.)));}
// from point p along the unit ray d for L metres: light scattered towards the eye, t — what is left of the light behind
vec3 smogAt(vec3 p,vec3 d,float L,out vec3 t){
  t=vec3(1.);if(uSmog[0].x<=0.)return vec3(0.);
  float s=min(uSmog[2].w,L);p+=d*s;L-=s;if(uSmog[0].x*L*(1.+uSmog[0].w)<.003)return vec3(0.);   // too close to see any smog
  float tc=abs(d.y)>1e-5?(uSmog[0].y-p.y)/d.y:L;tc=tc<0.?L:min(tc,L);   // where the ray meets the top
  float dh=uSmog[1].z>0.?uSmog[1].z*sgN(p.xz+d.xz*tc)*exp(-tc/14000.):0.;
  float y1=p.y+d.y*L,dy=y1-p.y,m=abs(dy)>2.?(sgAbove(p.y,dh)-sgAbove(y1,dh))/dy:sgHere(p.y+dy*.5,dh);
  bool over=p.y>uSmog[0].y;float a=over?tc:0.,reach=min(L-a,.8/uSmog[0].x),ts=a+reach*.6;   // the place most of the visible light comes from
  float od=uSmog[0].x*m*L;if(uSmog[1].w>0.)od*=1.+uSmog[1].w*sgN((p.xz+d.xz*ts)*1.37+4000.)*exp(-ts/20000.);
  t=exp(-max(od,0.)*vec3(.92,1.,1.13));
  float ys=p.y+d.y*ts,deep=uSmog[0].x*sgAbove(ys,dh)*uSmog[4].w,g=uSmog[5].w,c=dot(d,uSmog[3].xyz);
  float b=max(1.+g*g-2.*g*c,1e-3),ph=.0795775*mix((1.-g*g)/(b*sqrt(b)),1.,.45);
  vec3 lit=uSmog[4].rgb*mix(.42,1.,exp(-deep*1.4))+uSmog[5].rgb*ph*mix(.12,1.,exp(-deep/max(uSmog[3].y,.22)))+uSmog[6].rgb*exp(-max(ys-uSmog[6].w,0.)/220.);
  return lit*(1.-t);
}
vec3 smogOn(vec3 c,vec3 p,vec3 d,float L){vec3 t,s=smogAt(p,d,L,t);return c*t+s;}
// share of direct sun that reaches point p
float smogSun(vec3 p){return uSmog[0].x>0.?exp(-uSmog[0].x*sgAbove(p.y,0.)*uSmog[3].w/max(uSmog[3].y,.1)):1.;}
`
const up=(y,top,w)=>{const a=(top-y)/w;return a>25?top-y:w*Math.log(1+Math.exp(a))}
// G — env.smog; sea — height of the map zero above sea level; floor — ground under the view; start — where the path begins for a nearly parallel projection
export function putSmog(G,{solar,sea,floor,start}){
  if(!(G.density>0)){SMOG.fill(0);mirrorUni.uMrS.value.set(0,0,0,0);return false}
  const top=G.top-sea,low=top-Math.max(60,(top-Math.min(floor,top-100))*.6),w2=Math.max(G.soft,(top-low)*.22)
  SMOG.set([G.density,top,G.soft,G.ground,low,w2,G.wave,G.patch,1/G.size,G.shift/G.size,G.shift*.3/G.size,Math.max(0,start-2500),solar.x,solar.y,solar.z,G.dim,G.amb.r,G.amb.g,G.amb.b,G.depth,G.sun.r,G.sun.g,G.sun.b,G.forward,G.glow.r,G.glow.g,G.glow.b,floor])
  // the sky seen in glass and water: smog above street level
  const tau=G.density*(up(floor+20,top,G.soft)+G.ground*up(floor+20,low,w2)),q=.6+.4*Math.exp(-tau)
  mirrorUni.uMrS.value.set(G.amb.r*q+G.sun.r*.05+G.glow.r,G.amb.g*q+G.sun.g*.05+G.glow.g,G.amb.b*q+G.sun.b*.05+G.glow.b,tau);return true
}
