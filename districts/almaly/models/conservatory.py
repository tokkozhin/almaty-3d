"""Консерватория имени Курмангазы: жёлтый трёхэтажный корпус буквой П, памятник и фонтан перед концертным залом, белые пилястры и коринфские колонны ризалитов, северный ризалит с фронтоном.
Контур — OSM, крыша — спутник 2025, западный фасад — панорамы Яндекса 2024, восточный — 2023, северный — фото подсветки 2018. Южная стена и двор — оценка. Источники — conservatory.sources.json"""
import zonekit;zonekit.footprints((4060,5480,4190,5590))
from districts.kits.old_center import *
A=At(4095.4,5538.2,5.55);C=A(0,0);G=lambda u,v:gz(*A(u,v))-gz(*C)
P=fp('w51008104');bt=min(G(*A.inv(c)) for c in P.exterior.coords)-1
H=11.2;HN=12.;S=(1.,4.75,8.5);WH=1.95;SE=(1.95,5.2,8.5)   # SE — подоконники южного и восточного корпусов: земля там выше. Карниз корпуса и северного ризалита, подоконники трёх этажей, высота окна
def opening(a,b,c,z,w=1.3,h=WH,trim=True):   # белый наличник, импост и горбылёк, подоконник
    o=box(c-w/2,z,c+w/2,z+h)
    with made(WHITE):
        if trim:pan(a,b,o.buffer(.17,join_style=2).difference(o),0,.07);pan(a,b,box(c-w/2-.25,z-.2,c+w/2+.25,z-.08),0,.16)
        pan(a,b,box(c-.045,z,c+.045,z+h),-.2,-.12);pan(a,b,box(c-w/2,z+h*.68,c+w/2,z+h*.68+.08),-.2,-.12)
def facade(p,q,n,top=H,rows=S,pil_=False,skip=(),holes=(),margin=0,trim=True):
    """стена от p к q (местные координаты): n осей окон, гранитный цоколь, пояс над вторым этажом и венчающий карниз"""
    a,b=A(*p),A(*q);L=math.dist(a,b);s=(L-2*margin)/n if n else 0;X=[margin+(k+.5)*s for k in range(n)];O=[(x,z) for k,x in enumerate(X) for j,z in enumerate(rows) if(k,j) not in skip]
    wall(a,b,bt,top,[box(x-.65,z,x+.65,z+WH) for x,z in O]+list(holes),.25)
    for x,z in O:opening(a,b,x,z,trim=trim)
    with made(STONE):pan(a,b,box(0,bt,L,.35).difference(U(list(holes)) if holes else Point(0,-99).buffer(.1)),0,.08)
    if pil_:
        for k in range(n+1):pilaster(a,b,min(max(margin+k*s,.45),L-.45),.8)
    return a,b,L
def capital(a,b,x,w,z,o):   # коринфская капитель пилястры: расширяющаяся корзина с завитками
    for k,(e,h0,h1) in enumerate(((.02,0,.3),(.1,.3,.58),(.2,.58,.74))):pan(a,b,box(x-w/2-e,z+h0,x+w/2+e,z+h1),0,o+.05+e*.8)
    for t in(-1,1):pan(a,b,Point(x+t*(w/2+.02),z+.52).buffer(.15,3),0,o+.22)
def pilaster(a,b,x,w,o=.2,z1=7.3):
    with made(WHITE):pan(a,b,box(x-w/2,.35,x+w/2,z1-.74),0,o);pan(a,b,box(x-w/2-.08,.3,x+w/2+.08,.65),0,o+.08);capital(a,b,x,w,z1-.74,o)
    for t in(-1,1):pan(a,b,box(x+t*(w/2+.2)-.09,.35,x+t*(w/2+.2)+.09,z1),0,.1)   # жёлтые тяги по бокам
def belts(p,top):   # пояс-антаблемент и карниз по контуру (местный многоугольник)
    with made(WHITE):
        for z0,z1,o in((7.3,7.55,.26),(7.55,7.82,.42),(7.82,8.0,.62)):band(p,z0,z1,o)
        band(p,top-.42,top-.2,.32);band(p,top-.2,top,.7)
# ---- контур: углы OSM, выровненные по осям корпуса
W0,WR,W1=-10.,-6.7,6.8;NV0,NV1,NU=15.1,28.8,22.4;SV0,SV1,EU0,EU1=-36.3,-24.6,60.4,73.
D=3.05;door=lambda c,z,w=2.5,h=D:box(c-w/2,z,c+w/2,z+h)
# северный ризалит: три оси на запад, десять на север
ZN,ZS=.35,round(G(W0-1,-30)+.15,2)
def pavilion(v0,v1,top,z):
    L=v1-v0;c=L/2;a,b=A(W0,v1),A(W0,v0);d=door(c,z);o3=[box(c+s*4.75-w/2,S[2],c+s*4.75+w/2,S[2]+WH) for s,w in((-1,1.3),(0,1.7),(1,1.3))];o2=[box(c+s*4.75-w/2,S[1],c+s*4.75+w/2,S[1]+WH) for s,w in((-1,1.1),(0,1.6),(1,1.1))]
    wall(a,b,bt,top,[d,*o2,*o3],.3)
    for q in o2+o3:x0,z0,x1,_=q.bounds;opening(a,b,(x0+x1)/2,z0,x1-x0,trim=q in o3)
    with made(STONE):pan(a,b,box(0,bt,L,.35 if z<.6 else z+.3).difference(d),0,.1)
    with made(TIMBER):   # дубовая остеклённая дверь с фрамугой
        pan(a,b,d.difference(U([box(c+x-.24,z+.95,c+x+.24,z+2.15) for x in(-.9,-.31,.31,.9)]+[box(c+x-.24,z+2.35,c+x+.24,z+2.9) for x in(-.9,-.31,.31,.9)])),-.22,-.1)
    for x in(.6,L-.6):pilaster(a,b,x,1.05)
    zb=max(z,.0)
    for s in(-1,1):
        pilaster(a,b,c+s*3.6,.8);x,y=A(W0-.75,v1-(c+s*2.75))
        with made(WHITE):lathe(x,y,[(.62,zb-.1),(.62,zb+.18),(.55,zb+.22),(.58,zb+.38),(.46,zb+.5),(.46,3),(.39,6.5),(.44,6.56),(.41,6.62),(.46,6.85),(.6,7.1),(.52,7.14),(.62,7.3)],20)
        with made(WHITE):
            for k in range(8):t=k*TAU/8;q=pol((x,y),.52,t);ext(rect(*q,.16,.2,math.degrees(t)),6.62,7.02 if k%2 else 6.86,True)
        ext(rect(x,y,1.35,1.35,A.a),bt,zb-.1)
        with made(WHITE):pan(a,b,box(c+s*2.75-.62,7.18,c+s*2.75+.62,7.32),0,1.4)
    with made(WHITE):   # раскреповка антаблемента над колоннами
        for z0,z1,o in((7.3,7.55,1.35),(7.55,7.82,1.5),(7.82,8.0,1.75)):pan(a,b,box(c-4.1-o*.12,z0,c+4.1+o*.12,z1),0,o)
    return a,b,L
pavilion(NV0,NV1,HN,ZN);pavilion(SV0,SV0+13.4,H,ZS)
facade((NU,NV1),(W0,NV1),10,HN,pil_=True)
facade((NU,NV0+.3),(NU,NV1),4,HN)
facade((W1,NV0+.3),(NU,NV0+.3),5,HN,trim=False)
facade((W0,NV0),(WR,NV0),0,HN);facade((WR,SV0+13.4),(W0,SV0+13.4),0)
# западный корпус между ризалитами: двенадцать осей, пилястры в простенках
rw=facade((WR,NV0),(WR,SV0+13.4),12,pil_=True,margin=1.2)
facade((W1,SV1),(W1,NV0+.3),13,trim=False)
# южный корпус: у юго-западного угла пилястры (оценка), дальше гладкая стена с наличниками; восточный — наличники и водостоки
facade((W0,SV0),(6.,SV0),5,rows=SE,pil_=True);facade((6.,SV0),(EU1,SV0),22,rows=SE)
facade((EU1,SV0),(EU1,17.2),18,rows=SE);facade((EU1,17.2),(EU0,17.2),3,rows=SE);facade((EU0,17.2),(EU0,SV1),14,rows=SE,trim=False)
facade((EU0,SV1),(44.5,SV1),5,rows=SE,trim=False);facade((37.,SV1),(W1,SV1),10,rows=SE[1:],trim=False)
for p,q in(((44.5,SV1),(44.5,-18.1)),((37.,-18.1),(37.,SV1))):facade(p,q,1,rows=SE,trim=False)
a,b,L=facade((44.5,-18.1),(37.,-18.1),2,rows=SE[1:],holes=[box(2.9,1.1,4.6,3.7)],trim=False)   # лестничная клетка во двор
with made(TIMBER):pan(a,b,box(2.9,1.1,4.6,3.7),-.24,-.15)
with made(METAL):
    for p,q,X in(((EU1,SV0),(EU1,17.2),(3.6,21.3,38.9,53.2)),((WR,NV0),(WR,SV0+13.4),(.25,37.4)),((6.,SV0),(EU1,SV0),(.4,24.5,48.6))):
        for x in X:a,b=A(*p),A(*q);pan(a,b,box(min(x,math.dist(a,b)-.2)-.07,bt,min(x,math.dist(a,b)-.2)+.07,H-.3),.02,.16)
nw=A.poly((W0,NV0),(NU,NV0+.3),(NU,NV1),(W0,NV1))
body=A.poly((WR,NV0+.5),(WR,SV0+13.4),(W0,SV0+13.4),(W0,SV0),(EU1,SV0),(EU1,17.2),(EU0,17.2),(EU0,SV1),(44.5,SV1),(44.5,-18.1),(37.,-18.1),(37.,SV1),(W1,SV1),(W1,NV0+.5))
belts(nw,HN)
with made(WHITE):
    band(body,H-.42,H-.2,.32);band(body,H-.2,H,.7)
    for p,q in(((WR,NV0),(WR,SV0+13.4)),((WR,SV0+13.4),(W0,SV0+13.4)),((W0,SV0+13.4),(W0,SV0)),((W0,SV0),(6.,SV0))):   # пояс только на парадных сторонах
        a,b=A(*p),A(*q)
        for z0,z1,o in((7.3,7.55,.26),(7.55,7.82,.42),(7.82,8.,.62)):pan(a,b,box(-o*(p[0]==W0),z0,math.dist(a,b)+o*(q[0]==W0),z1),0,o)
# ---- кровля: тёмно-красный металл, вальмы; у северного ризалита фронтон
hip(A,W0,NV0,NU,NV1,HN,2.7,.7,(0,1))
hip(A,WR,SV0+6.7,W1,NV0+6,H,2.55,.7,(0,0));hip(A,W0,SV0,EU1,SV1,H,2.6,.7);hip(A,EU0,SV0,EU1,17.2,H,2.75,.7)
hip(A,37.,SV1-5,44.5,-18.1,H,1.9,.5,(0,0))
a,b=A(W0-.7,NV1+.7),A(W0-.7,NV0-.7);L=math.dist(a,b);t=Polygon([(0,HN),(L,HN),(L/2,HN+2.7)])
with made(WHITE):pan(a,b,t.difference(affinity.scale(t,.8,.62,origin=(L/2,HN+.42))),-.05,.16)
def dormer(p,q,x,z=H):   # слуховое окно: белый треугольный фронтон над карнизом
    a,b=A(*p),A(*q);f=Polygon([(x-1.1,z),(x+1.1,z),(x,z+1.15)])
    with made(WHITE):pan(a,b,f.difference(affinity.scale(f,.62,.6,origin=(x,z+.3))),-.9,-.1)
    pan(a,b,f.buffer(-.05),-3,-.3)
for x in(9.4,22.6,31.):dormer((WR,NV0),(WR,SV0+13.4),x)
for x in(8.,27.,45.):dormer((EU1,SV0),(EU1,17.2),x)
with made(CONCRETE):
    for u,v in((1.5,-4),(1,-14),(14,22.5),(40,-32),(67,-3)):ext(A.box(u-.4,v-.4,u+.4,v+.4),H,H+3.3)   # вентиляционные трубы
# ---- гранитная площадка перед северным входом: лестница, парапеты, пандус вдоль стены
g=G(-16,22);T0,T1=-14.4,W0;c=(NV0+NV1)/2
with made(STONE):
    ext(A.box(T0,NV0+.4,T1,NV1),bt,ZN-.05)
    n=max(2,round((ZN-.05-g)/.16))
    for i in range(n):ext(A.box(T0-.36*(i+1),c-2.6,T0,c+2.6),bt-1,ZN-.05-(ZN-.05-g)/n*(i+1)+.02)
    for v0,v1 in((NV0+.4,c-2.6),(c+2.6,NV1)):ext(A.box(T0-.05,v0,T0+.25,v1),bt,ZN+.75)
    ext(A.box(T0,NV1-.3,T1,NV1),bt,ZN+.75)
    r0,r1=NV0+.4,5.;z1=G(-9.,r1)+.04;q=[(-8.7,r0),(-8.7,r1),(WR-.1,r1),(WR-.1,r0)];Z=[ZN-.05,z1,z1,ZN-.05]   # пандус
    cap([A(*p) for p in q],Z);quad(A(-8.7,r0,bt),A(-8.7,r1,bt),A(-8.7,r1,z1),A(-8.7,r0,ZN-.05))
    ext(A.box(-8.9,NV0-.2,W0+.2,NV0+.4),bt,ZN-.05)
with made(METAL):
    def rail(p,q,h=.95,m=None):
        L=math.dist(p[:2],q[:2]);m=max(1,round(L/1.2));f=lambda t,e:[p[i]+(q[i]-p[i])*t+(e if i==2 else 0) for i in range(3)]
        for e in(h,h*.55):beam(f(0,e),f(1,e),.05)
        for k in range(m+1):beam(f(k/m,-.02),f(k/m,h),.05)
    rail(A(-8.62,r0,ZN-.05),A(-8.62,r1,z1))
    for v in(c-2.5,c+2.5):rail(A(T0,v,ZN-.05),A(T0-.36*n,v,g+.05))
    rail(A(T0+.1,NV1-.15,ZN+.72),A(T1,NV1-.15,ZN+.72),.3)
with made(STONE):ext(A.box(W0-1.9,SV0+4.2,W0,SV0+9.2),bt,ZS-.05);ext(A.box(W0-2.3,SV0+3.8,W0,SV0+9.6),bt,ZS-.18)
# ---- одноэтажная пристройка во дворе с серой плоской кровлей (по снимку)
an=A.box(9.,SV1,31.,SV1+4.6);zc=G(20,-20);[win(a,b,bt,zc+3.3,1,3.2,.45,.62,.86,.2) for a,b in edges(an)];roof(an,zc+3.3,.25,.2)
x,y=A(86,-39);z=G(86,-39)   # валун у дорожки с востока
with made(CONCRETE):lathe(x,y,[(.95,z-.2),(1.1,z+.2),(1.02,z+.6),(.6,z+.88),(0,z+.95)],7,False,.4)
finish('w51008104','Казахская национальная консерватория имени Курмангазы',C)
# ---- бюст Курмангазы на красном граните перед концертным залом
x,y=4096.9,5577.8;tw=lambda s,z0,z1,b=True:ext(rect(x,y,s,s*.85,A.a),z0,z1,b)
with made(TERRACOTTA):tw(1.9,-.5,.18);tw(1.5,.18,.4);tw(.95,.4,2.3);tw(1.15,2.3,2.45)
with made(GRAPHITE):
    d=A.e;f=lambda o,z:(x-d[0]*o,y-d[1]*o,z)
    lathe(x,y,[(.3,2.45),(.34,2.5),(.42,2.75),(.4,2.95),(.2,3.1),(.13,3.18),(.13,3.28)],14);ext(rect(x,y,.42,1.05,A.a),2.5,2.92,True)
    lathe(x,y,[(.12,3.25),(.2,3.34),(.225,3.5),(.21,3.66),(.24,3.68),(.2,3.8),(.08,3.9),(0,3.93)],14);beam(f(.16,3.32),f(.26,3.16),.14)
# фонтан в форме домбры, чаша на уровне площади (контур OSM w1145008502, бортик — панорама 2024)
w=orient(Polygon([(4078.3,5577.),(4078.6,5576.1),(4079.1,5575.4),(4080.5,5575.1),(4081.8,5575.2),(4082.8,5575.9),(4083.3,5576.4),(4087.4,5576.5),(4088.3,5576.8),(4088.8,5577.3),(4089.1,5577.8),(4089.1,5578.2),(4088.8,5578.6),(4088.2,5579.),(4087.3,5579.2),(4083.1,5579.1),(4082.1,5579.4),(4081.1,5579.6),(4079.8,5579.4),(4078.8,5578.8),(4078.4,5578.)])).buffer(-.1)
zf=max(gz(*q)-gz(x,y) for q in w.exterior.coords)+.46;r=w.buffer(.35).difference(w)
with made(STONE):ext(r,zf-1,zf+.42)
with made(TEAL):flat(w,zf+.24)
done('kurmangazy-bust','Памятник Курмангазы',x,y)
