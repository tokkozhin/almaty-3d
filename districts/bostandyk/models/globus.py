"""Globus: торговый корпус у круглой башни — арочные витрины, каменные пояса, входной портал с аркой. OSM, снимок Esri 2025-10-23, фотографии; высота по смещению крыши на снимке."""
import zonekit;zonekit.footprints('almaly-4')
from zonetools import *
p=orient(fp('w334783321').simplify(.5));C=mid(p);b=low(C,p);H=13.4;roof(p,H,1.3,.5)
for s,t in edges(p):
    L=math.dist(s,t);f=Face(s,t,b,H)
    if L<5:wall(s,t,b,H)
    else:
        m=max(1,round(L/6.4));st=L/m;wall(s,t,b,H,[arch((k+.5)*st,.3,st*.66,7.4,.02,8) for k in range(m)]+[box((k+j)*st-.8,9.4,(k+j)*st+.8,11.6) for k in range(m) for j in(.3,.7)],.6)
        for k in range(m+1):u=min(max(k/m,.5/L),1-.5/L);f.box(u-.5/L,u+.5/L,b,8.4,0,.45);f.box(u-.35/L,u+.35/L,9.1,H,0,.25)
        [f.box((k+.5)/m-.35/L,(k+.5)/m+.35/L,7.2,8.4,0,.4) for k in range(m)]
    f.box(0,1,8.4,9.1,0,.75);f.box(0,1,H-.7,H-.2,0,.6);f.box(0,1,H-.2,H+.2,0,.9)
F=Fr((1085.,4281.6),5.5)      # портал: арка в раме, карниз и аттик
W=box(-9.5,b,9.5,16.2).difference(arch(0,b,10.5,12.4-b,.02,14));slabz(W,F,-4.5,1.);flat(F.box(-9.5,9.5,-4.5,8),16.2);ext(F.box(-9.5,9.5,1,8),H,16.2)
q=F.box(-10.3,10.3,-5.3,8.4);ext(q,15.4,16.2,True);ext(F.box(-10.8,10.8,-5.8,8.6),16.2,16.7,True);ext(F.box(-8,8,-3.6,7),16.7,18.)
for s in(-1,1):
    ext(F.box(s*7.4-1.5,s*7.4+1.5,-5.2,-4.4),b,1.2);ext(F.box(s*7.4-1.1,s*7.4+1.1,-4.95,-4.4),1.2,11.6);ext(F.box(s*7.4-1.6,s*7.4+1.6,-5.3,-4.4),11.6,12.5,True)
f=Face(F(-5.2,.6),F(5.2,.6),b,12);f.pane();f.mull(1.75,.16,0,.2);f.rows((3.2,5.8,8.4),.2,0,.2)
x,y=1127.,4309.;p.contains(Point(x,y)) and lathe(x,y,[(6,H),(6,H+.8)]+[(5.7*math.cos(a),H+.8+3.2*math.sin(a)) for a in np.linspace(0,math.pi/2,7)],24)
for x,y in((1065,4304),):q=rect(x,y,8,6,5);ext(q,H,H+1.);T([[(*a,H+1.),(*c,H+1.),(x,y,H+3.2)] for a,c in loop(ccw(q.exterior.coords[:-1]))])
for x,y in((1066,4287),(1104,4290),(1117,4291),(1045,4306)):ext(rect(x,y,5.5,4,5),H,H+2.4)
done('w334783321','ТРЦ Globus',*C)
