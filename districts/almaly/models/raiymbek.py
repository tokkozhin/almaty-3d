"""Мавзолей Райымбек батыра, проспект Райымбека, 196а: складчатый каменный шатёр на 12 рёбер, зигзаг карниза, шатровый верх с металлическим
колпаком и полумесяцем, портал с юга, гранитная терраса, верблюд на постаменте и лестница к проспекту.
План — OSM, вид — фото 2025–2026 и панорамы Яндекса 2024. Строящийся рядом музей не сделан: он не закончен. Источники — raiymbek.sources.json"""
import zonekit;zonekit.footprints((1150,7000,1270,7110))
from districts.kits.old_center import *
from zone_signs import sign,on
A=At(1208.2,7057.2,13);C=A(0,0)   # начало — середина шатра, u вдоль проспекта на восток, v к проспекту (север)
g=lambda u,v:gz(*A(u,v))-gz(*C)
W1=1.0;Z=1.4   # верх тротуара и террасы над рельефом карты: на месте всё это поднято над проспектом
RED=TERRACOTTA;N=12
def star(ro,ri,t0=0.):return[A(r*math.cos(t),r*math.sin(t)) for k in range(2*N) for r,t in[((ro,ri)[k%2],math.pi*k/N+t0)]]
def ring(p,z0,q,z1):   # кольцо граней между двумя звёздами
    for i in range(len(p)):j=(i+1)%len(p);quad([*p[i],z0],[*p[j],z0],[*q[j],z1],[*q[i],z1])
# ==== тело: рёбра сужаются кверху
B0,B1=(4.36,3.5),(3.36,2.6);H0,H1=Z+.95,Z+11.0
at=lambda z:[B0[k]+(B1[k]-B0[k])*(z-H0)/(H1-H0) for k in(0,1)]
with made(TRAVERTINE):   # цоколь темнее стен
    ext(Polygon(star(4.54,3.68)),-.6,H0-.12);ring(star(4.54,3.68),H0-.12,star(4.4,3.54),H0)
ring(star(*B0),H0,star(*B1),H1)
for k in range(1,18):   # швы каменных рядов: узкий уступ
    z=H0+(H1-H0)*k/18;r=at(z);ring(star(r[0]+.015,r[1]+.015),z-.02,star(r[0]+.015,r[1]+.015),z+.02)
# ==== карниз: два зигзага, на рёбрах выше, в складках ниже, и косые тяги под ним
def zig(ro,ri,zo,zi,h,o):
    p=star(ro,ri);q=star(ro+o,ri+o);zz=[(zo,zi)[k%2] for k in range(2*N)]
    for i in range(2*N):
        j=(i+1)%(2*N);a,b,c,d=p[i],p[j],q[j],q[i];zi_,zj=zz[i],zz[j]
        quad([*d,zi_],[*c,zj],[*c,zj+h],[*d,zi_+h]);quad([*a,zi_+h],[*d,zi_+h],[*c,zj+h],[*b,zj+h]);quad([*a,zi_],[*b,zj],[*c,zj],[*d,zi_])
with made(ACCENT):
    r=at(H1-.3);zig(r[0]-.04,r[1]-.04,H1-.42,H1-.42,.42,.26)
    for dz,o in((.95,.09),(1.3,.07)):r=at(H1-dz);zig(r[0]-.03,r[1]-.03,H1-dz+.22,H1-dz-.38,.12,o+.03)
    # ==== шатёр: те же складки сходятся к колпаку
    E0,E1=star(3.62,2.86),star(1.04,.84);T1=Z+14.6;flat(Polygon(E0).difference(Polygon(star(2.6,2.1))),H1,False)
    ring(E0,H1,E0,H1+.12);ring(E0,H1+.12,E1,T1)
    for k in range(0,2*N,2):   # выступающие рёбра граней
        beam([*E0[k],H1+.12],[*E1[k],T1],.12,.1)
TIP=Z+16.2
with made(SILVER):   # металлический колпак с рёбрами, шар, полумесяц
    c0,c1=star(1.18,1.0),star(.1,.09);ring(c0,T1-.06,c0,T1+.02);ring(c0,T1+.02,c1,TIP)
    for k in range(0,2*N,2):beam([*c0[k],T1+.02],[*c1[k],TIP],.08)
    lathe(*C,[(.1,TIP-.05),(.1,TIP+.1),(.24,TIP+.24),(.24,TIP+.34),(.08,TIP+.5),(.05,TIP+.9),(.03,TIP+1.15)],10)
    R=.36;zc=TIP+1.15+R;m=Point(0,zc).buffer(R,24).difference(Point(.15,zc+.1).buffer(.3,24));m=max(pp(m),key=lambda p:p.area)
    a,b=A(-.04,1),A(-.04,-1);pan(a,b,affinity.translate(m,1,0),0,.07);a,b=A(-.03,-1),A(-.03,1);pan(a,b,affinity.translate(affinity.scale(m,-1,1,origin=(0,0)),1,0),0,.02)
# ==== портал с юга: каменная рама, ниша, чёрная доска с именем, кованая золотистая дверь
PH=Z+4.9;Y=-5.0
for s in(-1,1):ext(A.box(*sorted((s*.85,s*1.45)),1) if 0 else A.box(min(s*.85,s*1.45),Y,max(s*.85,s*1.45),-3.2),-.6,PH-.5)
ext(A.box(-1.45,Y,1.45,-3.0),PH-.5,PH,True)
a,b=A(-.85,Y+.36),A(.85,Y+.36)
with made(TRAVERTINE):wall(a,b,Z,PH-.5)
with made(BLACK):pan(a,b,box(.08,Z+2.75,1.62,PH-.55),0,.06);pan(a,b,box(.2,Z+.05,1.5,Z+2.3),0,.04)
with made(SILVER):   # восьмиугольный узор и имя
    for r in(.2,.32,.44):q=Polygon([(.85+r*math.cos(t),PH-1.08+r*math.sin(t)) for t in np.arange(8)*math.pi/4+math.pi/8]);pan(a,b,q.exterior.buffer(.018,join_style=2,cap_style=2),.06,.075)
sign(on(a,b),'РАЙЫМБЕК БАТЫР',.85,Z+3.05,.1,'times',SILVER,.015,.06,True);sign(on(a,b),'1705–1785',.85,Z+2.83,.1,'times',SILVER,.015,.06,True)
with made(GOLD):
    F_=[box(.2,Z+.05,1.5,Z+2.3).exterior.buffer(.04,join_style=2),box(.8,Z+.05,.9,Z+2.3),box(.2,Z+.7,1.5,Z+.76),box(.2,Z+1.85,1.5,Z+1.91)]
    for u in(.5,1.2):
        for z in np.arange(Z+.22,Z+2.25,.3):F_.append(Point(u,z).buffer(.13,6).exterior.buffer(.02,2))
    pan(a,b,U(F_),.04,.1)
with made(CONCRETE):ext(A.box(-1.7,Y-.7,1.7,-3.4),-.6,Z+.14)
# ==== терраса и тротуар вдоль проспекта
def slab(u0,v0,u1,v1,z,m):
    with made(m):ext(A.box(u0,v0,u1,v1),g((u0+u1)/2,(v0+v1)/2)-1.2,z)
TV=9.0
slab(-24,-5.4,9.5,TV,Z-.04,RED);slab(-9,-9,9.5,-5.3,Z-.04,RED)   # гранитная кромка
with made(CONCRETE):
    q=U([A.box(-23.6,-5.,9.1,TV-.4),A.box(-8.6,-8.6,9.1,-4.9)]).difference(Polygon(star(4.4,3.5)))
    with made(TRAVERTINE):flat(q,Z-.015)
    # светлая плитка полосами: шов утоплен
    for k in range(17):
        v=-8.6+17.2*k/17;flat(q.intersection(A.box(-23.6,v+.02,9.1,v+17.2/17-.02)),Z)
for i in range(3):slab(-24-.36*(i+1),-3.5,-24-.36*i+.01,TV-1.5,Z-.04-(i+1)*.33,RED)   # ступени с запада
slab(-24,TV,12,TV+3.2,W1,CONCRETE)   # тротуар
for u0,u1,z in((12,17,.8),(17,22,.6),(22,27,.4),(27,32,.2),(-29,-24,.8),(-34,-29,.6),(-39,-34,.4),(-44,-39,.2)):slab(u0,TV,u1,TV+3.2,z,CONCRETE)
for i in range(2):slab(-3.2,TV,3.2,TV+.7-.35*i,W1+.13*(i+1),RED)   # с тротуара на террасу
# ==== лестница к проспекту и постамент верблюда посередине
for i in range(6):slab(-.8,TV+3.2,6.0,TV+3.2+.38*(6-i),W1*(i+1)/6-.005,CONCRETE)
P0=(1.1,TV+2.5,4.1,TV+5.8);PZ=1.75;ext_=A.box(*P0)
with made(RED):ext(ext_,-1.,PZ-.16);ext(ext_.buffer(.12,join_style=2),PZ-.16,PZ,True)
a,b=A.side('n',*P0)
with made(BLACK):pan(a,b,box(.9,.35,2.1,1.35),0,.05)
# ==== верблюд: лежит головой к проспекту; каменные объёмы из сечений вдоль тела
def blob(S,n=14):   # S — [(v, z середины, полуширина, полувысота)]
    R_=[[A(2.6+w*math.cos(t),v,zc+h*math.sin(t)) for t in np.linspace(0,TAU,n,endpoint=False)] for v,zc,w,h in S]
    for p,q in zip(R_[:-1],R_[1:]):
        for i in range(n):j=(i+1)%n;quad(p[i],p[j],q[j],q[i])
    for r,f in((R_[0],1),(R_[-1],0)):
        c=np.mean(r,0)
        for i in range(n):j=(i+1)%n;T([[c,r[j],r[i]] if f else [c,r[i],r[j]]])
V=TV+2.75;P=PZ
def body(rows):   # направление обхода: наружу
    blob([(V+v,P+z,w,h) for v,z,w,h in rows][::-1])
with made(TRAVERTINE):
    body([(.0,.42,.3,.3),(.12,.55,.6,.52),(.5,.62,.8,.62),(1.0,.66,.86,.66),(1.6,.66,.84,.66),(2.1,.62,.7,.6),(2.4,.58,.45,.45),(2.5,.56,.2,.25)])   # туловище
    for v in(.72,1.55):   # горбы
        x,y=A(2.6,V+v);lathe(x,y,[(.52,P+1.0),(.46,P+1.3),(.34,P+1.55),(.18,P+1.72),(0,P+1.78)],12)
    def tube(pts,rs,x=2.6):
        for (p,r),(q,s) in zip(zip(pts[:-1],rs[:-1]),zip(pts[1:],rs[1:])):
            p_,q_=A(x,V+p[0],P+p[1]),A(x,V+q[0],P+q[1]);from zonetools import limb;limb(p_,q_,r,s,10)
    tube([(2.0,.75),(2.4,.95),(2.62,1.35),(2.6,1.8),(2.66,2.05)],[.45,.4,.29,.25,.24])   # шея
    tube([(2.45,2.08),(2.62,2.12),(2.95,2.1),(3.12,2.04),(3.13,2.04)],[.12,.25,.2,.13,0])   # голова
    for s in(-1,1):   # подогнутые ноги
        tube([(2.45,.16),(1.5,.18),(1.49,.18)],[.16,.2,0],2.6+s*.62);tube([(1.1,.2),(.25,.18),(.24,.18)],[.26,.18,0],2.6+s*.72)
# ==== подставка с каменным Кораном у портала
with made(RED):ext(A.box(-3.2,-7.3,-2.2,-6.7),Z,Z+.85);ext(A.box(-3.45,-7.45,-1.95,-6.55),Z+.85,Z+.97,True)
with made(BLACK):
    for u0,u1 in((-3.3,-2.74),(-2.66,-2.1)):ext(A.box(u0,-7.35,u1,-6.65),Z+.97,Z+1.0)
# ==== перила ступеней и пандуса с запада
rail([A(-25.2,-3.6),A(-21.5,-3.6)],Z,.95,1.2);rail([A(-25.2,TV-1.4),A(-21.5,TV-1.4)],Z,.95,1.2)
finish('w1185517583','Мавзолей Райымбек батыра',C)
