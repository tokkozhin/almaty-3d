"""Отель «Достык» и ЖК «Алма-Ата».
Контуры — OSM, проверены по снимку Esri; ритм фасадов — по фотографиям, высоты мелких деталей — на глаз."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
# ==================== отель «Достык»: светлый камень, вертикальные ряды окон, глухой верх
p=fp('w51155764').simplify(.3);C=mid(p);lo=low(C,p);H=16.;glazing(p.buffer(-.9,join_style=2),lo,H-.4)
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,lo,H);wall(a,b,lo,.5)
    if L<5:wall(a,b,.5,H);continue
    m=round(L/3.9);s=L/m;wall(a,b,.5,4.6,[arch((k+.5)*s,.8,s*.62,3.3,0.,6) for k in range(m)],.8);bays(a,b,4.6,H-2,3,s,[(.5,.18,.84,.6)]);wall(a,b,H-2,H)
    for k in range(m+1):u=min(max(k/m,.4/L),1-.4/L);f.box(u-.36/L,u+.36/L,4.9,H-1.6,0,.55)
belt(p,4.5,.45,.6);belt(p,H-2,.4,.7);belt(p,H-.4,.6,.5);roof(p,H,.9,.5);k=p.buffer(-4,join_style=2);[(side(q,H,H+1.8),flat(q,H+1.8)) for q in pp(k)]
for x,y in((4789,4784),(4800,4785)):hvac(x,y,3,6,1.8,-5,H+1.8)
q=fp('p1012');side(q,lo,5);roof(q,5,.7,.4);q=ccw(fp('m60b2f93c87b8'));g=Polygon(q);glazed(g,-1.5,2.6,1.5,1,.12,.15);hip(q,2.6,2.4,.3)
e=max((e for e in edges(p) if Face(*e,0,1).n[0]>.9),key=lambda e:math.dist(*e));f=Face(*e,lo,H);L=f.L;f.box(.5-5/L,.5+5/L,3.9,4.7,0,5);[f.box(.5+u/L-.3/L,.5+u/L+.3/L,-1.5,3.9,4,4.6) for u in(-4,4)]
done('w51155764','Отель «Достык»',*C,also=['p1012','m60b2f93c87b8'])
# ==================== ЖК «Алма-Ата»: две башни с зелёными куполами, уступчатые корпуса, двор на стилобате
C=(4584.,3415.)
S=solid(max(pp(U([fp('p%d'%k) for k in(598,599,600,601,602,603,605,606,608)]+[fp('w1456298747')]).buffer(.4,join_style=2).buffer(-.4,join_style=2)),key=lambda q:q.area));lo=low(C,S);glazing(S.buffer(-.8,join_style=2),lo,8.6);flat(S,9)
for a,b in edges(S.simplify(.3)):
    if math.dist(a,b)<4:wall(a,b,lo,9);continue
    bays(a,b,lo,9,2,4.6,[(.76,.2,.86,.6)])
belt(S.simplify(.3),8.5,.6,.4)
def house(p,H,seed,cham=0.):   # жилой корпус: эркеры через ось, пояса, уступ наверху
    G=9.;p=orient(p.simplify(.3));n=max(1,round((H-3-G)/3.2));fl=(H-3-G)/n;glazing(p.buffer(-.7,join_style=2),G,H-3)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,G,H-3)
        if L<2.4:wall(a,b,G,H-3);continue
        bays(a,b,G,H-3,n,3.8,[(.5,.26,.82,.4),(.74,.3,.95,.6)]);m=max(1,round(L/3.8))
        for k in range(m):
            if int(abs(k-(m-1)/2))%2:   # балконы
                u0,u1=(k+.12)/m,(k+.88)/m;[f.box(u0,u1,G+r*fl-.1,G+r*fl+.95,0,1.) for r in range(n)]
    belt(p,H-3,.5,.7);flat(p,H-2.6);q=orient(p.buffer(-2.4,join_style=2));side(q,H-2.6,H)
    for a,b in edges(q):
        if math.dist(a,b)>5:Face(a,b,H-2.6,H).mull(3.8,.5,0,.5)
    belt(q,H-.4,.4,.5);roof(q,H,.6,.35);boxes(q,H,seed,2)
for i,h in(('p599',45),('p600',45),('p601',39),('p602',39),('p603',24)):house(fp(i),h,int(i[1:]))
for sq,cr in(('p598','p596'),('w1456298747','p597')):
    p=solid(fp(sq));p=orient(p.buffer(-5,join_style=2).buffer(5,cap_style=3,join_style=3));x,y=mid(p);house(p,48,int(cr[1:]));q=orient(Point(x,y).buffer(10.6,5))
    glazed(q,45,51,2.2,2,.2,.35);belt(q,50.6,.7,.7);ball(x,y,51.2,10.6,8.2,36,18,3,9,.2);lathe(x,y,[(1.2,59.2),(1.2,60.4),(0,61.2)],12);beam([x,y,61],[x,y,66],.18)
r=fp('p606');side(solid(r),9,15);roof(solid(r),15,.7,.4);x,y=mid(fp('p604'));ring(x,y,4.4,4.9,15,16.4,24);ball(x,y,16.2,4.5,3.,24,12,2,6,.12)
p=fp('p605');glazed(p,9,14.6,2.4,2,.16,.25);q=ccw(p);hip(q,14.6,2.6,.6)
x,y=mid(fp('p607'));r=math.sqrt(fp('p607').area/math.pi);ring(x,y,r-.2,r+.9,8.9,10.4,56);ball(x,y,10,r-.2,3.6,48,24,6,9,.14)
for u,v in((4566,3411),(4603,3414)):q=ccw(rect(u,v,9,6,-5));side(Polygon(q),9,9.9);hip(q,9.9,1.,.1)
done('p608','ЖК «Алма-Ата»',*C,also=['w1456298747']+['p%d'%k for k in range(596,608)])
