import * as T from 'three'
import {D,clock} from './fade.js'
import {hash,P,PATCH,RUNS} from './trees.js'
import {CELL,GX,GY} from './grid.js'
import {bytes,woods} from './cells.js'
import {CROWNS,CROWN_VERT,CROWN_CULL,CROWN_FRAG,BARK_FRAG,LEAF_LIGHT,leafTexture,named,uniforms} from './crowns.js'
import {SNOW_TREE} from './snow.js'
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js'

// Лес всего города: одни и те же деревья на любом расстоянии, меняется только их форма. Клетки города к нему отношения не имеют.
// Деревья лежат в таблице uTrees (trees.js), на каждую форму одна сетка, и получает она только номера деревьев. При смене уровня старая и новая формы дополняют друг друга точка в точку, поэтому скачка нет.
// Формы: высота 1, радиус кроны 1. Породу определяет zone_trees.py по снимкам трёх сезонов, порядок KINDS — тот же, что там.
const bare=g=>{g.deleteAttribute('uv');return g.index?g.toNonIndexed():g}
const join=list=>mergeGeometries(list.map(bare))
// неровный объём листвы: середина, радиус, полувысота; sag тянет низ вниз, как у плакучих
function lump([x,y,z,r,h,sag=0],detail,rough=.17){
  let g=new T.IcosahedronGeometry(1,detail);g.deleteAttribute('uv');g.deleteAttribute('normal');g=mergeVertices(g,1e-4)
  const p=g.attributes.position
  for(let i=0;i<p.count;i++){
    const a=p.getX(i),b=p.getY(i),c=p.getZ(i),k=1-rough*.6+rough*hash(a+x*3,b+y*5,c+z*7),low=c<0?1+sag:1
    p.setXYZ(i,x+a*r*k,y+b*r*k,z+c*h*k*low)
  }
  g.computeVertexNormals();return g.toNonIndexed()
}
// ярус хвои: зубчатый конус от z0 до z1, нижний край радиуса r
function tier(z0,z1,r,sides,spin,jag=.2){
  const P=[],n=sides*2,at=i=>{const a=spin+i/n*Math.PI*2,k=r*(i%2?1-jag:1);return[Math.cos(a)*k,Math.sin(a)*k,z0+(i%2?.02:0)]}
  for(let i=0;i<n;i++){const a=at(i),b=at((i+1)%n);P.push(...a,...b,0,0,z1,...b,...a,0,0,z0+(z1-z0)*.22)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.computeVertexNormals();return g
}
// тело вращения с неровным краем: туя, тополь
function spindle(profile,sides,rough=0){
  const ring=([r,z],j)=>Array.from({length:sides},(_,i)=>{const a=(i+j*.5)/sides*Math.PI*2,k=r*(1-rough+rough*2*hash(i,j,r));return[Math.cos(a)*k,Math.sin(a)*k,z]})
  const R=profile.map(ring),P=[]
  for(let j=1;j<R.length;j++)for(let i=0;i<sides;i++){const k=(i+1)%sides,[a,b,c,d]=[R[j-1][i],R[j-1][k],R[j][i],R[j][k]];P.push(...a,...b,...d,...a,...d,...c)}
  let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g=mergeVertices(g,1e-4);g.computeVertexNormals();return g.toNonIndexed()
}
function branch(a,b,w,sides=5){
  const p=new T.Vector3(...a),q=new T.Vector3(...b),g=new T.CylinderGeometry(w*.5,w,p.distanceTo(q),sides,1,true)
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),q.clone().sub(p).normalize()))
  g.translate(...p.lerp(q,.5).toArray());return bare(g)
}
const trunk=(top,w)=>[branch([0,0,-.05],[0,0,top],w)]
// листва пучками (drop — во сколько раз вытянуты боковые и нижние): мелкие комки по поверхности объёмов. Нормали смотрят от середины кроны, поэтому свет ложится цельно, а край рваный
function foliage(lumps,count,size,drop=1,lod=0){
  const total=lumps.reduce((s,l)=>s+l[3]**2,0),list=[],top=Math.max(...lumps.map(l=>l[2]+l[4])),low=Math.min(...lumps.map(l=>l[2]-l[4])),mid=(top+low)/2,half=(top-low)/2
  lumps.forEach(([x,y,z,r,h],k)=>{
    const n=Math.max(3,Math.round(count*r*r/total))
    for(let i=0;i<n;i++){
      const v=1-(i+.5)/n*1.72,a=i*2.399963+k*1.7,c=Math.sqrt(Math.max(0,1-v*v)),j=.80+.24*hash(i,k,r),p=[x+Math.cos(a)*c*r*j,y+Math.sin(a)*c*r*j,z+v*h*j]
      if(lumps.some((q,m)=>m!==k&&((p[0]-q[0])/q[3])**2+((p[1]-q[1])/q[3])**2+((p[2]-q[2])/q[4])**2<.38))continue   // внутри соседнего объёма не видно
      const t=size*(.8+.45*hash(k,i,z)),e=1+(drop-1)*Math.min(1,Math.max(0,.75-v)),g=new T.IcosahedronGeometry(1,lod?0:1);g.deleteAttribute('uv')
      {const a=g.attributes.position.array;g.setAttribute('normal',new T.Float32BufferAttribute(a.slice(),3))}g.rotateX(i*1.3+k);g.rotateZ(i*2.1);   // нормали пучка круглые: граней на свету не видно
      g.scale(t,t,t*h/r*1.2*e);g.translate(p[0],p[1],p[2]-(e-1)*t*h/r)
      list.push(g.index?g.toNonIndexed():g)
    }
    if(lod<2)list.push(lump([x,y,z,r*.78,h*.78],0,.1))   // тёмная сердцевина, чтобы крона не просвечивала
  })
  const g=mergeGeometries(list),P=g.attributes.position,N=g.attributes.normal,n=new T.Vector3(),o=new T.Vector3()
  for(let i=0;i<P.count;i++){
    o.set(P.getX(i),P.getY(i),(P.getZ(i)-mid)/half).normalize();n.set(N.getX(i),N.getY(i),N.getZ(i)).multiplyScalar(.3).add(o).normalize();N.setXYZ(i,n.x,n.y,n.z)
  }
  return g
}
// лиственное: count — сколько пучков вблизи, size — их размер, drop — насколько листва свисает
const leafy=(lumps,fork,w,count,size,drop=1)=>({
  near:()=>foliage(lumps,count,size,drop),
  mid:()=>foliage(lumps,Math.round(count*.3),size*1.55,drop,1),
  far:()=>join(lumps.slice(0,3).map(([x,y,z,r,h])=>lump([x*.8,y*.8,z,r*1.12,h*1.08],0,.2))),
  dot:()=>{const z=lumps.reduce((v,l)=>v+l[2],0)/lumps.length;return join([lump([0,0,z,.92,Math.max(...lumps.map(l=>l[2]+l[4]))-z],0,.2)])},
  wood:()=>join([...trunk(fork+.12,w),...lumps.slice(0,4).map(([x,y,z])=>branch([0,0,fork-.12],[x*.8,y*.8,z],w*.55))]),
  stick:()=>join([branch([0,0,-.05],[0,0,fork+.1],w,3)])
})
const ripple=(n,z0,r)=>Array.from({length:n},(_,i)=>{const t=i/n;return[z0+(1-z0)*t*.93,Math.min(1,z0+(1-z0)*(t*.93+1.75/n)),r*(1-t)**.85+.05,i*.7]})
const cone=(n,sides)=>()=>join(ripple(n,.07,1).map(([a,b,r,s])=>tier(a,b,r,sides,s)))
export const KINDS=[
  {name:'ель',near:cone(8,7),mid:cone(5,5),far:cone(3,4),dot:()=>join([tier(.06,1,.95,3,0,.12)]),wood:()=>join(trunk(.3,.07)),stick:null},
  {name:'сосна',...leafy([[.05,0,.84,.60,.12],[-.42,.22,.69,.54,.09],[.44,.16,.62,.54,.09],[.02,-.46,.56,.52,.08],[-.12,.08,.94,.34,.07]],.5,.06,46,.2),
    wood:()=>join([...trunk(.9,.065),branch([0,0,.5],[-.42,.22,.66],.03),branch([0,0,.45],[.44,.16,.6],.03),branch([0,0,.4],[.02,-.46,.54],.03)])},
  {name:'туя',near:()=>spindle([[.55,.02],[.95,.16],[1,.34],[.78,.62],[.4,.86],[0,1]],9,.08),mid:()=>spindle([[.6,.02],[1,.25],[.72,.66],[0,1]],7,.06),far:()=>spindle([[.75,.02],[1,.3],[0,1]],5),dot:()=>spindle([[.8,.02],[.9,.4],[0,1]],3),wood:null,stick:null},
  {name:'широкая',...leafy([[-.42,.12,.60,.54,.21],[.42,.26,.63,.52,.20],[.06,-.46,.58,.52,.19],[.04,.04,.79,.56,.19],[-.10,.54,.55,.42,.15]],.32,.085,64,.21)},
  {name:'округлая',...leafy([[0,0,.60,.80,.30],[.32,-.22,.72,.52,.21],[-.30,.26,.52,.56,.20],[.05,.05,.83,.44,.14]],.3,.075,50,.23)},
  {name:'тополь',...leafy([[0,0,.36,.92,.24],[.05,.05,.56,.86,.24],[-.04,0,.76,.62,.18],[0,0,.90,.32,.09]],.2,.12,46,.30,1.5)},
  {name:'берёза',...leafy([[.05,0,.78,.52,.18],[-.36,.14,.60,.46,.17],[.38,.12,.55,.44,.17],[.02,-.40,.48,.42,.15]],.5,.05,42,.17,1.7)},
  {name:'ива',...leafy([[0,0,.74,.76,.22],[-.52,.18,.55,.46,.24],[.50,.28,.54,.46,.24],[.12,-.55,.55,.46,.24],[-.2,.6,.53,.40,.22]],.34,.08,62,.17,2.3)},
  {name:'плодовое',...leafy([[0,0,.62,.82,.32],[.36,.26,.52,.50,.25],[-.34,-.24,.55,.50,.24]],.22,.09,34,.27)}
]
const NAMES=['near','mid','far','dot','wood','stick','cnear','cmid','cfar','cdot','cwood','cstick','chero','chwood','cmwood']   // c… — кроны «Фотореализма» (crowns.js)
// крона, ствол и до какого м/пиксель: от подробного дерева вблизи до восьми треугольников издалека
const LODS=[['near','wood',.028],['near','wood',.115],['mid','wood',.32],['far','stick',.75],['dot',null,2],['speck',null,99]],CARDS=[['chero','chwood',.028],['cnear','cwood',.115],['cmid','cmwood',.32],['cfar','cstick',.75],['cdot',null,2],['speck',null,99]],DOT=4,SPECK=5
const END=11,THIN=[1.5,3]   // м/пиксель, после которых не видно даже самых высоких; высота в пикселях: дерево исчезло и показано целиком
const shapes=new Map()   // формы общие на весь лес
const PACK=64   // дальние деревья уходят в видеокарту пачками: одна запись списка — 64 дерева подряд
// самая дальняя форма: шесть вершин, восемь граней. Нормали смотрят вверх сильнее, чем у настоящей формы: издалека крона светлая, как у подробных деревьев
function speck(fir){
  const mid=fir?.12:.58,low=fir?0:.2,r=fir?.9:1,P=[0,0,1],N=[0,0,1],I=[]
  for(let i=0;i<4;i++){const a=i*Math.PI/2,j=(i+1)%4;P.push(Math.cos(a)*r,Math.sin(a)*r,mid);N.push(Math.cos(a)*.7,Math.sin(a)*.7,1.1);I.push(0,i+1,j+1,5,j+1,i+1)}
  P.push(0,0,low);N.push(0,0,-.4);return{P,N,I}
}
function pack(fir){
  const {P,N,I}=speck(fir),g=new T.InstancedBufferGeometry(),p=[],n=[],x=[]
  for(let i=0;i<PACK;i++){p.push(...P);n.push(...N);for(const v of I)x.push(v+i*6)}
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setIndex(x);return g
}
const shape=(k,name)=>{const id=k+name;if(!shapes.has(id))shapes.set(id,name[0]==='c'?(CROWNS[k][name.slice(1)]??(/wood/.test(name)?CROWNS[k].wood:null))?.()??null:KINDS[k][name]?.()??null);return shapes.get(id)}
const UNIT=256,WIDE=2048,MARGIN=45,SIDE=8   // место в таблице выдаётся по 256 деревьев; запас вокруг кадра на тени, м; клеток в стороне файла
export function makeForest(city,mobile){
  const ROWS=mobile?512:2688,SLOTS=ROWS*WIDE/UNIT,data=new Uint32Array(WIDE*ROWS*4),tex=new T.DataTexture(data,WIDE,ROWS,T.RGBAIntegerFormat,T.UnsignedIntType),free=[[0,SLOTS]],group=new T.Group()
  tex.internalFormat='RGBA32UI';tex.unpackAlignment=4;tex.needsUpdate=true;tex.onUpdate=()=>{tex.sent=true}
  const line=new Uint32Array(WIDE*ROWS),list=new T.DataTexture(line,WIDE/4,ROWS,T.RGBAIntegerFormat,T.UnsignedIntType);list.internalFormat='RGBA32UI';list.needsUpdate=true;list.onUpdate=()=>{list.sent=true}   // номера деревьев от высоких к низким, по четыре в точке
  group.name='Лес';city.world.add(group)
  const take=n=>{const i=free.findIndex(f=>f[1]>=n);if(i<0)return-1;const f=free[i],r=f[0];f[0]+=n;f[1]-=n;if(!f[1])free.splice(i,1);return r}
  const give=(r,n)=>{free.push([r,n]);free.sort((a,b)=>a[0]-b[0]);for(let i=free.length-1;i>0;i--)if(free[i-1][0]+free[i-1][1]===free[i][0]){free[i-1][1]+=free[i][1];free.splice(i,1)}}
  // ---- материалы. Мелкое дерево тает, когда становится тоньше пикселя, а издалека тает весь лес
  const uni={uTrees:{value:tex},uList:{value:list},uNow:city.uni.uNow,uSpin:city.uni.uSpin,uCam:city.uni.uCam,uK:city.uni.uK,uReal:city.uni.uReal,uSnow:city.uni.uSnow,uAll:{value:1},...uniforms()}
  const HEAD=`#ifdef PACK
attribute vec4 aC;uniform highp usampler2D uList;
#else
attribute vec2 aI;
#endif
uniform highp usampler2D uTrees;uniform vec3 uCam;uniform float uK,uAll;uniform vec4 uSnow;varying float vF;varying vec3 vSn;${city.RISE}${CROWN_VERT}
vec3 tA,tS;mat2 tR;bool none=false;float born;void tree(){
#ifdef PACK
int v=gl_VertexID/6,n=int(aC.y+.5);none=v>=n;v=int(aC.x+.5)+min(v,n-1);born=aC.w;int i=int(aC.z+.5)+int(texelFetch(uList,ivec2(v>>2&${WIDE/4-1},v/${WIDE}),0)[v&3]);
#else
int i=int(aI.x+.5);born=aI.y;
#endif
uvec4 q=texelFetch(uTrees,ivec2(i&${WIDE-1},i/${WIDE}),0);vec4 b=vec4(q.w&255u,q.w>>8&255u,q.w>>16&255u,q.w>>24);tA=uintBitsToFloat(q.xyz);float h=b.x*.1,r=b.y*.025,d=b.z/255.,a=d*6.28,c=cos(a),s=sin(a);tR=mat2(c,s,-s,c);tint(b.w/200.,d,tA.xy);vSn=vec3(uSnow.x*smoothstep(-70.,70.,tA.z-uSnow.y+(d-.5)*60.),step(.78,b.w/200.),d);
float mp=max(distance((modelMatrix*vec4(tA,1.)).xyz,uCam),1.)*uK;tS=vec3(r*(.94+.12*d),r*(1.06-.12*d),h)*max(smoothstep(${THIN[0].toFixed(1)},${THIN[1].toFixed(1)},h/mp),1e-4);}\n`
  const BODY='#include <begin_vertex>\ntransformed=vec3(tR*(position.xy*tS.xy)+tA.xy,position.z*tS.z+tA.z);vF=riseAt(born)*uAll;',FAR='#include <project_vertex>\nif(none)gl_Position=vec4(2.,2.,2.,1.);'
  const shade=(tone,card)=>s=>{Object.assign(s.uniforms,uni)
    s.vertexShader=HEAD+s.vertexShader.replace('#include <beginnormal_vertex>','tree();vec3 objectNormal=vec3(tR*(normal.xy/tS.xy),normal.z/tS.z);').replace('#include <begin_vertex>',BODY).replace('#include <project_vertex>',FAR+CROWN_CULL)
    let f=s.fragmentShader.replace('#include <color_fragment>',`${card&&tone?'if(vSn.x*vSn.y>.3&&vP.x<0.)discard;leafCut(diffuseColor);if(vSn.x*vSn.y>.3&&vP.x>=0.&&leafAt.r>.40&&fract(sin(dot(floor(vP.xy*230.),vec2(12.9898,78.233)))*43758.5453)<.62*vSn.x)discard;':''}${tone||card?'diffuseColor.rgb=diffuseColor.rgb*vMix.a+vMix.rgb;':''}${card&&tone?'leafColor(diffuseColor.rgb);':''}${tone?SNOW_TREE+(card?'':'if(vSn.x*vSn.y>.3&&fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5453)<.5)discard;'):''}\n#ifdef SOFT\nif(dither()>=vF)discard;\n#endif`)
    if(card&&tone)f=f.replace('void main() {',CROWN_FRAG+'void main() {').replace('#include <lights_lambert_pars_fragment>','#include <lights_lambert_pars_fragment>\nuniform vec4 uLeaf;varying vec4 vP;'+LEAF_LIGHT).replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal=normalize(vNormal);leafTilt(normal);').replace(CROWN_FRAG,CROWN_FRAG.replace('uniform vec4 uLeaf;','').replace('varying vec4 vP;',''))
    if(card&&!tone){s.vertexShader=s.vertexShader.replace('#include <project_vertex>','vT=vec4(transformed-tA,aP.w);\n#include <project_vertex>');f=f.replace('void main() {',BARK_FRAG+'void main() {').replace('#ifdef SOFT\nif','bark(diffuseColor.rgb);\n#ifdef SOFT\nif')}
    s.fragmentShader=`uniform vec4 uSnow;varying vec3 vSn;varying vec4 vMix;varying float vF;${city.DITHER}`+f}
  const crown=new T.MeshLambertMaterial(),crownS=new T.MeshLambertMaterial(),wood=new T.MeshLambertMaterial({color:0xf0f0ef}),woodS=new T.MeshLambertMaterial({color:0xf0f0ef}),depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking}),packs=[new T.MeshLambertMaterial(),new T.MeshLambertMaterial()],packDepth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking})
  // карточки: видны с двух сторон, край листьев сглажен покрытием точек
  const [card,cardS]=[0,1].map(()=>new T.MeshLambertMaterial({side:T.DoubleSide,alphaToCoverage:true})),[stem,stemS]=[0,1].map(()=>new T.MeshLambertMaterial()),cardDepth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide})
  for(const [m,s,tone] of [[card,0,1],[cardS,1,1],[stem,0,0],[stemS,1,0]]){m.onBeforeCompile=shade(tone,1);m.customProgramCacheKey=()=>'crown'+tone;m.defines={CARD:1,...(tone?{}:{WOOD:1}),...(s?{SOFT:1}:{})}}
  cardDepth.defines={CARD:1}
  for(const [m,s,tone] of [[crown,0,1],[crownS,1,1],[wood,0,0],[woodS,1,0],[packs[0],0,1],[packs[1],1,1]]){m.onBeforeCompile=shade(tone);m.customProgramCacheKey=()=>'forest'+tone;if(s)m.defines={SOFT:1}}
  packs[0].defines={PACK:1};packs[1].defines={PACK:1,SOFT:1};packDepth.defines={PACK:1}
  crown.color=crownS.color=packs[0].color=packs[1].color=city.leaf;wood.color=woodS.color=stem.color=stemS.color=city.bark;card.color=cardS.color=city.leaf   // общие с картой: меняются вместе с темой и слоем «Цвета»
  depth.onBeforeCompile=packDepth.onBeforeCompile=s=>{Object.assign(s.uniforms,uni);s.vertexShader=HEAD+s.vertexShader.replace('#include <begin_vertex>','tree();\n'+BODY).replace('#include <project_vertex>','#include <project_vertex>\nif(none||vF<.5)gl_Position=vec4(2.,2.,2.,1.);')}
  cardDepth.onBeforeCompile=s=>{depth.onBeforeCompile(s);s.fragmentShader='uniform sampler2D uLeafMap;uniform float uCut;varying vec4 vP;\n'+s.fragmentShader.replace('#include <map_fragment>','if(vP.x>=0.&&texture2D(uLeafMap,vP.xy).a<uCut)discard;')}
  cardDepth.customProgramCacheKey=()=>'crownDepth'
  // тень не самых близких крон отбрасывает только расширенная сердцевина: без прозрачности карта теней рисуется быстро
  const coreDepth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking});coreDepth.defines={CARD:1};coreDepth.customProgramCacheKey=()=>'crownCore'
  coreDepth.onBeforeCompile=s=>{depth.onBeforeCompile(s);s.vertexShader=s.vertexShader.replace('vec3(tR*(position.xy*tS.xy)','vec3(tR*(position.xy*1.45*tS.xy)').replace('if(none||','if(aP.x>=0.||none||')}
  // пока весь лес проявляется или гаснет, все деревья рисует материал с растворением
  let melting=false;const pairs=new Map([[crown,crownS],[wood,woodS],[card,cardS],[stem,stemS]]),worn=m=>melting?pairs.get(m)||m:m
  // ---- списки: одна сетка на форму. soft — деревья, которые сейчас проявляются или гаснут; ближние и дальние лежат отдельно, потому что дальние меняются редко
  const lists=[new Map(),new Map()]
  function part(set,k,name,soft){
    const id=k*64+NAMES.indexOf(name)*2+soft;let p=set.get(id)
    if(p===undefined){const g=shape(k,name);p=g?{g,fine:name==='cnear'||name==='chero'||k===1,a:new Float32Array(2048),n:0,mesh:null,mat:/^c([hm]?wood|stick)$/.test(name)?soft?stemS:stem:name[0]==='c'?soft?cardS:card:/wood|stick/.test(name)?soft?woodS:wood:soft?crownS:crown}:null;set.set(id,p)}
    return p
  }
  function fit(p){   // сетка под текущий размер списка
    if(p.mesh){p.mesh.removeFromParent();release(p.mesh.geometry)}
    const g=new T.InstancedBufferGeometry();for(const k in p.g.attributes)g.setAttribute(k,p.g.attributes[k]);g.setIndex(p.g.index)
    g.setAttribute('aI',new T.InstancedBufferAttribute(p.a,2).setUsage(T.DynamicDrawUsage));g.instanceCount=0
    const m=p.mesh=new T.Mesh(g,worn(p.mat));m.name='trees';m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.customDepthMaterial=p.mat===card||p.mat===cardS?p.fine?cardDepth:coreDepth:depth;m.matrixAutoUpdate=false;group.add(m);m.updateMatrixWorld(true)
    const u=p.g.userData;if(u.half){const n=p.fine?u.half:u.core;m.onBeforeShadow=()=>g.setDrawRange(0,n);m.onAfterShadow=()=>g.setDrawRange(0,Infinity)}
  }
  const release=g=>{for(const k of ['position','normal','aP'])g.deleteAttribute(k);g.index=null;g.dispose()}   // формы общие, их буферы остаются
  function emit(p,a,b,t){
    if(!p||a===b)return
    const need=(p.n+b-a)*2;if(need>p.a.length){const o=new Float32Array(Math.max(need,p.a.length*2));o.set(p.a);p.a=o;p.big=true}
    for(let i=a,q=p.n*2,A=p.a;i<b;i++){A[q++]=i;A[q++]=t}
    p.n+=b-a
  }
  // дальние пачки: [круглые, ели] × [обычные, растворяются]
  const heaps=[0,1].map(fir=>[0,1].map(soft=>{const g=pack(fir),a=new Float32Array(mobile?16384:65536),b=new T.InstancedBufferAttribute(a,4).setUsage(T.DynamicDrawUsage);g.setAttribute('aC',b);g.instanceCount=0
    const m=new T.Mesh(g,packs[soft]);m.name='дальний лес';m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.customDepthMaterial=packDepth;m.matrixAutoUpdate=false;m.visible=false;group.add(m);m.updateMatrixWorld(true);return{a,b,m,n:0}}))
  // деревья клетки выше low (дециметры). Список отсортирован, поэтому граница находится делением пополам
  function heap(c,low,t){
    for(const fir of [0,1]){
      const from=fir?c.first:c.first+c.cone,to=fir?c.first+c.cone:c.first+c.n;let a=from,z=to
      while(a<z){const m=a+z>>1;(data[(c.base+line[m])*4+3]&255)>low?a=m+1:z=m}
      const h=heaps[fir][t?1:0];for(let i=from;i<a&&h.n*4<h.a.length;i+=PACK){h.a.set([i,Math.min(PACK,a-i),c.base,t],h.n*4);h.n++}
    }
  }
  let view=LODS   // какие формы показываются: карты или «Фотореализма»
  // деревья a…b породы k: новая форма, а при смене ещё и прежняя. old: −1 — без перехода, −2 — появляются впервые
  function put(set,k,a,b,lod,old,t){
    if(a===b)return
    const [leaf,stem]=view[lod],soft=old===-1?0:1,s=soft?t:0
    if(old<0){emit(part(set,k,leaf,soft),a,b,s);if(stem)emit(part(set,k,stem,soft),a,b,s);return}
    const [leaf0,stem0]=view[old];if(leaf===leaf0){emit(part(set,k,leaf,0),a,b,0);if(stem)emit(part(set,k,stem,0),a,b,0);return}
    emit(part(set,k,leaf,1),a,b,t);emit(part(set,k,leaf0,1),a,b,-t)
    if(stem===stem0){if(stem)emit(part(set,k,stem,0),a,b,0)}else{if(stem)emit(part(set,k,stem,1),a,b,t);if(stem0)emit(part(set,k,stem0,1),a,b,-t)}
  }
  const upload=set=>{for(const p of set.values())if(p){
    if(p.n&&(!p.mesh||p.big)){fit(p);p.big=false}
    if(!p.mesh)continue
    p.mesh.visible=p.n>0;p.mesh.geometry.instanceCount=p.n
    if(p.n){const a=p.mesh.geometry.attributes.aI;a.clearUpdateRanges();a.addUpdateRange(0,p.n*2);a.needsUpdate=true}
  }}
  // ---- файлы деревьев: 8×8 клеток, ближние загружаются первыми, при нехватке места уходят самые дальние
  const files=woods.map(([a,b])=>({a,b,x:GX+(a+.5)*SIDE*CELL,y:GY+(b+.5)*SIDE*CELL,st:0,d:0,cells:[],at:0,size:0,wait:0,full:1e9}))
  let busy=0,hold=true,stale=[true,true],until=[0,0],moved=true
  async function load(f){
    f.st=1;busy++
    try{
      const buf=await bytes(`trees/${f.a}_${f.b}.gzbin`),o=await city.ask({grow:buf},undefined,[buf]),size=Math.ceil(o.n/UNIT)
      let at=take(size)
      for(const q of files.filter(q=>q.st===2&&q.d>f.d*1.1).sort((a,b)=>b.d-a.d)){if(at>=0)break;drop(q);at=take(size)}
      if(at<0){f.st=0;f.full=f.d*.8}   // места нет: ещё раз, когда камера подойдёт ближе
      else{
        f.at=at;f.size=size;data.set(o.data,at*UNIT*4)
        if(tex.sent)for(let i=at*UNIT,e=i+o.n;i<e;){const z=Math.min(e,(Math.floor(i/WIDE)+1)*WIDE);tex.addUpdateRange(i*4,(z-i)*4);i=z}
        line.set(o.order,at*UNIT);if(list.sent)for(let i=at*UNIT,e=i+o.n;i<e;){const z=Math.min(e,(Math.floor(i/WIDE)+1)*WIDE),s=i&~3;list.addUpdateRange(s,(z-s+3)&~3);i=z}
        tex.needsUpdate=list.needsUpdate=true
        f.cells=o.cells.map(([i,j,first,n,cone],h)=>{
          const high=o.high.subarray(h*P*P*2,(h+1)*P*P*2);let lo=1e9,hi=-1e9;for(let p=0;p<P*P;p++)if(high[p*2+1]){lo=Math.min(lo,high[p*2]-high[p*2+1]);hi=Math.max(hi,high[p*2]+high[p*2+1])}
          return{x:GX+(i+.5)*CELL,y:(lo+hi)/2,z:-GY-(j+.5)*CELL,r:Math.hypot(CELL*.71,(hi-lo)/2),n,cone,base:at*UNIT,first:at*UNIT+first,low:0,runs:o.runs.subarray(h*(RUNS+1),(h+1)*(RUNS+1)),high,lod:-1,old:-1,t:0,fresh:!hold&&!last?.rendering,p:null}
        })
        f.st=2;f.full=1e9;moved=true
      }
    }catch(e){console.warn('деревья не загрузились',f.a,f.b,e);f.st=0;f.wait=performance.now()+5000}
    busy--
  }
  function drop(f){give(f.at,f.size);f.st=0;f.cells=[];stale=[true,true]}
  // ---- раз в кадр: какая подробность у каждого куска. Возвращает true, пока что-то проявляется
  const ball=new T.Sphere(),pick=(m,lod)=>{let l=0;while(l<LODS.length-1&&m>=LODS[l][2]*(lod===l?1.12:1))l++;return l}
  // новая подробность q на месте o; переход плавный, если кусок уже был на экране
  function turn(o,l,now){
    if(l===o.lod)return false
    if(l>=0&&o.lod>=0){if(o.old!==-1&&now<o.t+D)return false;o.old=o.lod;o.t=now}else o.old=-1
    o.lod=l;return true
  }
  function update(on,scale,eye){
    if(group.visible!==on)group.visible=on
    if(!on)return false
    const now=clock();moved=false;let specks=false
    for(const f of files)for(const c of f.cells){
      const d=Math.hypot(eye.x-c.x,eye.y-c.y,eye.z-c.z),near=scale(Math.max(1,d-c.r))
      ball.center.set(c.x,c.y,c.z);ball.radius=c.r+(c.lod>=0||c.p?400:120)
      const see=near<END&&frustum.intersectsSphere(ball)
      if(see&&near<LODS[DOT-1][2]*(c.p?1.15:1.05)){   // вблизи — по кускам 44 м
        if(!c.p){c.p=Array.from({length:P*P},()=>({lod:c.lod,old:-1,t:0}));if(c.lod>=0)stale[1]=true;c.lod=c.old=-1;stale[0]=true;if(c.fresh){c.fresh=false;for(const q of c.p){q.old=-2;q.t=now;q.lod=DOT}}}
        for(let i=0;i<P*P;i++){
          const q=c.p[i],r=c.high[i*2+1];if(!r)continue
          const x=c.x+(i%P-P/2+.5)*PATCH,y=c.high[i*2],z=c.z-(Math.floor(i/P)-P/2+.5)*PATCH;ball.center.set(x,y,z);ball.radius=r+MARGIN+(last.rendering?80:0)
          if(turn(q,frustum.intersectsSphere(ball)?pick(scale(Math.max(1,Math.hypot(eye.x-x,eye.y-y,eye.z-z)-r)),q.lod):-1,now))stale[0]=true
        }
        continue
      }
      if(c.p){c.p=null;stale[0]=true;if(see){c.lod=DOT;c.old=-1;stale[1]=true}}
      c.low=Math.floor(THIN[0]*near*10);if(see||c.lod===SPECK)specks=true
      if(turn(c,see?Math.max(DOT,pick(scale(d),c.lod)):-1,now))stale[1]=true
      if(c.fresh&&see){c.fresh=false;c.old=-2;c.t=now;stale[1]=true}
    }
    for(const g of [0,1])if(stale[g]||until[g]&&now>=until[g]){
      const set=lists[g],near=[];for(const p of set.values())if(p)p.n=0
      until[g]=0;stale[g]=false
      const live=o=>{if(o.old!==-1){if(now>=o.t+D)o.old=-1;else until[g]=Math.max(until[g],o.t+D)}return o.lod>=0}
      for(const f of files)for(const c of f.cells){
        if(g?c.p||!live(c):!c.p)continue
        const R=c.runs,b=c.first
        if(g){
          if(c.lod===SPECK||c.old===SPECK){const [l,o]=[c.lod,c.old];if(l!==SPECK||o>=0&&o!==SPECK){const s=l===SPECK?-c.t:c.t,q=l===SPECK?o:l;for(let k=0;k<KINDS.length;k++)emit(part(set,k,view[q][0],1),b+R[k*P*P],b+R[(k+1)*P*P],s)}}
          else for(let k=0;k<KINDS.length;k++)put(set,k,b+R[k*P*P],b+R[(k+1)*P*P],c.lod,c.old,c.t)
        }else for(let i=0;i<P*P;i++){const q=c.p[i];if(live(q))near.push([Math.hypot(last.cam.position.x-c.x-(i%P-P/2+.5)*PATCH,last.cam.position.z-c.z+(Math.floor(i/P)-P/2+.5)*PATCH),q,R,b,i])}
      }
      near.sort((a,b)=>a[0]-b[0]);for(const [,q,R,b,i] of near)for(let k=0;k<KINDS.length;k++)put(set,k,b+R[k*P*P+i],b+R[k*P*P+i+1],q.lod,q.old,q.t)   // ближние куски первыми: закрытое ими видеокарта не красит
      upload(set)
    }
    // дальние пачки пересобираются каждый раз: их немного
    if(specks||heaps.some(h=>h.some(q=>q.m.visible))){
      for(const h of heaps.flat())h.n=0
      for(const f of files)for(const c of f.cells)if(!c.p&&c.lod>=0){
        const t=c.old!==-1&&now<c.t+D?c.t:0
        if(c.lod===SPECK)heap(c,c.low,t);else if(c.old===SPECK&&t)heap(c,c.low,-t)
      }
      // дальний лес отбрасывает тень, только если хоть одна его клетка попала в карту теней
      const s=last.shade,lit=!s||files.some(f=>f.cells.some(c=>!c.p&&c.lod===SPECK&&Math.hypot(c.x-s[0],c.z+s[1])<s[2]))
      for(const h of heaps.flat()){h.m.castShadow=lit;h.m.visible=h.n>0;h.m.geometry.instanceCount=h.n;if(h.n){h.b.clearUpdateRanges();h.b.addUpdateRange(0,h.n*4);h.b.needsUpdate=true}}
    }
    return until[0]>0||until[1]>0
  }
  // камера: рамка вида и м/пиксель на расстоянии
  const frustum=new T.Frustum(),matrix=new T.Matrix4();let last=null
  const aim=()=>{const c=last.cam,k=2*Math.tan(c.fov*Math.PI/360)/innerHeight*last.bias;c.updateMatrixWorld();frustum.setFromProjectionMatrix(matrix.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse));return d=>d*k}
  let want=0,alive=false
  // какие файлы нужны: вокруг середины вида, во всём кадре и там, куда летит камера
  function look(v){
    last=v;want=0;if(!v.on.trees||v.flat)return
    const {x,y,goal}=v,scale=aim(),eye=v.cam.position,now=performance.now(),R=SIDE*CELL*.71
    for(const f of files){
      const d=Math.max(1,Math.hypot(eye.x-f.x,eye.y,eye.z+f.y)-R);ball.center.set(f.x,eye.y*.1,-f.y);ball.radius=R+500+(v.rendering?400:0)
      const see=scale(d)<END&&frustum.intersectsSphere(ball);f.d=Math.hypot(f.x-x,f.y-y)+(see?0:4000);if(goal)f.d=Math.min(f.d,Math.hypot(f.x-goal.x,f.y-goal.y));f.see=see
      if(see&&f.st!==2&&f.wait<now&&f.d<f.full)want++
    }
    const next=files.filter(f=>!f.st&&f.wait<now&&f.d<f.full).sort((a,b)=>a.d-b.d),room=free.reduce((s,f)=>s+f[1],0)>400
    while(busy<(hold?6:2)&&next.length&&(room||next[0].see))load(next.shift())
  }
  return{
    look,reveal(){hold=false},
    // доля показа всего леса 0…1
    part(k){uni.uAll.value=k;const s=k>0&&k<1;moved=true;if(s===melting)return;melting=s;for(const set of lists)for(const p of set.values())if(p?.mesh)p.mesh.material=worn(p.mat);for(const h of heaps)h[0].m.material=packs[s?1:0]},
    // раз в кадр, пока камера движется или что-то проявляется
    frame(){if(!last)return false;const scale=aim();return alive=update(last.on.trees&&!last.flat,scale,last.cam.position)},
    // надо ли рисовать, хотя камера стоит
    get alive(){return alive||moved},
    get pending(){return want},
    // по дереву на каждый материал: чтобы программы видеокарты собрались заранее
    // листва «Фотореализма»: null — обычные деревья карты
    // part — съёмка ролика: оттенок крон меняется вместе с силой режима, а не разом
    foliage(o,part=false){
      const on=!!o&&o.k>.5;if(part)uni.uCrown.value=o.k;else if(uni.uCrown.value%1)uni.uCrown.value=on?1:0;if(o){uni.uLeaf.value.set(o.vary,o.glow,o.deep,o.sat);uni.uCut.value=Math.min(.9,Math.max(.12,1-o.dense*.5))}
      if(on===(view===CARDS))return
      if(on)uni.uLeafMap.value??=leafTexture();if(!part)uni.uCrown.value=on?1:0;view=on?CARDS:LODS;for(const set of lists)for(const p of set.values())if(p?.mesh)p.mesh.visible=false
      for(const p of files)for(const c of p.cells)for(const q of [c,...c.p||[]])if(q.old!==-2)q.old=-1
      stale=[true,true];moved=true
    },
    // по карточке на материал, чтобы программы «Фотореализма» собрались до первого кадра
    cards(){uni.uLeafMap.value??=leafTexture();const g=new T.Group();for(const m of [card,cardS,stem,stemS])g.add(new T.Mesh(named(shape(0,'dot'),0),m));return g},
    samples(){return[crown,crownS,wood,woodS,...packs].map(mat=>{const g=new T.InstancedBufferGeometry(),s=shape(0,'dot');for(const k of ['position','normal'])g.setAttribute(k,s.attributes[k].clone());const far=packs.includes(mat);g.setAttribute(far?'aC':'aI',new T.InstancedBufferAttribute(new Float32Array(far?4:2),far?4:2));g.instanceCount=1;const m=new T.Mesh(g,mat);m.customDepthMaterial=far?packDepth:depth;return m})},
    stats:()=>({деревьев_в_памяти:files.reduce((s,f)=>s+f.cells.reduce((a,c)=>a+c.n,0),0),деревьев_на_экране:lists.reduce((s,l)=>s+[...l].reduce((a,[id,p])=>a+(p&&/^c?(hero|near|mid|far|dot)$/.test(NAMES[id%64>>1])?p.n:0),0),0)+heaps.flat().reduce((s,h)=>{for(let i=0;i<h.n;i++)s+=h.a[i*4+1];return s},0)})
  }
}
