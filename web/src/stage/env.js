// Состояние сцены на один кадр. Карта заполняет его тем, что показала бы сама, режимы по очереди меняют числа, stage.js рисует итог.
// Режимы не трогают ни сцену, ни друг друга, поэтому их можно включать вместе. Новое свойство сцены — новая запись здесь и её обработка в stage.js.
import {Color} from 'three'
export const neutral=()=>({
  sun:{c:new Color(1,1,1),i:0},          // прямой свет солнца: цвет и сила
  amb:{c:new Color(1,1,1),i:0},          // рассеянный свет неба
  bounce:new Color(0xc4c6c9),            // свет, отражённый от земли
  side:{c:new Color(1,1,1),i:0},         // зарево со стороны солнца
  soft:1.6,                              // мягкость края тени
  real:0,                                // цвета домов и земли (looks.js): больше половины — включены
  sky:{k:0,tex:null,sun:new Color(0,0,0),size:1,glow:.76,gain:1},                                               // своё небо: k — доля показа
  clouds:{cover:0,height:1.9,thick:1.3,size:1,soft:.4,stretch:.2,shift:0,shade:0,over:0,   // доля неба, низ и толщина слоя в км, размер, рыхлость, вытянутость, сдвиг, сила тени на земле, показ облаков под камерой
    c:new Color(1,1,1),amb:new Color(.5,.5,.5)},
  smog:{density:0,top:1050,soft:20,ground:0,wave:0,patch:0,size:2500,shift:0,dim:1,depth:1,forward:.6,       // smog (smog.js): density 1/m, top above sea level and edge softness in metres, extra density near the ground, waves of the top (m), patchiness, patch size and shift (m), dimming of the sun, darkening at depth, forward scattering
    amb:new Color(0,0,0),sun:new Color(0,0,0),glow:new Color(0,0,0)},                                          // colour lit by the sky, by the sun, and by the city at night
  haze:{density:0,height:1200,ring:Array.from({length:5},()=>new Color(1,1,1))},                                // плотность у земли, 1/м; ring — цвет у горизонта от солнца (0) до противоположной стороны (4)
  relief:{k:0,bright:1,sat:1,bump:1,fir:1,rock:1,cave:.5,snow:9000},   // подробная земля вне застройки (relief.js): доля, яркость, насыщенность, рельеф, кроны, камень, впадины, граница снега над морем, м
  snow:{k:0,on:0,cover:0,dry:0,ice:0,line:9000,trees:0,roofs:0,ski:0,pace:1,flood:1},          // снег (snow.js): покров, нижняя граница над морем в метрах, на кронах, на крышах; on — доля режима для воды: снег на льду, сухие русла, лёд; лыжники, их скорость и свет трасс (pistes.js)
  facade:{k:0,seams:1,dirt:1,vary:1,far:1,mirror:1,wave:1,drapes:.3,lit:0,glow:1,tint:.5,signs:0,rough:1},                // фасады (facade.js): швы, потёки, разнобой, окна вдали, отражение и кривизна стекла, шторы, свет в окнах: доля и сила, синева стекла, вывески, шероховатость (grain.js)
  surface:{k:0,grain:1,bump:1,gloss:1,wild:0,paint:0,tone:0,patch:0},   // фактура земли (surface.js): доля, зерно и разнобой, неровности, отблески, живость: сухая трава, тропы, заплатки
  ground:{k:0,seams:1,vary:1},             // покрытия вблизи (paving.js): доля, швы плит, зерно и разнобой
  water:{k:0,ripple:1,mirror:1,glint:1,deep:1,time:0,foam:1,run:false},   // вода (water.js): доля, рябь, отражение, солнечная дорожка, светлое дно у берега, время ряби, пена на быстром течении; run — вода движется, пока она в кадре
  foliage:{k:0,dense:1,vary:1,glow:1,deep:1,sat:1},   // кроны из пучков листьев и хвои (crowns.js): густота, разнобой оттенков, просвет на солнце, глубина, сочность
  lamps:{k:0,size:1,house:1},            // фонари и подсветка (lamps.js): сила, радиус света, доля света зданий (nightlights.js)
  ao:{k:0,r:8},                          // затенение углов: сила и радиус, м
  skylight:{k:0,back:1},                 // свет в тени (skylight.js): насколько дома заслоняют небо и сила отсветов от освещённых стен
  mirror:{k:0,scene:1,clouds:1},         // отражения в стекле и воде (mirror.js): доля, соседние дома и деревья, облака
  bloom:0,tone:0,punch:0,                // ореол ярких мест; плёночная передача яркости (AgX) и её сочность
  auto:{k:0,key:.24},                   // автоэкспозиция: доля подстройки и средняя яркость, к которой тянется кадр
  grade:{warm:0,contrast:1,sat:1,vignette:0},
  shot:{k:0,n:64,sun:.5,dof:0,focus:1,size:3840,msaa:true},   // снимок (shot.js): сколько кадров сложить, радиус солнца в градусах, размытие, фокус в долях расстояния, размер файла; msaa — сглаживать ещё и каждый кадр отдельно
  crawl:false,                           // something drifts slowly (smog): ten frames a second are enough
  alive:false                            // кадр меняется сам по себе: рисовать без остановки
})
export const mix=(a,b,k)=>a+(b-a)*k
