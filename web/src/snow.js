// Снег: лёгкий слой поверх готовых цветов земли, крыш и крон. Числа задаёт режим «Снег» (modes/winter), пока он выключен, шейдеры сюда не заходят.
// uIce — вода зимой: доля режима, снег на льду, сухие русла, лёд на водоёмах
// uSnow — доля, высота нижней границы в метрах карты, снег на кронах, снег на крышах
import * as T from 'three'
export const iceUniform=()=>({value:new T.Vector4(0,0,0,0)})
export const snowUniform=()=>({value:new T.Vector4(0,0,0,0)})
export const SNOW_HEAD='uniform vec4 uSnow,uIce;\nfloat snowLine(float y,float n){return smoothstep(-90.,60.,y-uSnow.y+(n-.5)*150.);}\n'
// земля: дороги чистят, стоянки и дорожки — наполовину, на крутом камне снег не держится. Трассы (слой 8) укатаны ратраком — вблизи видны полосы вельвета
export const SNOW_COLOR=`
float snowOn=0.;
if(uSnow.x>0.){
  vec3 n1=rnd3(vG/60.),n2=rnd3(vG/7.);vec3 g=normalize(cross(dFdx(vW3),dFdy(vW3)));float up=abs(g.y);if(relW>.004)up=min(up,mix(1.,relN.z,relW));
  int k=int(vLayer+.5);float on=k==7?.10:k==6?.34:k==2?.42:k==3?.55:k==4?.8:k==10?.6:1.;if(k==2||k==3||k==6)on=mix(on,.93,smoothstep(1370.,1450.,vW3.y));   // выше базы курорта тропы и проезды не чистят
  float hold=k==8?1.:smoothstep(.38,.62,up+(n2.x-.5)*.16);
  on*=hold*snowLine(vW3.y,n1.x);if(k==5)on*=wtDry>.5?.94:1.-uIce.x*wtIce*(.55-.45*smoothstep(.35,.6,n1.x*.6+n2.x*.4));if(k==2||k==3||k==6)on=clamp(on+(n2.x-.5)*.9*on+(n1.x-.5)*.3*on,0.,1.);
  snowOn=on*uSnow.x;float px=max(length(fwidth(vG)),1e-3);vec3 c=mix(vec3(.74,.78,.84),vec3(.83,.85,.88),n1.x)*(1.+(n2.x-.5)*.07*(1.-smoothstep(1.5,4.,px)));
  if(k==8)c=vec3(.84,.86,.89)*(1.-.10*(1.-smoothstep(.12,.4,px))*step(.5,fract((vG.x+vG.y*.6)/.9)));
  diffuseColor.rgb=mix(diffuseColor.rgb,c,snowOn);relN=normalize(mix(relN,vec3(relN.xy*.55,relN.z),snowOn));
}
`
// крыши и всё, что смотрит вверх у домов. Нужны vNormal и vP (место в пространстве)
export const SNOW_ROOF='if(uSnow.x*uSnow.w>0.){float u=dot(normalize(vNormal),viewMatrix[1].xyz);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.83,.87),uSnow.x*uSnow.w*smoothstep(.55,.8,u)*snowLine(vP.y,.5));}\n'
// мелочь клеток: скамьи, бордюры, кусты
export const SNOW_PART='if(uSnow.x>0.){float u=abs(dot(normalize(vNormal),viewMatrix[1].xyz));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.83,.87),uSnow.x*.8*smoothstep(.6,.85,u)*snowLine(vWp.y,.5));}\n'
// кроны: на ели снег лежит сверху лап, лиственные стоят голыми — цвет веток и редкая крона. vSn: x — доля снега здесь, y — 1 у лиственных, z — случайное число дерева
export const SNOW_TREE='if(vSn.x>0.){float u=dot(normalize(vNormal),viewMatrix[1].xyz);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.145,.125)*(.75+.6*vSn.z),vSn.x*vSn.y);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.74,.78,.84),vSn.x*uSnow.z*mix(smoothstep(-.1,.75,u+(vSn.z-.5)*.3)*.82,.16*smoothstep(.2,.9,u),vSn.y));}\n'
