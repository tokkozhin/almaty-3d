"""Жилые комплексы зоны «Алматы-2» в 12–17 этажей: Lifetown, «Евразия», Atlant, «12 месяцев»."""
import zonekit;zonekit.footprints('almaty-2')
from districts.kits.almaty_2 import *
from shapely.geometry import MultiPolygon
estate('w767812878','ЖК «Евразия»',[f'w7678128{k}' for k in(69,*range(70,79))],55.,17,foot=1,bay=3.4,pier=1.3,loggia=3)
estate('w392624885','ЖК «Евразия», внутренний корпус',['w392624885'],41.5,13,foot=1,bay=3.4,pier=1.3,loggia=3)
tk=[f'w12201833{k}' for k in(36,40,30,29,32,31,25,42,38,28,41,39,34,33,35,37,27)]+['r19717626','w50875797','w1442327319','w1391618511','w1442366465','w1391618510']
tk=[i for i in tk if i in FP];a=[i for i in tk if fp(i).centroid.x<2885];z=[i for i in tk if i not in a]
estate(a[0],'ЖК Lifetown, Торекулова, 93',a,40.,12,bay=3.3,pier=.7,fill=.38,seed=3)
estate(z[0],'ЖК Lifetown, Торекулова, 95',z,40.,12,bay=3.3,pier=.7,fill=.38,seed=5)
nw=[f'w13916185{k}' for k in('08','12','06','09','07')];estate(nw[0],'Жилой комплекс, улица Торекулова',nw,40.,12,bay=3.3,pier=.8,fill=.2,seed=8)
at=['w1249467080','w50875677']+[f'w8068652{k}' for k in range(61,70)];at=[i for i in at if i in FP];estate(at[0],'ЖК Atlant',at,51.,16,foot=5,bay=3.3,pier=1.2)
mo=[f'w1282507{k}' for k in('098','099','101','100','103','102','096','097')]+['w50875732','w1148785767','w1148785768','w1148785769']
w=[i for i in mo if fp(i).centroid.x<2103+(7100-fp(i).centroid.y)*.12];e=[i for i in mo if i not in w]
for q,n in((w,'западный'),(e,'восточный')):estate(q[0],f'ЖК «12 месяцев», {n} корпус',q,43.,13,bay=3.4,pier=.8,loggia=3)
