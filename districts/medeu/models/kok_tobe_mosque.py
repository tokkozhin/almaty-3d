"""Мечеть Аль-Хамид у подъёма на Кок-Тобе: контур OSM, положение куполов и минарета по снимку Esri, ярусы и высоты — по фотографиям."""
import zonekit;zonekit.footprints('kok-tobe-hill')
from districts.kits.kok_tobe_hill import *
p=FP['w249965023'][0];X=Ax(*np.mean(p[:4],0),math.degrees(math.atan2(p[0][1]-p[1][1],p[0][0]-p[1][0])));C=X.c;l,w,H=13.9,8.7,10.6
def cres(x,y,z,s):lathe(x,y,[(.1*s,z-.3*s),(.26*s,z),(.08*s,z+.3*s),(.17*s,z+.55*s),(.05*s,z+.8*s),(.04*s,z+1.3*s)],10);path3([(x+X.v[0]*.32*s*math.sin(t),y+X.v[1]*.32*s*math.sin(t),z+1.6*s-.32*s*math.cos(t)) for t in np.linspace(-2.4,2.4,10)],.09*s)
b=X.r(-l,-w,l,w);ext(b.buffer(.5,join_style=2),-6,.5)
for a,c in edges(b):
    L=math.dist(a,c);m=5 if L>20 else 3;st=L/m;q=[arch((k+.5)*st,3.9,1.5,4.3,.35) for k in range(m)]
    if L<20 and Point(*X(-l,0)).distance(Point(*((A2(a)+A2(c))/2)))<1:q=[q[0],q[2]]   # в середине западной стены — михраб
    wall(a,c,-6,H,q+[box((k+.5)*st-.6,.9,(k+.5)*st+.6,2.3) for k in range(m)],.45)
    for g in q:pan(a,c,g.buffer(.45,join_style=2).difference(g.buffer(.05)),0,.18);u=(g.bounds[0]+g.bounds[2])/2;pan(a,c,box(u-.05,3.9,u+.05,8),-.45,-.3);pan(a,c,box(u-.75,5.8,u+.75,5.9),-.45,-.3)
    for k in range(m+1):u=min(max(k*st,.45),L-.45);pan(a,c,box(u-.45,-3,u+.45,H-1.),0,.3);pan(a,c,box(u-.6,H-1.7,u+.6,H-1.),0,.42)
for z,h,o in((2.9,.3,.35),(H-1.,.35,.45),(H-.4,.4,.75)):belt(b,z,h,o)
roof(b,H,1.1);belt(b,H+.9,.3,.25)
x,y=X(-l,0);lathe(x,y,[(2.5,-6),(2.5,6.6),(2.8,6.7),(2.8,7.1),(2.4,7.2)],32);lathe(x,y,[(2.3,7.1),(2.05,8.),(1.3,8.8),(0,9.2)],32);[path3([(x+r*math.cos(t),y+r*math.sin(t),z) for r,z in((2.35,7.1),(2.1,8.),(1.35,8.85))],.12) for t in np.arange(12)*np.pi/6]   # михраб со стеклянным полукуполом
x,y=X(-3.2,.2);z=H;lathe(x,y,[(4.9,z),(4.9,z+.7),(4.3,z+.8)],40);k=16
for i in range(k):   # барабан с арочными окнами
    t0,t1=[2*np.pi*j/k for j in(i,i+1)];a,c=[(x+4.1*math.cos(t),y+4.1*math.sin(t)) for t in(t0,t1)];L=math.dist(a,c);wall(a,c,z+.6,z+2.7,[arch(L/2,z+.9,.8,1.5,.1)],.25)
lathe(x,y,[(4.1,z+2.6),(4.55,z+2.7),(4.55,z+3.),(4.1,z+3.1)],40);lathe(x,y,dome(4.15,4.6,z+3.05,.5),40);cres(x,y,z+7.8,1.2)
for u in(-11.1,11.1):
    for v in(-6.2,6.2):q=X(u,v);lathe(*q,[(1.7,H),(1.7,H+1.3),(1.95,H+1.4),(1.95,H+1.65),(1.6,H+1.7)],8,False);lathe(*q,dome(1.62,1.9,H+1.65,.5,10),24);cres(*q,H+3.6,.6)
# крыльцо с лестницей с северной стороны и минарет
for i in range(9):ext(X.r(6.2,w,10.6,w+1.6+i*.38),-6,2.9-i*.32)
ext(X.r(5.8,w,11.,w+2.4),6.6,7.1,True);[lathe(*X(u,w+2.),[(.26,2.6),(.22,6.6)],12) for u in(6.2,10.6)];pan(X(l,w),X(-l,w),box(l-9.6,2.95,l-7.2,5.9),.02,.14)
x,y=6538.5,2334.7;m=lambda *q:lathe(x,y,q,16);m((2.,-5),(2.,3.2),(2.2,3.3),(2.2,3.7),(1.5,3.9));m((1.35,3.8),(1.2,11.6),(1.3,11.8),(1.95,12.5),(1.95,12.8),(1.,12.8));rail([(x+1.8*math.cos(t),y+1.8*math.sin(t)) for t in np.arange(10)*np.pi/5],12.8,.9,.9,True)
m((.95,12.8),(.95,13.2));[beam([x+.85*math.cos(t),y+.85*math.sin(t),13.1],[x+.85*math.cos(t),y+.85*math.sin(t),15.],.22) for t in np.arange(8)*np.pi/4];m((.5,13),(.5,15));m((.9,14.9),(1.25,15.),(1.25,15.3),(1.,15.4));lathe(x,y,dome(1.02,1.8,15.35,.6,10),20);cres(x,y,17.2,.6)
done('w249965023','Мечеть Аль-Хамид',*C)
