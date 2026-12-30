// «Смог» — группа настроек «Фотореализма»: слой грязного воздуха под инверсией. Рисует его stage/smog.js, здесь ползунки, наборы и перевод их в числа env.smog.
import {drift} from '../../time.js'
import {mix} from '../../stage/env.js'
export const SMOG={title:'Смог',icon:'smog',on:'smog',off:true,items:[
  ['smsee','Видимость в смоге',.3,20,.1,3.5,'км','Дальше этого расстояния дома не видны'],
  ['smtop','Верхняя граница',700,2500,10,1050,'м','Над уровнем моря. Центр города — около 800, Кок-Тобе — 1100. Выше границы воздух чистый'],
  ['smedge','Чёткость кромки',0,100,1,80,'%','Больше — смог обрывается ровной линией, как при сильной инверсии'],
  ['smlow','Гуще у земли',0,300,1,60,'%'],
  ['smsoot','Копоть',0,100,1,50,'%','0 — белый туман, 100 — чёрный смог'],
  ['smtone','Оттенок',-100,100,1,12,'','Меньше нуля — сизый, больше — жёлто-бурый'],
  ['smlit','Яркость',20,250,1,100,'%'],
  ['smglow','Свечение у солнца',0,250,1,100,'%','Смог светлее в стороне солнца'],
  ['smdim','Приглушает солнце',0,200,1,100,'%','Под смогом солнце слабее, тени мягче'],
  ['smwave','Волны кромки',0,300,5,35,'м'],
  ['smpatch','Неоднородность',0,100,1,35,'%','Где-то гуще, где-то реже'],
  ['smsize','Размер пятен',.3,10,.1,2.5,'км'],
  ['smshift','Сдвиг',0,50,.1,0,'км','Меняет рисунок пятен и волн'],
  ['smnight','Свет города ночью',0,300,1,100,'%','Смог светится над фонарями'],
  ['smwind','Движение',0,30,.5,0,'м/с','Смог медленно плывёт, кадр обновляется постоянно']],
  presets:{
    'Зимняя инверсия':{},
    'Лёгкая дымка':{smsee:12,smtop:1250,smedge:35,smsoot:25,smtone:10,smlow:40},
    'Чёрный смог':{smsee:2.4,smtop:1080,smedge:92,smsoot:88,smtone:20,smlow:110,smglow:80},
    'Жёлтая мгла':{smsee:3,smtop:1250,smedge:45,smsoot:35,smtone:85,smglow:140},
    'Сизый вечер':{smsee:5,smtop:1100,smedge:60,smsoot:40,smtone:-60,smlow:120},
    'Низкий слой':{smsee:1.6,smtop:900,smedge:88,smsoot:40,smlow:30,smwave:25},
    'Молочный туман':{smsee:.8,smtop:980,smedge:55,smsoot:0,smtone:-10,smdim:140,smwave:60},
    'Рассеивается':{smsee:8,smtop:1150,smedge:20,smsoot:35,smwave:160,smpatch:90,smsize:3.5}
  }}
const lum=c=>c[0]*.2126+c[1]*.7152+c[2]*.0722
// q — усиление кадра, E — свет неба, s — свет солнца, night — 0 днём, 1 ночью
export function applySmog(env,v,k,{q,E,s,night,blow}){
  if(drift.smog!=null)blow.run=drift.smog;else if(v.smwind>0){const n=performance.now()/1000;blow.run+=Math.min(.3,n-blow.at)*v.smwind;blow.at=n;env.crawl=true}
  const G=env.smog,t=v.smtone/100,a=mix(1.35,.22,(v.smsoot/100)**.6)*v.smlit/100,Y=lum(E)
  // бурый смог съедает синеву, сизый — красное
  const tint=(t>0?[1+.10*t,1,1-.42*t]:[1+.14*t,1+.03*t,1-.14*t]).map(x=>x*a)
  G.density=3.912/(v.smsee*1000)*k;G.top=v.smtop;G.soft=mix(110,6,Math.sqrt(v.smedge/100));G.ground=v.smlow/100;G.wave=v.smwave;G.patch=v.smpatch/100*.9;G.size=v.smsize*1000;G.shift=v.smshift*1000+blow.run
  G.dim=v.smdim/100*.6;G.depth=mix(.5,1.5,v.smsoot/100)
  G.amb.setRGB(...E.map((x,i)=>mix(x,Y,.65)*tint[i]*q/Math.PI));G.sun.setRGB(...s.map((x,i)=>x*tint[i]*q*1.3*v.smglow/100))
  const g=.05*night*v.smnight/100*mix(1.2,.7,v.smsoot/100);G.glow.setRGB(g,g*.62,g*.30)
}
