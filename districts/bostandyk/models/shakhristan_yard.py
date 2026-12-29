"""Дворы «Шахристана» и «Сезама»: подпорные стенки клумб, павильоны, вентиляционные башенки, пергола и фонтан, беседки, ограды, спортплощадка, въездная арка.
Вид — панорамы Яндекса 2017 (двор) и 2024 (улицы), места — снимок Esri 2025-10-23."""
import zonekit;zonekit.footprints((-650,250,-300,720))
from districts.kits.alfarabi_west import *
from districts.kits import shakhristan_yard as Y
P2=lambda a:np.array(a[:2],float);C=(-505.,470.);Z0=gz(*C);Z=lambda x,y:gz(x,y)-Z0+.45   # покрытия двора лежат на 0,45 м выше голого рельефа
def ribbon_wall(P,h,w,top=None,closed=True,z0=-.6):
    """стенка по рельефу: коричневый камень, сверху светлая плита"""
    L=LineString([*P,P[0]] if closed else P).segmentize(4.);c=[q[:2] for q in L.coords]
    for a,b in zip(c[:-1],c[1:]):
        if math.dist(a,b)<.1:continue
        n=np.array([b[1]-a[1],a[0]-b[0]])/math.dist(a,b)*w/2;za,zb=Z(*a),Z(*b);p=[(P2(a)+n,za),(P2(b)+n,zb),(P2(b)-n,zb),(P2(a)-n,za)];V=lambda k,d:[*p[k][0],p[k][1]+d]
        quad(V(0,z0),V(1,z0),V(1,h),V(0,h));quad(V(2,z0),V(3,z0),V(3,h),V(2,h))
        with made(top or AUTO):
            quad(V(0,h),V(1,h),V(2,h),V(3,h));quad(V(0,h-.12),V(1,h-.12),V(1,h),V(0,h)) if top else None
def grille(p,z,h,closed=True):   # розовая ажурная решётка по контуру
    for a,b in edges(orient(p)):
        L=math.dist(a,b)
        if L<.8:continue
        m=max(2,int(L/.62));n=max(2,int(h/.6));st=(L-.3)/m;sz=(h-.3)/n
        with made(ACCENT):pan(a,b,box(0,z,L,z+h).difference(U([box(.15+(k+.18)*st,z+.15+(r+.18)*sz,.15+(k+.82)*st,z+.15+(r+.82)*sz) for k in range(m) for r in range(n)])),-.12,0)
def pavilion(p,h=3.7,grid=1.3,door=True):
    """каменный павильон: светлый козырёк, над ним решётчатый парапет"""
    p=orient(p.simplify(.3));z=[Z(*q) for q in p.exterior.coords];b,t=min(z)-1,max(z)+h;side(p,b,t)
    for a,q in edges(p):
        L=math.dist(a,q)
        if L>3.4:
            f=Face(a,q,b,t)
            with made(PANE):f.box(.5-.55/L,.5+.55/L,max(z)+1.4,max(z)+2.4,0,.06)
    o=p.buffer(.9,join_style=2)
    with made(PLASTER):loft(ccw(p.exterior.coords[:-1]),ccw(o.exterior.coords[:-1]),t-.45,t-.1) if len(p.exterior.coords)==len(o.exterior.coords) else None;side(o,t-.1,t+.3);flat(o.difference(p.buffer(-.5)),t+.3);flat(o,t-.1,False)
    flat(p,t+.25)
    if grid:grille(p.buffer(.25,join_style=2),t+.3,grid)
def vent(x,y,a=14,s=2.7):   # вентиляционная башенка: камень, стык, розовый решётчатый куб
    q=rect(x,y,s,s,a);z=Z(x,y);side(q,z-.6,z+3.1);flat(q,z+3.1)
    with made(GRAPHITE):ext(q.buffer(-.15,join_style=2),z+3.1,z+3.4)
    i=q.buffer(.12,join_style=2);grille(i,z+3.4,2.5);flat(i,z+5.9)
    with made(GRAPHITE):side(q.buffer(-.25,join_style=2),z+3.4,z+5.8)
def hip(q,z,h,e=.7,m=TERRACOTTA):   # четырёхскатная крыша
    o=orient(q.buffer(e,join_style=2));c=o.centroid;r=ccw(o.exterior.coords[:-1])
    with made(m):T([[(*a,z),(*b,z),(c.x,c.y,z+h)] for a,b in loop(r)])
    with made(TERRACOTTA):side(o,z-.18,z);flat(o,z-.18,False)
def gazebo(p):
    c=p.centroid;b=p.minimum_rotated_rectangle.exterior.coords;a=math.degrees(math.atan2(b[1][1]-b[0][1],b[1][0]-b[0][0]));q=rect(c.x,c.y,4.6,4.6,a);z=Z(c.x,c.y)
    with made(TERRACOTTA):
        for x,y in q.exterior.coords[:-1]:ext(rect(x,y,.2,.2,a),z-.3,z+2.6)
        e=list(edges(orient(q)))
        for u,v in e[1:]:f=Face(u,v,z,z+1.);f.pane(m=TERRACOTTA);wall(v,u,z,z+1.);f.box(0,1,z+.98,z+1.06,-.12,.05)
        ext(q.buffer(-.3,join_style=2).difference(q.buffer(-.8,join_style=2)),z+.38,z+.46,True)
    hip(q,z+2.6,1.5)
def fence(P,h=1.6,medal=0,closed=False):
    """чёрная кованая ограда по рельефу, medal — каждая k-я секция с золотым солнцем"""
    L=LineString([*P,P[0]] if closed else P);n=max(1,round(L.length/2.6));p=[L.interpolate(k/n,normalized=True).coords[0][:2] for k in range(n+1)]
    for k,(a,b) in enumerate(zip(p[:-1],p[1:])):
        za,zb=Z(*a),Z(*b)
        with made(BLACK):
            beam([*a,za-.2],[*a,za+h+.15],.1)
            for t in(.15,h-.25):beam([*a,za+t],[*b,zb+t],.05)
            for s in np.arange(1,9)/9:x=[a[j]*(1-s)+b[j]*s for j in(0,1)];z=za*(1-s)+zb*s;d=(P2(b)-a)/math.dist(a,b)*.018;quad([*(x-d),z+.1],[*(x+d),z+.1],[*(x+d),z+h],[*(x-d),z+h]);quad([*(x+d),z+.1],[*(x-d),z+.1],[*(x-d),z+h],[*(x+d),z+h])
        if medal and k%medal==medal//2:
            f=Face(a,b,0,1);c=[(math.dist(a,b)/2+.42*math.cos(t),(za+zb)/2+h/2+.42*math.sin(t)) for t in np.arange(12)*np.pi/6]
            with made(GOLD):pan(a,b,Polygon(c),-.05,.05)
def lantern(x,y,h=3.4):   # фонарь двора: бронзовая стойка и два светильника
    z=Z(x,y)
    with made(GRAPHITE):
        lathe(x,y,[(.24,z-.2),(.24,z+.25),(.1,z+.5),(.065,z+1.2),(.055,z+h)],8);beam([x-.5,y,z+h-.1],[x+.5,y,z+h-.1],.06)
        for s in(-.5,.5):lathe(x+s,y,[(.05,z+h-.1),(.1,z+h),(.17,z+h+.36)],6);lathe(x+s,y,[(.24,z+h+.36),(.08,z+h+.55),(0,z+h+.7)],6)
    with made(LIGHT):
        for s in(-.5,.5):lathe(x+s,y,[(.09,z+h+.02),(.15,z+h+.36)],6)
def bench(x,y,a):
    z=Z(x,y);R=lambda u,v,w,l:rect(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),w,l,math.degrees(a))
    with made(TERRACOTTA):ext(R(0,0,1.9,.5),z+.42,z+.5,True);ext(R(0,-.27,1.9,.07),z+.6,z+1.,True)
    with made(BLACK):[ext(R(u,-.05,.07,.5),z-.1,z+.42) for u in(-.75,.75)]
# ---- клумбы с подпорными стенками
for q in Y.BEDS+Y.SEZAM_BEDS:
    for g in pp(q.difference(Y.hard.buffer(.3))):
        if g.area>9:ribbon_wall([v[:2] for v in orient(g.simplify(.3)).exterior.coords[:-1]],.55,.42,TRAVERTINE)
# уступ между верхним и нижним двором: длинные стенки с перилами
for P in([(-558,528.5),(-534,535.5)],[(-534,563),(-507,569.5),(-494,567)],[(-509.5,423.7),(-497,427),(-482,431.5)],[(-516,366),(-494,372)]):
    ribbon_wall(P,1.1,.5,TRAVERTINE,False);fence(P,1.9)
# ---- павильоны над подземным паркингом: места из OSM и два со снимка
VT='w1332537753 w1165341493 w1165341494 w1165341495 w1165341490 w1165341492 w1165341489'.split()
for i in VT:pavilion(fp(i),3.4 if fp(i).area<50 else 3.9)
pavilion(Polygon([(-513.4,454.4),(-505.8,456.7),(-504,449.3),(-511.8,447.4)]),4.)
def guard(i,h=3.6):   # домики и гараж с бурой крышей
    p=orient(fp(i).simplify(.4));z=max(Z(*q) for q in p.exterior.coords)+h;side(p,z-h-2,z);ext(p.buffer(.5,join_style=2),z,z+.35,True)
    for a,b in edges(p):
        if math.dist(a,b)>5:
            with made(PANE):Face(a,b,z-h,z).box(.25,.75,z-h+.9,z-.8,0,.06)
for i in('w1165341491','m14cd42a51840','ma8ee9608b7f6'):guard(i)
q=Polygon([(-478.6,365.6),(-468.8,368),(-467.4,364.4),(-477.8,362.4)]);z=max(Z(*v) for v in q.exterior.coords)
side(orient(q),z-3,z+3.1);hip(q,z+3.1,.9,.5)
# бирюзовый навес над рампой паркинга
q=[(-510.6,447.2),(-501.6,450),(-497,433.6),(-506,431.4)];lo=[Z(*v) for v in q];hi=[3.4,3.4,.9,.9];zz=[max(lo)+h for h in hi]
for k in range(4):a,b=q[k],q[(k+1)%4];quad([*b,lo[(k+1)%4]-1],[*a,lo[k]-1],[*a,zz[k]],[*b,zz[(k+1)%4]]) if Polygon(q).exterior.is_ccw is False else quad([*a,lo[k]-1],[*b,lo[(k+1)%4]-1],[*b,zz[(k+1)%4]],[*a,zz[k]])
with made(TEAL):cap(ccw(q),[zz[min(range(4),key=lambda k:math.dist(q[k],v))]+.12 for v in ccw(q)])
with made(METAL):
    for s in np.linspace(0,1,7):u=[P2(q[0])*(1-s)+P2(q[1])*s,P2(q[3])*(1-s)+P2(q[2])*s];beam([*u[0],zz[0]+.16],[*u[1],zz[2]+.16],.1)
# ---- вентиляционные башенки
for x,y in((-508.2,469.3),(-502.8,465),(-346,404),(-549.6,588.5),(-549,653.2)):vent(x,y)
# ---- фонтан: чаша с каменным бортом, белый портал с водой, мостик
rim=orient(Y.POOL.buffer(.35,join_style=2));c=rim.centroid;zf=min(Z(*v) for v in rim.exterior.coords)+.25;ring=rim.difference(rim.buffer(-.55,join_style=2))
side(ring,zf-1.5,zf+.85)
with made(TRAVERTINE):ext(rim.buffer(.06,join_style=2).difference(rim.buffer(-.6,join_style=2)),zf+.75,zf+.9)
flat_=rim.buffer(-.5,join_style=2)
with made(TEAL):flat(flat_,zf+.62)
d=P2((-468,464))-P2((-481,460));d/=np.hypot(*d);n=np.array([-d[1],d[0]]);an=math.degrees(math.atan2(d[1],d[0]))
with made(WHITE):
    for s in(-1.9,1.9):ext(rect(*(P2((c.x,c.y))-d*2+n*s),1.3,1.,an),zf,zf+4.4)
    ext(rect(*(P2((c.x,c.y))-d*2),1.5,5.,an),zf+4.4,zf+5.5,True)
with made(CLEAR):ext(rect(*(P2((c.x,c.y))-d*2),.12,2.8,an),zf+.6,zf+4.4)
# ---- пергола вдоль фонтана: серые каменные столбы и деревянные балки
A,B=P2((-497.5,463.6)),P2((-468.5,472.8));l=math.dist(A,B);d=(B-A)/l;n=np.array([-d[1],d[0]]);m=9;zp=[Z(*(A+d*l*k/m)) for k in range(m+1)]
for k in range(m+1):
    for s in(-1.7,1.7):
        x=A+d*l*k/m+n*s
        with made(CONCRETE):ext(rect(*x,.5,.5,math.degrees(math.atan2(d[1],d[0]))),zp[k]-.5,zp[k]+2.6);ext(rect(*x,.8,.8,math.degrees(math.atan2(d[1],d[0]))),zp[k]+2.6,zp[k]+2.85,True)
with made(TERRACOTTA):
    for s in(-1.7,1.7):[beam([*(A+d*l*k/m+n*s),zp[k]+2.98],[*(A+d*l*(k+1)/m+n*s),zp[k+1]+2.98],.2,.26) for k in range(m)]
    for t in np.linspace(0,1,34):z=np.interp(t*m,range(m+1),zp)+3.2;beam([*(A+d*l*t-n*2.5),z],[*(A+d*l*t+n*2.5),z],.12,.2)
# сетка пергол южной площадки: белый каркас над плиткой
o=P2((-496,418));e=P2((.97,.25));v=P2((-.25,.97))
with made(TERRACOTTA):
    for k in range(3):
        for (a,b) in((o+e*(k-1)*4.2-v*5,o+e*(k-1)*4.2+v*5),(o+v*(k-1)*4.4-e*5,o+v*(k-1)*4.4+e*5)):beam([*a,Z(*o)+2.9],[*b,Z(*o)+2.9],.14)
        for j in range(3):x=o+e*(k-1)*4.2+v*(j-1)*4.4;ext(rect(*x,.16,.16,14),Z(*x)-.2,Z(*o)+2.9)
# ---- беседки и ограда сада
for p in Y.PADS:gazebo(p)
fence([v[:2] for v in Y.GARDEN.exterior.coords[:-1]],1.5,3,True)
# ---- спортплощадка: сетка на стойках, ворота
r=orient(Y.COURT.minimum_rotated_rectangle.buffer(.5,join_style=2));c4=[v[:2] for v in r.exterior.coords[:-1]]
with made(TEAL):
    for a,b in loop(c4):
        L=math.dist(a,b);k=round(L/3)
        for j in range(k):
            u,v=[P2(a)+(P2(b)-a)*q/k for q in(j,j+1)];zu,zv=Z(*u),Z(*v);beam([*u,zu-.3],[*u,zu+4],.09)
            for h in(.1,1.3,2.6,4.):beam([*u,zu+h],[*v,zv+h],.05)
            for s in(.25,.5,.75):w=u*(1-s)+v*s;zw=zu*(1-s)+zv*s;beam([*w,zw+.1],[*w,zw+4.],.025)
e=sorted(loop(c4),key=lambda q:math.dist(*q))[:2]
with made(WHITE):
    for a,b in e:
        m_=(P2(a)+b)/2;d=(P2(b)-a)/math.dist(a,b);i=P2((r.centroid.x,r.centroid.y))-m_;m_=m_+i/np.hypot(*i)*1.6;z=Z(*m_)
        for s in(-1.5,1.5):beam([*(m_+d*s),z],[*(m_+d*s),z+2],.1)
        beam([*(m_-d*1.5),z+2],[*(m_+d*1.5),z+2],.1)
# ---- въездная арка с Навои и ограда у реки
a,b=(-574.6,457.6),(-568.4,433.5);L=math.dist(a,b);z=max(Z(*a),Z(*b));g=box(0,z-1.5,L,z+7).union(box(L/2-5.2,z+7,L/2+5.2,z+8.6)).difference(U([arch(L/2,z-1.5,7.4,7.4,0),arch(L/2-8.6,z-1.5,2.4,4.9,0),arch(L/2+8.6,z-1.5,2.4,4.9,0)]))
with made(PLASTER):
    pan(a,b,g,-1.4,0);pan(a,b,arch(L/2,z,8.6,6.6,0).difference(arch(L/2,z-1.5,7.4,7.4,0)).intersection(box(0,z,L,z+9)),0,.2);f=Face(a,b,z,z+7)
    for u0,u1,h in((0,.5-5.2/L,7),(.5+5.2/L,1,7),(.5-5.2/L,.5+5.2/L,8.6)):f.box(u0,u1,z+h-.1,z+h+.35,-1.7,.3)
river=LineString([(-474,653),(-449,622),(-422,588),(-402,556),(-387,525),(-364,476),(-355,456),(-330,394),(-320,335)]);fence([q for q in river.coords],1.7,6)
# ---- фонари и скамьи по дорожкам
LAMPS=[(-521,456.5),(-499.5,460.6),(-487,468.6),(-461,477),(-498.5,478.5),(-513,482.5),(-518,494),(-506,431.6),(-487,436),(-509,414),(-485,404),(-499,392),(-480,383),(-462,476),(-541,541),(-545,560),(-536,585),(-541,606),(-546,628),(-528,600),(-519,575),(-533,622),(-436,476),(-428,462),(-441,455),(-424,440),(-420,420),(-414,398),(-408,383),(-484,337),(-468,341),(-479,322)]
road=U([Y.POOL.buffer(.5)]+[fp(i) for i in VT])
for x,y in LAMPS:
    if not road.contains(Point(x,y)):lantern(x,y)
for x,y,a in((-515,461.4,3.4),(-511,461.6,3.4),(-492,474,.3),(-484,476.4,.3),(-476,478.6,.3),(-498,407,1.8),(-486,411,-1.3),(-541.5,596,1.4),(-538.6,583,1.4),(-534,571,1.4),(-547,617,1.4)):bench(x,y,a)
# ---- двор «Сезама»: белый тентовый навес над детской площадкой и дуги скамей
t=[(-486.1,338),(-482.5,342.5),(-478.9,338.5),(-482.1,332.2)];c=(-482.3,337.8);zt=Z(*c)
with made(WHITE):
    for k in range(4):
        a,b=t[k],t[(k+1)%4];m_=tuple((P2(a)+b)/2*.84+P2(c)*.16);za,zb=zt+(2.4 if k%2 else 3.4),zt+(3.4 if k%2 else 2.4)
        for tri in([(*c,zt+4.6),(*a,za),(*m_,zt+3.1)],[(*c,zt+4.6),(*m_,zt+3.1),(*b,zb)]):T([tri]);T([tri[::-1]])
        beam([*a,Z(*a)],[*a,za],.12)
    beam([*c,zt],[*c,zt+4.6],.16)
for i in('w1332537784','w1332537785','w1332537786'):
    q=orient(affinity.translate(fp(i),-6.5,3.6));z=Z(q.representative_point().x,q.representative_point().y);side(q,z-.5,z+.45)
    with made(TERRACOTTA):flat(q,z+.45)
done('w1165341494','Двор ЖК «Шахристан»',*C,also=[i for i in VT if i!='w1165341494']+['w1165341491','m14cd42a51840','ma8ee9608b7f6','w1165341496','w1165341497','w1332537784','w1332537785','w1332537786','ma63284b410a3','m012dd9f41e34'])
