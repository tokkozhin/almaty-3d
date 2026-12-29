import zonekit;zonekit.footprints((-2300,4280,-2040,4390))
from zonetools import *
# Озеро Сайран после реконструкции 2025–2026 годов. Места и размеры в плане — мозаика Esri от сентября 2026 года и OSM, вид — фото сдачи.
# Источники и то, что осталось оценкой: sairan_lake.sources.json. Уровень берега ровный (terrain.py: SAIRAN), вода на 0,45 м ниже
def tri(a,b,c):T([[a,b,c],[a,c,b]])
def post(x,y,z0,z1,r=.12):ext(rect(x,y,2*r,2*r),z0,z1)
# ---- пергола над променадом у лотосов: два ряда стоек, решётка и полотнища вдоль волны
p=orient(fp('w1385065554'));C=mid(p);c=[np.array(q) for q in list(p.exterior.coords)[:-1]]
W=min(range(len(c)),key=lambda i:c[i][0]);R=max(range(len(c)),key=lambda i:c[i][0])
half=lambda i,j:LineString([c[(i+k)%len(c)] for k in range((j-i)%len(c)+1)])
a,b=half(W,R),half(R,W).reverse()
def at(t,v):q=a.interpolate(t,True);r=b.interpolate(t,True);return(q.x+(r.x-q.x)*v,q.y+(r.y-q.y)*v)
n=int(a.length/.95);N=int(a.length/4)
for i in range(1,n):beam((*at(i/n,.02),5.72),(*at(i/n,.98),5.72),.1,.14)
for v in(.03,.26,.5,.74,.97):
    for i in range(N):beam((*at(.004+.992*i/N,v),5.55),(*at(.004+.992*(i+1)/N,v),5.55),.14 if .1<v<.9 else .2,.24)
for v in(.14,.26,.38,.5,.62,.74,.86):   # полотнища провисают между балками
    for i in range(2*N):
        t0,t1=.01+.98*i/2/N,.01+.98*(i+1)/2/N;z=lambda k:5.42 if k%2==0 else 4.95
        q=[(*at(t0,v-.022),z(i)),(*at(t1,v-.022),z(i+1)),(*at(t1,v+.022),z(i+1)),(*at(t0,v+.022),z(i))];quad(*q);quad(*q[::-1])
m=round(a.length/6.2)
for v in(.13,.84):
    for i in range(m+1):post(*at(.012+.976*i/m,v),-.2,5.5,.13)
done('w1385065554','Пергола у озера лотосов',*C)
# ---- водозаборная башня: П-образная площадка на сваях
C=(-2234,5063);U=orient(Polygon([(-2245.5,5073),(-2241.5,5054),(-2222,5060),(-2224.6,5068.2),(-2226.8,5078),(-2231,5076.6),(-2228.6,5067.3),(-2239.4,5064),(-2242.2,5074)]))
ext(U,.35,.95,True);glazing(U.buffer(-.5,join_style=2),-.7,.35);ext(U.difference(U.buffer(-.14,join_style=2)),.95,2.0)
for x,y in edges(U):
    L=math.dist(x,y);f=Face(x,y,.95,2.)
    for k in range(int(L/2.6)):f.box((k+.12)*2.6/L,(k+.88)*2.6/L,1.15,1.85,0,.07)      # щиты с надписью SAYRAN
    for s in np.arange(.6,L,1.5):q=np.array(x)+(np.array(y)-x)*s/L;post(*(q-f.n*.25),-1.2,.4,.13)
ext(rect(-2232,5062.6,2.4,1.8,17),.95,3.1);done('sairan-intake','Водозаборная башня',*C)
# ---- «Алые паруса» на круглой площадке: мачта, полотнища, настил
C=(-2054,4922);M=(-2049,4920.5);D=Polygon([(-2050,4929.5),(-2044,4923.6),(-2032,4924),(-2032,4920),(-2041,4919),(-2043.5,4913),(-2050,4907.5),(-2054.5,4920)])
with made(TIMBER):ext(D,-.2,.32)
with made(CONCRETE):ext(D.buffer(.35).difference(D),-.2,.5)
with made(METAL):limb((*M,0),(*M,13.2),.17,.07,8)
def sail(top,foot,tip,sag=.9,k=8):   # полотнище от мачты: нижняя кромка вогнута
    A,B,E=(np.array(v,float) for v in(top,foot,tip));f=lambda s,t:(A+(E-A)*s)*(1-t)+(B+(E-B)*s)*t+np.array([.5*math.sin(math.pi*s)*math.sin(math.pi*t),0,sag*math.sin(math.pi*s)*t])
    for i in range(k):
        for j in range(3):q=[f(i/k,j/3),f((i+1)/k,j/3),f((i+1)/k,(j+1)/3),f(i/k,(j+1)/3)];quad(*q);quad(*q[::-1])
sail((*M,12.6),(*M,3.4),(-2050.6,4911.4,.9));sail((-2049.2,4919,10.6),(-2049.3,4918.4,2.6),(-2051.4,4908.6,.7),.7);sail((-2049.5,4917.4,8.),(-2049.6,4916.6,1.8),(-2052.4,4906,.5),.5)
B0,B1=np.array([-2050.5,4926.6,.6]),np.array([-2049.6,4921.6,11.2])      # косой парус-лестница с другой стороны мачты
for t in np.linspace(0,1,13):q=B0+(B1-B0)*t;beam(q,(M[0],M[1],q[2]+.2),.07)
beam(B0,B1,.1);tri(B0,(*M,.8),(*M,12.4));tri(B0,(*M,12.4),B1)
for g in np.arange(0,360,30):
    if g in(0,330,30):continue
    q=(C[0]+17.6*math.cos(math.radians(g)),C[1]+17.6*math.sin(math.radians(g)))
    with made(CONCRETE):ext(rect(*q,.6,2.6,g),.05,.5,True)
done('sairan-sails','«Алые паруса»',*C)
# ---- входная арка с проспекта Толе би: четыре пилона, ротонда с куполом, решётки
C=(-2055.5,5122.5);F=Fr(C,14.5)
for u,h in((-6.4,7.4),(-1.9,10.),(1.9,10.),(6.4,7.4)):
    q=F.box(u-.42,u+.42,-.5,.5);ext(q,-.4,h);belt(q,h-.35,.35,.14);belt(q,3.9,.35,.14);ext(q.buffer(.22,join_style=2),-.4,.8)
    for z in np.arange(1.2,h-.8,.9):
        for s in(-1,1):ext(F.box(u-.2,u+.2,.5*s-.05,.5*s+.05),z,z+.55)
for u0,u1 in((-5.98,-2.32),(2.32,5.98)):   # стрельчатые решётки пролётов
    w=u1-u0
    for z in(5.6,6.5):beam(F(u0,0,z),F(u1,0,z),.12,.16)
    for k in range(12):s,t=k/12,(k+1)/12;g=lambda s:4.1+1.35*(1-abs(2*s-1)**1.7);beam(F(u0+w*s,0,g(s)),F(u0+w*t,0,g(t)),.12,.16);beam(F(u0+w*s,0,g(s)),F(u0+w*s,0,5.6),.05);beam(F(u0+w*s,0,5.6),F(u0+w*t,0,6.5),.05);beam(F(u0+w*t,0,5.6),F(u0+w*s,0,6.5),.05)
beam(F(-1.5,0,9.),F(1.5,0,9.),.12,.16);beam(F(-1.5,0,6.7),F(1.5,0,6.7),.1,.12);ext(F.box(-.75,.75,-.09,.09),6.9,8.7,True)
for k in range(9):ext(F.box(-1.25+k*.29,-1.1+k*.29,-.07,.07),9.2,9.55+.2*(k%3==0),True)      # название «Сайран»
r=F.box(-2.5,2.5,-4.6,-.6);ext(r,3.7,4.2,True);belt(r,4.,.3,.3);lathe(*F(0,-2.6),[(1.9,4.3),(1.88,4.8),(1.6,5.5),(1.05,6.),(.4,6.25),(0,6.3)],20)
for u in(-2.1,2.1):
    for v in(-4.2,-1.):q=F.box(u-.28,u+.28,v-.28,v+.28);ext(q,-.4,3.8);belt(q,-.1,.5,.18);belt(q,3.4,.3,.14)
done('sairan-arch','Входная арка «Сайран»',*C)
# ---- павильоны западного пляжа: перфорированные панели, плоская крыша с широким карнизом
C=(-2576.5,4796)
for q in(Polygon([(-2580,4806),(-2573,4806),(-2573,4804),(-2571,4804),(-2571,4800.2),(-2573,4800.2),(-2573,4794.3),(-2580,4794.3)]),box(-2579,4785.6,-2573,4793)):
    w=q.buffer(-.35,join_style=2);side(w,-.8,3.1);ribs(ccw(w),.1,3.05,.42,.08,.14);ext(q.buffer(.15,join_style=2),3.05,3.55,True)
    for x,y in edges(w):
        if math.dist(x,y)>3 and x[0]>-2574 and y[0]>-2574:Face(x,y,.1,2.3).box(.3,.3+1.1/math.dist(x,y),.1,2.3,0,.16)
done('sairan-west-pavilions','Павильоны западного пляжа',*C)
# ---- стенка озера лотосов: волной отделяет мелкую воду
C=(-2170,4385);w=[(-2318,4358),(-2300,4356),(-2280,4358),(-2260,4360),(-2248,4363),(-2240,4367),(-2230,4378),(-2220,4388),(-2210,4394),(-2200,4397),(-2188,4399),(-2175,4397),(-2160,4390),(-2150,4382),(-2140,4376),(-2126,4371),(-2110,4369),(-2095,4371),(-2080,4380),(-2068,4390),(-2057,4400),(-2040,4414),(-2028,4421),(-2017,4425)]
for _ in range(3):w=[w[0]]+[(a[0]*k+b[0]*(1-k),a[1]*k+b[1]*(1-k)) for a,b in zip(w[:-1],w[1:]) for k in(.75,.25)]+[w[-1]]
ext(LineString(w).simplify(.05).buffer(.5,cap_style=2),-1.3,-.12);done('sairan-lotus-wall','Стенка озера лотосов',*C)
# ---- скейт-парк: фанбоксы, квотеры, рейлы на асфальте
C=(-1912,4022);F=Fr(C,34);k0=gz(*C);g=lambda u,v:gz(*F(u,v))-k0
P=lambda px,py:tuple(np.array([(-2080+px*.1857-C[0]),(4200-py*.1857-C[1])])@np.c_[F.d,F.n])
def ramp(u,v,w,l,h,s=1,deck=1.4):   # квотер: вогнутый скат вдоль v, площадка сверху
    z=g(u,v);pr=[(0,0)]+[(l*t,h*(1-math.sqrt(max(0,1-t*t)))) for t in np.linspace(.15,1,8)]+[(l+deck,h),(l+deck,-.6),(0,-.6)];slabz(Polygon(pr),lambda x,y,q:F(u-w/2+y,v+s*(x-l/2),z+q) if s>0 else F(u+w/2-y,v+s*(x-l/2),z+q),0,w)
    q=v+s*(l/2+deck-.05);beam(F(u-w/2,q,z+h+1.),F(u+w/2,q,z+h+1.),.07);[beam(F(u+x,q,z+h),F(u+x,q,z+h+1.),.06) for x in np.linspace(-w/2,w/2,max(2,round(w/1.6)))]
def fun(u,v,w,l,h):   # фанбокс: въезд, полка, съезд вдоль u
    z=g(u,v);slabz(Polygon([(-w/2,-.4),(w/2,-.4),(w/2,0),(w*.17,h),(-w*.17,h),(-w/2,0)]),lambda x,y,q:F(u+x,v+y,z+q),-l/2,l/2);ext(F.box(u-w*.3,u+w*.3,v+l*.2,v+l*.38),z-.3,z+h+.35)
    beam(F(u-w*.42,v-l*.3,z+.75),F(u+w*.42,v-l*.3,z+h+.25),.07);[beam(F(u+x,v-l*.3,z),F(u+x,v-l*.3,z+h*.6+.35),.06) for x in(-w*.25,0,w*.25)]
ramp(*P(955,830),11,5.5,1.9);ramp(*P(1100,890),8,5,1.6,-1);ramp(*P(893,1035),8,5,2.,-1);ramp(*P(990,965),12,5.5,1.7);fun(*P(850,935),25,7,1.1);fun(*P(850,893),7,4,.6)
u,v=P(805,860);z=g(u,v);ext(F.box(u-9.5,u+9.5,v-.35,v+.35),z-.4,z+.55);[beam(F(u+x,v,z+.5),F(u+x,v,z+1.),.06) for x in np.linspace(-9,9,8)];beam(F(u-9.4,v,z+1.),F(u+9.4,v,z+1.),.07)
q=P(745,790)
for k in range(28):   # памп-трек петлёй
    t=k/28*2*math.pi;x,y=q[0]+7.5*math.cos(t),q[1]+(3.6+1.4*math.cos(2*t))*math.sin(t);z=g(x,y);ext(rect(*F(x,y),1.9,1.6,34+math.degrees(t)),z-.3,z+.5+.3*math.sin(4*t))
done('sairan-skate','Скейт-парк',*C)
# ---- футбольная клетка и песчаная площадка в ограде
C=(-1972,3990);k0=gz(*C);q=ccw(Polygon([(-1998,4006.5),(-1971.5,4019),(-1948,3975),(-1968,3963)]));L=LineString(q+q[:1]);H=4.
for i in range(round(L.length/3)):
    s=L.interpolate(i/round(L.length/3),True);e=L.interpolate(((i+1)%round(L.length/3))/round(L.length/3),True);z,y=gz(s.x,s.y)-k0,gz(e.x,e.y)-k0;post(s.x,s.y,z-.4,z+H,.08)
    for h in(.15,2.,H-.1):beam((s.x,s.y,z+h),(e.x,e.y,y+h),.07)
    for t in np.linspace(0,1,9)[1:-1]:x=s.x+(e.x-s.x)*t,s.y+(e.y-s.y)*t;w=z+(y-z)*t;beam((*x,w+.15),(*x,w+H-.1),.03)
done('sairan-football','Футбольная площадка',*C)
# ---- купол у катка
C=(-2004,4123);lathe(*C,[(3.7,-.3),(3.7,.6),(3.5,1.7),(2.9,2.8),(1.9,3.6),(.8,4.),(0,4.1)],20)
for k in range(10):t=k*math.pi/5;[beam((C[0]+3.76*math.cos(t)*math.cos(e),C[1]+3.76*math.sin(t)*math.cos(e),.5+3.66*math.sin(e)),(C[0]+3.76*math.cos(t)*math.cos(f),C[1]+3.76*math.sin(t)*math.cos(f),.5+3.66*math.sin(f)),.09) for e,f in zip(np.linspace(0,1.5,6)[:-1],np.linspace(0,1.5,6)[1:])]
done('sairan-dome','Купол проката',*C)
# ---- детский городок: деревянные башни, верёвочный комплекс, сетка-пирамида
C=(-2170,4280);k0=gz(*C);G=lambda x,y:gz(x,y)-k0
def hut(x,y,a,h):
    F=Fr((x,y),a);z=G(x,y);[beam(F(u*1.25,v*1.25,z-.3),F(u,v,z+h+2.),.18) for u in(-1.,1.) for v in(-1.,1.)];ext(F.box(-1.25,1.25,-1.25,1.25),z+h,z+h+.15,True)
    for s in(-1,1):quad(F(-1.6,s*1.6,z+h+1.9),F(1.6,s*1.6,z+h+1.9),F(1.6,0,z+h+3.1),F(-1.6,0,z+h+3.1));quad(F(-1.6,0,z+h+3.1),F(1.6,0,z+h+3.1),F(1.6,s*1.6,z+h+1.9),F(-1.6,s*1.6,z+h+1.9));beam(F(-1.1,s*1.1,z+h+.95),F(1.1,s*1.1,z+h+.95),.09);beam(F(s*1.1,-1.1,z+h+.95),F(s*1.1,1.1,z+h+.95),.09)
    quad(F(1.2,-.4,z+h),F(1.2+h*1.5,-.4,z+.1),F(1.2+h*1.5,.4,z+.1),F(1.2,.4,z+h));[beam(F(1.2,s*.42,z+h+.15),F(1.2+h*1.5,s*.42,z+.25),.07) for s in(-1,1)]
    return x,y,z+h
T1=[hut(-2180,4282,20,2.4),hut(-2167,4284,110,1.8),hut(-2150,4284,-60,2.8),hut(-2142,4267,60,2.2),hut(-2179,4261,200,1.8)]
for a,b in((T1[0],T1[1]),(T1[2],T1[3])):   # верёвочные мосты
    a,b=np.array(a),np.array(b);f=lambda t,o=0:a+(b-a)*t+np.array([0,0,o-.8*math.sin(math.pi*t)]);[beam(f(k/10,h),f((k+1)/10,h),.07) for k in range(10) for h in(.1,1.)];[beam(f(k/10,.1),f(k/10,1.),.04) for k in range(1,10)]
def net(x,y,r,h):
    z=G(x,y);limb((x,y,z-.2),(x,y,z+h),.12,.08,6)
    for k in range(8):t=k*math.pi/4;beam((x,y,z+h),(x+r*math.cos(t),y+r*math.sin(t),z),.05);[beam((x+r*s*math.cos(t),y+r*s*math.sin(t),z+h*(1-s)),(x+r*s*math.cos(t+math.pi/4),y+r*s*math.sin(t+math.pi/4),z+h*(1-s)),.04) for s in(.3,.5,.7,.88)]
net(-2177,4311,4.8,5.2);net(-2226,4276,3.8,4.2);z=G(-2194,4268);lathe(-2194,4268,[(3.6,z-.2),(3.6,z+.35),(3.1,z+.35),(3.1,z+.1),(0,z+.1)],20)
done('sairan-kids','Детский городок',*C)
