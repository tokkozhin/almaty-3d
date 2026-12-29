"""ТРЦ Sanzhar: четыре этажа, светлые панели над тёмным цоколем, выпуклый витраж посередине фасада, расширяющийся парапет, крыльцо. OSM, фотографии; высота оценена по пропорциям фасада."""
import zonekit;zonekit.footprints('alatau-10')
from zonetools import *
p=orient(fp('w837314731').simplify(.3));C=mid(p);b=low(C,p);H=13.4;T_=15.2;z0=1.1
side(p,b,H);c=ccw(p);u=ccw(p.buffer(.7,join_style=2));c1=[min(c,key=lambda q:math.dist(q,a)) for a in u];loft(c1,u,H,T_);q=Polygon(u);flat(q.difference(q.buffer(-.5,join_style=2)),T_);k=ccw(q.buffer(-.5,join_style=2))
for a,e in loop(k):quad([*e,H+.2],[*a,H+.2],[*a,T_],[*e,T_])
flat(Polygon(k),H+.2);belt(p,H-.15,.25,.2);belt(p,z0+3.5,.22,.14);belt(p,z0-.2,.2,.18)
front=max(edges(p),key=lambda e:(e[0][0]+e[1][0])/2+math.dist(*e)*.1)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L;fr=(s,t)==front
    f.rows(np.arange(z0+4.3,H-.3,1.1),.05,0,.05);m=round(L/1.25);[f.box(max(0,i/m-.025/L),min(1,i/m+.025/L),z0,H,0,.05) for i in range(m+1)]
    X=[(2.2,1.7),(5.,1.7),(L-5.,1.7),(L-2.2,1.7)] if fr else [(2.4,1.2),(L-2.4,1.2)]+([(L/2,1.6)] if L>18 else [])
    for x,w in X:   # вертикальные витражи во всю высоту
        f.box((x-w/2-.12)/L,(x+w/2+.12)/L,z0+.3,H-.5,0,.1);f.box((x-w/2)/L,(x+w/2)/L,z0+.4,H-.6,.1,.14)
        for g in(-w/2,0,w/2):f.box((x+g-.05)/L,(x+g+.05)/L,z0+.4,H-.6,.14,.24)
        for z in np.arange(z0+1.6,H-.8,1.2):f.box((x-w/2)/L,(x+w/2)/L,z,z+.07,.14,.22)
    if not fr:continue
    W,n,za,zb=7.6,14,z0+3.6,H-.1;P=lambda i,z,o=0:f.at((L/2-W/2+W*i/n)/L,z,.05+1.35*math.sin(math.pi*i/n)**.8+o)
    for i in range(n):
        quad(P(i,za),P(i+1,za),P(i+1,zb),P(i,zb));A,B=[f.at((L/2-W/2+W*j/n)/L,0,0) for j in(i,i+1)]
        quad([*B[:2],za],P(i+1,za),P(i,za),[*A[:2],za]);quad([*A[:2],zb],P(i,zb),P(i+1,zb),[*B[:2],zb])
        for z in np.linspace(za,zb,8):beam(P(i,z,.04),P(i+1,z,.04),.28 if z in(za,zb) else .09)
    for i in range(0,n+1,2):beam(P(i,za,.05),P(i,zb,.05),.1)
    f.box((L/2-W/2)/L,(L/2+W/2)/L,za-.9,za-.1,0,1.1);f.box((L/2-W/2+.2)/L,(L/2+W/2-.2)/L,z0,za-1.,0,.08);[f.box((x-.05)/L,(x+.05)/L,z0,za-1.,.08,.2) for x in np.linspace(L/2-W/2+.3,L/2+W/2-.3,7)]
    f.box((L/2-4.6)/L,(L/2+4.6)/L,b,z0,0,2.4)       # крыльцо и ступени
    for j in range(6):f.box((L/2-4.6)/L,(L/2+4.6)/L,b,z0-.18*(j+1),2.4+.34*j,2.4+.34*(j+1))
    for x in(L/2-4.5,L/2+4.5):rail([tuple(f.at(x/L,0,.1)[:2]),tuple(f.at(x/L,0,2.3)[:2])],z0,1.,.8)
    x=f.at(.5,0,1.)[:2];d=f.d;V=lambda a,z,o=.75:[*(np.array(f.at(.5,0,o)[:2])+d*a),z]
    a=np.linspace(0,2*np.pi,21);[beam(V(1.*math.cos(i),T_+.95+math.sin(i)),V(1.*math.cos(j),T_+.95+math.sin(j)),.24) for i,j in zip(a[:-1],a[1:])];beam(V(-.6,T_+.5),V(.6,T_+1.4),.3)
    [f.box((x-.75)/L,(x+.75)/L,z,z+1.3,.05,.22) for x in(L/2-5.1+1.,) for z in()]
F=Fr(C,8.5);[hvac(*F(a,v),2.,3.6,1.8,8,H+.2) for a,v in((-3,6),(-2,-6))];ext(F.box(0,3.6,-1.8,1.8),H+.2,H+2.7);belt(orient(F.box(0,3.6,-1.8,1.8)),H+2.5,.25,.25)
done('w837314731','ТРЦ Sanzhar',*C)
