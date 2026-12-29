"""Храм Петра и Павла, памятник и малый фонтан в парке Первого Президента. Колоннада, большой фонтан и MEGA — в landmarks.py.
Храм: контур OSM, расположение глав, апсиды и колокольни — по снимку Esri, ярусы — по фотографиям, высоты оценочные."""
import zonekit;zonekit.footprints('alfarabi-west')
from districts.kits.alfarabi_west import *
# ==================== храм святых апостолов Петра и Павла: алтарь на восток, колокольня с запада
C=(363.9,-874.1);AN=3.8;ca,sa=math.cos(math.radians(AN)),math.sin(math.radians(AN))
L=lambda u,v:(C[0]+u*ca-v*sa,C[1]+u*sa+v*ca)
G=lambda g:orient(shapely.transform(g,lambda q:np.array([L(*e) for e in q])))
ngon=lambda u,v,r,n=8:G(Polygon([(u+r*math.cos(2*np.pi*(k+.5)/n),v+r*math.sin(2*np.pi*(k+.5)/n)) for k in range(n)]))
def cross(x,y,z,s=1.):
    lathe(x,y,[(.1*s,z-.3),(.34*s,z+.25*s),(.1*s,z+.6*s)],10);beam([x,y,z],[x,y,z+2.9*s],.13*s);d=np.array([sa,-ca])*s   # перекладины с севера на юг
    for h,w in((2.3,.35),(1.85,.75)):beam([x-d[0]*w,y-d[1]*w,z+h*s],[x+d[0]*w,y+d[1]*w,z+h*s],.12*s)
    beam([x-d[0]*.4,y-d[1]*.4,z+1.35*s],[x+d[0]*.4,y+d[1]*.4,z+1.05*s],.1*s)
def onion(x,y,z,r,h):   # луковица: шире барабана, с острым верхом
    q=[(.86,0),(1.,.14),(1.05,.27),(.98,.42),(.76,.57),(.46,.7),(.22,.81),(.1,.91),(.05,1.)];lathe(x,y,[(a*r,z+b*h) for a,b in q],24)
def drum(u,v,r,z0,z1,n,w,h,cor=.35):
    p=ngon(u,v,r,n)
    for a,b in edges(p):
        l=math.dist(a,b);wall(a,b,z0,z1,[arch(l/2,z1-h-.55,w,h,.1)] if w else [],.3)
        ext(rect(*a,.28,.28),z0,z1)
    for z,o in((z1-.3,cor*.6),(z1,cor)):q=p.buffer(o,join_style=2);ext(q,z,z+.3,True)
    return p
H=9.6;E0=Point(8.6,0).buffer(8.2,16);body=G(shapely.union_all([box(-13,-12,12,12),E0.intersection(box(8,-12,20,12)),box(-14.6,-4.4,-12,4.4)]))
for a,b in edges(body):
    l=math.dist(a,b);f=Face(a,b,-2,H)
    if l<1.2 or l>6 or True:
        if l>6:   # высокие арочные окна в глубоких нишах, пояс и пилястры
            m=max(1,round(l/3.3));st=l/m;wall(a,b,-2,H,[arch((k+.5)*st,3.9,1.35,3.9,.05) for k in range(m)]+[box((k+.5)*st-.5,.6,(k+.5)*st+.5,1.9) for k in range(m)],.4)
            for k in range(m+1):u=min(max(k/m,.26/l),1-.26/l);f.box(u-.24/l,u+.24/l,-2,H,0,.22)
            for k in range(m):
                for s in(-1,1):u=((k+.5)*st+s*.86)/l;f.box(u-.09/l,u+.09/l,3.8,6.9,0,.16)
        else:f.pane(m=AUTO)
for z,h,o in((2.6,.35,.25),(H-1.1,.25,.2),(H-.4,.4,.55)):q=body.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(body.buffer(-.05));flat(r,z+h);flat(r,z,False)
for t in(-50,-25,0,25,50):   # окна апсиды накладными арками
    e=math.radians(t);x,y=L(8.6+8.25*math.cos(e),8.25*math.sin(e));q=(-math.sin(e+math.radians(AN)),math.cos(e+math.radians(AN)));o=.9;pts=[(-o,3.9),(-o,6.9)]+[(-o*math.cos(g),6.9+o*math.sin(g)) for g in np.linspace(.4,np.pi-.4,5)]+[(o,6.9),(o,3.9)]
    for p0,p1 in zip(pts[:-1],pts[1:]):beam([x+q[0]*p0[0],y+q[1]*p0[0],p0[1]],[x+q[0]*p1[0],y+q[1]*p1[0],p1[1]],.2)
box4=lambda u0,v0,u1,v1:[L(*q) for q in((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
flat(body,H);loft(box4(-13.6,-12.6,12.6,12.6),box4(-7,-6.6,7,6.6),H,13.);flat(Polygon(box4(-7,-6.6,7,6.6)),13.)   # вальмовая крыша
ap=[L(8.6+8.8*math.cos(t),8.8*math.sin(t)) for t in np.linspace(-1.35,1.35,15)];tip=[*L(7.2,0),12.6]
for a,b in zip(ap[:-1],ap[1:]):T([[[*a,H],[*b,H],tip]])
drum(0,0,7.4,11,15.4,8,1.5,2.2,.7)   # второй ярус, гранёная крыша, барабан и глава
r0,r1=[list(ngon(0,0,r).exterior.coords)[:-1] for r in(8.2,3.6)];loft(r0,r1,15.7,18.2);drum(0,0,3.3,18,21.6,8,1.1,2.3,.45);x,y=L(0,0);lathe(x,y,[(3.5,21.9),(3.,22.3)],24);onion(x,y,22.1,3.7,5.2);cross(x,y,27.2,1.1)
for u in(-7.3,7.3):
    for v in(-7.3,7.3):
        ext(ngon(u,v,2.),10,12.4);drum(u,v,1.7,12.2,14.9,8,.6,1.6,.3);x,y=L(u,v);onion(x,y,15.1,1.95,2.9);cross(x,y,17.9,.75)
U=-14.4   # колокольня: восьмерик, ярус звона, шатёр
for a,b in edges(ngon(U,0,4.3)):l=math.dist(a,b);wall(a,b,-2,14.6,[arch(l/2,9.9,1.2,3.2,.05),arch(l/2,3.4,1.2,3.4,.05)],.4)
for z in(8.8,14.2):ext(ngon(U,0,4.8),z,z+.5,True)
b8=ngon(U,0,3.9);flat(ngon(U,0,4.4),14.72)
for a,b in edges(b8):
    l=math.dist(a,b);wall(a,b,14.7,20.6,[arch(l/2,15.6,1.9,4.1,.05)],.5,False);ext(rect(*a,.6,.6),14.7,20.6)
for a,b in edges(ngon(U,0,3.35)):l=math.dist(a,b);wall(b,a,14.7,20.6,[arch(l/2,15.6,1.62,4.1,.05)],.0,False)
flat(b8,20.,False);x,y=L(U,0)
for k in range(5):t=k*2*np.pi/5;lathe(x+1.5*math.cos(t),y+1.5*math.sin(t),[(.55,17.3),(.42,17.6),(.3,18.2),(.12,18.45),(.05,20)],10)   # колокола
for z,o in((20.4,4.4),(20.9,4.8)):ext(ngon(U,0,o),z,z+.5,True)
r0,r1=[list(ngon(U,0,r).exterior.coords)[:-1] for r in(4.7,.55)];loft(r0,r1,21.4,31.);lathe(x,y,[(.6,30.8),(.6,31.8)],12);onion(x,y,31.7,.85,1.6);cross(x,y,33.2,.95)
for e in range(0,8,2):   # слухи на шатре
    t=2*np.pi*(e+1)/8+math.radians(AN);q=(x+3.1*math.cos(t),y+3.1*math.sin(t));ext(rect(*q,1.3,.9,math.degrees(t)),22.4,24.4);lathe(*q,[(.8,24.4),(0,25.6)],4,False,math.radians(45)+t)
for s,w in((-1,3.),(1,3.)):   # крыльца с лестницами на южной и северной сторонах
    for k in range(7):ext(G(box(-1.6-w/2,min(s*12,s*(13.4+k*.45)),-1.6+w/2,max(s*12,s*(13.4+k*.45)))),-2,2.5-k*.36)
    ext(G(box(-3.6,min(s*12,s*14.2),.4,max(s*12,s*14.2))),6.6,7.,True)
    for u in(-3.4,.2):lathe(*L(u,s*13.9),[(.2,-2),(.2,6.6)],10)
done('w253470628','Храм святых апостолов Петра и Павла',*C,also=['me1964afe46d9'])   # ложный контур Microsoft: тень храма
# ==================== памятник: сидящая фигура перед каменными крыльями на стойках
C=(-564,-1026);A0=math.radians(35);d=np.array([math.cos(A0),math.sin(A0)]);n=np.array([-d[1],d[0]]);Q=np.array(C)+d*4.2;R=8.6
P=lambda f,s:tuple(np.array(C)+d*f+n*s);deg=math.degrees(A0)
B=lambda f,s,w,l,z0,z1:ext(rect(*P(f,s),w,l,deg),z0,z1,True)
ts=np.linspace(-1.12,1.12,29);at=lambda t,r:(Q[0]+r*math.cos(A0+np.pi+t),Q[1]+r*math.sin(A0+np.pi+t))
lo=lambda t:2.5+1.5*(abs(t)/1.12)**1.6;hi=lambda t:4.1+2.*(abs(t)/1.12)**1.3-(.9*max(0,1-abs(t)/.18))
for t0,t1 in zip(ts[:-1],ts[1:]):
    a,b,a1,b1=at(t0,R),at(t1,R),at(t0,R+.75),at(t1,R+.75)
    quad([*b,lo(t1)],[*a,lo(t0)],[*a,hi(t0)],[*b,hi(t1)]);quad([*a1,lo(t0)],[*b1,lo(t1)],[*b1,hi(t1)],[*a1,hi(t0)]);quad([*a,hi(t0)],[*a1,hi(t0)],[*b1,hi(t1)],[*b,hi(t1)]);quad([*b,lo(t1)],[*b1,lo(t1)],[*a1,lo(t0)],[*a,lo(t0)])
for t,s in((ts[0],1),(ts[-1],-1)):e=[[*at(t,R),lo(t)],[*at(t,R+.75),lo(t)],[*at(t,R+.75),hi(t)],[*at(t,R),hi(t)]];quad(*(e if s>0 else e[::-1]))
ring=lambda r0,r1,z0,z1,m=1.12:ext(orient(Polygon([at(t,r0) for t in np.linspace(-m,m,29)]+[at(t,r1) for t in np.linspace(m,-m,29)])),z0,z1)
ring(R-.7,R+1.3,-1,.5,1.2)
for t in np.linspace(-1.05,1.05,9):q=at(t,R+.37);ext(rect(*q,.6,.45,math.degrees(A0+t)),.4,lo(t)+.1)
for t in np.linspace(-.98,.98,16):   # кованая решётка: спирали между стойками
    q=np.array(at(t,R+.37));e=np.array([-math.sin(A0+t),math.cos(A0+t)]);c=[(.5*(1-k/16)*math.cos(k*.75),1.45+.7*(1-k/16)*math.sin(k*.75)) for k in range(14)]
    for (u0,z0),(u1,z1) in zip(c[:-1],c[1:]):beam([*(q+e*u0),z0],[*(q+e*u1),z1],.07)
ext(rect(*P(0,0),4.4,4.,deg),-1,.25);ext(rect(*P(0,0),2.8,2.4,deg),.25,1.75);ext(rect(*P(0,0),3.,2.6,deg),1.75,1.95)
with made(ACCENT):
    B(-.35,0,1.2,1.5,1.95,3.);B(-.8,0,.35,1.4,3.,3.6)   # сиденье и фигура
    for s in(-.36,.36):beam([*P(-.4,s),3.25],[*P(.72,s*1.25),3.2],.5,.46);beam([*P(.72,s*1.25),3.35],[*P(.82,s*1.25),2.],.42,.42);B(1.02,s*1.25,.72,.32,1.95,2.2);beam([*P(-.45,s*1.75),4.55],[*P(-.25,s*2.25),3.75],.34);beam([*P(-.25,s*2.25),3.8],[*P(.5,s*1.4),3.55],.28)
    x,y=P(-.5,0);lathe(x,y,[(.55,3.),(.56,3.5),(.64,4.2),(.66,4.55),(.45,4.85),(.19,4.95),(.18,5.1)],14);lathe(x,y,[(.05,5.02),(.23,5.1),(.31,5.32),(.31,5.52),(.2,5.72),(0,5.8)],14)
done('nazarbaev-monument','Памятник Назарбаеву',*C)
# ==================== малый фонтан перед колоннадой
C=(-405.7,-867.2);lathe(*C,[(5.75,-1.5),(5.75,.75),(5.95,.85),(5.95,1.1),(5.1,1.1),(5.1,.55)],48,False)
with made(TEAL):lathe(*C,[(5.12,.62),(0,.62)],48)
lathe(*C,[(1.5,.4),(1.1,.9),(.7,1.3),(.6,2.),(.9,2.2),(2.6,2.55),(2.75,2.8),(2.5,2.75),(.5,2.55),(.4,3.4),(.6,3.55),(1.5,3.8),(1.6,4.),(1.4,3.95),(.3,3.8),(.22,4.7),(.42,4.95),(.12,5.3),(0,5.6)],32)
for k in range(8):t=k*np.pi/4;lathe(C[0]+4.3*math.cos(t),C[1]+4.3*math.sin(t),[(.16,.5),(.22,1.),(.08,1.3),(0,1.5)],8)
done('president-park-fountain','Малый фонтан у колоннады',*C)
