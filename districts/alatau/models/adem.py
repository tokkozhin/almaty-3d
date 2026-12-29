"""Торговые центры «Адем»: 1 — тёмный металл и наклонные порталы, 2 — пятиярусный корпус с арками и стеклянными пирамидами, 3 — красная кровля с продольным фонарём.
OSM, снимок Esri 2025-10-23, фотографии; высоты оценочные."""
import zonekit;zonekit.footprints('alatau-14')
from zonetools import *
def dark(p,C,H,gl,big):   # витраж понизу, сверху металл с горизонтальными швами; на длинных фасадах скошенные порталы
    b=low(C,p);glazing(p.buffer(-.5,join_style=2),b,gl);flat(p.difference(p.buffer(-.6,join_style=2)),gl,False);side(p,gl,H);roof(p,H,.8,.5)
    for s,t in edges(p):
        f=Face(s,t,b,H);L=f.L;m=max(1,round(L/3.2));[f.box(max(0,k/m-.08/L),min(1,k/m+.08/L),b,gl,-.5,-.2) for k in range(m+1)];f.rows(np.arange(gl+1.1,H-.2,1.1),.12,0,.12);f.box(0,1,gl,gl+.35,0,.3)
        if L<60:continue
        n=max(1,round(L/big))
        for k in range(n):
            u=(k+.5)*L/n;q=Polygon([(u-15,b),(u-9,H+3.4),(u+11,H+3.4),(u+15,b),(u+12.6,b),(u+9.4,H+1.4),(u-7.4,H+1.4),(u-12.6,b)])
            G=lambda x,v,z,f=f,L=L:f.at(x/L,z,-v);slabz(q,G,-3.,1.) if 0 else None
            for g in pp(q):
                g=orient(g);R=np.array(g.exterior.coords);t3=cut(g);T(np.array([[f.at(x/L,z,3.) for x,z in w] for w in t3]));T(np.array([[f.at(x/L,z,0.) for x,z in w[::-1]] for w in t3]))
                for i,j in zip(R[:-1],R[1:]):quad(f.at(i[0]/L,i[1],3.),f.at(i[0]/L,i[1],0.),f.at(j[0]/L,j[1],0.),f.at(j[0]/L,j[1],3.))
            f.box((u-11)/L,(u+11)/L,gl,H+1.,.1,.5);[f.box((u+x)/L-.07/L,(u+x)/L+.07/L,b,H+.6,.1,.75) for x in np.arange(-8,9.5,2.4)]
    return b
M=lambda x,y:(-395+(x-1200)*.367,8490-(y-600)*.367)
p=orient(fp('w127625261').simplify(.6));C=mid(p);H=12.9;dark(p,C,H,5.,95)
for x,y,w,l in((1497,620,8,16),(1515,682,15,11),(1483,743,8,22),(1469,848,8,22),(1436,910,15,12),(1455,978,8,22),(1437,1120,8,32),(1372,1140,15,12)):q=rect(*M(x,y),w,l,-6.5);p.contains(q) and(ext(q,H,H+1.6),belt(q,H+1.3,.35,.25),ext(q.buffer(-1.2,join_style=2),H+1.6,H+2.1))
F=Fr(C,83.5);[[ext(g,H,H+.3) for g in pp(F.box(u-.3,u+.3,-60,60).intersection(p.buffer(-1)))] for u in range(-105,120,21)]
vents(p,H,12,6,83);done('w127625261','ТЦ «Адем»',*C)
# «Адем 2»
p=orient(fp('w127625262').simplify(.6));C=mid(p);b=low(C,p);H=18.6;glazing(p.buffer(-.5,join_style=2),b,H);roof(p,H,1.,.5)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L;m=max(1,round(L/6));wall(s,t,b,H,[box((k+.1)*L/m,.3,(k+.9)*L/m,3.8) for k in range(m)]+[box((k+.12)*L/m,z,(k+.88)*L/m,z+1.7) for k in range(m) for z in(5.8,9.1,12.4)],.45)
    [f.box(0,1,z,z+.7,0,.45) for z in(4.3,7.9,11.2,14.5)];[f.box(max(0,k/m-.3/L),min(1,k/m+.3/L),b,H,0,.3) for k in range(m+1)]
    A=[(L*x,14.9+5.4*math.sin(math.pi*x)**.8) for x in np.linspace(0,1,25)]       # пологий арочный фронтон
    for a,q in zip(A[:-1],A[1:]):
        P=lambda x,z,o:f.at(x/L,z,o);quad(P(a[0],14.5,.7),P(q[0],14.5,.7),P(*q,.7),P(*a,.7));quad(P(*a,.7),P(*q,.7),P(*q,-.6),P(*a,-.6));quad(P(q[0],14.5,-.6),P(a[0],14.5,-.6),P(*a,-.6),P(*q,-.6))
        beam(P(a[0],a[1]-1.5,.75),P(q[0],q[1]-1.5,.75),.4)
    for x in np.linspace(.3,.7,9)[1:-1]:f.box(x-.12/L,x+.12/L,b,14.5,.3,.7)
    f.box(.36,.64,4.,4.4,0,4.);[beam(f.at(u,b,3.7),f.at(u,4.,3.7),.35) for u in(.37,.5,.63)]
for x,y in((-296,8583),(-253,8577),(-301,8545),(-257,8540)):
    q=rect(x,y,13,13,-6.5);ext(q,H,H+.9);e=ccw(q.exterior.coords[:-1]);T([[(*a,H+.9),(*c,H+.9),(x,y,H+5.6)] for a,c in loop(e)]);[beam([*a,H+1.],[x,y,H+5.7],.25) for a in e]
vents(p,H,4,5,-6);done('w127625262','ТЦ «Адем 2»',*C)
# «Адем 3»
p=orient(fp('w127625263').simplify(.6));C=mid(p);H=13.2;dark(p,C,H,4.6,110)
q=orient(Polygon([(-294,8626),(-287,8625),(-270,8830),(-276,8831)]));q=orient(affinity.translate(q,0,2).intersection(p.buffer(-1.5)));e=ccw(q.exterior.coords[:-1]);ext(q,H,H+1.2);L=Fr(q.centroid.coords[0],85);[ext(g,H+1.2,H+1.7) for g in pp(L.box(-110,110,-1.6,1.6).intersection(q))];[ext(g,H+1.2,H+1.5) for u in np.arange(-96,98,6.) for g in pp(L.box(u-.2,u+.2,-6,6).intersection(q))]
for x,y,w,l in((-253,8755,9,9),(-250,8728,9,11)):q=rect(x,y,w,l,-5);p.contains(q) and(ext(q,H,H+3.),belt(q,H+2.6,.4,.3))
ext(rect(-272,8604,7,12,-6),b if False else 6.,10.,True)      # переход ко второму корпусу
vents(p,H,9,8,85);done('w127625263','ТЦ «Адем 3»',*C)
