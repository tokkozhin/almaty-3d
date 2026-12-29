"""ГУМ: Г-образный корпус, арочные витрины, пилястры, мансарда с люкарнами, три стеклянных свода над входом. OSM, снимок Esri 2025-10-23, фотографии; высота оценочная."""
import zonekit;zonekit.footprints('old-center')
from zonetools import *
p=orient(fp('w50651504').simplify(.5));C=mid(p);b=low(C,p);E_=13.4;F=Fr(C,4.8)
glazing(p.buffer(-.5,join_style=2),b,E_);flat(p,E_)
for s,t in edges(p):
    L=math.dist(s,t);f=Face(s,t,b,E_)
    if L<4:wall(s,t,b,E_);continue
    m=max(1,round(L/5.4));st=L/m
    wall(s,t,b,E_,[arch((k+.5)*st,.5,st*.62,4.9,.02,8) for k in range(m)]+[box((k+j)*st-.72,z,(k+j)*st+.72,z+2.1) for k in range(m) for j in(.28,.72) for z in(6.6,10.)],.45)
    for k in range(m+1):u=min(max(k/m,.4/L),1-.4/L);f.box(u-.4/L,u+.4/L,b,5.7,0,.4);f.box(u-.32/L,u+.32/L,6.1,12.6,0,.28)
    f.box(0,1,5.5,6.1,0,.5);f.box(0,1,9.1,9.4,0,.2);f.box(0,1,12.6,13.,0,.45);f.box(0,1,13.,E_+.15,0,.85)
N=orient(Polygon([(4472,7300),(4474.2,7276.4),(4581.4,7284.8),(4579,7309)]))       # мансарда северного крыла
u0,u1=ccw(N.buffer(.3,join_style=2).exterior.coords[:-1]),ccw(N.buffer(-2.6,join_style=2).exterior.coords[:-1]);u2=ccw(N.buffer(-9.5,join_style=2).exterior.coords[:-1])
loft(u0,u1,E_+.15,17.6);loft(u1,u2,17.6,19.4);flat(Polygon(u2),19.4)
for s,t in loop(u0):
    L=math.dist(s,t);f=Face(s,t,E_,18);m=max(1,round(L/5.4))
    for k in range(m):
        u=(k+.5)/m;h=1./L;f.box(u-h,u+h,E_+.4,16.4,-2.6,-.25);f.box(u-h*.68,u+h*.68,E_+.8,15.9,-.25,-.18);A,B,D=f.at(u-h*1.2,16.4,-.05),f.at(u+h*1.2,16.4,-.05),f.at(u,17.3,-.05);a,q,d=f.at(u-h*1.2,16.4,-2.9),f.at(u+h*1.2,16.4,-2.9),f.at(u,17.3,-2.9);T([[A,B,D]]);quad(B,q,d,D);quad(a,A,D,d)   # люкарны
e=[(4563.6,7282),(4566,7242.5),(4583.6,7244),(4581.4,7284)];e=ccw(e);q=orient(Polygon(e).buffer(-.5,join_style=2));ext(q,E_,15.);k=ccw(q.exterior.coords[:-1]);ext(q.buffer(-3.5,join_style=2),15.,16.)      # восточное крыло
# вход: три свода на ажурных колоннах
s,t=np.array([4579.,7309.]),np.array([4472.,7300.]);d=(t-s)/math.dist(s,t);o=np.array([d[1],-d[0]]);c0=(s+t)/2
for i in(-1,0,1):
    c1=c0+d*i*7.6;P=lambda a,v,r=3.7:[*(c1+d*r*math.cos(a)+o*v),4.6+r*1.05*math.sin(a)];A=np.linspace(0,math.pi,13)
    for a,z in zip(A[:-1],A[1:]):quad(P(a,0),P(a,5.6),P(z,5.6),P(z,0));quad(P(z,0,3.6),P(z,5.6,3.6),P(a,5.6,3.6),P(a,0,3.6))
    for v in(.2,2.9,5.6):[beam(P(a,v,3.75),P(z,v,3.75),.18) for a,z in zip(A[:-1],A[1:])]
    for r in(2.4,1.2):[beam(P(a,5.6,r),P(z,5.6,r),.09) for a,z in zip(A[:-1],A[1:])]
    [beam(P(a,5.6,.2),P(a,5.6),.08) for a in A[1:-1:2]]
for i in(-1.5,-.5,.5,1.5):x,y=c0+d*i*7.6+o*5.5;lathe(x,y,[(.32,b),(.32,.6),(.16,.8),(.16,4.3),(.3,4.6)],10,False)
done('w50651504','ГУМ',*C)
