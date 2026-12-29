"""Музей Алматы (Верненский детский приют), Кабанбай Батыра, 132: деревянный одноэтажный дом на высоком каменном цоколе,
жёлтые стены, резные наличники, фриз и фронтоны, в середине поднятый аттик и крыльцо на столбах с гранитной лестницей.
План — OSM, крыша — спутник 2025, фасад и высоты — панорамы Яндекса 2017–2024. Двор и юг — оценка. Источники — museum_almaty.sources.json"""
import zonekit;zonekit.footprints((3480,5180,3660,5290))
from districts.kits.old_center import *
A=At(3576.8,5246,3.7);C=A(0,-8)   # начало — середина уличного фасада, u на восток, v на север (к улице)
g=lambda u,v:gz(*A(u,v))-gz(*C)
G=g(0,6);F=G+1.6;E=F+4.0;TOP=E+.45   # земля у крыльца, пол, верх стены, верх фриза
bt=min(g(u,v) for u in(-35,0,33) for v in(-30,0,6))-1.0
WOOD=TIMBER
def at(a,b,u,o=0.):   # точка на стене a→b: u метров от начала, вынос o
    a_,d,n,L=frame3(a,b);p=a_+d*u+n*o;return float(p[0]),float(p[1])
def teeth(a,b,u0,u1,z,h=.34,step=.55,o=.06,t=.14):   # резной подзор: ряд зубцов вниз и доска над ними
    n=max(1,round((u1-u0)/step));s=(u1-u0)/n
    pan(a,b,U([Polygon([(u0+i*s+.03,z),(u0+i*s+s/2,z-h),(u0+(i+1)*s-.03,z)]) for i in range(n)]+[box(u0,z-.02,u1,z+.1)]),o,t)
def window(a,b,u,w=1.25,z0=None,h=2.3,n=1,head=True):
    """окно с наличником: n створок в общей раме, сверху резное очелье, снизу подоконная доска с подзором"""
    z0=F+.85 if z0 is None else z0;W=w*n+.14*(n-1);x0=u-W/2;x1=u+W/2;H=box(x0,z0,x1,z0+h)
    with made(PANE):pan(a,b,H,.02,.04)
    with made(WOOD):
        G_=[H.buffer(.2,join_style=2).difference(H)]
        for i in range(n):
            c=x0+i*(w+.14)+w/2;G_+=[box(c-.04,z0,c+.04,z0+h),box(c-w/2,z0+h*.66,c+w/2,z0+h*.66+.09),box(c-w/2,z0+h*.3,c+w/2,z0+h*.3+.05)]
            if i<n-1:G_+=[box(c+w/2,z0,c+w/2+.14,z0+h)]
        pan(a,b,U(G_),.04,.13)
        pan(a,b,box(x0-.32,z0-.34,x1+.32,z0-.2),0,.26);teeth(a,b,x0-.22,x1+.22,z0-.34,.3,.45,0,.1)
        pan(a,b,box(x0-.3,z0+h+.2,x1+.3,z0+h+.48),0,.12);pan(a,b,box(x0-.45,z0+h+.48,x1+.45,z0+h+.62),0,.3)
        if head:
            teeth(a,b,x0-.3,x1+.3,z0+h+.3,.2,.36,.12,.18)
            pan(a,b,Polygon([(x0-.2,z0+h+.62),(u-.45,z0+h+.72),(u,z0+h+1.02),(u+.45,z0+h+.72),(x1+.2,z0+h+.62)]),0,.11)
def pilaster(a,b,u,w=.46,z0=None,z1=None):   # светлая лопатка с жёлтой филёнкой
    z0=F if z0 is None else z0;z1=E if z1 is None else z1
    with made(ACCENT):pan(a,b,box(u-w/2,z0,u+w/2,z1),0,.14)
    pan(a,b,box(u-w*.2,z0+.5,u+w*.2,z1-.6),.14,.17)
    with made(WOOD):pan(a,b,box(u-w/2-.06,z1-.22,u+w/2+.06,z1),0,.22);pan(a,b,box(u-w/2-.06,z0,u+w/2+.06,z0+.16),0,.2)
def plinth(a,b,L,windows=True):   # цоколь из рваного тёмного камня с продухами и поясом
    with made(GRAPHITE):
        wall(a,b,bt,F-.14)
        r=np.random.default_rng(int(abs(a[0]*7+a[1]*3))%9999);Z0=min(g(*A.inv(a)),g(*A.inv(b)))-.2
        u=.1
        while u<L-.4:
            w=r.uniform(.8,1.5);z=Z0
            while z<F-.45:
                h=min(r.uniform(.5,.8),F-.2-z);pan(a,b,box(u,z,min(u+w,L-.05)-.05,z+h-.05),0,r.uniform(.02,.08));z+=h
            u+=w
    with made(CONCRETE):pan(a,b,box(0,F-.14,L,F+.04),0,.18)
def facade(a,b,wins,pil=(),low=True):
    """стена a→b: цоколь, жёлтые венцы, окна, лопатки, фриз и карниз; wins — [(u, створок, ширина)]"""
    L=math.dist(a,b);plinth(a,b,L);wall(a,b,F,TOP)
    holes=[box(u-(w*n+.14*(n-1))/2-.42,F+.3,u+(w*n+.14*(n-1))/2+.42,F+4.0) for u,n,w in wins]
    pans=[box(u-.3,F,u+.3,E) for u in pil]
    Z=np.arange(F+.45,E-.75,.55)
    lines=U([box(0,z,L,z+.035) for z in Z]).difference(U(holes+pans))
    pan(a,b,lines,0,.02)
    for u,n,w in wins:
        window(a,b,u,w,n=n)
        if low and w*n>1:
            with made(PANE):pan(a,b,box(u-.45,F-1.0,u+.45,F-.45),0,.1)
    for u in pil:pilaster(a,b,u)
    with made(WOOD):
        pan(a,b,box(-.05,E-.55,L+.05,E-.42),0,.1);teeth(a,b,0,L,E-.55,.22,.5,0,.07)
        pan(a,b,box(-.1,E,L+.1,TOP),0,.34)
        for k in range(int(L/.9)+1):u=min(.15+k*.9,L-.15);pan(a,b,box(u-.07,E-.3,u+.07,E),0,.28)
def cresting(a,b,z):   # кружевной гребень по карнизу
    L=math.dist(a,b);n=int(L/.65)
    with made(WOOD):
        for k in range(n):u=(k+.5)*L/n;pan(a,b,Polygon([(u-.14,z),(u,z+.36),(u+.14,z)]),.22,.28)
def gable(a,b,u0,u1,z,h,back=4.,roofed=True):
    """резной фронтон над участком стены: тёмный тимпан, вертикальный тёс, свесы и двускатная крыша назад"""
    m=(u0+u1)/2;tri=Polygon([(u0,z),(u1,z),(m,z+h)])
    with made(WOOD):
        pan(a,b,tri,.0,.16)
        n=int((u1-u0)/.3)
        for k in range(1,n):
            x=u0+(u1-u0)*k/n;t=z+h*(1-abs(x-m)/((u1-u0)/2))-.3
            if t>z+.3:pan(a,b,box(x-.05,z+.15,x+.05,t),.16,.2)
        pan(a,b,box(u0-.45,z-.14,u1+.45,z+.1),0,.55)
        for s,e in((u0-.45,1),(u1+.45,-1)):
            top=(m,z+h+.28);pan(a,b,Polygon([(s,z),(s+e*.45,z),(m,z+h),top]),.1,.6)
            k=int(math.dist((s,z),top)/.3)
            for i in range(1,k):
                x=s+(m-s)*i/k;y=z+(top[1]-z)*i/k;pan(a,b,Polygon([(x-.11,y-.02),(x,y-.34),(x+.11,y-.02)]),.5,.56)
        teeth(a,b,u0-.3,u1+.3,z-.14,.22,.24,.4,.5)
    if roofed:   # скаты назад, в основную крышу
        P=lambda u,o,zz:[*at(a,b,u,o),zz]
        for s in(u0-.5,u1+.5):
            q=[P(s,.62,z+.02),P(m,.62,z+h+.3),P(m,-back,z+h+.3),P(s,-back,z+.02)]
            n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))
            if n[2]<0:q=q[::-1]
            quad(*q)
# ==== стены по контуру OSM
W=lambda *p:[A(*q) for q in p]
def run(p,q,wins,pil=(),**k):
    a,b=A(*p),A(*q);facade(a,b,wins,pil,**k);return a,b
def spread(L,n,m=1,w=1.15,pad=0.):return[(pad+(L-2*pad)*(k+.5)/n,m,w) for k in range(n)]
# уличный фасад идёт с востока на запад (наружу — на север)
# восточный торцовый ризалит
a,b=run((33.3,-2.4),(25.6,-2.4),[(3.85,3,.85)],(.3,7.4));gable(a,b,1.5,6.2,TOP,1.75,4.5);cresting(a,b,TOP)
a,b=run((25.6,-2.4),(8.1,-2.4),spread(17.5,4,pad=.3),(17.2,));cresting(a,b,TOP)
run((8.1,-2.4),(8.1,2.3),[],(4.4,))
# середина: два боковых прясла с малыми фронтонами и поднятый аттик за крыльцом
a,b=run((8.1,2.3),(5.4,2.3),[(1.35,2,.6)],(.25,),low=False);gable(a,b,.25,2.6,TOP,1.45,3.)
a,b=A(5.4,2.3),A(-5.4,2.3);plinth(a,b,10.8);wall(a,b,F,TOP)
pilaster(a,b,.3,.55,F,E);pilaster(a,b,10.5,.55,F,E)
for u in(2.6,8.2):window(a,b,u,.62,F+.75,2.5,2,False)
with made(WOOD):   # парадная дверь с фрамугой
    D=box(4.35,F,6.45,F+3.15);pan(a,b,D,0,.05);pan(a,b,D.buffer(.24,join_style=2).difference(D).intersection(box(0,F,10.8,F+9)),0,.18)
    pan(a,b,U([box(5.37,F,5.43,F+2.45),box(4.35,F+2.45,6.45,F+2.58),box(4.55,F+.25,5.2,F+1.0),box(5.6,F+.25,6.25,F+1.0),box(4.55,F+1.25,5.2,F+2.25),box(5.6,F+1.25,6.25,F+2.25)]),.05,.09)
    pan(a,b,box(3.9,F+3.4,6.9,F+3.65),0,.32)
with made(PANE):pan(a,b,box(4.5,F+2.66,6.3,F+3.05),.05,.07)
with made(GOLD):
    for u in(3.75,7.05):pan(a,b,box(u-.28,F+1.45,u+.28,F+2.25),0,.07)
a,b=run((-5.4,2.3),(-8.2,2.3),[(1.35,2,.6)],(2.55,),low=False);gable(a,b,.2,2.55,TOP,1.45,3.)
run((-8.2,2.3),(-8.2,-4.3),[],(1.9,))
a,b=run((-8.2,-4.3),(-23.9,-4.3),spread(15.7,4,pad=.2),(.25,));cresting(a,b,TOP)
run((-23.9,-4.3),(-23.9,-3.1),[])
# западный торцовый ризалит
a,b=run((-23.9,-3.1),(-31.4,-3.1),[(3.75,3,.85)],(.3,7.2));gable(a,b,1.4,6.1,TOP,1.75,4.5);cresting(a,b,TOP)
run((-31.4,-3.1),(-31.3,-6.7),[],(1.8,))
a,b=run((-31.3,-6.7),(-34.9,-6.7),[(1.8,1,1.1)],(3.35,))
# торцы, двор и южное крыло (не видны со съёмок улицы — по соседним стенам)
for p,q,n in(((-34.9,-6.7),(-34.9,-19.0),3),((-34.9,-19.0),(-5.2,-18.9),8),((-5.2,-18.9),(-5.1,-31.6),3),((-5.1,-31.6),(7.6,-31.5),3),
             ((7.6,-31.5),(7.6,-15.8),4),((7.6,-15.8),(33.3,-15.8),7),((33.3,-15.8),(33.3,-2.4),3)):
    L=math.dist(p,q);run(p,q,spread(L,n,pad=.4),(.25,L-.25))
# ==== поднятый аттик над серединой: световой ярус с резным фризом и гребнем
T1=G+10.4;K=A.box(-5.6,-7.6,5.6,2.3)
for k in'senw':
    a,b=A.side(k,-5.6,-7.6,5.6,2.3);L=math.dist(a,b);wall(a,b,TOP-.4,T1-.5)
    with made(ACCENT):
        for u in(.35,L-.35):pan(a,b,box(u-.3,TOP,u+.3,T1-1.55),0,.12)
    with made(PANE):
        for u in np.linspace(1.7,L-1.7,5):pan(a,b,Polygon([(u-.3,F+5.7),(u,F+5.4),(u+.3,F+5.7),(u,F+6.0)]),.02,.04)
    with made(WOOD):
        pan(a,b,box(0,T1-1.55,L,T1-.5),0,.1)
        for i in range(int(L/.36)):u=.2+i*.36;pan(a,b,box(u-.09,T1-1.45,u+.09,T1-.75),.1,.17)
        teeth(a,b,0,L,T1-1.55,.3,.3,.06,.16);pan(a,b,box(-.3,T1-.5,L+.3,T1-.2),0,.5);pan(a,b,box(-.45,T1-.2,L+.45,T1),0,.65)
    cresting(a,b,T1)
hip(A,-5.6,-7.6,5.6,2.3,T1,1.1,.3)
# ==== крыши крыльев: вальмы из красного железа
for u0,v0,u1,v1,h in((8.1,-15.8,33.3,-2.4,2.3),(-34.9,-19.0,-8.2,-6.7,2.3),(-31.4,-12.,-23.9,-3.1,1.9),(-23.9,-13.,-8.2,-4.3,2.0),(-8.2,-19.0,8.1,2.3,2.5),(-5.15,-31.6,7.6,-15.,2.0)):
    hip(A,u0,v0,u1,v1,TOP,h,.4)
with made(WHITE):   # трубы и слуховые окна
    for u,v in((-28,-12.5),(-16,-11),(15,-9),(27,-9),(1,-24)):ext(rect(*A(u,v),.6,.6,A.a),TOP+1.,TOP+2.9,True)
with made(METAL):
    for u in(-4,0,4):beam(A(u,-3,T1+.8),A(u,-3,T1+1.7),.08)
    beam(A(0,1.2,T1),A(0,1.2,T1+4.2),.09)   # флагшток, полотнище — в extra
# ==== крыльцо: площадка, четыре резных столба, фронтон на них и лестница в гранитных щеках
ST=G+1.62;PV=4.5;EP=G+5.55
with made(STONE):
    q=A.box(-3.7,2.3,3.7,PV);ext(q,bt,ST-.08)
    for u0,u1 in((-3.7,-2.45),(2.45,3.7)):ext(A.box(u0,PV,u1,PV+1.0),bt,ST+.12);ext(A.box(u0+.1,PV+1.0,u1-.1,PV+3.0),bt,G+.75)
with made(TERRACOTTA):
    ext(A.box(-3.75,2.3,3.75,PV+.05),ST-.08,ST,True)
    for u in(-3.05,3.05):ext(A.box(u-.72,PV,u+.72,PV+1.05),ST+.12,ST+.24,True);ext(A.box(u-.64,PV+1.,u+.64,PV+3.05),G+.75,G+.85,True)
n=11;run_=.3;rise_=(ST-G)/n
with made(STONE):
    for k in range(n):v=PV+run_*(n-1-k);ext(A.box(-2.45,PV-.1,2.45,v),bt if k==0 else G+rise_*k-.02,G+rise_*(k+1))
with made(BLACK):   # кованые перила по щекам и краям площадки
    for u in(-2.3,2.3):
        beam(A(u,PV,ST+1.0),A(u,PV+run_*(n-1),G+rise_+1.0),.08)
        for k in range(0,n,1):
            v=PV+run_*(n-1-k);z=G+rise_*(k+1);beam(A(u,v-.05,z),A(u,v-.05,z+.9),.035)
    for u in(-3.55,3.55):
        beam(A(u,2.4,ST+1.0),A(u,PV,ST+1.0),.08)
        for v in np.arange(2.55,PV,.22):beam(A(u,v,ST),A(u,v,ST+1.0),.035)
    for u in(0,):
        beam(A(u,PV+.1,ST+.9),A(u,PV+run_*(n-1),G+rise_+.9),.06)
        for k in(0,5,10):v=PV+run_*(n-1-k);beam(A(u,v-.05,G+rise_*(k+1)),A(u,v-.05,G+rise_*(k+1)+.9),.05)
with made(WOOD):
    for u in(-3.3,-1.75,1.75,3.3):
        x,y=A(u,PV-.35);ext(rect(x,y,.42,.42,A.a),ST,ST+.95)
        lathe(x,y,[(.19,ST+.95),(.24,ST+1.15),(.14,ST+1.35),(.17,ST+2.4),(.13,EP-.95),(.23,EP-.7),(.16,EP-.45)],10)
        ext(rect(x,y,.46,.46,A.a),EP-.45,EP,True)
        for s in(-1,1):
            if abs(u+s*.6)<3.5:beam(A(u,PV-.35,EP-.95),A(u+s*.6,PV-.35,EP-.12),.12)
    for u in(-3.3,3.3):
        ext(rect(*A(u,2.45),.36,.36,A.a),ST,EP);ext(A.box(u-.18,2.3,u+.18,PV-.2),EP-.3,EP,True)
    ext(A.box(-3.7,2.3,3.7,PV-.1),EP,EP+.35,True)
a,b=A(3.7,PV-.1),A(-3.7,PV-.1);gable(a,b,.0,7.4,EP+.5,2.15,1.9)
with made(WOOD):teeth(a,b,0,7.4,EP+.02,.34,.3,0,.12)
with made(TRAVERTINE):pan(A(1.5,PV-.1),A(-1.5,PV-.1),box(.2,EP+.04,2.8,EP+.3),.14,.17)   # вывеска под фронтоном
with made(WOOD):   # крыльцо западного торца: столбы, двускатный навес, ступени
    for v in(-14.6,-11.4):ext(rect(*A(-37.0,v),.25,.25,A.a),F-.1,F+3.0)
    ext(A.box(-37.3,-15.0,-34.9,-11.0),F+3.0,F+3.2,True)
hip(A,-37.3,-15.,-34.9,-11.,F+3.2,1.1,.3,(0,0))
with made(STONE):
    ext(A.box(-37.2,-14.8,-34.9,-11.2),bt,F-.1)
    for k in range(9):ext(A.box(-37.2,-11.2,-34.9,-11.2+.3*(9-k)),g(-36,-10)-1+0*k if k==0 else g(-36,-10)+(F-.1-g(-36,-10))*k/9,g(-36,-10)+(F-.1-g(-36,-10))*(k+1)/9)
finish('w51008058','Музей Алматы (Верненский детский приют)',C)
