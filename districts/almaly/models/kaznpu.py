"""Корпус КазНПУ имени Абая, Толе би, 84: персиковый трёхэтажный корпус углом, на север — белый портал с аттиком, парными пилястрами, тремя арками и рельефами студентов.
Длины — OSM и семь панорам Яндекса 2023–2024 (портал 17,1 м, шире контура), крыша — спутник 2025. Западная и дворовые стены — оценка. Источники — kaznpu.sources.json"""
import zonekit;zonekit.footprints((3500,5750,3590,5815))
from districts.kits.old_center import *
A=At(3574.4,5805.6,4.07);C=A(-26,-14);G=lambda u,v:gz(*A(u,v))-gz(*C)   # начало — северо-восточный угол, u на восток, v на север
Z=-155.55-gz(*C)   # пол крыльца; окна трёх этажей, верх главного карниза и аттика
bt=min(G(u,v) for u,v in((-64.7,-9.3),(0,0),(-17,0),(-64.7,-27)))-1.2
S=[Z+.72,Z+4.67,Z+8.62];WH=2.05;EW=1.3;H=Z+12.3;HA=Z+16.4
PW,NW,WE,WN,WS,HW=-64.7,-50.8,-10.4,-12.3,-22.5,-12.8   # запад павильона, восток его выступа, запад восточного крыла, север и юг западного крыла, запад головы
def frame(a,b,x,z,w=EW,h=WH):   # переплёт: стойка, импост, рама и отлив
    o=box(x-w/2,z,x+w/2,z+h)
    with made(WHITE):
        pan(a,b,o.difference(o.buffer(-.07,join_style=2)),-.2,-.1);pan(a,b,box(x-.045,z,x+.045,z+h),-.2,-.1);pan(a,b,box(x-w/2,z+h*.68,x+w/2,z+h*.68+.08),-.2,-.1);pan(a,b,box(x-w/2-.1,z-.09,x+w/2+.1,z),0,.12)
def facade(p,q,X,top=H,rows=S,extra=(),w=EW,m=AUTO,plinth=STONE):
    """стена от p к q: X — оси окон во всех этажах, extra — ещё проёмы (x, z, ширина, высота)"""
    a,b=A(*p),A(*q);L=math.dist(a,b);O=[(x,z,w,WH) for x in X for z in rows]+list(extra)
    with made(m):wall(a,b,bt,top,[box(x-e/2,z,x+e/2,z+h) for x,z,e,h in O],.25)
    for x,z,e,h in O:frame(a,b,x,z,e,h)
    if plinth:
        with made(plinth):pan(a,b,box(0,bt,L,Z-.12),0,.07)
    return a,b,L
def strip(a,b,x0,x1,z0,z1,o=.12,m=WHITE):
    with made(m):pan(a,b,box(x0,z0,x1,z1),0,o)
def pilaster(a,b,x,w=1.1):strip(a,b,x-w/2,x+w/2,Z-.1,H-.62,.14);strip(a,b,x-w/2-.06,x+w/2+.06,H-1.0,H-.85,.2)
def rust(a,b,x0,x1,z0,z1,m=WHITE,h=.62,l=1.5,o=.08):   # руст: плоскость и блоки со швами вразбежку
    n=round((z1-z0)/h);h=(z1-z0)/n
    with made(m):
        pan(a,b,box(x0,z0,x1,z1),0,o-.04)
        for i in range(n):
            c=[x0]+[x for x in np.arange(x0+(l if i%2 else l/2),x1-.3,l)]+[x1]
            for s,t in zip(c[:-1],c[1:]):pan(a,b,box(s+.02*(s>x0),z0+i*h+.025,t-.02*(t<x1),z0+(i+1)*h),o-.04,o)
def ring(x,z,r,k=.62):c=Point(x,z);return c.buffer(r,8).difference(c.buffer(r*k,8))
def medal(a,b,x,z,r=.33):
    with made(WHITE):pan(a,b,ring(x,z,r),0,.1);pan(a,b,Point(x,z).buffer(r*.3,4),0,.12)
def emblem(a,b,x,z,r=.8):   # знак университета: красный круг, белые кольцо и раскрытая книга
    with made(TERRACOTTA):pan(a,b,Point(x,z).buffer(r,12),0,.14)
    with made(WHITE):
        pan(a,b,ring(x,z,r*.98,.9),0,.17)
        for t in(-1,1):pan(a,b,Polygon([(x+t*.06,z-r*.45),(x+t*r*.5,z-r*.2),(x+t*r*.5,z+r*.35),(x+t*.06,z+r*.55)]),0,.17)
def bracket(a,b,x,z):   # лепная консоль на пилоне
    pan(a,b,box(x-.42,z+.34,x+.42,z+.5),0,.42);pan(a,b,box(x-.3,z,x+.3,z+.34),0,.26)
def duo(a,b,x0,x1):   # общая белая рама двух осей на два этажа, между ними медальон
    t=S[1]+WH+.42;c=(x0+x1)/2
    with made(WHITE):
        O=[box(x-EW/2,z,x+EW/2,z+WH) for x in(x0,x1) for z in S[:2]]+[box(x-.48,S[0]+WH+.3,x+.48,S[1]-.35) for x in(x0,x1)]
        pan(a,b,U([box(x-1.02,Z-.1,x+1.02,t) for x in(x0,x1)]).difference(U(O)),0,.09)
        for x in(x0-.98,x1+.98):pan(a,b,box(x-.1,Z-.1,x+.1,t),0,.2)
        pan(a,b,box(x0-1.08,t,x1+1.08,t+.16),0,.22);pan(a,b,box(c-.9,t+.16,c+.9,t+.4),0,.28);pan(a,b,box(c-.3,S[1]+.05,c+.3,S[1]+.4),0,.14)
    medal(a,b,c,S[1]+WH-.25)
def single(a,b,x):   # одна ось в белой раме
    t=S[1]+WH+.35
    with made(WHITE):pan(a,b,box(x-1.0,Z-.1,x+1.0,t).difference(U([box(x-EW/2,z,x+EW/2,z+WH) for z in S[:2]]+[box(x-.48,S[0]+WH+.3,x+.48,S[1]-.35)])),0,.09);pan(a,b,box(x-1.1,t,x+1.1,t+.16),0,.22)
def flood(p,q,x,o=.55,z=None):   # прожектор-подсветка у стены
    a,b=A(*p),A(*q);z=Z if z is None else z
    with made(BLACK):pan(a,b,box(x-.17,z,x+.17,z+.26),o,o+.2)
# ==== северный портал: пилоны, пары пилястр, три оси окон, аттик с арками
U0=-17.1;p,q=(0,0),(U0,0);PL=2.15
X3=(3.45,8.55,13.65);door=box(7.85,Z,9.25,Z+2.85)
a,b=A(*p),A(*q);L=math.dist(a,b)
O=[(x,z,1.2,WH) for x in(X3[0],X3[2]) for z in S]+[(X3[1],z,1.1,WH) for z in S[1:]]
AC=[Polygon([(x-1.2,H),(x+1.2,H)]+[(x+1.2*math.cos(t),H+.62+1.2*math.sin(t)) for t in np.linspace(0,math.pi,13)]) for x in X3]
wall(a,b,bt,H,[box(x-e/2,z,x+e/2,z+h) for x,z,e,h in O]+[door],.3);wall(a,b,H,HA,AC,.16,back=False)
pan(a,b,U([c.buffer(.05) for c in AC]),-.3,-.16)
for x,z,e,h in O:frame(a,b,x,z,e,h)
with made(WHITE):   # белая дверь с фрамугой
    pan(a,b,door.difference(U([box(8.55+t*.33-.24,Z+.95,8.55+t*.33+.24,Z+2.1) for t in(-1,1)]+[box(8.0,Z+2.3,9.1,Z+2.75)])),-.24,-.12)
strip(a,b,0,L,bt,Z-.1,.07,TERRACOTTA)
CAP=[]
def column(x,w=.62):   # пилястра: круглёная, с базой
    c=[(x+w/2*math.cos(t),.1+.26*math.sin(t)) for t in np.linspace(0,math.pi,7)];d=lambda u,o:tuple(np.array(a)+(np.array(b)-a)/L*u+np.array([(b[1]-a[1]),-(b[0]-a[0])])/L*o)
    P=orient(Polygon([d(x-w/2,0),*[d(u,o) for u,o in c[::-1]],d(x+w/2,0)]))
    with made(WHITE):ext(P,Z,H-1.25,True);pan(a,b,box(x-w/2-.07,Z,x+w/2+.07,Z+.4),0,.46);pan(a,b,box(x-w/2-.06,H-1.45,x+w/2+.06,H-1.25),0,.45)
for x0 in(5.0,10.35):
    for x in(x0+.33,x0+1.42):column(x)
    c=x0+.875
    with made(WHITE):pan(a,b,box(c-.95,H-1.25,c+.95,H-.55),0,.42);pan(a,b,box(c-1.1,H-.55,c+1.1,H-.35),0,.6);pan(a,b,box(c-1.3,H-.35,c+1.3,H-.1),0,.8);pan(a,b,box(c-1.2,H-.1,c+1.2,H),0,.7)
def pier(a,b,x0,x1):rust(a,b,x0,x1,Z-.1,H-1.0,h=.98,l=9)
for x0,x1 in((0,PL),(L-PL,L)):
    pier(a,b,x0,x1);c=(x0+x1)/2;bracket(a,b,c,S[2]-.55)
e1,e2=A(0,-PL),A(0,0);w1,w2=A(U0,0),A(U0,-PL)
with made(WHITE):   # венец над пилонами продолжает главный карниз
    for z0,z1,o in((H-1.0,H-.55,.12),(H-.55,H-.35,.35),(H-.35,H-.1,.62),(H-.1,H,.55)):
        for x0,x1 in((-o,PL+o*.3),(L-PL-o*.3,L+o)):pan(a,b,box(x0,z0,x1,z1),0,o)
        pan(w1,w2,box(-o,z0,PL,z1),0,o)
    for c in AC:pan(a,b,c.buffer(.42,join_style=1).intersection(box(0,H,L,HA)).difference(c),0,.14)
    for x in(6,11.1):pan(a,b,box(x-.16,HA-2.0,x+.16,HA-.75),0,.12);pan(a,b,box(x-.26,HA-1.0,x+.26,HA-.8),0,.16)
for x in X3:medal(a,b,x,H-.72,.42)
with made(WHITE):   # портал входа: рама на два этажа, карниз, герб в венке над дверью
    t=S[1]+WH+.5;x=X3[1]
    pan(a,b,box(x-1.22,Z,x+1.22,t).difference(U([door,box(x-.55,S[1],x+.55,S[1]+WH),box(x-.72,Z+3.05,x+.72,S[1]-.12)])),0,.16);pan(a,b,box(x-1.3,t,x+1.3,t+.14),0,.34);pan(a,b,box(x-1.42,t+.14,x+1.42,t+.3),0,.48);pan(a,b,box(x-.8,S[2]+WH+.35,x+.8,S[2]+WH+.5),0,.25);pan(a,b,box(x-.8,S[2]-.24,x+.8,S[2]-.09),0,.25)
with made(CONCRETE):
    z=Z+3.8;pan(a,b,ring(x,z,.6,.74).difference(box(x-.22,z+.35,x+.22,z+1)),0,.13);pan(a,b,ring(x+.05,z,.34,.6).difference(box(x+.05,z-.12,x+1,z+.12)),0,.15);pan(a,b,box(x-.04,z-.3,x+.04,z+.42),0,.17)
with made(BLACK):   # фонарики по бокам герба
    for t in(-1,1):pan(a,b,box(x+t*1.0-.08,Z+3.65,x+t*1.0+.08,Z+4.05),.14,.34)
# рельефы студентов: юноша с книгой и девушка с поднятой рукой, у восточного пилона — книга, у западного — факел
def limb2(x0,z0,x1,z1,r0,r1,o):pan(a,b,U([Point(x0,z0).buffer(r0,4),Point(x1,z1).buffer(r1,4)]).convex_hull,0,o)
def pair(x,s,torch):
    z=Z+.75
    with made(CONCRETE):
        pan(a,b,box(x-.85,z-.12,x+.85,z),0,.3)
        for k,(c,skirt) in enumerate(((x-s*.33,0),(x+s*.3,1))):
            h=z+(0 if not skirt else .06)
            if skirt:pan(a,b,Polygon([(c-.34,h+.45),(c+.34,h+.45),(c+.17,h+1.3),(c-.17,h+1.3)]),0,.22);limb2(c-.1,h+.05,c-.08,h+.6,.08,.1,.18);limb2(c+.12,h+.05,c+.08,h+.6,.08,.1,.16)
            else:limb2(c-.17,h+.05,c-.08,h+1.05,.1,.14,.2);limb2(c+.2,h+.05,c+.08,h+1.05,.1,.14,.17)
            limb2(c,h+1.15,c,h+1.68,.18,.24,.24);pan(a,b,Point(c+s*.03,h+2.08).buffer(.16,5),0,.25)
            if skirt:limb2(c+s*.2,h+1.72,c+s*.33,h+2.15,.09,.07,.2);limb2(c+s*.33,h+2.15,c+s*.28,h+2.55,.07,.06,.2);pan(a,b,box(c+s*.28-(.09 if torch else .2),h+2.55,c+s*.28+(.09 if torch else .2),h+2.95),0,.16)
            else:limb2(c-s*.22,h+1.68,c-s*.36,h+1.2,.09,.07,.24);limb2(c-s*.36,h+1.2,c-s*.42,h+.85,.07,.07,.24);pan(a,b,box(c-s*.45-.17,h+.55,c-s*.45+.17,h+.85),0,.2)
pair(1.15,-1,False);pair(L-1.1,-1,True)
strip(a,b,.1,1.15,Z+3.35,Z+3.55,.12,TEAL);strip(a,b,.2,.75,Z+2.6,Z+3.2,.12,GOLD);strip(a,b,L-2.0,L-1.55,Z+2.75,Z+3.2,.12,BLACK)   # адрес, вывеска, доска
# торцы и тыл портала, аттик во всю глубину
with made(AUTO):wall(e1,e2,bt,HA);wall(w1,w2,bt,HA);wall(A(U0,-PL),A(HW,-PL),bt,HA);wall(A(HW,-PL),A(0,-PL),H-.2,HA)
pier(e1,e2,0,PL);pier(w1,w2,0,PL)
at=A.box(U0,-PL,0,0);flat(at,HA)
with made(WHITE):
    for z0,z1,o in((HA-.55,HA-.38,.2),(HA-.38,HA-.12,.5),(HA-.12,HA,.7)):band(at,z0,z1,o)
# ==== восточный фасад на Наурызбай батыра: оси от южного угла (замер по четырём панорамам)
E0=-44.5;p,q=(0,E0),(0,-PL);VX=(8.4,11.42,14.45,17.47,23.0,26.05,32.55,35.45,38.35,41.25)
sw=[(29.35,z-1.28,.85,1.15) for z in S[1:]]
a,b,L=facade(p,q,VX,extra=sw)
for x in(7.0,18.95,21.6,27.72,30.98):pilaster(a,b,x)
duo(a,b,VX[1],VX[2]);duo(a,b,VX[7],VX[8])
with made(WHITE):
    for x,z,w,h in sw:o=box(x-w/2,z,x+w/2,z+h);pan(a,b,o.buffer(.26,join_style=2).difference(o),0,.12)
    for z in S:o=box(19.75,z-.1,20.8,z+WH-.1);pan(a,b,o.difference(o.buffer(-.13,join_style=2)),0,.08)   # глухая ось между пилястрами: рамки
za=Z+3.75;ar=arch(2.95,Z,1.25,2.85,0,8)   # юго-восточный угол: белый руст, внизу персиковый с глухой аркой
rust(a,b,0,5.9,za,H-.62,l=2.1);strip(a,b,2.32,3.58,Z,Z+2.2,.05);
with made(WHITE):pan(a,b,ar,0,.06);pan(a,b,box(0,za-.14,5.9,za),0,.12)
rust(a,b,0,2.0,Z+.05,za-.2,AUTO,.6,2.1,.07);rust(a,b,3.9,5.9,Z+.05,za-.2,AUTO,.6,2.1,.07)
for t in np.linspace(.12,math.pi-.12,9):r0,r1=.72,1.12;c=(2.95,Z+2.22);d=.15;pan(a,b,Polygon([(c[0]+r*math.cos(t+s),c[1]+r*math.sin(t+s)) for r,s in((r0,-d),(r1,-d),(r1,d),(r0,d))]),0,.09)
emblem(a,b,2.95,Z+10.3);bracket(a,b,2.95,S[2]-1.2)
with made(METAL):
    for x in(1.2,4.8):pan(a,b,box(x-.05,za+.1,x+.05,za+.55),.08,.16);pan(a,b,box(x-.32,za+.45,x+.32,za+.68),.5,.75);pan(a,b,box(x-.03,za+.5,x+.03,za+.56),.08,.6)   # прожекторы на кронштейнах
# ==== западное крыло: северный фасад в сквер, одиннадцать осей
a,b,L=facade((HW,WN),(NW,WN),NX:=[2.4+3.34*k for k in range(11)],plinth=TERRACOTTA)
duo(a,b,NX[5],NX[6]);single(a,b,NX[2]);single(a,b,NX[9]);emblem(a,b,(NX[5]+NX[6])/2,Z+10.35)
# голова: западная стена портала (две оси — оценка)
facade((HW,-PL),(HW,WN),(2.6,6.9),plinth=TERRACOTTA)
# западный павильон: белые рустованные углы, три оси, вход в подвал
a,b,L=facade((NW,-9.3),(PW,-9.3),(3.4,6.95,10.5),plinth=False)
g=G(-53.6,-8);strip(a,b,0,2.0,bt,Z-.12,.07,TERRACOTTA);strip(a,b,4.2,L,bt,Z-.12,.07,TERRACOTTA);strip(a,b,2.0,4.2,bt,min(Z-.5,g+1.75),.04,BLACK);strip(a,b,1.9,4.3,min(Z-.5,g+1.75),Z-.12,.3,CONCRETE)
for x0,x1 in((0,2.1),(L-2.1,L)):rust(a,b,x0,x1,Z-.1,H-.62,h=.98,l=9)
for x in(5.2,8.7):pilaster(a,b,x,1.0)
facade((NW,WN),(NW,-9.3),())
a,b,L=facade((PW,-9.3),(PW,-27.6),(3.2,6.2,9.2,12.2,15.2))   # запад — оценка
rust(a,b,0,1.6,Z-.1,H-.62,h=.98,l=9);rust(a,b,L-1.6,L,Z-.1,H-.62,h=.98,l=9)
# ==== двор: светлая гладкая штукатурка (цвет по спутнику, оси — оценка)
PE=-54.4
for p,q in(((PW,-27.6),(PE,-27.6)),((PE,-27.6),(PE,WS)),((PE,WS),(WE,WS)),((WE,WS),(WE,E0)),((WE,E0),(0,E0))):
    L=math.dist(p,q);n=int(L/3.25);X=[L/2+(k-(n-1)/2)*3.25 for k in range(n)];ex=();k=n//2
    if p==(PE,WS):ex=[(X[k],S[0]-.72,1.3,2.5),(X[k],S[1],1.1,WH),(X[k],S[2],1.1,WH)];X=X[:k]+X[k+1:]
    a,b,_=facade(p,q,X,extra=ex,m=PLASTER)
    if ex:
        x=ex[0][0]
        with made(CONCRETE):ext(A.box(PE+x-1.4,WS-1.6,PE+x+1.4,WS),bt,Z-.02);ext(A.box(PE+x-1.5,WS-1.4,PE+x+1.5,WS),Z+2.75,Z+2.9,True)
# ==== карниз и крыша: красный металл, вальмы
body=A.poly((0,-PL),(0,E0),(WE,E0),(WE,WS),(PE,WS),(PE,-27.6),(PW,-27.6),(PW,-9.3),(NW,-9.3),(NW,WN),(HW,WN),(HW,-PL))
with made(WHITE):
    for z0,z1,o in((H-.62,H-.42,.16),(H-.42,H-.14,.42),(H-.14,H,.68)):band(body,z0,z1,o)
hip(A,HW+1.2,E0,0,-PL+.6,H,2.6,.7,(1,0));hip(A,PW+4.5,WS,WE+5,WN,H,2.5,.7,(0,0));hip(A,PW,-27.6,PE,-9.3,H,2.55,.7);hip(A,PE-2,WN-4,NW,-9.3,H,1.7,.7)
flat(body.buffer(.3,join_style=2),H-.03)
with made(CONCRETE):
    for u,v in((-3.4,-13.6),(-7.5,-35),(-30,-15.2),(-42,-15.3)):ext(A.box(u-.35,v-.35,u+.35,v+.35),H,H+2.4)
for u in(-24,-45):   # слуховые окна над двором
    c=A.box(u-.9,WS+1.2,u+.9,WS+3.6);ext(c,H,H+1.5)
with made(METAL):   # водостоки
    for p,q,X in(((0,E0),(0,-PL),(6.2,42.1)),((HW,WN),(NW,WN),(.25,37.7)),((PE,WS),(WE,WS),(.3,43.6))):
        a,b=A(*p),A(*q)
        for x in X:pan(a,b,box(x-.06,bt,x+.06,H-.5),.03,.16)
# ==== крыльцо: бордовая площадка во всю ширину портала, ступени на север, вазоны, пандус к западу
D=2.6;g=min(G(-3,D+2),G(-14,D+2))+.2;R0,R1=-15.6,-1.5;n=max(3,round((Z-g)/.16));h=(Z-g)/n
with made(TERRACOTTA):
    ext(A.box(U0,0,0,D),bt,Z)
with made(STONE):
    for i in range(1,n+1):ext(A.box(R0,D,R1,D+.34*(n-i+1)),bt,g+h*(i-1)+.01)
    for u0,u1 in((R1,0),(U0,R0)):ext(A.box(u0,D,u1,D+.34*n),bt,Z-.02)
with made(CONCRETE):   # чаши-вазоны
    for u in((R1)/2,(U0+R0)/2):x,y=A(u,D+.9);lathe(x,y,[(.42,Z-.03),(.42,Z+.12),(.3,Z+.2),(.5,Z+.32),(.82,Z+.55),(.86,Z+.62),(.72,Z+.62),(.6,Z+.52),(0,Z+.5)],20)
r1=U0-8.6;z1=max(G(r1,.9),G(r1,2.4))+.05
with made(TERRACOTTA):
    P=[(U0,.5),(r1,.5),(r1,2.1),(U0,2.1)];cap([A(*c) for c in P],[Z-.01,z1,z1,Z-.01]);quad(A(r1,.5,bt),A(U0,.5,bt),A(U0,.5,Z),A(r1,.5,z1));quad(A(U0,2.1,bt),A(r1,2.1,bt),A(r1,2.1,z1),A(U0,2.1,Z))
with made(METAL):
    def rail(p,q,k=None):
        L=math.dist(p[:2],q[:2]);k=max(1,round(L/1.3));f=lambda t,e:[p[i]+(q[i]-p[i])*t+(e if i==2 else 0) for i in range(3)]
        for e in(.95,.55):beam(f(0,e),f(1,e),.05)
        for j in range(k+1):beam(f(j/k,-.03),f(j/k,.95),.05)
    for v in(.55,2.05):rail(A(U0,v,Z),A(r1,v,z1))
    rail(A(U0+.1,2.1,Z),A(U0+.1,D,Z))
for x in(.5,1.8,4.9,6.9,10.2,12.2,15.3,16.6):flood((0,0),(U0,0),x,1.7)
for x in(7.0,18.95,21.6,27.72,30.98):flood((0,E0),(0,-PL),x,.6,Z-.45)
finish('w50878602','Казахский национальный педагогический университет имени Абая',C)
