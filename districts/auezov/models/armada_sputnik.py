"""ТК Armada и Sputnik Mall. Контуры — OSM, кровля — снимок Esri 2025-10-23, фасады по фотографиям; высоты оценочные."""
import zonekit;zonekit.footprints('auezov-1')
from zonetools import *
def strip(p,C,H,zg,step=2.4):   # длинный корпус: лента витрин понизу, над ней горизонтальные металлические панели
    b=low(C,p);glazing(p.buffer(-.7,join_style=2),b,zg);side(p,zg,H);flat(p.difference(p.buffer(-.75,join_style=2)),zg,False);roof(p,H,.8,.5);glazing(p.buffer(-.2,join_style=2),b,-.4 if b<-.4 else b+.1)
    for s,t in edges(p):
        f=Face(s,t,b,H);f.mull(step,.16,-.7,-.45) if 0 else None;L=f.L;m=max(1,round(L/step))
        for k in range(m+1):u=min(max(k/m,.1/L),1-.1/L);f.box(u-.09/L,u+.09/L,b,zg,-.7,-.42)
        f.rows(np.arange(zg+.9,H,.9),.1,0,.12);f.box(0,1,zg,zg+.3,0,.35)
    return b
def gate(F,u,v,s,w,h,b,o=5.):   # гранитный портал: рама, утопленные двери; s — сторона наружу
    B=lambda u0,u1,a,c:F.box(u0,u1,*sorted((v+s*a,v+s*c)))
    ext(B(u-w/2,u-w/2+1.8,-1,o),b,h);ext(B(u+w/2-1.8,u+w/2,-1,o),b,h);ext(B(u-w/2,u+w/2,-1,o),h-1.7,h,True);q=orient(B(u-w/2+1.8,u+w/2-1.8,-.9,.3));glass(q,b,h-1.7,1.6,2.6,.12)
p=orient(fp('w48207800'));C=mid(p);F=Fr(C,17.95);H=8.4;b=strip(p,C,H,3.7);U,V=178.6,108.
for u in(-130,-65,0,65,130):gate(F,u,-V,-1,15,6.2,b);gate(F,u,V,1,13,6.,b)
G=Fr(C,107.95);[gate(G,u,-U,-1,14,6.2,b) for u in(-55,45)];[gate(G,u,U,1,14,6.2,b) for u in(-55,45)]
for u,v in((-U,-V),(U,-V),(U,V),(-U,V)):q=orient(F.box(*sorted((u-math.copysign(20,u),u+math.copysign(.5,u))),*sorted((v-math.copysign(16,v),v+math.copysign(.5,v)))));glass(q,b,5.6,2.,2.8,.2);belt(q,5.4,.5,.5)   # стеклянные углы
for u in(-119,-59.5,0,59.5,119):ext(F.box(u-.4,u+.4,-V+1,V-1),H,H+.45)
ext(F.box(-U+1,U-1,-.4,.4),H,H+.45)
for u in np.arange(-160,165,29.):
    for v in np.arange(-92,96,23.):x,y=F(u,v);ext(rect(x,y,2.2,2.2,18),H,H+.9);ext(rect(x,y,1.6,1.6,18),H+.9,H+1.2)
vents(p,H,14,5,18);done('w48207800','ТК Armada',*C)
# ==================== Sputnik Mall: каменный низ, металлический верх, стеклянный цилиндр, овальный фонарь-«корабль»
p=orient(fp('r3071377').simplify(.6));C=mid(p);H=15.;b=low(C,p);side(p,b,H);roof(p,H,1.1,.5)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L
    if L<4:continue
    m=max(1,round(L/6));f.box(0,1,7.4,7.9,0,.4);f.rows((9.7,11.5,13.3),.14,0,.16);[f.box(k/m-.07/L,k/m+.07/L,7.9,H,0,.14) for k in range(1,m)];[f.box(k/m-.3/L,k/m+.3/L,b,7.4,0,.35) for k in range(1,m)]
    for k in range(m):f.box((k+.14)/m,(k+.86)/m,.4,3.4,0,.14);f.box((k+.2)/m,(k+.8)/m,4.7,6.7,0,.2) if k%3 else 0
W,E=np.array([-4097.,1269.]),np.array([-4041.,1101.]);f=Face(W,E,b,H);n=round(f.L/7)    # козырёк вдоль улицы на кронштейнах
f.box(.22,.97,4.2,4.4,0,3.6)
for k in range(n+1):
    u=k/n
    if .22<=u<=.97:beam(f.at(u,4.3,3.5),f.at(u,7.2,.1),.16);f.box(u-.12/f.L,u+.12/f.L,b,4.2,3.1,3.35)
c=(-4064.,1182.);lathe(*c,[(5.6,b),(5.6,19.5),(0,19.5)],28,False)
for k in range(28):t=2*math.pi*k/28;beam([c[0]+5.65*math.cos(t),c[1]+5.65*math.sin(t),b],[c[0]+5.65*math.cos(t),c[1]+5.65*math.sin(t),20.6],.16)
for z in np.arange(2.2,20,2.2):lathe(*c,[(5.6,z-.1),(5.78,z-.1),(5.78,z+.1),(5.6,z+.1)],28,False)
F=Fr((-4037,1176),-73);el=lambda a,d,n=40:[F(a*math.cos(t),d*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
R=[(28.5,11.2,H),(28.5,11.2,H+1.6),(24,9,H+3.1),(15,5.6,H+4.1),(6,2.2,H+4.5)]
for(a0,d0,z0),(a1,d1,z1) in zip(R[:-1],R[1:]):loft(el(a0,d0),el(a1,d1),z0,z1)
flat(Polygon(el(6,2.2)),H+4.5);belt(Polygon(el(28.5,11.2)),H+1.3,.35,.5)
for u in np.linspace(-20,20,6):[ext(F.box(u-1.,u+1.,v-.8,v+.8),H+2.6,H+4.8) for v in np.arange(-3.8,4.2,1.9)]
q=orient(rect(-4040.5,1114.5,14,25,18.5).intersection(p.buffer(1.2,join_style=2)));glass(q,b,17.,2.,3.4,.25);roof(q,17.,.4,.3)
q=orient(rect(-4013,1181,11,12,18.5));glass(q,b,17,2.,3.4,.2);roof(q,17.,.4,.3)
F=Fr((-4041,1191),-71.6);[ext(F.box(u-.3,u+.3,-30,30).intersection(p.buffer(-1)),H,H+.9) for u in(-26,-10,52)];[hvac(*F(u,v),2.6,7,2.2,18,H) for u,v in((-20,8),(-20,14),(-16,-10),(-13,-6),(60,14),(62,6),(45,20))];vents(p,H,9,4,18)
done('r3071377','ТРЦ Sputnik Mall',*C)
