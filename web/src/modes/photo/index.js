// Режим «Фотореализм»: свет, небо, облака, дымка и передача цвета как на снимке. Следующие шаги плана (горы, фасады, зелень) добавляют сюда свои группы настроек.
import {drift} from '../../time.js'
import {Color} from 'three'
import {mix} from '../../stage/env.js'
import {makeAir,phaseM} from '../../stage/scatter.js'
import {SMOG,applySmog} from './smog.js'
const lum=c=>c[0]*.2126+c[1]*.7152+c[2]*.0722,ss=(x,a,b)=>{const q=Math.min(1,Math.max(0,(x-a)/(b-a)));return q*q*(3-2*q)}
const NIGHT=[.00030,.00033,.00046]   // свет ночного неба и города: без него ночь была бы полностью чёрной
export default{
  id:'photo',title:'Фотореализм',icon:'camera',order:10,
  about:'Свет, небо и воздух как на снимке. Время суток берётся из раздела «Солнце».',
  params:[
    {title:'Цвета домов и земли',icon:'palette',on:'colors',items:[]},
    {title:'Фасады',icon:'flat',on:'facade',items:[
      ['fseam','Швы и облицовка',0,200,1,100,'%'],
      ['fvary','Разнобой оттенков',0,250,1,100,'%','Панели, кирпичи и вставки отличаются друг от друга'],
      ['fdirt','Потёки и пыль',0,250,1,45,'%'],
      ['frough','Шероховатость',0,300,5,100,'%','Мелкое зерно бетона, штукатурки, кирпича и кровли. Видно вблизи'],
      ['ffar','Окна дальних домов',0,100,1,100,'%'],
      ['gmir','Отражение в стекле',0,250,1,100,'%'],
      ['gwave','Неровность стекла',0,300,1,100,'%','Соседние окна отражают разные куски неба'],
      ['gtint','Синева стекла',0,100,1,50,'%'],
      ['gdrape','Шторы',0,100,1,34,'%'],
      ['wlit','Горящие окна',0,100,1,18,'%','Загораются, когда солнце садится'],
      ['wglow','Яркость окон',0,300,1,45,'%']]},
    {title:'Дороги и земля',icon:'road',on:'surface',items:[
      ['sgrain','Фактура',0,250,1,100,'%','Зерно асфальта, трава, камни, брусчатка'],
      ['sbump','Неровности',0,250,1,100,'%','Заметнее всего при низком солнце'],
      ['sgloss','Отблески',0,250,1,100,'%','Небо и солнце на асфальте и плитке'],
      ['swild','Живая земля',0,150,1,100,'%','Сухая трава, пыль, тропы'],
      ['spaint','Потёртость разметки',0,200,1,100,'%','0 — краска как новая'],
      ['stone','Разный асфальт',0,200,1,100,'%','Оттенок каждой улицы, колеи, пыль у бордюра'],
      ['spatch','Заплатки и трещины',0,200,1,100,'%','Швы, латки, залитые битумом трещины, люки']]},
    {title:'Вода',icon:'water',on:'water',items:[
      ['wrip','Рябь',0,300,1,100,'%'],
      ['wmir','Отражение',0,250,1,100,'%','Небо и дома в воде'],
      ['wsun','Солнечная дорожка',0,300,1,100,'%'],
      ['wfoam','Пена на реках',0,250,1,100,'%','Больше на быстром течении. Скорость и направление — по уклону русла'],
      ['wdeep','Дно у берега',0,100,1,70,'%','Светлее на мелководье'],
      ['wrun','Течение и рябь',0,300,1,100,'%','Реки текут по уклону русла, по озёрам идёт рябь. 0 — вода замерла. Пока вода в кадре, карта рисуется непрерывно']]},
    {title:'Ночной свет',icon:'moon',on:'night',items:[
      ['nlamp','Фонари',0,300,1,100,'%','Свет на земле, кронах и стенах'],
      ['nhouse','Свет у зданий',0,300,1,100,'%','Торговые центры, магазины, входы и подъезды'],
      ['nsize','Радиус света',40,200,1,100,'%'],
      ['nsign','Вывески и подсветка',0,300,1,100,'%','Вывески, витрины и световые линии на домах']]},
    {title:'Покрытия (пилот у Esentai)',icon:'area',on:'ground',items:[
      ['pseam','Швы плит',0,200,1,100,'%'],
      ['pvary','Зерно и разнобой',0,250,1,100,'%','Плиты, асфальт, трава']]},
    {title:'Листва вблизи',icon:'green',on:'leaves',items:[
      ['ldens','Густота',40,160,1,100,'%','Меньше — больше просветов в кронах'],
      ['lvary','Разнобой оттенков',0,200,1,100,'%','Деревья и ветви отличаются друг от друга'],
      ['lglow','Просвет на солнце',0,250,1,45,'%','Листва светится против солнца'],
      ['ldeep','Глубина кроны',0,130,1,100,'%','Внутри и снизу темнее'],
      ['lsat','Сочность зелени',0,200,1,100,'%']]},
    {title:'Горы и земля',icon:'mount',on:'relief',items:[
      ['mbright','Яркость',30,200,1,100,'%'],
      ['msat','Насыщенность',0,200,1,85,'%'],
      ['mbump','Рельеф поверхности',0,250,1,100,'%','Мелкие гребни, камни и кочки'],
      ['mfir','Лес',0,150,1,100,'%','Отдельные кроны вблизи'],
      ['mrock','Рисунок камня',0,250,1,100,'%'],
      ['mcave','Глубина ущелий',0,100,1,55,'%','Впадины темнее, гребни светлее'],
      ['snow','Граница снега',600,5000,20,4100,'м','Над уровнем моря. Ледники со снимка остаются всегда']]},
    {title:'Свет',icon:'bulb',items:[
      ['ev','Экспозиция',-3,3,.05,0,'EV','Светлее или темнее весь кадр'],
      ['auto','Автоэкспозиция',0,100,1,60,'%','Тёмный кадр светлеет, светлый темнеет. Ночью почти не действует'],
      ['sun','Сила солнца',0,200,1,100,'%'],
      ['fill','Свет неба в тени',0,250,1,85,'%'],
      ['gold','Теплота солнца',0,200,1,100,'%','100 % — как в природе'],
      ['soft','Мягкость теней',.5,8,.1,2,'×']]},
    {title:'Небо',icon:'sun',items:[
      ['dust','Пыль в воздухе',.2,10,.1,1.2,'×','Чем больше, тем белее небо и ярче зарево'],
      ['blue','Синева',40,180,1,100,'%'],
      ['sky','Яркость неба',20,250,1,100,'%'],
      ['size','Размер солнца',.5,8,.1,1.5,'×'],
      ['halo','Собранность зарева',50,92,1,78,'%','Больше — узкий ореол у солнца']]},
    {title:'Облака',icon:'cloud',on:'clouds',items:[
      ['cover','Сколько облаков',0,100,1,40,'%'],
      ['cloudy','Плотность',5,100,1,55,'%','Больше — резче край'],
      ['csize','Размер',30,400,5,130,'%'],
      ['cstretch','Вытянутость',0,100,1,15,'%'],
      ['cheight','Высота',1,12,.1,1.9,'км','Низ облаков над городом. Горы могут подниматься выше'],
      ['cthick','Толщина',.2,5,.1,1.4,'км'],
      ['cshade','Тени на земле',0,100,1,85,'%'],
      ['cover2','Облака под камерой',0,100,1,0,'%','Когда камера выше облаков, они закрывают город'],
      ['clight','Яркость',20,250,1,100,'%'],
      ['cshift','Сдвиг',0,200,.5,30,'км','Меняет рисунок неба'],
      ['wind','Ветер',0,100,1,0,'м/с','Облака движутся, кадр обновляется постоянно']]},
    SMOG,
    {title:'Дымка',icon:'haze',on:'haze',items:[
      ['see','Видимость',3,200,1,120,'км'],
      ['hh','Высота слоя',100,4000,50,1200,'м'],
      ['hl','Яркость дымки',20,200,1,85,'%']]},
    {title:'Отражения',icon:'mirror',on:'mirr',items:[
      ['mscr','Дома и деревья',0,100,1,100,'%','В стекле и воде. То, чего нет в кадре, отражается силуэтом'],
      ['mcld','Облака',0,100,1,100,'%']]},
    {title:'Свет в тени',icon:'corner',on:'skyl',items:[
      ['skyk','Дома заслоняют небо',0,100,1,90,'%','Узкий двор темнее открытой площади'],
      ['skyb','Отсвет от стен',0,300,1,100,'%','Освещённая стена подсвечивает тень напротив']]},
    {title:'Затенение углов',icon:'model',on:'ao',items:[
      ['aok','Сила',0,100,1,60,'%'],
      ['aor','Радиус',1,40,.5,9,'м']]},
    {title:'Камера',icon:'camera',on:'camera',items:[
      ['punch','Сочность плёнки',0,200,1,100,'%','Глубина теней и цвет до цветокоррекции'],
      ['contrast','Контраст',60,150,1,104,'%'],
      ['sat','Насыщенность',0,200,1,102,'%'],
      ['warm','Баланс белого',-100,100,1,0,'','Меньше нуля — холоднее'],
      ['bloom','Свечение ярких мест',0,100,1,25,'%'],
      ['vig','Тёмные края',0,100,1,14,'%']]}
  ],
  presets:{
    'Как в жизни':{},
    'Открытка':{sat:110,contrast:110,gold:125,cover:48,dust:2.2,bloom:38,see:70},
    'Прозрачно':{dust:.6,see:160,cover:18,blue:112,vig:6},
    'Марево':{dust:5,see:14,hh:700,cover:30,contrast:94,bloom:45},
    'Снег в горах':{snow:2300,sat:96,dust:1.2},
    'Зимний смог':{smog:true,cover:12,dust:2,see:90,sat:94,contrast:102},
    'Пасмурно':{cover:86,cloudy:60,csize:170,cstretch:10,cheight:1.5,cthick:1.1,cshade:60,sun:14,fill:135,see:22,sat:86,dust:4,clight:190,gold:60}
  },
  actions:[
    {title:'Утро',run:c=>c.sunTo(9,'rise')},{title:'День',run:c=>c.sunTo(90,'noon')},{title:'Золотой час',run:c=>c.sunTo(5,'set')},{title:'Закат',run:c=>c.sunTo(1.2,'set')},{title:'Сумерки',run:c=>c.sunTo(-4,'set')},{title:'Ночь',run:c=>c.sunTo(-12,'set')},{title:'К солнцу',run:c=>c.faceSun()}
  ],
  make(){
    let air=null,airKey='',sky=null,skyKey='',L=null;const t=new Color(),since={at:0,run:0},blow={at:0,run:0},flow={at:0,run:0}
    const rgb=(a,q)=>t.setRGB(a[0]*q,a[1]*q,a[2]*q)
    // всё, что зависит только от солнца и воздуха, считается один раз и живёт до их смены
    function solve(v,alt){
      const a=v.dust+'|'+v.blue;if(a!==airKey){air=makeAir(v.dust,v.blue/100);airKey=a;skyKey=''}
      const over=v.clouds?ss(v.cover,70,100):0,k=alt.toFixed(2)+'|'+v.halo+'|'+over;if(k===skyKey)return;skyKey=k;const g=v.halo/100
      sky=air.sky(Math.max(alt,-12),g);const up=ss(alt,-.6,.8),s=sky.sun.map(x=>x*up);for(let i=0;i<sky.A.length;i+=4)for(let c=0;c<3;c++)sky.A[i+c]+=NIGHT[c]/Math.PI
      // под сплошными облаками солнце светит со всего неба
      const h=Math.max(.06,Math.sin(Math.max(alt,0)*Math.PI/180)),E=sky.E.map((x,i)=>x*(1-over*.4)+s[i]*h*.45*over+NIGHT[i])
      // как глаз: к сумеркам кадр темнеет медленнее, чем падает свет
      const meter=lum(s)*Math.max(.42,Math.sin(Math.max(alt,0)*Math.PI/180))+lum(E)+lum(sky.ring[0])*.9,gain=Math.PI*1.15/Math.pow(meter,.78)
      L={s,E,over,gain,high:air.sunlight(5,Math.sin((alt+1.6)*Math.PI/180)).map(x=>x*ss(alt,-5.5,0))}
    }
    return{apply(env,v,k,ctx){
      const alt=ctx.sun().alt;solve(v,alt)
      const q=L.gain*2**v.ev*mix(1,.20,ss(-alt,5,11)),warm=c=>{const y=lum(c),g=v.gold/100;return c.map(x=>Math.max(0,y+(x-y)*g))},s=warm(L.s),m=Math.max(...s,1e-6),to=(o,c,i)=>{o.c.lerp(t.setRGB(...c),k);o.i=mix(o.i,i,k)}
      to(env.sun,s.map(x=>x/m),m*q*v.sun/100)
      // в тень попадает и свет, отражённый от домов и земли: он светлее и теплее чистого неба
      const Y=lum(L.E),F=L.E.map(x=>mix(x,Y,.6)),e=Math.max(...F),f=v.fill/100;to(env.amb,F.map(x=>x/e),e*q*f*1.95)
      env.bounce.lerp(t.setRGB(...[.34,.32,.27].map((r,i)=>r*(L.E[i]+L.s[i]*Math.max(.12,Math.sin(Math.max(alt,0)*Math.PI/180)))/e)),k)
      const r=sky.ring[0],rm=Math.max(...r);to(env.side,r.map(x=>x/rm),Math.min(rm*.9,e*.8)*q*f)
      env.soft=mix(env.soft,v.soft,k);if(v.colors)env.real=Math.max(env.real,k)
      if(v.facade)Object.assign(env.facade,{k,seams:v.fseam/100,dirt:v.fdirt/100,vary:v.fvary/100,rough:v.frough/100,far:v.ffar/100,mirror:v.gmir/100,wave:v.gwave/100,tint:v.gtint/100,drapes:v.gdrape/100,lit:v.wlit/100*(1-ss(alt,-5,2.5)),glow:.75*v.wglow/100})
      if(v.night){const d=k*(1-ss(alt,-5,1));env.facade.signs=d*4.2*v.nsign/100;env.lamps.k=d*mix(10,46,ss(-alt,5,11))*v.nlamp/100;env.lamps.size=v.nsize/100;env.lamps.house=v.nhouse/100}
      if(v.surface)Object.assign(env.surface,{k,grain:v.sgrain/100,bump:v.sbump/100,gloss:v.sgloss/100,wild:v.swild/100,paint:v.spaint/100,tone:v.stone/100,patch:v.spatch/100})
      if(v.water){
        if(drift.flow!=null)flow.run=drift.flow/100;else if(v.wrun>0){const n=performance.now()/1000;flow.run+=Math.min(.1,n-flow.at)*v.wrun/100;flow.at=n;env.water.run=true}
        Object.assign(env.water,{k,ripple:v.wrip/100,mirror:v.wmir/100,glint:v.wsun/100,deep:v.wdeep/100,foam:v.wfoam/100,time:flow.run})
      }
      if(v.ground)Object.assign(env.ground,{k,seams:v.pseam/100,vary:v.pvary/100})
      if(v.leaves)Object.assign(env.foliage,{k,dense:v.ldens/100,vary:v.lvary/100,glow:v.lglow/100,deep:v.ldeep/100,sat:v.lsat/100})
      if(v.relief)Object.assign(env.relief,{k,bright:v.mbright/100,sat:v.msat/100,bump:v.mbump/100,fir:v.mfir/100,rock:v.mrock/100,cave:v.mcave/100,snow:v.snow})
      // небо
      const S=env.sky,b=v.sky/100*(1+.55*ss(alt,4,30));S.k=mix(S.k,1,k);S.tex=sky;S.glow=v.halo/100;S.gain=q*b;S.size=v.size;S.sun.copy(rgb(s,Math.min(60,q*900*v.sun/100)/Math.max(m,.02)*Math.min(1,m*8)))
      if(v.clouds){
        const C=env.clouds;if(drift.wind!=null)since.run=drift.wind/1000;else if(v.wind>0){const n=performance.now()/1000;since.run+=Math.min(.1,n-since.at)*v.wind/1000;since.at=n;env.alive=true}
        C.cover=v.cover/100*k;C.height=v.cheight;C.size=v.csize/100;C.soft=1-v.cloudy/100;C.stretch=v.cstretch/100;C.thick=v.cthick;C.shade=v.cshade/100*k;C.over=v.cover2/100;C.shift=v.cshift+since.run
        const z=q*v.clight/100;C.c.copy(rgb(warm(L.high),z*.30*v.sun/100));const y=lum(L.E);C.amb.copy(rgb(L.E.map(x=>mix(x,y,L.over*.7)),z*mix(.36,.62,ss(alt,4,30))))
      }
      if(v.smog)applySmog(env,v,k,{q,E:L.E,s,night:1-ss(alt,-6,1),blow})
      if(v.haze){env.haze.density+=3.912/(v.see*1000)*k;env.haze.height=mix(env.haze.height,v.hh,k);sky.ring.forEach((c,i)=>env.haze.ring[i].lerp(rgb(c,q*b*v.hl/100),k))}
      if(v.mirr)Object.assign(env.mirror,{k,scene:v.mscr/100,clouds:v.mcld/100})
      if(v.skyl){env.skylight.k=mix(env.skylight.k,v.skyk/100,k);env.skylight.back=v.skyb/100}
      if(v.ao){env.ao.k=mix(env.ao.k,v.aok/100,k);env.ao.r=v.aor}
      env.tone=mix(env.tone,1,k);env.auto.k=mix(env.auto.k,v.auto/100*(1-ss(-alt,1,7)),k);env.auto.key=.24*2**v.ev   // экспозиция, заданная вручную, не отменяется
      if(v.camera){const g=env.grade;env.bloom=mix(env.bloom,v.bloom/100,k);env.punch=mix(env.punch,v.punch/100,k);g.contrast*=mix(1,v.contrast/100,k);g.sat*=mix(1,v.sat/100,k);g.warm+=v.warm/100*k;g.vignette=mix(g.vignette,v.vig/100,k)}
    }}
  }
}
