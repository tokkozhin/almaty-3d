"""Медеу, нижняя часть: станция канатной дороги Медеу — Шымбулак, Medeu Park Hotel, фонтан у катка.
Контуры — OSM и снимок Esri; этажность, фасады и форма крыш — по фотографиям. Отель на снимке ещё строится, фасады — по фото после открытия. Сам каток — в landmarks.py."""
import zonekit;zonekit.footprints('medeu')
from districts.kits.alpine import Ax,inside
from zonekit import *
def bays(a,b,z0,z1,n,step,w=.5,lo=.24,hi=.84,d=.35):   # стена с окнами по сетке
    L=math.dist(a,b);m=max(1,round(L/step));st=L/m;fl=(z1-z0)/n
    wall(a,b,z0,z1,[box((k+.5-w/2)*st,z0+(r+lo)*fl,(k+.5+w/2)*st,z0+(r+hi)*fl) for k in range(m) for r in range(n)] if L>2.5 else [],d)
# ==================== станция канатной дороги
C=(12935.,-4297.);Z0=gz(*C);G=lambda x,y:gz(x,y)-Z0
M=lambda px,py:(12890+px*.09,-4252-py*.09)   # точка вырезки снимка 90×90 м → карта
PZ=6.6   # верхняя площадка
p=fp('w472275325');p=orient(p.buffer(-3).buffer(3).buffer(4).buffer(-4).simplify(.15));lo=min(G(*q[:2]) for q in p.exterior.coords)-1.5
glazing(p.buffer(-.9,join_style=2),lo,PZ-.1);flat(p,PZ)
for a,b in edges(p):   # каменный цоколь-паркинг: на открытых участках широкие проёмы
    L=math.dist(a,b);g=max(G(*a),G(*b));h=PZ-g;t=[]
    if L>5 and h>3.2:
        m=max(1,round(L/6.4));st=L/m;t=[box((k+.1)*st,PZ-2.6,(k+.9)*st,PZ-.9) for k in range(m)]
        if h>6.4:t+=[box((k+.1)*st,PZ-5.7,(k+.9)*st,PZ-3.7) for k in range(m)]
    NOW.append(TRAVERTINE);wall(a,b,lo,PZ,t,.7);f=Face(a,b,lo,PZ+1.);f.box(0,1,PZ-.35,PZ+1.,-.35,.14);NOW.pop()
# корпус-пластина: зелёная стена с окнами и наклонным торцом
ax=np.array([math.cos(math.radians(-60.1)),math.sin(math.radians(-60.1))]);ay=np.array([-ax[1],ax[0]]);O=np.array([12938.,-4311.]);X=lambda u,v:tuple(O+ax*u+ay*v)
U0,U1,V,H=-25.,22.,5.2,PZ+20.8;TILT=4.2   # торец над дорогой отклонён наружу
def slab(a,b,ta,tb):   # стена вдоль корпуса, верх длиннее низа со стороны наклонного торца
    L=math.dist(a,b);wall(a,b,PZ-7,H,[box((k+.5)*3.35-.85,PZ+1.1+r*3.4,(k+.5)*3.35+.85,PZ+2.9+r*3.4) for k in range(int(L/3.35)) for r in range(6)],.35)
    f=Face(a,b,PZ,H,H,a if not ta else tuple(np.array(a)+ax*TILT),b if not tb else tuple(np.array(b)+ax*TILT));q=f.at(1,PZ) if tb else f.at(0,PZ);t=f.at(1,H) if tb else f.at(0,H);w=[*(q[:2]),H]
    T([[q,t,w]] if tb else [[q,w,t]])
slab(X(U1,V),X(U0,V),1,0);slab(X(U0,-V),X(U1,-V),0,1)
bays(X(U0,V),X(U0,-V),PZ-7,H,8,3.4)
a,b=X(U1,-V),X(U1,V);e=lambda o:(tuple(np.array(a)+ax*o),tuple(np.array(b)+ax*o));f=Face(a,b,PZ,H,H,*e(TILT));f.pane(m=AUTO)   # торец: рама и утопленный экран
wall(a,b,PZ-7,PZ);f.box(0,.09,PZ,H,0,.7);f.box(.91,1,PZ,H,0,.7);f.box(0,1,H-1.2,H,0,.7);f.box(0,1,PZ+3,PZ+4,0,.7)
for z in np.arange(PZ+6,H-2,2.2):f.box(.09,.91,z,z+.12,0,.18)
rf=orient(Polygon([X(U0,-V),X(U1+TILT,-V),X(U1+TILT,V),X(U0,V)]));roof(rf,H,1.,.4)
ang=-60.1
for u,w,l,h in((-20,6,5,3.2),(-8,3,6,2.),(3,4,4,2.6),(14,3,5,1.8)):q=X(u,.8);ext(rect(*q,l,w,ang),H,H+h)
for u in(-13,8,18):hvac(*X(u,-2.4),1.8,3.4,1.5,ang+90,H)
# круглый навес посадочной площадки на наклонных опорах
cx,cy=12935.,-4287.;R=18.;hz=PZ+9.4;disc=Point(cx,cy).buffer(R,24);cutout=orient(Polygon([X(-60,-V),X(60,-V),X(60,V),X(-60,V)]))
d=max(pp(disc.difference(cutout)),key=lambda g:g.area);west=min(pp(disc.difference(cutout)),key=lambda g:g.area)
NOW.append(SILVER)
for g in(d,west):ext(g,hz,hz+.5,True)
rim=disc.difference(Point(cx,cy).buffer(R-1.5,24)).difference(cutout);ext(rim,hz-.35,hz+1.,True)
for k in range(24):   # радиальные балки снизу
    t=k*math.pi/12;a=np.array([cx+R*.95*math.cos(t),cy+R*.95*math.sin(t)]);b=np.array([cx+5*math.cos(t),cy+5*math.sin(t)])
    if d.contains(LineString([a,b])):beam([*a,hz-.25],[*b,hz-.25],.2,.6)
for r in(7,12):
    q=LineString(Point(cx,cy).buffer(r,12).exterior.coords)
    for a,b in zip(q.coords[:-1],q.coords[1:]):
        if d.contains(LineString([a,b])):beam([*a,hz-.4],[*b,hz-.4],.16,.35)
for t in(-.35,.35,1.05,1.75,2.45):   # трубчатые опоры наклонены наружу
    x,y=cx+math.cos(t)*15.5,cy+math.sin(t)*15.5
    if d.contains(Point(x,y)):beam([cx+math.cos(t)*11.5,cy+math.sin(t)*11.5,PZ],[x,y,hz],.75);ext(Point(cx+math.cos(t)*11.5,cy+math.sin(t)*11.5).buffer(.8,6),PZ,PZ+.5)
NOW.pop()
with made(LIGHT):
    for k in range(0,24,2):
        t=k*math.pi/12;q=(cx+R*.7*math.cos(t),cy+R*.7*math.sin(t))
        if d.contains(Point(q)):ext(Point(q).buffer(.35,6),hz-.5,hz-.4,True)
# стеклянный скат между пластиной и цоколем
out=[M(*q) for q in((250,470),(252,560),(282,655),(340,745),(415,812),(500,860),(590,888))];inn=[M(*q) for q in((318,470),(322,560),(352,625),(398,672),(446,702),(490,722),(540,742))];zo,zi=PZ+1.2,PZ+13.
res=lambda P,n:np.array([LineString(P).interpolate(k/n,normalized=True).coords[0] for k in range(n+1)]);N=18;o_,i_=res(out,N),res(inn,N);K=6
row=[]
for k in range(K+1):   # выпуклый профиль
    t=k/K*math.pi/2;s=1-math.cos(t);row.append((o_+(i_-o_)*s,zo+(zi-zo)*math.sin(t)))
for (A0,za),(A1,zb) in zip(row[:-1],row[1:]):
    for j in range(N):
        with made(CLEAR):quad([*A0[j],za],[*A0[j+1],za],[*A1[j+1],zb],[*A1[j],zb])
        beam([*A0[j],za+.04],[*A0[j+1],za+.04],.13)
    for j in range(0,N+1):beam([*A0[j],za+.04],[*A1[j],zb+.04],.15)
for j in range(N):quad([*o_[j],PZ],[*o_[j+1],PZ],[*o_[j+1],zo],[*o_[j],zo])
wa,wb=X(-14,-V),X(U1,-V);top=orient(Polygon([*map(tuple,i_),wb,wa]).buffer(0));flat(top,zi);side(top,zi-3,zi)
for r_ in(0,N):   # торцы ската закрыты
    P=[[*row[k][0][r_],row[k][1]] for k in range(K+1)]+[[*i_[r_],PZ]];q0=[*o_[r_],PZ]
    for a,b in zip(P[:-1],P[1:]):T([[q0,a,b],[q0,b,a]])
# машинный зал: белый обтекаемый кожух вдоль линии, выход кабин к югу
g0_=np.array([12951.,-4309.5]);Y=lambda u,v:g0_+ax*u+ay*v;pr=[(-2.9,0),(-3.2,1.4),(-2.7,3.4),(-1.4,4.4),(1.4,4.4),(2.7,3.4),(3.2,1.4),(2.9,0)];zc=PZ+3.4
S=[(-9,.8),(-7,1.),(7,1.),(9.5,.86)];NOW.append(BLACK)
for (u0,s0),(u1,s1) in zip(S[:-1],S[1:]):
    for (v0,h0),(v1,h1) in zip(pr[:-1],pr[1:]):quad([*Y(u0,v0*s0),zc+h0*s0],[*Y(u0,v1*s0),zc+h1*s0],[*Y(u1,v1*s1),zc+h1*s1],[*Y(u1,v0*s1),zc+h0*s1])
    a,b,c_,d_=Y(u0,-2.9*s0),Y(u0,2.9*s0),Y(u1,2.9*s1),Y(u1,-2.9*s1);quad([*a,zc],[*d_,zc],[*c_,zc],[*b,zc])
for u,s,e in((-9,.8,-1),(9.5,.86,1)):   # край кожуха: толщина и светлая рамка
    P=[(v*s,h*s) for v,h in pr];q=[(v*.9,h*.92) for v,h in P]
    for (a,b),(c,d) in zip(zip(P[:-1],P[1:]),zip(q[:-1],q[1:])):
        K=[[*Y(u,a[0]),zc+a[1]],[*Y(u,b[0]),zc+b[1]],[*Y(u,d[0]),zc+d[1]],[*Y(u,c[0]),zc+c[1]]];quad(*(K if e<0 else K[::-1]));quad(*(K[::-1] if e<0 else K))
        with made(SILVER):beam([*Y(u,a[0]),zc+a[1]],[*Y(u,b[0]),zc+b[1]],.16)
NOW.pop()
for u in(-5,4):
    x,y=Y(u,0);ext(rect(x,y,1.1,1.6,ang),G(x,y)-1,zc+.1)
for v in(-2.3,2.3):beam([*Y(-9,v),zc-.2],[*Y(12,v),zc-.2],.25,.3)
for u,v in((-6,-2.3),(1,2.3),(10.5,-2.3)):   # кабины у платформы
    x,y=Y(u,v);z=PZ+.55;L0=rect(x,y,1.9,1.7,ang);loft(ccw(L0.buffer(-.25,join_style=2).exterior.coords[:-1]),ccw(L0.exterior.coords[:-1]),z,z+.9);ext(L0,z+.9,z+1.9);ext(L0.buffer(-.15,join_style=2),z+1.9,z+2.1);beam([x,y,z+2.1],[x,y,zc-.2],.12)
XA=Ax(Y(0,0),Y(1,0));inside(XA,-8.95,9.45,[(-v*.74,h*.74) for v,h in pr],zc+.02,672.9-Z0,1.45,wheel=float(ax@(np.array([12945.7,-4311.2])-g0_)))   # нутро кожуха: рельсы, шины, шкив, свет
# длинный павильон касс у верхней парковки
q=orient(Polygon([M(175,268),M(490,98),M(540,190),M(228,365)]))
side(q,PZ-7,PZ)
for a,b in edges(q):bays(a,b,PZ,PZ+4.6,1,3.2,.74,.16,.86)
ext(q.buffer(.6,join_style=2),PZ+4.6,PZ+5.1,True);q=orient(Polygon([M(490,98),M(590,30),M(655,115),M(540,190)]));side(q,PZ-7,PZ)
for a,b in edges(q):bays(a,b,PZ,PZ+3.6,1,3.,.7,.1,.86)
ext(q.buffer(.5,join_style=2),PZ+3.6,PZ+4.,True)
done('w472275325','Канатная дорога Медеу — Шымбулак, нижняя станция',*C)
# ==================== Medeu Park Hotel
W=lambda px,py:(13295+px*.11,-4445-py*.11);C=(13385.,-4515.);Z0=gz(*C);G=lambda x,y:gz(x,y)-Z0
lowz=lambda p:min(G(*q[:2]) for q in p.exterior.coords)-1.5
def floors(p,z0,n,fl,step,over=1.3,par=True):
    """этажи отеля: белые пилоны, между ними тёмные окна во всю высоту этажа, сплошная белая плита-карниз с выносом"""
    lz=lowz(p);z1=z0+n*fl
    if lz<z0:side(p,lz,z0)
    glazing(p.buffer(-.8,join_style=2),z0,z1)
    for a,b in edges(p):
        L=math.dist(a,b);m=max(1,round(L/step));st=L/m
        if L<3:wall(a,b,z0,z1);continue
        wall(a,b,z0,z1,[box((k+(.14 if (k+r)%2 else .3))*st,z0+r*fl+.55,(k+(.7 if (k+r)%2 else .86))*st,z0+(r+1)*fl-.45) for k in range(m) for r in range(n)],.6)
        f=Face(a,b,z0,z1)
        for k in range(m+1):u=min(max(k/m,.22/L),1-.22/L);f.box(u-.2/L,u+.2/L,z0,z1,0,.42)
        for r in range(1,n):f.box(0,1,z0+r*fl-.18,z0+r*fl+.1,0,.2)
    o=p.buffer(over,join_style=2);ext(o,z1,z1+.75,True);ext(o.difference(o.buffer(-.4,join_style=2)),z1+.7,z1+1.1);return z1+.75
main=orient(Polygon([(13335.,-4497.5),(13388.3,-4543.),(13437.,-4540.6),(13434.5,-4519.),(13396.,-4521.5),(13349.,-4483.5)]))
FZ=max(G(*q[:2]) for q in main.exterior.coords[:3])+.3;t=floors(main,FZ,4,3.7,4.1)
for a,b,n in(((13344,-4493),(13385,-4527),4),((13393,-4531.5),(13430,-4530),3)):   # агрегаты и выходы на кровлю
    an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
    for k in range(n):s=(k+.5)/n;x,y=a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s;(hvac(x,y,2.4,5,1.7,an+90,t) if k%2 else ext(rect(x,y,5.4,3.6,an),t,t+2.8))
def block(p,h,step,hi=.86,w=.8,over=.5,sky=()):   # низкий корпус со сплошным остеклением и белой полосой наверху
    p=orient(p);zb=max(min(G(*q[:2]) for q in p.exterior.coords),-3);lz=lowz(p);side(p,lz,zb)
    for a,b in edges(p):bays(a,b,zb,h-1.5,1,step,w,.05,hi,.5)
    o=p.buffer(over,join_style=2);ext(o,h-1.5,h,True);ext(o.difference(o.buffer(-.4,join_style=2)),h-.05,h+.45)
    for x,y,l,q,an in sky:ext(rect(x,y,l,q,an),h,h+.7);ext(rect(x,y,l-.5,q-.5,an),h+.7,h+.95)
block(Polygon([(13297.,-4476.3),(13311.5,-4458.2),(13344.,-4486.5),(13332.4,-4505.5)]),7.,3.6)
block(Polygon([(13353.9,-4477.5),(13386.3,-4494.5),(13378.5,-4506.5),(13351.,-4484.6)]),4.8,4.)
block(Polygon([(13386.,-4495.5),(13413.,-4515.7),(13408.,-4520.2),(13396.2,-4521.2),(13378.7,-4507.)]),6.2,4.,sky=[(13390.5,-4504.5,4.2,3,-37),(13396.8,-4509.2,4.2,3,-37),(13402.2,-4513.,4.2,3,-37)])
lob=orient(Polygon([(13333.,-4506.),(13339.,-4498.6),(13373.7,-4530.6),(13388.4,-4543.2),(13399.4,-4543.),(13398.4,-4550.),(13381.,-4552.),(13365.4,-4543.)]).buffer(-1.5).buffer(1.5,quad_segs=5))
block(lob.difference(main),6.6,4.4,over=1.6)   # вестибюль с широким белым козырьком
for s in np.linspace(0,1,7):x,y=np.array([13382.,-4557.])+np.array([19.,1.4])*s;z=G(x,y);lathe(x,y,[(.42,z-1),(.3,5.4)],10)
ext(orient(Polygon([(13378.,-4551.),(13400.,-4548.5),(13404.,-4557.),(13381.,-4560.)])),5.3,6.9,True)   # навес подъезда
done('w1151949728','Medeu Park Hotel',*C,also=['w1151949727'])
p=fp('w1426247241').simplify(.3);c=p.centroid;C=(round(c.x,1),round(c.y,1));Z0=gz(*C);G=lambda x,y:gz(x,y)-Z0
t=floors(p,1.,4,3.7,4.1)
for x,y,an in((13477,-4499,-51),(13489,-4514,-51),(13492,-4537,68),(13486,-4551,68)):hvac(x,y,2.4,5,1.7,an+90,t) if an>0 else ext(rect(x,y,5.4,3.6,an),t,t+2.8)
done('w1426247241','Medeu Park Hotel, второй корпус',*C)
# ==================== фонтан на кольце у катка
C=(13522.,-4743.);lathe(*C,[(7.4,-1.5),(7.4,.55),(6.8,.55),(6.8,.2),(2.6,.2),(2.6,.9),(2.2,.9),(2.2,.6),(.5,.6),(.4,2.),(1.5,2.4),(1.5,2.5),(.25,2.45),(.2,3.4),(0,3.5)],36,False)
for k in range(12):t=k*math.pi/6;lathe(C[0]+5*math.cos(t),C[1]+5*math.sin(t),[(.09,.1),(.05,.8)],6)
done('medeu-fountain','Фонтан у катка Медеу',*C)
