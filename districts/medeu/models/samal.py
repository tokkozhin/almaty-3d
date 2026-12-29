"""Samal Mall: торговый корпус, коричневые реечные порталы, четырёхэтажное стеклянное крыло с треугольным двором и круглой башней.
Контуры — части здания в OSM, кровля — снимки Esri 2025-10-23 и марта 2026; высоты оценены по фотографиям и мартовской тени."""
import zonekit;zonekit.footprints('republic')
from zonetools import *
P=[f'p{k}' for k in range(955,969)]+['r18382491'];m=orient(fp('r18382491').simplify(.4))
W=shapely.union_all([fp(f'p{k}').buffer(.4,join_style=2) for k in(955,956,968)]).buffer(-.4,join_style=2);W=orient(max(pp(W),key=lambda g:g.area).simplify(.6));C=mid(shapely.union_all([m,W]));b=low(C,shapely.union_all([m,W]).convex_hull);H=13.6;T_=15.4
panels(m,C,H,6.,3.4,4.4,.3,31)
# западное крыло: этажи сплошного стекла, пояса и рёбра с переменным шагом
glazing(W.buffer(-.35,join_style=2),b,T_);roof(W,T_,.9,.5);r=np.random.default_rng(8)
for s,t in edges(W):
    f=Face(s,t,b,T_);L=f.L
    if L<1.2:f.box(0,1,b,T_,-.35,0);continue
    [f.box(0,1,z,z+.75,-.35,.1) for z in(3.9,7.6,11.3,14.9-.1)]
    for z0,z1 in((4.65,7.6),(8.35,11.3),(12.05,14.8)):
        n=max(1,round(L/1.5));sh=r.uniform(.2,.8)
        for k in range(n):
            u=(k+sh)/n;h=.07/L;f.box(max(0,u-h),min(1,u+h),z0,z1,-.35,.32 if k%2 else .12)
    n=max(1,round(L/4.5));[f.box(max(0,k/n-.25/L),min(1,k/n+.25/L),b,3.9,-.35,.1) for k in range(n+1)]
# круглая башня на углу
c=tuple(fp('p957').centroid.coords[0]);q=orient(fp('p958').union(fp('p957')).buffer(.2).simplify(.5));q=max(pp(q),key=lambda g:g.area);glass(orient(q),b,11.4,1.6,3.7,.2);roof(q,11.4,.9,.4);lathe(*c,[(9.6,11.4),(9.6,17.6),(8.9,17.6),(8.9,16.6),(5.6,16.6),(5.6,18.6),(0,18.6)],36,False)
for k in range(36):t=2*math.pi*k/36;x,y=c[0]+9.65*math.cos(t),c[1]+9.65*math.sin(t);beam([x,y,11.4],[x,y,17.4],.22)
# реечные порталы с юга и севера: частые вертикальные рейки, высокий проём с витражом
for ids,h,(s,t) in((('p960','p962'),15.6,((4777.,3444.3),(4797.,3446.2))),(('p959','p963'),15.6,((4786.,3541.8),(4766.,3539.)))):
    q=orient(shapely.union_all([fp(i).buffer(.3,join_style=2) for i in ids]).buffer(-.3,join_style=2).simplify(.6));q=orient(max(pp(q),key=lambda g:g.area));ext(q,b,h);ribs(ccw(q.exterior.coords[:-1]),4.4,h+.5,.75,.28,.22)
    f=Face(s,t,b,h);f.box(.3,.7,b,h-3.,0,.75);f.box(.33,.67,b,h-3.6,.75,.8);f.box(.2,.8,3.9,4.3,0,3.2)
for i,h in(('p964',9.),('p965',7.),('p966',7.),('p961',10.),('p967',3.)):q=orient(fp(i));side(q,b,h);roof(q,h,.5,.3);[Face(s,t,b,h).mull(2.4,.14,0,.16) for s,t in edges(q)]
F=Fr((4825,3520),5.4)
for u in range(-44,48,14):
    for v in(-9,3,14):x,y=F(u,v);m.buffer(-3).contains(Point(x,y)) and lathe(x,y,[(.7,H),(.7,H+.9),(1.1,H+1.),(0,H+1.6)],10,False)
for y in(3460,3470,3480,3490):lathe(4800,y,[(.7,H),(.7,H+.9),(1.1,H+1.),(0,H+1.6)],10,False)
vents(m,H,5,3,5);done('r18382491','ТРЦ Samal Mall',*C,also=[i for i in P if i!='r18382491'])
