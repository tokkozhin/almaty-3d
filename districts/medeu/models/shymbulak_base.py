"""Базовая станция Шымбулака: станции канаток, здание ресторанов Chalet и Paul, ангары, крупные шале посёлка.
Контуры — OSM, направление коньков — по снимкам, форма станций и ресторанов — по фотографиям; высоты оценочные, окна шале типовые."""
import zonekit;zonekit.footprints('shymbulak')
from districts.kits.alpine import *
from zone_signs import sign,on
# ==================== Chalet и Paul: два крыла под коричневыми скатами, белые фронтоны к площади
i='w171508702';p=fp(i);C=(15280,-8184);Z=gz(*C);body(p,C,10.4,3.2,3.4,(1.5,1.7))
gable(mid((15267,-8223.3),(15294,-8218.1)),mid((15257.6,-8172),(15288,-8167)),27.3,10.4,4.)
gable((15264.5,-8178.5),(15297.5,-8159),25.6,10.4,5.2)
x=gable((15298.2,-8175.6),(15288.6,-8161.8),15,10.6,4.4,1.5)   # фронтон над рестораном Paul: деревянная ферма под свесом
NOW.append(TIMBER)
for v in(-6,-3,0,3,6):beam(x(-1.2,v,10.5),x(-1.2,v,10.5+4.2*(1-abs(v)/7.5)),.28)
beam(x(-1.2,-7.6,10.5),x(-1.2,7.6,10.5),.35);g=gz(15299,-8177)-Z
for z in(g+3.6,):ext(x.rect(-6,0,-8.5,8.5),z,z+.5,True)   # остеклённая терраса
for v in np.linspace(-8.2,8.2,9):beam(x(-5.8,v,g-1),x(-5.8,v,g+3.6),.2)
NOW.pop()
with made(SHOP):side(x.rect(-5.6,0,-8,8),g-1,g+3.6)
for u,v in((15281,-8166),(15284,-8168)):lathe(u,v,[(.75,12),(.75,17.2),(1.05,17.2),(1.05,17.7),(0,18.2)],14)
for u,v in((15266,-8184),(15268,-8196),(15270,-8208)):hvac(u,v,2.2,3.4,2,10,11.2)
# вывески и тёплая линия света под карнизом: ночное видео 2022 года, дневное — ноябрь 2023
with made(BLACK):ext(orient(x.rect(-6.35,-5.75,-8.4,8.4)),g+3.55,g+4.75,True)
A_,B_=x(-6.4,8,0),x(-6.4,-8,0);sign(on(B_,A_),'PAUL',8,g+3.8,.72,'serif',center=True)
with made(LIGHT):beam(x(-6.3,-8.2,g+3.5),x(-6.3,8.2,g+3.5),.09)
E_=[q for q in edges(p) if math.dist(*q)>40 and (q[0][0]+q[1][0])/2>15285]
for a,b in E_:
    f=on(a,b);L=math.dist(a,b);h=max(gz(*a),gz(*b))-Z
    with made(LIGHT):beam([*f(1,0,.25)[:2],h+3.35],[*f(L-1,0,.25)[:2],h+3.35],.1)
    with made(TIMBER):   # деревянный навес с тремя фронтонами вдоль террасы
        for k in range(3):
            u=L*(.2+.3*k);P_=lambda s,z,o:f(u+s,h+z,o);beam(P_(-3,2.7,2.2),P_(0,4,2.2),.22);beam(P_(3,2.7,2.2),P_(0,4,2.2),.22);quad(P_(-3.2,2.7,2.4),P_(0,4.1,2.4),P_(0,4.1,0),P_(-3.2,2.7,0));quad(P_(0,4.1,2.4),P_(3.2,2.7,2.4),P_(3.2,2.7,0),P_(0,4.1,0))
            for q in(-3,3):beam(P_(q,-.5,2.2),P_(q,2.7,2.2),.2)
    sign(f,'CHALET',L*.5,h+2.95,.55,'bold',SIGN_O,off=2.45,center=True)
done(i,'Рестораны Chalet и Paul',*C)
# ==================== верхняя станция гондолы: стилобат по рельефу и длинный гладкий кожух вдоль канатки
i='w538503423';p=fp(i);C=(15310.2,-8147.8);Z=gz(*C);sq=gz(15318,-8161)-Z
with made(TRAVERTINE):ext(p,-9,sq+.3)
x=Ax((15264.2,-8084.1),(15312.5,-8158.8));u=x.L
flat(p,sq+.3);ring=p.difference(p.buffer(-.35,join_style=2)).difference(x.rect(u-40,u+20,-4.6,4.6));ext(ring,sq+.3,sq+1.3)
rp=1339.2-Z;hood(x,u-23,u+4,4.3,sq+.3,8.6,rope=rp,wheel=u,floor=False,deck=rp-4.75)   # канат входит внутрь, кабины идут над платформой
for a,b,f in((-19,-14,3.4),(-10,-3,4.2)):q=x.rect(u+a,u+b,-11.5,-6.2).intersection(p.buffer(-.6));ext(q,sq+.3,sq+f);
q=x.rect(u-20,u-15,6,9).intersection(p.buffer(-.5));ext(q,sq+.3,sq+3.2)
for a,b in edges(p):
    if gz(*mid(a,b))-Z<sq-2.5:
        f=Face(a,b,-6,sq+.3)
        for k in range(1,int(f.L/3)):f.box(k*3/f.L-.8/f.L,k*3/f.L+.8/f.L,sq-3.2,sq-1.4,0,.1)
q0,q1=x(u+4.6,-6,0),x(u+4.6,6,0);sign(on(q1,q0),'SHYMBULAK',6,sq+8.95,.95,'bold',center=True,off=1.2)
done(i,'Канатная дорога Медеу — Шымбулак, верхняя станция',*C)
# ==================== нижняя станция Combi-1: овальный кожух-кольцо, внутри жёлтое приводное колесо
i='w472284867';C=(15349,-8196);Z=gz(*C);x=Ax((15343.3,-8192.5),(15420.8,-8244.6));c0=x(-2.5,0,0)[:2];c1=x(12.5,0,0)[:2]
S=LineString([c0,c1]);tube=S.buffer(4.2,quad_segs=8);hole=S.buffer(2.5,quad_segs=8);g=max(gz(*c0),gz(*c1))-Z
deck=S.buffer(4.6,quad_segs=8)
with made(CONCRETE):ext(deck,-4,g+.35)
NOW.append(SILVER)
for a,b,o in((4.2,4.7,.35),(4.7,5.6,0),(5.6,6.1,.4)):ext(S.buffer(4.2-o,quad_segs=8).difference(S.buffer(2.5+o,quad_segs=8)),g+a,g+b,True)
for u in(-1,4,9,13):
    for v in(-3.3,3.3):beam(x(u,v,g),x(u,v,g+4.4),.35)
    beam(x(u,-3.3,g+4.6),x(u,3.3,g+4.6),.25)
NOW.append(GOLD);q=x(0,0,0);lathe(q[0],q[1],[(2.2,g+3.7),(2.2,g+4)],24);flat(Point(q[:2]).buffer(2.2,12),g+4);flat(Point(q[:2]).buffer(2.2,12),g+3.7,False);lathe(q[0],q[1],[(.5,g),(.5,g+4.3),(0,g+4.4)],12)
NOW.pop();ext(x.rect(15.5,18.5,-1.4,1.4),-4,g+4.6)
for v in(-2.4,2.4):   # балансиры роликов на выходе каната
    beam(x(13,v,g+4.6),x(23,v,g+6),.3);beam(x(20,v,-3),x(20,v,g+5.6),.35)
    for u in np.arange(14,23,1.1):beam(x(u,v-.25,g+4.75+(u-13)*.14),x(u,v+.25,g+4.75+(u-13)*.14),.4)
NOW.pop()
with made(LIGHT):ext(S.buffer(4.75,quad_segs=8).difference(S.buffer(4.62,quad_segs=8)),g+4.85,g+5.05,True)
done(i,'Combi-1, нижняя станция',*C)
# ==================== нижняя станция кресельной ККД-4
i='w1164988769';C=(15316,-8238.5);Z=gz(*C);x=Ax((15314.8,-8237.6),(15427.6,-8344.));g=gz(*x(5,0,0)[:2])-Z
ext(x.rect(-7,8,-3.6,3.6),-3,g+.25);hood(x,-6,6,2.2,g+3.4,2.3,7,.8,2.,rope=1346.-Z,g=1.2,wheel=0)
for u in(-3.5,3.5):beam(x(u,0,g),x(u,0,g+3.5),.8)
ext(x.rect(-6.5,-3.5,3.8,6.4),-3,g+2.7,True)
done(i,'ККД-4, нижняя станция',*C)
# ==================== ангары: пологие скаты из профлиста, ворота
def hall(i,name,h,rise,gates=2,also=[]):
    p=fp(i);C=p.centroid.coords[0];Z=gz(*C);c=[q[:2] for q in p.minimum_rotated_rectangle.exterior.coords]
    if math.dist(c[0],c[1])<math.dist(c[1],c[2]):c=c[1:]+[c[1]]
    a,b=mid(c[0],c[3]),mid(c[1],c[2]);w=math.dist(c[1],c[2]);side(p,-7,h);x=gable(a,b,w,h,rise,.5,.25)
    for u in np.arange(0,x.L+.1,1.5):
        for s in(-1,1):beam(x(u,0,h+rise+.04),x(u,s*(w/2+.45),h-.0),.1)
    for s in(-1,1):   # стойки и ленточное окно под карнизом
        A,B=x(0,s*w/2,0)[:2],x(x.L,s*w/2,0)[:2];f=Face(*((A,B) if s>0 else(B,A)),-7,h);f.mull(5,.3,0,.15)
        g=max(gz(*A),gz(*B))-Z;f.box(.03,.97,h-2,h-1.9,0,.12);f.box(.03,.97,h-.8,h-.7,0,.12)
        for k in range(gates):u=(k+.5)/gates;f.box(u-2.2/f.L,u+2.2/f.L,g-1,min(g+4,h-2.3),0,.12)
    done(i,name,*C,also=also)
NOW.append(SILVER)
hall('w171508703','Ангар ратраков',8.6,2.4);hall('w171508732','Служебный корпус курорта',7.4,1.6);hall('w472284882','Гараж курорта',7.,1.6,4)
NOW.pop()
# ==================== крупные шале: у обычной карты у них плоские крыши
for r in(('w1164988793','Шале у дороги',7,'l',.6),('w1164988797','Шале у дороги',8,'l',.55),('w1164988798','Шале у дороги',6.2,'l',.35),('w1164988788','Rifugio del Monte',5.6,'s',None),('w1164988790','Шале у дороги',5.6,'s',None),('w1164988791','Дом с зимним садом',6.6,'l',.5),('w1164988785','Шале «Верхнее»',6.8,'l',None),('w1164988784','Дом на склоне',6.8,'l',None),
        ('w1164988796','Шале у дороги',5.4,'l',None),('w472284888','Гостевой дом',6.8,'l',.5),('w472284886','Гостевой дом с двойной крышей',9.6,'l',None),('w472284876','Шале у спуска',6.8,'l',None),('w472284891','Шале у леса',6.8,'l',None),('w1164988807','Шале в посёлке',6.8,'l',None),('w255904824','Шале в посёлке',6.8,'l',None),('w255904866','Шале в посёлке',5.8,'l',None),
        ('w167106509','Дом у верхней дороги',8,'l',.5),('w536650849','Дом у верхней дороги',6.8,'l',None),('w255904821','Дом у верхней дороги',8,'l',None)):chalet(*r)
# Hostel Shymbulak: сруб из двух частей, у каждой свой острый конёк
i='w472284878';p=fp(i);C=p.representative_point().coords[0];body(p,C,4.6,2.9,2.8,(1.1,1.2))
gable(mid((15306.9,-8036),(15325.7,-8028.5)),mid((15313.1,-8050.7),(15325.7,-8046.6)),16.5,4.6,6.4,1.1);gable(mid((15319.3,-8029.8),(15321.3,-8038.3)),mid((15325.7,-8021.1),(15331.4,-8032.9)),12,4.6,5,1.1)
done(i,'Hostel Shymbulak',*C)

# ==================== террасы у площади: красные и светлые зонты со столами рядами, как на снимке Esri z17 и видео 2023 года
C=(15308.,-8196.);Z=gz(*C)
def parasol(x,y,a,r=1.55,red=False):
    z=max(gz(x+u,y+v) for u in(-1,1) for v in(-1,1))-Z+.05
    with made(METAL):lathe(x,y,[(.045,z-.4),(.045,z+2.9)],6)
    NOW.append(ACCENT if red else AUTO);q=rect(x,y,r*2,r*2,a);p=[c[:2] for c in orient(q).exterior.coords][:4]
    for u,v in zip(p,p[1:]+p[:1]):quad([*u,z+2.15],[*v,z+2.15],[*v,z+2.33],[*u,z+2.33]);T([[*u,z+2.33],[*v,z+2.33],[x,y,z+2.98]]);T([[*v,z+2.32],[*u,z+2.32],[x,y,z+2.95]])
    NOW.pop()
    with made(TIMBER):
        ext(rect(x,y,1.7,.8,a),z+.7,z+.76,True);ext(rect(x,y,.5,.5,a),z-.3,z+.7)
        t=math.radians(a)
        for o in(-.85,.85):ext(rect(x-math.sin(t)*o,y+math.cos(t)*o,1.7,.32,a),z+.4,z+.46,True);ext(rect(x-math.sin(t)*o,y+math.cos(t)*o,1.3,.1,a),z-.3,z+.4)
for i in range(6):
    for j in range(3):parasol(15298+i*3.5+j*2.2,-8210+i*3.1-j*2.6,41,red=True)
for i in range(5):parasol(15297+i*4.1,-8190+i*2.1,28)
for i in range(8):parasol(15271+i%4*4.6,-8228-i//4*5,0)
for i in range(9):t=-2.3+i*.22;parasol(15366+math.cos(t)*22.5,-8145+math.sin(t)*22.5,math.degrees(t))
done('shymbulak-terrace','Террасы под зонтами',*C)
