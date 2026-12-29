import zonekit;zonekit.footprints((16300,-10600,18700,-8900))
from districts.kits.alpine import *
from zone_signs import sign,on
import json
# Верх Шымбулака: станции Combi-1, Combi-2, ККД-4 и «Левый Талгар», ресторан и терраса на перевале (3200 м), гостиница S.N.e.G, круглый ресторан.
# Контуры и оси канаток — OSM. Настил с белыми перилами, столб-указатель и кресла — видео YouTube f3QuBB7exnc (ноябрь 2023) и HP5SMMSYYeg (декабрь 2026).
# Снимков и панорам этих домов нет: этажность, форма крыш и расстановка окон — оценка.
RW={r['id']:r for r in json.load(open('districts/medeu/district.json'))['ropeways']}
def end(r,k):p,q=RW[r][k],RW[r]['ba'['ab'.index(k)]];return p[:2],q[:2],p[2]
def lift(i,name,r,k,**kw):a,b,h=end(r,k);return station(i,name,a,b,rope=h,gauge=RW[r]['gauge']/2,**kw)
lift('w515809874','Combi-1, верхняя станция','combi-1','b',half=3.,back=7.,front=9.,H=2.8)
lift('w515809876','Combi-2, нижняя станция','combi-2','a',half=3.,back=7.,front=9.,H=2.8)
lift('w472284896','Combi-2, верхняя станция','combi-2','b',half=3.,back=6.,front=10.,H=2.8,hut=0)
lift('w1320285396','ККД-4, верхняя станция «Конус»','kkd-4','b',half=2.2,back=4.,front=5.,H=2.)
lift('w1318362407','«Левый Талгар», нижняя станция','left-talgar','a',half=2.,back=4.,front=5.,H=1.8)
lift('w1318362406','«Левый Талгар», верхняя станция','left-talgar','b',half=2.,back=4.,front=5.,H=1.8)
def house(i,name,h,flip=0,win=(1.6,1.6),bay=3.2,shop=None):
    """дом с двускатной крышей и витриной в сторону склона; h — карниз от земли в середине дома. Возвращает оси, ширину и высоту конька"""
    p=fp(i);C=p.centroid.coords[0];c=[q[:2] for q in p.minimum_rotated_rectangle.exterior.coords][:4]
    if (math.dist(c[0],c[1])<math.dist(c[1],c[2]))!=bool(flip):c=c[1:]+c[:1]
    a,b=mid(c[0],c[3]),mid(c[1],c[2]);w=math.dist(c[1],c[2]);k=w/2*.42;body(p,C,h,3.2,bay,win);x=gable(a,b,w,h,k,1.2,.4)
    return p,C,x,w,k
# ---- ресторан на перевале и терраса на стойках: ровный настил выше склона
i='w437949897';p,C,x,w,k=house(i,'Ресторан на перевале',4.6);Z=gz(*C);dz=2231.2-Z
a,b=(17773.7,-9835.3),(17741.5,-9812.3);f=on(a,b);L=math.dist(a,b)
if Point(*f(L/2,0,2)[:2]).within(p):a,b=b,a;f=on(a,b)
F=Face(a,b,-2.2,3.8)
with made(SHOP):quad(f(1.2,-1.9,.12),f(L-1.2,-1.9,.12),f(L-1.2,3.4,.12),f(1.2,3.4,.12))
with made(TIMBER):
    for u in np.linspace(1.2,L-1.2,13):beam(f(u,-2.,.22),f(u,3.6,.22),.2)
    for z in(-2.,.75,3.5):beam(f(1.1,z,.22),f(L-1.1,z,.22),.22)
with made(LIGHT):beam(f(.6,3.75,.6),f(L-.6,3.75,.6),.1)
sign(f,'3200',L/2,4.75,1.3,'bold',center=True,off=1.25)
D=orient(Polygon([(17768,-9820.5),(17779,-9812.5),(17808,-9834),(17792,-9857),(17777,-9846),(17774.6,-9835.6)]).difference(p.buffer(.05)))
with made(TIMBER):
    ext(D,dz-.35,dz)
    for q in D.buffer(-.5).exterior.coords[:-1]:beam([*q[:2],gz(*q[:2])-Z-.5],[*q[:2],dz-.3],.28)
    B=D.bounds
    for X in np.arange(B[0]+3,B[2],5.5):
        for Y in np.arange(B[1]+3,B[3],5.5):
            if D.buffer(-1).contains(Point(X,Y)):g=gz(X,Y)-Z;g<dz-.5 and beam([X,Y,g-.5],[X,Y,dz-.3],.26)
with made(WHITE):   # перила террасы белые, просвет — стойки через 1,6 м
    R=D.exterior
    for s in np.arange(0,R.length,1.6):
        q=R.interpolate(s)
        if p.distance(q)>.8:beam([q.x,q.y,dz],[q.x,q.y,dz+1.1],.1)
    for u,v in edges(D):
        if p.distance(Point(*mid(u,v)))<.8:continue
        for z in(.4,.75,1.1):beam([*u,dz+z],[*v,dz+z],.09 if z<1 else .13)
with made(TIMBER):   # столб-указатель «3200 м»
    q=(17801,-9836);beam([*q,dz],[*q,dz+4.2],.24)
    for j,(z,t,s) in enumerate(((3.7,'3200 m',.3),(3.1,'SHYMBULAK',.26),(2.55,'TALGAR',.26))):
        t0=math.radians(35+j*38);d=np.array([math.cos(t0),math.sin(t0)]);u,v=np.array(q)-d*1.25,np.array(q)+d*1.25;n=np.array([d[1],-d[0]])*.09
        ext(orient(Polygon([u+n,v+n,v-n,u-n])),dz+z-.12,dz+z+.4,True)
        for A_,B_ in((u,v),(v,u)):sign(on(A_,B_),t,1.25,dz+z,s,'bold',center=True,off=.1,depth=.03)
for X,Y in((17784,-9824),(17791,-9829),(17798,-9842),(17789,-9845),(17783,-9838)):   # столы террасы
    with made(TIMBER):
        ext(rect(X,Y,.9,2.,35),dz+.7,dz+.78,True);ext(rect(X,Y,.12,1.6,35),dz,dz+.72)
        for o in(-.8,.8):ext(rect(X+o*math.cos(math.radians(35)),Y+o*math.sin(math.radians(35)),.35,2.,35),dz+.4,dz+.47,True)
done(i,'Ресторан на перевале, 3200 м',*C)
# ---- служебные дома на перевале и у Combi-1
for i,name,h in(('w1320328911','Дом у станции Combi-2',4.2),('w1321773383','Будка станции Combi-2',2.9),('w1254864628','Домик на перевале',2.9),('w1469487544','Дом спасателей на перевале',3.4),('w1320328304','Домик у станции Combi-2',2.9),('w538503421','Домик у станции Combi-2',2.9),('w1320328303','Домик у станции Combi-1',2.9)):
    p,C,*_=house(i,name,h,win=(1.1,1.2),bay=2.6);done(i,name,*C)
# ---- круглый ресторан под перевалом: деревянный барабан, шатровая крыша
i='w1321773387';p=fp(i);C=p.centroid.coords[0];Z=gz(*C);r=math.sqrt(p.area/math.pi);lo=min(gz(*q[:2]) for q in p.exterior.coords)-Z-1;ring=lambda r:orient(Point(*C).buffer(r,6))
with made(STONE):side(ring(r),lo,1.2)
glazing(ring(r-.15),1.2,3.3,SHOP)
with made(TIMBER):
    side(ring(r),3.3,3.8)
    for a,b in edges(ring(r)):beam([*a,1.1],[*a,3.5],.22)
with made(GRAPHITE):lathe(*C,[(r+1.1,3.5),(r+1.1,3.8),(1.1,7.2)],24,False)
with made(METAL):lathe(*C,[(1.1,7.),(1.1,7.7),(1.4,7.7),(0,8.4)],16)
with made(LIGHT):ext(ring(r+1.12).difference(ring(r+.98)),3.42,3.54,True)
done(i,'Ресторан Tenir',*C)
# ---- S.N.e.G: гостиница и ресторан у верхней станции Combi-1
i='w472284895';p,C,x,w,k=house(i,'S.N.e.G',7.4);Z=gz(*C)
E_=max(edges(p),key=lambda e:-gz(*mid(*e)));a,b=E_;f=on(a,b);L=math.dist(a,b);g=max(gz(*a),gz(*b))-Z   # фасад вниз по склону
with made(SHOP):quad(f(2,g+.6,.1),f(L-2,g+.6,.1),f(L-2,g+3.6,.1),f(2,g+3.6,.1))
with made(TIMBER):
    q=orient(Polygon([f(1,0,0)[:2],f(1,0,5)[:2],f(L-1,0,5)[:2],f(L-1,0,0)[:2]]));ext(q,g+.05,g+.4,True)
    for u in np.linspace(1.2,L-1.2,8):
        beam(f(u,gz(*f(u,0,4.7)[:2])-Z-.6,4.7),f(u,g+4.6,4.7),.24);beam(f(u,g+.4,.2),f(u,g+3.8,.2),.18)
    beam(f(1.1,g+1.45,4.8),f(L-1.1,g+1.45,4.8),.12);ext(q,g+4.1,g+4.3,True);beam(f(1.1,g+5.3,4.8),f(L-1.1,g+5.3,4.8),.12)
with made(LIGHT):beam(f(1.1,g+4.,4.9),f(L-1.1,g+4.,4.9),.09)
sign(f,'S.N.E.G',L/2,g+4.45,.7,'bold',center=True,off=5.)
done(i,'S.N.e.G Hotel & Restaurant',*C)
