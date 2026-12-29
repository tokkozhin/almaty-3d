import zonekit;zonekit.footprints((1440,1400,2420,2740))
from zonetools import *
from zone_signs import sign,on
# Главный ботанический сад: три входных павильона, оранжерея на реконструкции, теплицы, перголы, амфитеатр, японский сад, курган. Источники — botanic_garden.sources.json
def B(F,u0,u1,v0,v1,z0,z1):ext(F.box(u0,u1,v0,v1),z0,z1,True)
def pole(x,y,z0,z1,r=.09,n=8):lathe(x,y,[(r,z0),(r,z1)],n)
def strip(P,w,z0,z1):   # стенка вдоль ломаной
    ext(LineString(P).buffer(w/2,cap_style=2,join_style=2),z0,z1)
def tree(F,u,z,s,v=-.04):   # знак сада: крона из кружков на стволе
    for a,b,r in[(0,1.5,.34),(-.42,1.3,.27),(.42,1.3,.27),(-.26,1.78,.25),(.26,1.78,.25),(0,2.05,.22),(-.6,1.62,.17),(.6,1.62,.17)]:
        slabz(Point(u+a*s,z+b*s).buffer(r*s,6),F,v,0)
    slabz(box(u-.05*s,z+.3*s,u+.05*s,z+1.4*s),F,v,0)

# ---------- северный павильон: длинный стеклянный дом под белым козырьком, западная часть — открытый навес с ламелями
F=Fr((1718.5,2701.7),5.5);C=(1734,2711);zc=gz(*C);L,W,H=28.,16.7,4.7
ext(F.box(-.2,L,-.2,W+.2),-1.6,.22)
for k in range(3):B(F,.5,L-1,W+.2+k*.45,W+.65+k*.45,-1.6,.1-k*.17)          # ступени к Тимирязева
g=orient(F.box(8,L-1.3,1.6,W-1.7));glazing(g,.22,H-.85,SHOP)
for a,b in edges(g):f=Face(a,b,.22,H-.85);f.mull(1.55,.09,0,.12);f.rows([.24,2.75],.09,0,.1)
with made(TIMBER):ext(F.box(12,17,6,10),.22,H-.8);flat(F.box(7.6,L-.3,.3,W-.3),H-.86,False)
with made(WHITE):
    for u in np.arange(.6,L,3.9):
        for v in(.55,W-.55):pole(*F(u,v),.2,H-.8,.11,10)
    for v in(5.8,11):pole(*F(.6,v),.2,H-.8,.11,10)
    rim=F.box(0,L,0,W).difference(F.box(.35,7.6,.35,W-.35));side(rim,H-.85,H);flat(rim,H);flat(F.box(0,L,0,W).difference(F.box(.3,L-.3,.3,W-.3)),H-.85,False)
    for u in np.arange(.75,7.5,.42):B(F,u,u+.09,.35,W-.35,H-.7,H-.15)
flat(F.box(7.9,L-.3,.3,W-.3),H+.03)
with made(WHITE):ext(F.box(L,L+4.4,2.8,9.8),-1.6,H-.7)
with made(PANE):B(F,L+4.4,L+4.46,4,6,.2,2.4)
hvac(*F(20,6),2.2,4.2,1.1,5.5,H);hvac(*F(24,11),2,3,1.,5.5,H)
for x,y in((1750.5,2724.2),(1712.6,2721.5)):                                   # стелы с деревом
    z=gz(x,y)-zc;G=Fr((x,y),185.5)
    with made(CONCRETE):B(G,-.75,.75,0,.5,z-.8,z+5.2)
    with made(GRAPHITE):tree(G,0,z+2.4,.85)
    sign(on(G(-.75,0),G(.75,0)),'БАС БОТАНИКАЛЫҚ БАҚ',.75,z+1.75,.105,'bold',GRAPHITE,.03,.01,True)
sign(on(F(L-1,W),F(8,W)),'БАС БОТАНИКАЛЫҚ БАҚ',4.,H-.62,.36,'bold',GRAPHITE,.04,.02)
done('w1185775723','Ботанический сад: северный вход',*C)

# ---------- западный вход: белая плита, белый кирпичный цилиндр, рыжий кирпичный коридор
C=(1486,1970);zc=gz(*C)
R=box(1482.5,1960.5,1494.5,1981.5);H=3.9
ext(R.buffer(-.2),-1.4,.12)
with made(WHITE):ext(R,H,H+.55,True)
g=orient(box(1484.3,1965.4,1492.6,1977.8));glazing(g,.12,H,SHOP)
for a,b in edges(g):f=Face(a,b,.12,H);f.mull(1.6,.09,0,.12);f.rows([2.7],.08,0,.1)
with made(WHITE):
    for y in np.arange(1961.3,1981,3.9):
        for x in(1483.1,1493.9):pole(x,y,.1,H,.1,10)
    ext(box(1481.5,1972.7,1488.5,1975.5),H+.55,H+1.5)
    x,y,r,n=1490,1981.5,3.8,28;a=np.linspace(0,2*np.pi,n,endpoint=False);P=[(x+r*math.cos(t),y+r*math.sin(t)) for t in a];Z=[6.9-1.3*math.sin(t) for t in a]
    for i in range(n):j=(i+1)%n;quad((*P[i],-1.4),(*P[j],-1.4),(*P[j],Z[j]),(*P[i],Z[i]))
    cap(P,Z)
with made(PLASTER):
    for z in np.arange(.4,5.4,.42):lathe(x,y,[(r+.03,z),(r+.03,z+.05)],28)
with made(TERRACOTTA):
    for P in([(1461.6,1961.2),(1470.5,1961.3),(1471.5,1959.3),(1472.6,1959),(1474.4,1960.2),(1474.6,1961.3),(1484.3,1961.3)],[(1461.5,1962.6),(1460.6,1964),(1476.9,1964),(1477.1,1965),(1478.7,1965.9),(1479.7,1965.7),(1480.5,1964),(1484.3,1964)]):
        strip(P,.4,-1.4,3.1);strip(P,.5,3.1,3.22)
with made(METAL):
    for k in range(9):beam((1466+k*.3,1963.78,.3),(1466+k*.3,1963.78,2.6),.04)
with made(GOLD):ext(box(1495.6,1962,1495.85,1964.6),-.6,2.9,True)
G=on((1495.85,1962),(1495.85,1964.6));sign(G,'БАТЫС КІРЕБЕРІС',1.3,1.7,.17,'bold',GRAPHITE,.03,.01,True);sign(G,'ЗАПАДНЫЙ ВХОД',1.3,1.35,.17,'bold',GRAPHITE,.03,.01,True)
done('w1120947842','Ботанический сад: западный вход',*C)

# ---------- южный вход: высокая белая решётка на пучках тонких колонн, под ней стеклянный дом
F=Fr((2378,1429),45);C=(2373,1446);zc=gz(*C);U=[(0,0),(15.8,0),(17,4),(20.2,4.8),(20.7,21.6),(24.4,24),(24.4,29.3),(.5,29.3)];Q=Polygon(U);H=8.
h=fp('w1168452517');b=low(C,h);side(h,b,.3)
g=orient(h.buffer(-.5,join_style=2));glazing(g,.3,3.7,SHOP)
for a,q in edges(g):
    if math.dist(a,q)>1.2:f=Face(a,q,.3,3.7);f.mull(1.5,.09,0,.12);f.rows([2.6],.08,0,.1)
with made(WHITE):side(h.buffer(.5,join_style=2),3.7,4.4);flat(h.buffer(.5,join_style=2),3.7,False)
flat(h.buffer(.5,join_style=2),4.4);flat(h,.3)
def panel(i,m,u0=.1,u1=.9):   # цветные стеновые панели
    a,q=list(edges(g))[i]
    with made(m):Face(a,q,.3,3.7).box(u0,u1,.3,3.6,0,.16)
E=sorted(range(len(list(edges(g)))),key=lambda i:-math.dist(*list(edges(g))[i]));panel(E[2],ACCENT);panel(E[3],GOLD)
with made(WHITE):
    lines=lambda ax:[(k,LineString([(k,-5),(k,40)] if ax=='u' else[(-5,k),(40,k)])) for k in np.arange(.05,24.4 if ax=='u' else 29.3,1.95)]
    for ax in'uv':
        for k,l in lines(ax):
            s=l.intersection(Q.buffer(.45,join_style=2))
            for s in getattr(s,'geoms',[s]):
                if s.length<1:continue
                p,q=s.coords[0],s.coords[-1];d=.055;P=[(p[0]-d,p[1]),(p[0]+d,p[1]),(q[0]+d,q[1]),(q[0]-d,q[1])] if ax=='u' else[(p[0],p[1]-d),(q[0],q[1]-d),(q[0],q[1]+d),(p[0],p[1]+d)];ext(Polygon([F(*t) for t in P]),H-.75,H,True)
    r=np.random.default_rng(4);N=0
    for u in np.arange(2,24,3.9):
        for v in np.arange(2,29,3.9):
            if not Q.buffer(-.6).contains(Point(u,v)):continue
            for i in range(3):
                x,y=F(u+[0,.98,0][i]+r.uniform(-.1,.1),v+[0,0,.98][i]);inside=h.buffer(.6).contains(Point(x,y));pole(x,y,4.4 if inside else gz(x,y)-zc-.2,H-.7,.075,7)
# решётчатая мачта с флюгером на круглом основании
x,y=2392,1441;z=gz(x,y)-zc
with made(CONCRETE):lathe(x,y,[(2.2,z-.6),(2.2,z+.45),(0,z+.45)],24,False)
with made(WHITE):
    for i in range(4):
        c=lambda i:(x+.6*math.cos(i*math.pi/2),y+.6*math.sin(i*math.pi/2));p,q=c(i),c(i+1);beam((*p,z+.4),(*p,z+14),.1)
        for k in range(9):beam((*p,z+.6+k*1.5),(*q,z+2.1+k*1.5),.05);beam((*p,z+2.1+k*1.5),(*q,z+2.1+k*1.5),.05)
    pole(x,y,z+14,z+16.2,.05,6);beam((x-1.2,y,z+15.6),(x+1.2,y,z+15.6),.07);T([[(x+1.2,y,z+15.3),(x+1.9,y,z+15.6),(x+1.2,y,z+15.9)]]);T([[(x+1.2,y,z+15.9),(x+1.9,y,z+15.6),(x+1.2,y,z+15.3)]])
G=Fr((x+.55,y-.75),45)
with made(WHITE):B(G,-.9,.9,0,.12,z+3.2,z+6.4)
with made(GRAPHITE):tree(G,0,z+3.9,.8)
sign(on(G(-.9,0),G(.9,0)),'БОТАНИКА',.9,z+3.45,.2,'bold',GRAPHITE,.03,.01,True)
done('w1168452517','Ботанический сад: южный вход',*C,also=['w1564636863'])

# ---------- оранжерея на реконструкции (ноябрь 2026): белый каркас без стекла, восьмигранная башня в лесах
C=(1831,2456);zc=gz(*C);b=-2.4;w=.16
def gab(F,L,W,e,t,n,m=3):   # каркас двускатной теплицы: рамы, прогоны, цоколь
    with made(CONCRETE):r=F.box(0,L,0,W);ext(r.difference(r.buffer(-.35,join_style=2)),b,.75)
    with made(WHITE):
        for k in range(n+1):
            u=L*k/n;beam(F(u,.17,.7),F(u,.17,e),w);beam(F(u,W-.17,.7),F(u,W-.17,e),w);beam(F(u,.1,e),F(u,W/2,t),w);beam(F(u,W-.1,e),F(u,W/2,t),w);beam(F(u,.17,e),F(u,W-.17,e),.09)
        for v,z in[(.17,2.3),(.17,e),(W-.17,2.3),(W-.17,e),(W/2,t)]+[(W/2*(q/m)*s+(W if s<0 else 0),e+(t-e)*q/m) for q in range(1,m) for s in(1,-1)]:beam(F(0,v,z),F(L,v,z),.1)
        for u in(0,L):
            for v in np.arange(W/6,W-.5,W/6):beam(F(u,v,.7),F(u,v,e+(t-e)*(1-abs(v-W/2)/(W/2))),.09)
gab(Fr((1838,2466.5),94.5),21,16,4.2,8.2,8)                   # северное крыло
gab(Fr((1822.4,2488),4.5),16.5,7.5,6,9.6,5)                   # поперечный торец
gab(Fr((1843.6,2425),94.5),24,16.5,4.2,8.2,9)                 # южное крыло
gab(Fr((1826.6,2417.2),4.5),17.6,7.5,6,9.6,5)
x,y,r,n=1835.8,2458,8.6,8;V=[(x+r*math.cos(2*math.pi*(k+.5)/n+.08),y+r*math.sin(2*math.pi*(k+.5)/n+.08)) for k in range(n)];O=Polygon(V);E,TP=14.4,20.
with made(CONCRETE):ext(O.difference(O.buffer(-.4)),b,.8)
with made(WHITE):
    for i,(p,q) in enumerate(loop(ccw(V))):
        beam((*p,.7),(*p,E),.28);beam((*p,E),(x,y,TP),.24)
        for k in(1,2):m=[p[j]+(q[j]-p[j])*k/3 for j in(0,1)];beam((*m,.7),(*m,E),.12);beam((*m,E),(x+(m[0]-x)*.33,y+(m[1]-y)*.33,E+(TP-E)*.67),.1)
        for z in np.arange(2.8,E+.1,2.32):beam((*p,z),(*q,z),.12)
        for s in(.33,.67):e=lambda t:(x+(t[0]-x)*(1-s),y+(t[1]-y)*(1-s),E+(TP-E)*s);beam(e(p),e(q),.11)
        if i in(1,2,5,6):f=Face(p,q,.8+2.4*(i%3),E-(i%2)*2.6);f.pane(-.1,m=PLASTER)          # плёнка на части граней
    lathe(x,y,[(.5,TP-.3),(.5,TP+.9),(0,TP+1.3)],8,False)
D=O.buffer(1.25,join_style=2);ring=D.difference(O.buffer(.3,join_style=2))
with made(CONCRETE):
    for z in np.arange(2.4,E,2.1):side(ring,z,z+.07);flat(ring,z+.07);flat(ring,z,False)
with made(METAL):
    for p,q in loop(ccw(D.exterior.coords[:-1])):
        m=max(2,round(math.dist(p,q)/2.3))
        for k in range(m):t=[p[j]+(q[j]-p[j])*k/m for j in(0,1)];beam((*t,-.6),(*t,E+1),.06)
        for z in np.arange(3.4,E+1,2.1):beam((*p,z),(*q,z),.05)
done('w398852043','Оранжерея ботанического сада (реконструкция)',*C)

# ---------- теплицы рядом
P=fp('w1332451239');C=mid(P);x0,y0,x1,y1=P.bounds;zc=gz(*C);F=Fr((1869.2,2461.6),94.8);n=3;W=6.7
for k in range(n):
    v0=.2+k*(W+.45);A=[(v0+W/2-W/2*math.cos(t),.6+3.1*math.sin(t)) for t in np.linspace(0,math.pi,13)]
    with made(PLASTER):
        for(a,za),(c,zb) in zip(A[:-1],A[1:]):quad(F(0,a,za),F(0,c,zb),F(23.5,c,zb),F(23.5,a,za));quad(F(0,a,za),F(23.5,a,za),F(23.5,c,zb),F(0,c,zb))
        for v in(A[0][0],A[-1][0]):quad(F(0,v,-1),F(23.5,v,-1),F(23.5,v,.6),F(0,v,.6));quad(F(0,v,.6),F(23.5,v,.6),F(23.5,v,-1),F(0,v,-1))
        for u,s in((0,1),(23.5,-1)):t=[F(u,a,z) for a,z in A]+[F(u,A[-1][0],-1),F(u,A[0][0],-1)];[quad(*(q if s>0 else q[::-1])) for q in[(t[0],t[i],t[i+1],t[i+1]) for i in range(1,len(t)-1)]]
    with made(METAL):
        for u in np.arange(0,23.6,2.35):
            for(a,za),(c,zb) in zip(A[::2][:-1],A[::2][1:]):beam(F(u,a,za+.04),F(u,c,zb+.04),.07)
done('w1332451239','Плёночные теплицы ботанического сада',*C)
P=fp('w1270586832');C=mid(P);zc=gz(*C);e,t=2.8,5.
def house(F,L,W,e,t):
    p=F.box(0,L,0,W);side(p,-1.6,.7);glazing(p,.7,e,CLEAR)
    for u,s in((0,0),(L,1)):
        q=[F(u,0,e),F(u,W/2,t),F(u,W,e)]
        with made(CLEAR):T([q]);T([q[::-1]])
    with made(CLEAR):quad(F(0,0,e),F(L,0,e),F(L,W/2,t),F(0,W/2,t));quad(F(L,W,e),F(0,W,e),F(0,W/2,t),F(L,W/2,t))
    with made(METAL):
        for k in range(int(L/2.4)+1):
            u=k*L/int(L/2.4)
            for v in(0,W):beam(F(u,v,.6),F(u,v,e),.09);beam(F(u,v,e+.03),F(u,W/2,t+.03),.08)
        for v,z in((0,e),(W,e),(W/2,t+.05)):beam(F(0,v,z),F(L,v,z),.12)
house(Fr((1890.4,2451.5),94.8),29,14,e,t);house(Fr((1908.6,2452.6),94.8),29,14.8,e,t)
G=Fr((1873.9,2481),4.6)
with made(WHITE):ext(G.box(0,32,0,8),-1.6,3.9);belt(G.box(0,32,0,8),3.8,.3,.2)
with made(PANE):[B(G,u,u+1.4,8,8.05,1.1,2.6) for u in np.arange(2,30,3.6)]
done('w1270586832','Теплицы ботанического сада',*C)

# ---------- деревянный домик у пруда
P=fp('w1332451203');C=mid(P);F=Fr((1770.5,2445.3),-4.6)
with made(TIMBER):
    side(F.box(.8,14,.8,7.1),-1.2,2.7)
    for u,s in((.8,1),(14,-1)):q=[F(u,.8,2.7),F(u,7.1,2.7),F(u,3.95,4.4)];T([q,q[::-1]])
    for u in np.arange(.4,14.6,2.8):beam(F(u,.2,-.4),F(u,.2,2.5),.16)
with made(PANE):[B(F,u,u+1.3,.74,.8,.9,2.1) for u in(2.4,5.6,10.6)];B(F,8.2,9.2,.74,.8,0,2.1)
for s,(v0,v1) in((1,(-.2,3.95)),(-1,(8.1,3.95))):q=[F(-.1,v0,2.45),F(14.9,v0,2.45),F(14.9,v1,4.6),F(-.1,v1,4.6)];q=q if s>0 else q[::-1];quad(*q);quad(*[(a,b_,z-.12) for a,b_,z in q[::-1]])
done('w1332451203','Домик в ботаническом саду',*C)
