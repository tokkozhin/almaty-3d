"""Almaty Mall: тёмные ламели верхних этажей в светлой раме, нависающий входной корпус на наклонных опорах. OSM, снимок Esri 2025-10-23, фотографии; высота по стереосъёмке и тени."""
import zonekit;zonekit.footprints('bostandyk-1')
from zonetools import *
p=orient(fp('w250450518').simplify(.5));C=mid(p);b=low(C,p);H=19.9;F=Fr(C,-11.4)
g=orient(shapely.union_all(pp(p.buffer(-3.,join_style=2))));glazing(p.buffer(-.6,join_style=2),b,9.);roof(p,H,1.2,.5);glazing(p.buffer(-.8,join_style=2),9.,H-.1);flat(p.difference(p.buffer(-1.,join_style=2)),9.,False)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L;south=f.n[1]<-.8
    f.box(0,1,8.2,9.6,-.8,.35);f.box(0,1,H-1.6,H+1.2,-.8,.35)
    m=max(1,round(L/ (22 if L>40 else 14)))
    for k in range(m+1):u=min(max(k/m,.9/L),1-.9/L);f.box(u-.9/L,u+.9/L,b,H,-.8,.4)       # светлые пилоны рамы
    if south or L<35:[f.box(0,1,z,z+.42,-.8,-.05) for z in np.arange(10.2,H-1.8,.95)]     # ламели
    else:f.box(0,1,9.6,H-1.6,-.8,0);f.rows((12.,14.4,16.8),.12,0,.1);w=max(1,round(L/7));[f.box(k/w-.07/L,k/w+.07/L,9.6,H-1.6,0,.1) for k in range(1,w)]
    w=max(1,round(L/3.2));[f.box(k/w-.09/L,k/w+.09/L,b,8.2,-.6,-.3) for k in range(1,w)];f.box(0,1,4.,4.6,-.6,.1)
# входной корпус: плита-козырёк и ряд наклонных опор
s,t=(-2728.,639.),(-2684.,647.);f=Face(s,t,b,H);f.box(0,1,7.4,9.6,0,4.2);f.box(0,1,4.2,4.7,0,2.6)
for k in range(7):
    u=(k+.5)/7;q0,q1=f.at(u,b,1.),f.at(u,7.4,3.7);w=f.d*.75
    A=[np.array(q0[:2])-w*.7-f.n*.5,np.array(q0[:2])+w*.7-f.n*.5,np.array(q0[:2])+w*.7+f.n*.5,np.array(q0[:2])-w*.7+f.n*.5];B=[np.array(q1[:2])-w-f.n*.6,np.array(q1[:2])+w-f.n*.6,np.array(q1[:2])+w+f.n*.6,np.array(q1[:2])-w+f.n*.6]
    A,B=([v[::-1] for v in(A,B)] if not Polygon(A).exterior.is_ccw else (A,B));loft(A,B,b,7.4)
for x,y in((-2726,672),(-2700,677)):q=rect(x,y,5.4,20,11);ext(q,H,H+1.5);L=Fr((x,y),101);[beam([*L(u,-2.6),H+1.55],[*L(u,2.6),H+1.55],.16) for u in np.linspace(-9,9,8)]
for v in(-3.,14.):ext(F.box(-64,64,v-.25,v+.25).intersection(p.buffer(-1)),H,H+.5)
for u,v in((-20,-34),(-8,-30),(4,-36),(12,-30),(52,8),(52,14),(-56,-14),(-56,-6),(-30,22),(38,24)):hvac(*F(u,v),2.6,5.5,2.,-11,H)
vents(p,H,6,3,-11);done('w250450518','ТРЦ Almaty Mall',*C)
