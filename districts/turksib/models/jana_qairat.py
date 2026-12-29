"""ТК Jana Qairat: двухэтажный кирпичный корпус у дороги, тёмный фриз, крыльца, ворота под аркой, газовая труба вдоль фасада.
Контур OSM продлён на запад по снимку Esri (на нём здание длиннее); высота оценочная по фотографиям."""
import zonekit;zonekit.footprints('medeu-r-6')
from zonetools import *
O=fp('w1328059597');P=[(8608.,12205.2),(8634.4,12193.6),(8639.7,12205.5),(8617.4,12215.3)];p=orient(Polygon(P));C=mid(p);b=low(C,p);H=6.9;zg=max(gz(*q) for q in P)-gz(*C)
S,N=map(np.array,P[:2]);L=math.dist(S,N);f=Face(S,N,b,H)
A=L-3.3;U=[2.4,6.2,10.2,14.2,18.2,22.4]      # оси окон; у восточного края ворота
top=[box(u-.85,zg+4.1,u+.85,zg+5.6) for u in U]+[box(L-4.3,zg+4.1,L-2.3,zg+5.8)];D=[(2.4,2.),(6.2,1.6),(10.2,2.2),(14.2,1.5),(18.2,2.4),(22.4,1.6)]
wall(S,N,b,H,top+[box(u-w/2,zg+.6,u+w/2,zg+3.1) for u,w in D]+[arch(A,b,4.2,zg+3.4-b,0,10)],.3)
for g in top:
    x0,z0,x1,z1=g.bounds;f.box((x0-.1)/L,(x1+.1)/L,z0-.14,z0,0,.2);[f.box((x-.04)/L,(x+.04)/L,z0,z1,-.26,-.14) for x in np.linspace(x0,x1,4)];f.box(x0/L,x1/L,z1-.5,z1-.44,-.26,-.16)
for i,(u,w) in enumerate(D):
    [f.box((x-.05)/L,(x+.05)/L,zg+.6,zg+3.1,-.26,-.12) for x in np.linspace(u-w/2,u+w/2,3)];f.box((u-w/2-.35)/L,(u+w/2+.35)/L,zg+3.25,zg+3.4,0,.9);f.box((u-w/2-.4)/L,(u+w/2+.4)/L,b,zg+.55,0,1.3)
    for k in range(3):f.box((u-w/2-.4)/L,(u+w/2+.4)/L,b,zg+.38-.17*k,1.3+.3*k,1.6+.3*k)
    for s in(-1,1):x=(u+s*(w/2+.35))/L;rail([tuple(f.at(x,0,.1)[:2]),tuple(f.at(x,0,1.25)[:2])],zg+.55,1.,.6)
[f.box((A+x-.05)/L,(A+x+.05)/L,b,zg+3.,-.28,-.15) for x in np.arange(-1.8,1.9,.45)]
f.box(0,1,H-.95,H+.55,0,.45);[f.box((x-.04)/L,(x+.04)/L,H-.95,H+.55,.45,.53) for x in np.arange(.6,L,.6)];f.box(0,1,zg+3.62,zg+3.74,0,.1)
z=zg+3.;beam(f.at(0,z+.5,1.9),f.at(1,z+.5,1.9),.14);[beam(f.at(x/L,b,1.9),f.at(x/L,z+.5,1.9),.09) for x in np.arange(1,L,4.4) if abs(x-A)>2.2]       # газовая труба на стойках
for s,t in list(edges(p)):
    if math.dist(s,S)<.1:continue
    l=math.dist(s,t);m=max(1,round(l/4));wall(s,t,b,H,[box((k+.5)*l/m-.7,zg+4.1,(k+.5)*l/m+.7,zg+5.5) for k in range(m)]+[box((k+.5)*l/m-.6,zg+1.,(k+.5)*l/m+.6,zg+2.4) for k in range(m) if k%2==0],.25)
q=p.buffer(.4,join_style=2);c=ccw(q);n=-f.n;e=[H+.55-.09*float((np.array(a)-S)@n) for a in c];cap(c,e);cap(c,[x-.25 for x in e],False)       # односкатная кровля вглубь участка
for i in range(len(c)):j=(i+1)%len(c);quad([*c[i],e[i]-.25],[*c[j],e[j]-.25],[*c[j],e[j]],[*c[i],e[i]])
for x in np.arange(1.2,L,1.2):a=S+f.d*x;w=11.6;beam([*(a),H+.58],[*(a+n*w),H+.58-.09*w],.07)
done('w1328059597','ТК Jana Qairat',*C)
