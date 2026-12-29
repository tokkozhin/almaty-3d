"""Площадь парка Кок-Тобе: верхняя станция канатки, ресторан Abay, колесо обозрения, перевёрнутый дом, карусель, фонтан «Алма», «Битлз», навесы.
Контуры OSM; того, чего в OSM нет, — по снимку Esri с поправкой на наклон съёмки (постройки на нём сдвинуты на север метра на 3–4). Высоты оценены по фотографиям."""
import zonekit;zonekit.footprints('kok-tobe-hill')
from districts.kits.kok_tobe_hill import *
A=lambda px,py,dy=-3.2:(6784.6+(px-500)*.15,3585+(500-py)*.15+dy)   # точка вырезки снимка 6785,3585 ±75 м → метры
# ==================== верхняя станция канатной дороги: пологий свод вдоль линии канатки, торец с вывеской смотрит на площадь
X=Ax(6782.65,3630.15,-34.9);C=X.c;F=gz(*X(17,0))-gz(*C);W,E0,E1=9.25,-15,14.8;zs=4.9
def arc(z,rise,h=W,n=16):R=(h*h+rise*rise)/2/rise;m=math.asin(h/R);return[(h+R*math.sin(t),z+rise-R+R*math.cos(t)) for t in np.linspace(m,-m,n+1)]
vault(X,E0-2.4,E1+3.2,-W-1.5,W+1.5,F+zs-.1,3.8,.35,18)
for u in np.arange(E0-2,E1+3,3.4):   # гнутые фермы под сводом
    q=[X(u,v-W,z-.55) for v,z in arc(F+zs,3.4)];path3(q,.22)
a,b=X(E1,-W),X(E1,W);wall3=Polygon([(0,-12),(2*W,-12),(2*W,F+zs)]+arc(F+zs,3.2)[1:-1]+[(0,F+zs)])
door=[box(u-1.5,F+.1,u+1.5,F+3.1) for u in(3.2,6.9,11.6,15.3)];pan(a,b,wall3.difference(U(door)),-.4,0)
for g in door:pan(a,b,g,-.4,-.32);m=(g.bounds[0]+g.bounds[2])/2;pan(a,b,box(m-.06,F,m+.06,F+3.1),-.32,-.1);pan(a,b,box(g.bounds[0],F+2.3,g.bounds[2],F+2.42),-.32,-.1)
t,e=text('KOK TOBE',0,0,1.5,.32)
with made(SIGN_W):pan(a,b,affinity.translate(t,W-e/2+.2,F+4.6),0,.35)
plate([X(E1,-W+.6,F+3.75),X(E1+2.6,-W+.6,F+3.55),X(E1+2.6,W-.6,F+3.55),X(E1,W-.6,F+3.75)],.2)
for s in(-1,1):   # боковые стены с окнами; западная треть открыта под посадку
    p,q=(X(-6,-W),X(E1,-W)) if s<0 else(X(E1,W),X(-6,W));L=math.dist(p,q);n=6;wall(p,q,-12,F+zs+.25,[box((k+.5)*L/n-1.2,F+1.1,(k+.5)*L/n+1.2,F+3.3) for k in range(n)],.35)
    for u in np.arange(E0,-5,3):ext(X.rot(u,s*W,.45,.45),-12,F+zs+.2)
    beam(X(E0-2,s*W,F+zs),X(E1+2,s*W,F+zs),.4)
ext(X.r(E0-3,-W,-6,W),-14,F,True);rail([X(E0-3,-W+.2),X(E0-3,-3.6)],F);rail([X(E0-3,3.6),X(E0-3,W-.2)],F)
side(X.r(-6,-W+.3,E1-.4,W-.3),F-1,F+zs)
ext(X.rot(-10.5,0,1.1,1.1),F,F+4.3);Z=158.7-gz(*C)   # опора обводного шкива; высота каната и место шкива — ropeways в district.json, кабины рисует web/src/ropeway.js
with made(METAL):
    lathe(*X(-10.5,0),[(2.45,Z-.12),(2.76,Z-.16),(2.8,Z),(2.76,Z+.16),(2.45,Z+.12)],32);lathe(*X(-10.5,0),[(.5,Z-.3),(.5,Z+.3),(0,Z+.3)],16)
    for k in range(8):t=k*np.pi/4;q=X(-10.5+2.5*np.cos(t),2.5*np.sin(t));beam([*X(-10.5,0),Z],[*q,Z],.14)
    for s in(-1,1):   # рельсы, по которым кабины идут вдоль перрона, и подвесы к своду
        beam(X(E0-3.6,s*3.25,Z+.35),X(-10.5,s*3.25,Z+.35),.16,.3)
        for u in(-17,-14,-11.4):beam(X(u,s*3.25,Z+.35),X(u,s*3.25,F+zs+2.6),.12)
done('w125728941','Верхняя станция канатной дороги',*C,also=['mb5be36c1f8ca','m3fde95d5ed3f'])
# ==================== ресторан Abay: стеклянный барабан, расширяющийся кверху, терраса над паркингом, каменный корпус с арками
C=(6757.,3570.);F=151.9-gz(*C);D=A(303,568);DR=Point(*D)
ter=orient(Polygon([A(*p) for p in((142,497),(250,738),(462,662),(462,592),(400,470),(250,470))]));ext(ter,F-.7,F,True);belt(ter,F-1.1,.95,.25)
low=orient(ter.buffer(-3.2,join_style=2));side(low,-16,F-4.6);glazed(low,F-4.6,F-.7,2.4,1,.14,.2)
for a,b in list(edges(ter))[:]:
    L=math.dist(a,b);m=max(1,round(L/5.4))
    for k in range(m):q=A2(a)+(A2(b)-A2(a))*(k+.5)/m;i=Point(*q);c=low.exterior.interpolate(low.exterior.project(i));d=(np.array([c.x,c.y])-q)*.22;ext(rect(*(q+d),.55,.55),-16,F-.7)
c=[q[:2] for q in ter.exterior.coords][:-1];o=min(range(len(c)),key=lambda i:math.dist(c[i],A(142,497)));c=c[o:]+c[:o];rail([Polygon(c).buffer(-.3,join_style=2).exterior.interpolate(Polygon(c).buffer(-.3,join_style=2).exterior.project(Point(q))).coords[0] for q in c[:4]],F,1.1,1.5)
rd=lambda z:12.4+2.*(z/8.2)**1.35                     # радиус стекла на высоте z от террасы
Z=np.linspace(0,8.2,7);lathe(*D,[(rd(z),F+z) for z in Z],64);N=44
P=lambda k,z,o=.08:(D[0]+(rd(z)+o)*math.cos(2*np.pi*k/N),D[1]+(rd(z)+o)*math.sin(2*np.pi*k/N),F+z)
for k in range(N):path3([P(k,z) for z in Z[::2]],.12)
for i,z in enumerate(Z[1:-1]):path3([P(k,z) for k in range(N+1)],.1)
for k in range(0,N,2):beam(P(k,Z[2]),P(k+1,Z[4]),.09);beam(P(k+2,Z[2]),P(k+1,Z[4]),.09)
lathe(*D,[(14.35,F+8.1),(15.1,F+8.3),(15.25,F+9.6),(14.7,F+9.75),(14.5,F+8.9)],64);lathe(*D,[(14.6,F+8.9),(5.2,F+9.15)],64)   # белый венец и плоская кровля
with made(SIGN_B):lathe(*D,[(15.19,F+8.55),(15.29,F+9.35)],64,False);lathe(*D,[(5.24,F+9.2),(5.24,F+9.6)],32,False)   # ночью венец светится синим кольцом: Commons, «Башня Коктобе4»
with made(LIGHT):lathe(*D,[(14.52,F+8.02),(14.52,F+8.12)],64,False)
lathe(*D,[(5.2,F+9.1),(5.2,F+9.75),(4.6,F+9.8),(4.4,F+9.5),(3.2,F+10.1),(0,F+10.45)],32)
B=orient(Polygon([A(*p) for p in((345,290),(521,345),(489,410),(446,470),(420,540),(408,610),(303,568),(240,470))]));H=F+5.6
for a,b in edges(B):
    L=math.dist(a,b);n=(A2(b)-A2(a))/L;n=(n[1],-n[0]);far=DR.distance(Point(*((A2(a)+A2(b))/2)))
    if far<11:wall(a,b,-10,H);continue
    if n[0]<-.6 and L>12:m=round(L/4.6);wall(a,b,-10,H,[arch((k+.5)*L/m,F+.5,2.9,4.2,.1,8) for k in range(m)],.6);[pan(a,b,box(k*L/m-.35 if k else 0,-6,k*L/m+.35 if k<m else L,H-.6),0,.22) for k in range(m+1)]
    else:m=max(1,round(L/3.));wall(a,b,-10,H,[box((k+.5)*L/m-.55,F+2.6,(k+.5)*L/m+.55,F+3.7) for k in range(m)] if L>5 else [],.35)
roof(B,H,1.);belt(B,H+.55,.45,.3)
wk=orient(Polygon([A(*p) for p in((521,345),(540,350),(520,440),(478,505),(462,592),(462,662),(405,640),(408,610),(420,540),(446,470),(489,410))]));ext(wk,-14,F+.05)   # наклонная дорожка с белым парапетом
for s in('p',):
    q=[A(*p) for p in((521,352),(497,410),(455,470),(430,540),(424,600))]
    for a,b in zip(q[:-1],q[1:]):ext(LineString([a,b]).buffer(.22,cap_style=3),F,F+1.15)
for (x,y),w,l,h in(((365,415),8.6,12.,1.),((392,385),5.,2.4,2.),((345,440),5.,3.,1.8),((340,468),5.,3.,1.8),((440,390),6.,4.,1.2)):hvac(*A(x,y),w,l,h,-19,H)
ext(rect(*A(372,268),2.3,2.3,-19),-8,F+9.4);ext(rect(*A(372,268),2.8,2.8,-19),F+9.4,F+9.9,True)   # труба
Y=Ax(*A(424,612),-70);a,b=Y(3.,-2.9),Y(3.,2.9);ext(Y.r(-4,-2.9,2.4,2.9),F,F+6.3);wall(a,b,F,F+6.7,[arch(2.9,F+.05,2.6,4.6,0.)],.6);[quad([*p,F],[*q,F],[*q,F+6.7],[*p,F+6.7]) for p,q in((b,Y(2.3,2.9)),(Y(2.3,-2.9),a))];flat(Y.r(2.3,-2.9,3,2.9),F+6.7)   # белый портал входа
ext(Y.r(-4,2.9,2.2,8.4),F,F+5.4);t,e=text('ABAY',0,0,.8,.16)
with made(SIGN_W):pan(a,b,affinity.translate(t,2.9-e/2+.1,F+5.4),0,.2)
G=[A(*p) for p in((225,330),(305,362),(262,470),(190,432))];gz0=max(gz(*p) for p in G)-gz(*C)+4.;L=lambda s,t:[*(A2(G[0])*(1-s)*(1-t)+A2(G[1])*s*(1-t)+A2(G[2])*s*t+A2(G[3])*(1-s)*t),gz0]   # перголa из белых панелей
for i in range(2):
    for j in range(4):plate([L(i/2+.02,(j+.95)/4),L((i+.96)/2,(j+.95)/4),L((i+.96)/2,(j+.05)/4),L(i/2+.02,(j+.05)/4)],.18)
for s in(0,1):
    for j in range(5):q=L(s,j/4);beam([q[0],q[1],gz0-14],[q[0],q[1],gz0],.25)
done('w451608121','Ресторан Abay',*C,also=['md38895774419'])
# ==================== колесо обозрения: 24 кабины, ось на опорах с двух сторон, плоскость вдоль бровки
X=Ax(6823.,3608.4,-71.5);C=X.c;R=14.6;zc=18.2;P=lambda r,t,n:X(r*math.cos(t),n,zc+r*math.sin(t));N=24
pl=orient(Polygon(FP['w1569484164'][0]));ext(pl,-3,.9);c=[q[:2] for q in pl.buffer(-.3,join_style=2).exterior.coords][:-1];rail(c,.9,1.1,1.6,True)
for n in(-.85,.85):
    for r,w in((R,.2),(R-1.7,.13),(R*.52,.1)):path3([P(r,2*np.pi*k/48,n) for k in range(49)],w)
    for k in range(N):
        t=2*np.pi*k/N;beam(P(.7,t,n*1.6),P(R,t,n),.12);beam(P(R-1.7,t,n),P(R,t+np.pi/N,n),.09);beam(P(R,t+np.pi/N,n),P(R-1.7,t+2*np.pi/N,n),.09)
for k in range(N):
    t=2*np.pi*(k+.5)/N;beam(P(R,t,-.85),P(R,t,.85),.12);t=2*np.pi*k/N;beam(P(R+.9,t,-1.),P(R+.9,t,1.),.14);[beam(P(R,t,n*.85),P(R+.9,t,n*.95),.13) for n in(-1,1)]
    x,y,z=P(R+.9,t,0);q=lambda w,l:[tuple(p) for p in np.array(rect(x,y,w,l,X.deg).exterior.coords)[:-1]];q=lambda w,l,x=x,y=y:ccw(np.array(rect(x,y,w,l,X.deg).exterior.coords)[:-1])
    beam([x,y,z],[x,y,z-.5],.12);flat(Polygon(q(1.2,1.2)),z-2.5,False);loft(q(1.2,1.2),q(1.7,1.55),z-2.5,z-1.75);loft(q(1.6,1.45),q(1.5,1.35),z-1.75,z-.7);loft(q(1.75,1.6),q(1.1,1.),z-.72,z-.4);flat(Polygon(q(1.1,1.)),z-.4);flat(Polygon(q(1.75,1.6)),z-.72,False)
    for a,b in((-.8,-.72),(.8,-.72),(-.8,.72),(.8,.72)):p=np.array([x,y])+X.u*a+X.v*b;beam([*p,z-1.78],[*p,z-.7],.09)
beam(X(0,-3.4,zc),X(0,3.4,zc),.9);[beam(X(0,n,zc),X(0,n*1.25,zc),1.7) for n in(-1.4,1.4)]
for n in(-1,1):
    for u in(-8.6,8.6):beam(X(u,n*5.3,.9),X(u*.02,n*3.,zc),.5);beam(X(u*.55,n*5.3,.9),X(u*.02,n*3.,zc),.3)
    beam(X(-4.6,n*4.2,9.6),X(4.6,n*4.2,9.6),.3);beam(X(0,n*9.,.2),X(0,n*3.1,zc),.36)
b=X.r(-1.7,3.4,1.7,3.6);ext(b,zc-1.3,zc+1.3,True)   # щит в центре
ext(X.rot(5.5,-3.2,3,2.4),.9,3.4);ext(X.rot(5.5,-3.2,3.5,2.9),3.4,3.6,True);ext(X.rot(0,0,8,3),.9,1.5)
done('w1569484164','Колесо обозрения',*C)
# ==================== перевёрнутый дом: стоит на коньке, фундамент наверху, на балконе жёлтая машина
X=Ax(6819.8,3629.2,196.5);C=X.c;q=lambda u0,v0,u1,v1:[X(u0,v0),X(u1,v0),X(u1,v1),X(u0,v1)];ze,zt=3.1,8.5
ext(X.r(-6.6,-6.6,6.2,6.6),-3,.06);loft(q(-1.2,-3.4,1.2,3.4),q(-6.1,-6.7,6.,6.7),.05,ze);ext(X.r(-6.6,-7.2,6.5,7.2),ze,ze+.35,True)
body=X.r(-5.2,-4.2,5.,6.2);bd=list(edges(body))
for a,b in bd:
    L=math.dist(a,b);m=max(2,round(L/3.4));H=[box((k+.5)*L/m-.65,4.7,(k+.5)*L/m+.65,6.9) for k in range(m)];wall(a,b,ze,zt,H,.25)
    for k in range(m):h=H[k];pan(a,b,h.buffer(.28,join_style=2).difference(h),0,.14);x=(k+.5)*L/m;pan(a,b,box(x-.05,4.7,x+.05,6.9),-.25,-.08);pan(a,b,box(x-1.05,6.98,x+1.05,7.25),0,.3)
    pan(a,b,box(0,ze+.3,.3,zt),0,.12);pan(a,b,box(L-.3,ze+.3,L,zt),0,.12)
    for z in np.arange(ze+.6,zt,.35):Face(a,b,z,z+.05).box(0,1,z,z+.05,0,.03)
ext(X.r(-6.4,-7.2,6.2,7.),zt,zt+.3,True);ext(X.r(-6.7,-7.5,6.5,7.3),zt+.3,zt+1.,True)
a,b=X(6.6,-1.),X(6.6,3.);ext(X.r(4.9,-1.,6.4,3.),1.2,zt);wall(a,b,1.2,zt,[box(1.2,1.7,2.8,4.4),box(1.1,5.1,2.9,7.7)],.2)   # средняя часть с окнами и фронтон остриём вниз
for u in(.15,3.85):pan(a,b,box(u-.22,1.2,u+.22,zt),0,.35)
pan(a,b,Polygon([(-1.6,ze+.35),(2.,.35),(5.6,ze+.35),(5.6,ze-.1),(2.,-.05+.1),(-1.6,ze-.1)]),-.2,.35);pan(a,b,box(.7,4.55,3.3,4.9),0,.5)
rail([X(-5,-6.9),X(5.6,-6.9),X(5.6,-4.4)],ze+.35,1.,1.);[ext(X.rot(u,-6.7,.3,.3),ze+.3,zt) for u in(-5,0,5.4)]
ca=Ax(*X(1.6,-5.7),X.deg);z=zt-.02;k=lambda u0,u1,w:[ca(u0,-w),ca(u1,-w),ca(u1,w),ca(u0,w)]   # машина вверх колёсами
loft(k(-1.2,.9,.62),k(-1.7,1.3,.76),z-1.75,z-1.15);flat(Polygon(k(-1.2,.9,.62)),z-1.75,False);ext(Polygon(ccw(k(-2.1,2.1,.82))),z-1.15,z-.45,True)
for u in(-1.3,1.3):
    for v in(-.75,.75):beam(ca(u-.0,v-.12,z-.3),ca(u,v+.12,z-.3),.6)
for i in range(11):ext(X.r(-5.6+i*.55,-8.4,-5.05+i*.55,-7.3),0 if i<1 else .3*i-.3,.3*i+.1,True)
path3([X(-5.6,-8.4,1.),X(.4,-8.4,4.4)],.08);done('w1569484163','Перевёрнутый дом',*C)
# ==================== карусель
C=(6799.,3655.);x,y=C
with made(CONCRETE):lathe(x,y,[(8.6,-4),(8.6,.25),(8.3,.35),(0,.35)],40,False)
lathe(x,y,[(4.9,.35),(4.9,.75),(0,.75)],32,False)
with made(ACCENT):lathe(x,y,[(5.1,4.35),(5.5,4.3),(5.5,5.),(5.2,5.05),(2.6,6.1),(.7,7.2),(.5,7.9),(.8,8.1),(0,8.7)],12,False)
lathe(x,y,[(0,4.4),(5.1,4.4)][::-1],32);lathe(x,y,[(1.25,.7),(1.,2.2),(1.45,4.4)],12,False)
for k in range(12):
    t=k*np.pi/6;e=np.array([math.cos(t),math.sin(t)]);g=np.array([-e[1],e[0]]);q=np.array(C)+e*5.4;finial(*q,4.95,.22)
    for r,h in((4.3,1.5+.3*(k%2)),(2.7,1.8-.3*(k%2))):
        p=np.array(C)+e*r;beam([*p,.75],[*p,4.4],.07);beam([*(p-g*.5),h],[*(p+g*.5),h+.05],.34,.42);beam([*(p+g*.42),h+.1],[*(p+g*.78),h+.62],.2);beam([*(p+g*.72),h+.62],[*(p+g*1.05),h+.45],.18);[beam([*(p+g*s),h],[*(p+g*s*1.35),h-.62],.1) for s in(-.42,.42)]
up=max(gz(x+8.6*math.cos(t),y+8.6*math.sin(t)) for t in np.arange(24)*np.pi/12)-gz(x,y)   # диск ровный, склон — нет
for q in OUT:q[:,:,2]+=up
done('kok-tobe-carousel','Карусель',*C)
# ==================== фонтан желаний «Алма»
C=(6827.6,3579.6);x,y=C;lathe(x,y,[(2.5,-.6),(2.5,.1),(2.25,.15),(2.2,.62),(2.4,.7),(2.4,.86),(1.9,.86),(1.85,.4)],40,False);lathe(x,y,[(1.9,.55),(0,.55)],32)
lathe(x,y,[(.62,.4),(.5,.8),(.55,.95),(1.1,1.08),(1.15,1.22),(.9,1.3),(.4,1.28)],24);lathe(x,y,[(0,1.42),(.42,1.27),(.78,1.5),(1.02,1.95),(1.08,2.4),(.95,2.85),(.62,3.1),(.3,3.05),(.06,2.86)],28)
path3([(x,y,2.8),(x+.05,y+.03,3.15),(x+.22,y+.12,3.42)],.12);plate([(x+.1,y,3.25),(x+.5,y-.35,3.18),(x+1.02,y-.1,2.98),(x+.55,y+.22,3.2)],.07);done('kok-tobe-apple','Фонтан желаний «Алма»',*C)
# ==================== памятник «Битлз»: Леннон на скамье с гитарой, трое за спинкой
X=Ax(6814.,3500.,200);C=X.c
with made(STONE):ext(X.r(-2.2,-3,2.4,3),-.5,.12)
for k in range(5):ext(X.r(-.32+k*.15,-1.7,-.2+k*.15,1.7),.5,.56,True)
for k in range(4):beam(X(-.42-k*.05,-1.7,.72+k*.14),X(-.42-k*.05,1.7,.72+k*.14),.05,.11)
for v in(-1.5,0,1.5):ext(X.rot(-.05,v,.7,.1),.1,.5);beam(X(-.32,v,.1),X(-.6,v,1.25),.09)
t=math.radians(X.deg);man(*X(-.1,.9),.12,1.1,True,t);p=X(.3,.75);beam([*p,.98],[*X(.35,1.0),1.05],.42,.16);beam([*X(.33,.8),1.05],[*X(.3,1.75),1.45],.07)
for v in(-1.3,-.55,.3):man(*X(-1.05,v),.1,1.1,False,t)
done('kok-tobe-beatles','Памятник «Битлз»',*C)
# ==================== тёмные парусные навесы: четырёхугольники на мачтах, два угла выше
C=A(630,490);g=gz(*C)
def sail(P,n=8):
    P=[np.array(p,float) for p in P];S=lambda s,t:(P[0]*(1-s)+P[1]*s)*(1-t)+(P[3]*(1-s)+P[2]*s)*t;m=sum(P)/4;f=lambda i,j:(lambda s,t:S(s,t)+(m-S(s,t))*[1,1,.0]*(.2*4*(s*(1-s)*abs(2*t-1)**3+t*(1-t)*abs(2*s-1)**3)))(i/n,j/n)
    for i in range(n):
        for j in range(n):a,b,c,d=f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1);quad(a,b,c,d);quad(d-[0,0,.05],c-[0,0,.05],b-[0,0,.05],a-[0,0,.05])
    for p in P:o=(p-m)*[.06,.06,0];beam([*(p+o)[:2],-2.5],[*(p+o)[:2],p[2]+.5],.22);beam(p+o+[0,0,.4],p,.06)
sail([[*A(585,500),3.6],[*A(565,435),6.6],[*A(645,412),3.6],[*A(660,468),6.6]][::-1]);sail([[*A(633,565),6.6],[*A(587,503),3.6],[*A(660,470),6.6],[*A(692,515),3.6]][::-1])
done('kok-tobe-sails','Навесы на площади',*C)
# ==================== надпись «I ♥ ALMATY» на смотровой площадке
X=Ax(6751.,3636.,-34.9);C=X.c;t,e=text('I♥ALMATY',0,0,1.7,.34);a,b=X(0,-e/2),X(0,e/2);
L=sorted(pp(affinity.translate(t,0,.55)),key=lambda g:g.bounds[0])   # второй знак — красное сердце
for k,g in enumerate(L):
    with made(SIGN_R if k==1 else SIGN_W):pan(a,b,g,-.25,.25);pan(b,a,affinity.scale(g,-1,1,origin=(e/2,0)),-.25,.25)
ext(X.r(-.6,-e/2-.5,.6,e/2+.5),-2.5,.5)
done('kok-tobe-love','I ♥ Almaty',*C)
