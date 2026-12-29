"""ТРК Maxima: белый корпус с пологим сводом поперёк, стеклянный вход, ряды квадратных окон. OSM, снимок Esri 2025-10-23, фотографии; высота оценочная."""
import zonekit;zonekit.footprints('zhetysu-7')
from zonetools import *
p=orient(fp('w50065137').simplify(.4));C=mid(p);b=low(C,p);H=16.6;glazing(p.buffer(-.4,join_style=2),b,H);roof(p,H,.9,.5);F=Fr(C,25.6)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L;m=max(1,round(L/6));front=f.n[1]<-.6
    if L<3:f.box(0,1,b,H,-.4,0);continue
    hs=[box((k+.12)*L/m,.3,(k+.88)*L/m,3.6) for k in range(m) if front or k%4==0]+[box((k+.2)*L/m,z,(k+.8)*L/m,z+2.2) for k in range(m) for z in((6.4,10.6) if front else (10.6,)) if front or k%2]
    wall(s,t,b,H,hs,.38);f.box(0,1,4.3,4.9,0,.9 if front else .3);f.box(0,1,9.2,9.6,0,.3);f.box(0,1,13.8,14.2,0,.3);f.box(0,1,H-.3,H+.9,0,.35)
    if front:   # уступ верхнего пояса и рекламные щиты
        [f.box((k+.1)/m,(k+.9)/m,14.4,H-.4,0,.5) for k in range(m) if k%3!=1]
V=Fr((630.,6987.),115.6);W=88.;n=26;z=lambda a:H+4.6*(1-(2*a/W)**2)      # свод: дуга вдоль длинной стороны, глубина 20 м
for a,c in zip(np.linspace(-W/2,W/2,n+1)[:-1],np.linspace(-W/2,W/2,n+1)[1:]):
    A,B=(lambda u,v,h=None:V(u,v,z(v) if h is None else h)),10.;quad(A(-B,a),A(B,a),A(B,c),A(-B,c));quad(A(-B,a,H),A(-B,a),A(-B,c),A(-B,c,H));quad(A(B,c,H),A(B,c),A(B,a),A(B,a,H))
    [quad(A(s*B-.4,a,z(a)+.35),A(s*B+.4,a,z(a)+.35),A(s*B+.4,c,z(c)+.35),A(s*B-.4,c,z(c)+.35)) for s in(-1,1)]
s,t=np.array([620.,6931.]),np.array([677.,6959.]);d=(t-s)/math.dist(s,t);o=np.array([d[1],-d[0]]);c=(s+t)/2;E=Fr(c,26.2)   # стеклянный входной объём
q=orient(E.box(-8.5,8.5,-3.2,10));glass(q,b,20.4,2.1,2.9,.3);belt(q,20.,.7,.5);roof(q,20.4,.4,.4);r=E.box(-10,10,-9,-3);ext(r,4.4,4.8,True)
for u in(-9,-3,3,9):beam([*E(u,-8.4),b],[*E(u,-8.4),4.5],.35);beam([*E(u,-8.6),4.8],[*E(u*.8,-3.2),8.6],.12)
ext(E.box(-9,6,10,42),H,H+1.5)
for x,y,l in((607,6961,14),(664,6988,14)):hvac(x,y,3,l,2.3,-64,H)
vents(p,H,9,6,25);done('w50065137','ТРК Maxima',*C)
