"""Немецкий драматический театр, Папанина, 70/1 (бывший кинотеатр): фойе в серых плитах с козырьком на двух столбах, за ним зал в розовом и рыжем профлисте, вышка связи на крыше.
План — OSM, высоты и места окон — по четырём панорамам Яндекса 2024 (общий расчёт камер). Юг, запад и север — оценка. Источники — german_theatre.sources.json"""
import zonekit;zonekit.footprints((5160,11200,5240,11280))
from districts.kits.old_center import *
from zone_signs import sign,on
from meshkit import TERRACOTTA as FRAME   # рамы тёмно-красного дерева
A=At(5217.7,11216.7,-17.03);C=A(-14,18)   # начало — юго-восточный угол фойе, u на восток, v на север вдоль фасада
g=lambda u,v:gz(*A(u,v))-gz(*C)
Z=g(1,6);bt=min(g(u,v) for u in(-37,-16,0) for v in(-3,20,39))-1.2   # Z — плитка у входа
TOP,HALL,SPLIT=Z+6.3,Z+9.5,Z+5.0
R=lambda x0,x1,z0,z1:box(x0,Z+z0,x1,Z+z1)
def skin(a,b,g,z0,z1,step,o=.07,w=.13):   # профлист: гладкая стена и вертикальные рёбра
    F=Face(a,b,z0,z1);n=int(F.L/step)
    for i in range(n):u=(i+.5)/n;F.box(u-w/2/F.L,u+w/2/F.L,z0,z1,0,o)
# ==== фойе: восточный фасад, сетка плит 1,55 × 1,26
a,b=A(0,0),A(0,20.2);DOOR=R(4.35,8.0,.3,3.75);W1=R(11.4,13.7,.95,3.85);W2=R(17.6,19.35,.95,3.85);PIT=R(14.45,16.65,1.25,4.65)
with made(TRAVERTINE):   # тёплые серо-лиловые плиты
    wall(a,b,bt,TOP,[DOOR,W1,W2],.35)
    pan(A(0,20.2),A(0,22),R(0,1.8,4.1,6.3),-4.1,0)   # козырёк над нишей у зала
with made(GRAPHITE):
    L=[box(0,Z+1.26*i-.018,20.2,Z+1.26*i+.018) for i in range(1,5)]+[box(.8+1.55*i-.018,Z,.8+1.55*i+.018,TOP) for i in range(13)]
    pan(a,b,U(L).difference(U([q.buffer(.02) for q in(DOOR,W1,W2)])),0,.012)
    pan(a,b,PIT.difference(PIT.buffer(-.08)),0,.1)   # рама афиши
def frame(q,xs,zs,o=-.3,w=.09):   # тёмно-красные деревянные переплёты
    x0,z0,x1,z1=q.bounds;G=[q.difference(q.buffer(-.11))]+[box(x0+(x1-x0)*t-w/2,z0,x0+(x1-x0)*t+w/2,z1) for t in xs]+[box(x0,z0+(z1-z0)*t-w/2,x1,z0+(z1-z0)*t+w/2) for t in zs]
    with made(FRAME):pan(a,b,U(G).intersection(q),o-.04,o+.05)
frame(DOOR,(.22,.5,.78),(.76,));frame(W1,(.5,),(.33,.68));frame(W2,(.5,),(.33,.68))
with made(FRAME):pan(a,b,U([R(5.15,7.2,.3,.95)]),-.3,-.24)
with made(METAL):
    for x in(6.0,6.35):pan(a,b,R(x-.02,x+.02,1.25,1.75),-.2,-.15)
# остальные стены фойе, пристройки у южной стены и низкое западное крыло
FY=A.poly((0,0),(0,20.2),(-24.2,20.2),(-24.2,0))
for p,q in(((-24.2,20.2),(-24.2,0)),((-24.2,0),(0,0)),((0,20.2),(-4.1,20.2))):wall(A(*p),A(*q),bt,TOP)
roof(FY.buffer(-.005),TOP-.4,.4,.25)
ext(A.box(-24.1,11.9,-.3,12.15),TOP-.45,TOP-.15)   # перепад кровли, виден со спутника
c=A.box(-4.1,20.2,-.01,22);side(c,Z+4.1,TOP);flat(c,TOP-.01);flat(c,Z+4.1,False)
with made(TRAVERTINE):ext(A.box(-.45,19.5,.03,20.2),bt,Z+4.1)
for p,h,o in((A.box(-24.3,-3.4,-15.8,0),3.3,.35),(A.box(-37.4,0,-24.2,5.05),3.6,.3)):
    side(p,bt,Z+h)
    with made(METAL):q=p.buffer(o,join_style=2);ext(q,Z+h,Z+h+.14,True)
wall(A(-37.4,-.02),A(-24.4,-.02),bt,Z+3.55,[box(x,Z+1.1,x+1.3,Z+2.5) for x in(1.6,4.6,7.6,10.4)],.2)
with made(METAL):   # водосток на южной стене
    x,y=A(-1.2,-.12);lathe(x,y,[(.07,Z+.2),(.07,TOP-.5)],8)
# ==== крыльцо и козырёк
with made(CONCRETE):ext(A.box(0,3.9,2.0,8.9),bt,Z+.16);ext(A.box(0,4.15,1.65,8.65),bt,Z+.3)
with made(BLACK):ext(A.box(.1,4.4,1.5,8.4),Z+.3,Z+.325)
K0,K1=3.05,9.35;P=A.box(-.05,K0,2.75,K1)
with made(GRAPHITE):   # оливково-серый короб и столбы
    side(P,Z+4.3,Z+5.35);flat(P,Z+5.35);flat(P,Z+4.42,False);r=P.difference(P.buffer(-.18,join_style=2));flat(r,Z+4.3,False);side(P.buffer(-.18,join_style=2),Z+4.3,Z+4.42)
    band(P,Z+5.27,Z+5.35,.05)
    for v in(3.75,8.7):x,y=A(2.3,v);lathe(x,y,[(.15,bt),(.15,Z+4.35)],14)
    for v in(4.9,7.4):x,y=A(2.55,v);ext(rect(x,y,.16,.24,-17),Z+5.4,Z+5.58,True)   # два прожектора над вывеской
    for v in(14.9,15.3,15.8,16.2):beam(A(0,v,Z+5.05),A(.75,v+.1,Z+5.3),.035);x,y=A(.78,v+.1);ext(rect(x,y,.16,.14,-17),Z+5.2,Z+5.34,True)   # над афишей
S=on(A(2.75,0),A(2.75,20))
with made(WHITE):pan(A(2.75,0),A(2.75,20),R(3.95,8.5,4.42,5.24),.0,.05)
for t,z,h in(('NEMIS TEATRY',4.99,.15),('НЕМЕЦКИЙ ТЕАТР',4.72,.2),('DEUTSCHES THEATER',4.5,.15)):sign(S,t,6.22,Z+z,h,'bold',BLACK,.015,.05,True,1.5)
# ==== зал: низ розовый, верх рыжий, оба в вертикальных рёбрах; юг гладкий
H=A.box(-36.3,20.2,-4.1,39.05)
for k in 'enw':
    p,q=A.side(k,-36.3,20.2,-4.1,39.05);skin(p,q,0,bt,SPLIT,.42)
    f=Face(p,q,bt,SPLIT);f.pane(m=AUTO)
    with made(ACCENT):skin(p,q,0,SPLIT,HALL,.42,.1,.15);Face(p,q,SPLIT,HALL).pane(0,m=ACCENT)
    with made(METAL):Face(p,q,0,1).box(0,1,SPLIT-.05,SPLIT+.04,0,.13)
wall(*A.side('s',-36.3,20.2,-4.1,39.05),bt,HALL);roof(H,HALL-.45,.45,.45)
with made(TEAL):pan(A(-4.1,20.2),A(-4.1,39.05),R(17.3,18.5,4.35,4.65),.09,.12)   # адресная табличка у угла
# ==== на крышах: шкафы, трап, вышка сотовой связи (места — спутник 2025, высота — панорама 2023)
with made(WHITE):
    for u,v,w,l,h in((-14,17.6,1.6,1.1,1.5),(-11.2,18.2,2.2,1.4,1.7),(-7.6,18.3,1.1,.8,1.1)):q=A.box(u-w/2,v-l/2,u+w/2,v+l/2);ext(q,TOP-.4,TOP-.4+h)
    q=A.box(-12.3,24.0,-10.1,25.9);ext(q,HALL+.0,HALL+2.0,True);ext(A.box(-9.7,28.6,-8.7,29.5),HALL,HALL+1.5,True)
with made(METAL):
    for v in(24.1,25.8):beam(A(-12.6,v,HALL-.05),A(-5.4,v,HALL-.05),.14)
    M=[A(-8+1.15*math.cos(t),26.6+1.15*math.sin(t)) for t in(math.pi/2,math.pi*7/6,math.pi*11/6)];zt=HALL+9.2
    for m in M:beam([*m,HALL-.45],[*m,zt],.13)
    N=6;hz=lambda i:HALL-.3+(zt-HALL+.1)*i/N
    for i in range(N+1):
        for p,q in loop(M):
            beam([*p,hz(i)],[*q,hz(i)],.06)
            if i<N:beam([*(p if i%2 else q),hz(i)],[*(q if i%2 else p),hz(i+1)],.05)
    for m in M:beam([*m,zt],[*m,zt+1.6],.05)
with made(WHITE):   # панельные антенны в два яруса
    c0=np.array(A(-8,26.6))
    for m in M:
        d=np.array(m)-c0;d/=np.hypot(*d);s=np.array([-d[1],d[0]]);t=math.degrees(math.atan2(d[1],d[0]))
        for k,z in((-.55,zt-2.3),(.55,zt-2.3),(0,zt-5.2)):q=np.array(m)+d*.4+s*k;ext(rect(*q,.16,.32,t),z,z+2.0,True)
with made(METAL):beam(A(-.35,13.6,TOP-.4),A(-.35,13.6,TOP+3.9),.07)   # флагшток, полотнище — в extra
finish('r21191159','Немецкий драматический театр',C,also=['w944590167'])
