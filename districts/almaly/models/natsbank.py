"""Национальный Банк, Айтеке би, 67: корпус буквой П в сером камне, двор на юг, портал в ступенчатой раме, торцы крыльев с уступами и нависающим верхним этажом.
Длины — OSM и пять панорам Яндекса 2024 (общий расчёт камер), план и крыша — спутник 2025. Задний фасад — оценка. Источники — natsbank.sources.json"""
import zonekit;zonekit.footprints((4060,6280,4190,6345))
from districts.kits.old_center import *
from zone_signs import sign,on
O=At(4072.3,6291.5,4.72);A=At(*O(53.55,0),4.72);C=A(0,20)   # начало — ось симметрии на линии торцов, x на восток, v на север
Z=-163.3-gz(*C)   # пол площадки у входа
g=lambda u,v:gz(*A(u,v))-gz(*C)
bt=min(g(u,v) for u in(-52,0,52) for v in(0,38))-1.2
T4=[2.35,5.6,8.85,12.1];WH=2.3   # верх окон четырёх этажей от Z
VF,XC,XO,XB=22.7,35.35,51.0,33.2   # фасад во дворе, дворовые и наружные стены крыльев, выступ торцевого блока
LEDGE,BAND,ATT,TOP,TB=14.2,16.4,17.9,21.2,21.9
RED=TIMBER   # красно-коричневые переплёты
class Side:
    """стена p→q (x, v; наружу — справа) восточной половины; s=-1 — та же стена, отражённая на запад"""
    def __init__(s,k,p,q):
        s.k=k;s.L=math.dist(p,q);s.a,s.b=(A(*p),A(*q)) if k>0 else (A(-q[0],q[1]),A(-p[0],p[1]))
    def fix(s,h):return h if s.k>0 else affinity.scale(h,-1,1,origin=(s.L/2,0))
    def pan(s,h,o0,o1):pan(s.a,s.b,s.fix(h).buffer(0),o0,o1)
    def box(s,x0,x1,z0,z1,o0,o1):s.pan(box(x0,Z+z0,x1,Z+z1),o0,o1)
    def wall(s,z0,z1,holes=(),depth=.25,o=0,x=None):   # o — вынос всей плоскости, x — часть длины
        _,d,n,L=frame3(s.a,s.b);x0,x1=x or(0,L);x0,x1=(x0,x1) if s.k>0 else(L-x1,L-x0);a=np.array(s.a)+n*o
        wall(tuple(a+d*x0),tuple(a+d*x1),Z+z0,Z+z1,[affinity.translate(s.fix(h),-x0,0) for h in holes],depth)
    def at(s,x,z,o):
        a,d,n,L=frame3(s.a,s.b);x=x if s.k>0 else L-x;p=a+d*x+n*o;return[p[0],p[1],Z+z]
    def prof(s,x0,x1,P,back=-.3):   # пилон с профилем [(z, вынос)]: грань, бока, верх
        if s.k<0:e=lambda x,z,o:s.at(x0+x1-x,z,o)
        else:e=s.at
        for (z0,o0),(z1,o1) in zip(P[:-1],P[1:]):
            quad(e(x0,z0,o0),e(x1,z0,o0),e(x1,z1,o1),e(x0,z1,o1));quad(e(x0,z0,back),e(x0,z0,o0),e(x0,z1,o1),e(x0,z1,back));quad(e(x1,z0,o0),e(x1,z0,back),e(x1,z1,back),e(x1,z1,o1))
        z,o=P[-1];quad(e(x0,z,o),e(x1,z,o),e(x1,z,back),e(x0,z,back))
        z,o=P[0];quad(e(x0,z,back),e(x1,z,back),e(x1,z,o),e(x0,z,o))
    def tiles(s,x0,x1,z0,z1,dx,dz,o=.05,h=None):   # каменные плиты: тёмная подложка и плиты с тонкими швами
        n,m=max(1,round((x1-x0)/dx)),max(1,round((z1-z0)/dz));dx,dz=(x1-x0)/n,(z1-z0)/m;e=.007
        q=lambda a,b,c,d,o:quad(*[s.at(x if s.k>0 else 2*0+x,z,o) for x,z in(((a,c),(b,c),(b,d),(a,d)) if s.k>0 else((b,c),(a,c),(a,d),(b,d)))])
        with made(STONE):q(x0,x1,z0,z1,o-.035)
        for i in range(n):
            for j in range(m):q(x0+i*dx+(e if i else 0),x0+(i+1)*dx-(e if i<n-1 else 0),z0+j*dz+(e if j else 0),z0+(j+1)*dz-(e if j<m-1 else 0),o)
def pane(F,x,top,w,h=WH,o=-.3,bars=(.3,.72),grill=False):   # окно: переплёт, фрамуга снизу, отлив
    b=box(x-w/2,Z+top-h,x+w/2,Z+top)
    with made(RED):
        F.pan(b.difference(b.buffer(-.08,join_style=2)),o-.2,o-.08)
        for t in bars:F.box(x-w/2+t*w-.04,x-w/2+t*w+.04,top-h,top,o-.2,o-.08)
        F.box(x-w/2,x+w/2,top-h*.7,top-h*.7+.08,o-.2,o-.08)
    F.box(x-w/2-.08,x+w/2+.08,top-h-.1,top-h,o-.05,o+.1)
    if grill:
        with made(BLACK):
            for t in np.linspace(.08,.92,max(4,round(w/.24))):F.box(x-w/2+t*w-.015,x-w/2+t*w+.015,top-h,top,o,o+.03)
            for z in(.12,.5,.88):F.box(x-w/2,x+w/2,top-h*z-.02,top-h*z+.02,o,o+.035)
P1=[(-.1,0),(11.0,0),(12.4,.1),(13.4,.28),(14.2,.52)]   # пилон отгибается наружу под лентой пятого этажа
P2=[(12.55,.12),(13.4,.28),(14.2,.52)]
def bays(F,X,B,ends,lo=bt-Z,W=1.85):
    """дворовый фасад: оси X с шагом B, пилоны от ends[0] до ends[1], над ними лента пятого этажа, решётка карниза и аттик"""
    CH=[(x,W) if isinstance(x,(int,float)) else x for x in X]
    F.wall(lo,LEDGE,[box(x-w/2,Z+t-WH,x+w/2,Z+t) for x,w in CH for t in T4],.22,o=-.3)
    e=[ends[0]]+[(a[0]+b[0])/2 for a,b in zip(CH[:-1],CH[1:])]+[ends[1]]
    for k,(x,w) in enumerate(CH):
        c=w/2+.26;l,r=e[k]+(.09 if k else 0),e[k+1]-(.09 if k<len(CH)-1 else 0)
        for x0,x1 in((l,x-c),(x+c,r)):
            if x1-x0>.08:F.prof(x0,x1,P1)
        F.prof(x-c,x+c,P2)
        for i in range(2):F.box(x-c,x+c,12.55-.13*(i+1),12.55-.13*i,-.3,.02-.1*(i+1))   # ступени над верхним окном
        for t in T4:
            pane(F,x,t,w,grill=t==T4[0])
            if t<12:F.box(x-w/2-.05,x+w/2+.05,t+.28,t+.72,-.3,-.18)   # плита между этажами
        if k<len(CH)-1:F.box(e[k+1]-.03,e[k+1]+.03,0,13.6,-.3,-.12)
    with made(TERRACOTTA):F.box(ends[0],ends[1],lo,-.1,-.3,.06)
    crown(F,ends[0],ends[1],[ends[0],*e[1:-1],ends[1]])
def crown(F,x0,x1,E):   # лента окон, решётка из трёх полок между кронштейнами, аттик
    with made(PANE):F.box(x0,x1,LEDGE,BAND,-.9,-.6)
    with made(RED):
        for z in(LEDGE+.04,LEDGE+.62,BAND-.1):F.box(x0,x1,z,z+.08,-.6,-.52)
        n=max(2,round((x1-x0)/1.05))
        for k in range(n+1):x=x0+(x1-x0)*k/n;F.box(max(x0,x-.045),min(x1,x+.045),LEDGE,BAND,-.6,-.52)
    for x in E[1:-1]:F.box(x-.22,x+.22,LEDGE,BAND,-.62,-.4)
    F.box(x0,x1,BAND,ATT,-.9,-.5)
    for i,(z,o) in enumerate(((BAND+.08,-.18),(BAND+.55,.08),(BAND+1.02,.3))):F.box(x0,x1,z,z+.24,-.5,o)
    for x in E:   # треугольные кронштейны на осях пилонов
        a,b=max(x0,x-.17),min(x1,x+.17)
        if b-a>.05:F.prof(a,b,[(BAND-.05,-.35),(ATT,.6)],-.5)
    F.box(x0,x1,ATT,TOP,-.5,.55);F.tiles(x0,x1,ATT+.12,TOP-.02,.72,1.1,.6)
# ==== двор: по шесть осей от портала, четыре на крыльях
STEP=4.17;XX=[10.4+STEP*k for k in range(6)]
for k in(1,-1):
    F=Side(k,(8.1,VF),(XC,VF));bays(F,[x-8.1 for x in XX],STEP,(0,XC-8.1))
    F=Side(k,(XC,VF),(XC,4.0));bays(F,[(1.35,1.3),5.2,9.5,13.8],4.3,(0,17.0))
    F.wall(bt-Z,LEDGE,[box(17.25,Z+.05,17.8,Z+12.1)],.4,x=(17.0,18.7));crown(F,17.0,18.7,[17.0,18.7])
for k in(1,-1):a,b=sorted((k*(XC-.05),k*(XC+1.2)));ext(A.box(a,VF-.05,b,VF+1.2),Z+13.5,Z+ATT)   # угол ленты окон
# ==== портал: рама в три ступени, лоджия с рёбрами, витраж, белая рама входа
F=Side(1,(-8.1,VF),(8.1,VF));c=8.1;R=lambda x,z0,z1:box(c-x,Z+z0,c+x,Z+z1)
outer=R(8.1,-1.5,LEDGE);F.pan(outer.difference(U([R(6.95,-2,12.75)])),-.6,.75)
F.pan(R(7.0,-1.5,12.8).difference(U([R(6.6,-2,12.45)])),-.6,.45);F.pan(R(6.65,-1.5,12.5).difference(U([R(6.25,-2,12.15)])),-.6,.15)
F.pan(R(6.3,9.2,12.2).difference(R(5.6,11.0,12.15)),-1.1,-.15);F.pan(R(6.3,10.1,10.85),-.2,.25);F.pan(R(6.1,9.65,10.1),-.2,.05)
for i,x in enumerate((6.3,5.95,5.65)):F.pan(R(x,-1.5,9.75-.18*i).difference(R(x-.32,-2,9.5-.18*i)),-1.4,-.15-.3*i)
with made(PANE):F.pan(R(5.6,11.0,12.15),-1.1,-.95)
with made(RED):
    for x in(-5.5,-4.7,-3.9,-3.2,3.2,3.9,4.7,5.5):F.box(c+x-.04,c+x+.04,11.0,12.15,-.95,-.85)
for i in range(9):x=-2.7+i*.675;F.box(c+x-.15,c+x+.15,11.0,12.15,-.95,-.2)
with made(PANE):F.pan(R(5.4,-.05,9.25),-1.5,-1.3)
with made(RED):
    for x in np.linspace(-5.35,5.35,11):F.box(c+x-.035,c+x+.035,0,9.2,-1.3,-1.2)
    for z in(.1,2.45,4.9,7.35,9.12):F.box(c-5.4,c+5.4,z-.035,z+.035,-1.3,-1.2)
    for x in(-1.6,-.8,0,.8,1.6):F.box(c+x-.05,c+x+.05,0,2.4,-1.2,-.75)
    for z in(2.4,3.7,4.95):F.box(c-2.5,c+2.5,z-.05,z+.05,-.85,-.75)
    for x in(-2.45,-.85,.85,2.45):F.box(c+x-.05,c+x+.05,2.4,6,-.85,-.75)
with made(PANE):F.pan(R(2.5,0,6.0),-1.0,-.85)
with made(WHITE):
    F.pan(R(3.6,0,7.5).difference(R(2.95,-1,6.35)),-1.3,.35);F.pan(R(3.0,0,6.4).difference(R(2.72,-1,6.12)),-1.3,.18);F.pan(R(2.75,0,6.15).difference(R(2.5,-1,5.95)),-1.3,.02)
    F.pan(R(3.7,7.5,7.62),-1.3,.42)
with made(GOLD):F.pan(Point(c,Z+7.0).buffer(.3,10),.35,.42)
S=on(F.a,F.b)
for x,L in((c-1.9,('QAZAQSTAN','ULTTYQ BANKI')),(c+1.95,('НАЦИОНАЛЬНЫЙ','БАНК КАЗАХСТАНА'))):
    for t,z in zip(L,(7.12,6.75)):sign(S,t,x,Z+z,.2,'times',GOLD,.03,.35,True)
crown(F,0,16.2,[0,4.05,8.1,12.15,16.2])
# ==== торцы крыльев: блок с уступами во дворовом углу, щель с окнами, глухой пилон, нависающий верхний этаж
XT=42.2;XR=44.0;XV=52.2;ST=[(XB,1.95),(34.15,1.45),(35.15,.95),(36.15,.45),(37.15,0)];SF=[17.9,17.1,16.3,15.5]
for k in(1,-1):
    for (x0,v),(x1,_) in zip(ST,ST[1:]+[(XT,0)]):   # уступы в плане
        F=Side(k,(x0,v),(x1,v));t=TB if v==0 else SF[ST.index((x0,v))]
        F.wall(bt-Z,t);F.tiles(0,x1-x0,-.7,t,1.0,1.06)
        w=Side(k,(x1,v),(x1,_))
        if v>0:
            w.wall(bt-Z,t)
            with made(GRAPHITE):F.box(x1-x0-.05,x1-x0+.0,-.7,12.3,0,.09)
            for i in range(3):F.box(x1-x0-.42+.06*i,x1-x0+.0,12.2+.2*i,12.4+.2*i,0,.2+.13*i)   # капитель у шва
    F=Side(k,(XB,4.0),(XB,1.95));F.wall(bt-Z,SF[0]);F.tiles(0,2.05,-.7,SF[0],1.0,1.06)
    F=Side(k,(XB,4.0),(XB,0));F.wall(SF[0],TB);F.tiles(0,4,SF[0],TB,1.0,1.06)
    F=Side(k,(XB,0),(37.15,0));F.pan(U([box(x0-XB,Z+z,x1-XB,Z+TB) for (x0,_),(x1,_),z in zip(ST[:-1],ST[1:],SF)]),-1.95,0);[F.tiles(x0-XB,x1-XB,z,TB,1.0,1.06) for (x0,_),(x1,_),z in zip(ST[:-1],ST[1:],SF)]
    Q=lambda *c:A.poly(*[(k*x,v) for x,v in c][::k])
    # щель: лестничные окна в глубине
    F=Side(k,(XT,1.7),(XR,1.7));F.wall(bt-Z,LEDGE,[box(.12,Z+t-WH-.1,1.7,Z+t) for t in T4],.15)
    for t in T4:pane(F,.91,t,1.58,WH+.1,.05,(.62,),t==T4[0])
    Side(k,(XT,0),(XT,1.7)).wall(bt-Z,LEDGE)
    # глухой пилон: плоскость отгибается под нависающий этаж, внутренняя грань сужается кверху
    N=[(bt-Z,.0),(9.6,0),(11.2,.12),(12.2,.38),(12.9,.7)];F=Side(k,(XR,.3),(XO,.3));F.prof(0,XO-XR,N,-1.4)
    F.tiles(0,XO-XR,-.7,9.6,1.0,1.06)
    for x in(1.6,3.5,5.4):F.box(x-.11,x+.11,-.7,9.6,0,.1)   # вертикальные рёбра
    with made(TERRACOTTA):F.box(0,XO-XR,bt-Z,-.7,0,.08);Side(k,(XT,1.7),(XR,1.7)).box(0,XR-XT,bt-Z,-.6,0,.1)
    # наружная стена: шесть осей парных окон
    F=Side(k,(XO,.3),(XO,34));V=[5.8+5.15*i for i in range(6)];hs=[box(v+t-.48,Z+z-2.15,v+t+.48,Z+z) for v in V for t in(-.75,.75) for z in T4[1:]]
    low=[box(v-1.35,Z+.1,v+1.35,Z+T4[0]) for v in V]
    F.wall(bt-Z,LEDGE,hs+low,.25,o=-.12)
    for i,v in enumerate(V):
        for t in(-.75,.75):
            for z in T4[1:]:pane(F,v+t,z,.96,2.15,-.12,(.7,));F.box(v+t-.6,v+t+.6,z+.02,z+.42,-.12,-.02)
        pane(F,v,T4[0],2.7,2.25,-.12,(.25,.5,.75),True)
    E=[0]+[(a+b)/2 for a,b in zip(V[:-1],V[1:])]+[33.7]
    for i,x in enumerate(E):
        a,b=(0,2.6) if i==0 else(32.9,33.7) if i==6 else(x-.8,x+.8);F.prof(a,b,[(bt-Z,0),(9.6,0),(11.2,.12),(12.2,.38),(12.9,.7)],-.12)
    with made(TERRACOTTA):
        F.box(0,33.7,bt-Z,-.35,-.12,.12)
        for v in V[1:]:F.box(v-1.6,v+1.6,-.55,.3,-.1,.75)   # гранитные ящики под решётками
    # нависающий этаж
    S0=Q((40.2,-.55),(XV,-.55),(XV,34.6),(40.2,34.6));F=Side(k,(40.2,-.55),(XV,-.55));W=12.0;L=XV-40.2
    band(Q((40.2,-.3),(XO+.9,-.3),(XO+.9,34.2),(40.2,34.2)),Z+12.45,Z+12.9,.0,1.6)
    flat(S0,Z+12.9,False)
    slot=box(2.35,Z+14.35,L,Z+18.0)
    F.wall(12.9,19.7,[slot],1.1);Side(k,(40.2,0),(40.2,-.55)).wall(12.9,19.7)
    F.tiles(0,2.3,12.95,19.7,1.1,1.06);F.tiles(2.35,L,12.95,14.3,1.0,1.35);F.tiles(2.35,L,18.45,19.7,1.0,1.2)
    F.box(2.35,L,18.0,18.4,-.5,-.12)
    for i in range(12):x=2.75+i*.72;F.prof(x-.17,x+.17,[(14.35,0),(17.2,-.08),(18.0,-.42)],-1.0)
    with made(RED):
        for x in(10.9,11.4,L-.06):F.box(x-.05,x+.05,14.35,18.0,-1.05,-.95)
        F.box(10.9,L,15.3,15.4,-1.05,-.95)
    G=Side(k,(XV,-.55),(XV,34.6));cells=box(0,Z+14.35,35.15,Z+18.0);G.wall(12.9,19.7,[cells],1.1)
    G.tiles(0,35.15,12.95,14.3,1.0,1.35);G.tiles(0,35.15,18.45,19.7,1.0,1.2);G.box(0,35.15,18.0,18.4,-.5,-.12)
    for i in range(1,27):
        x=i*1.29+.55
        if x<35:G.prof(x-.2,x+.2,[(14.35,0),(17.2,-.08),(18.0,-.42)],-1.0)
    with made(RED):G.box(0,35.15,15.3,15.38,-1.05,-.95)
    ext(Q((XO-.55,-.05),(XO+.6,-.05),(XO+.6,1.0),(XO-.55,1.0)),Z+12.9,Z+13.0)
    Side(k,(XV,34.6),(XC,34.6)).wall(12.9,19.7)
    Side(k,(XO,34),(XC,34)).wall(bt-Z,LEDGE,[box(x-.9,Z+t-WH,x+.9,Z+t) for x in(4,8,12) for t in T4],.25)
    # крыши: блок, терраса над нависающим этажом, надстройка
    B=Q((XB,0),(XT,0),(XT,4.2),(XB,4.2));roof(B,Z+TB-.35,.35,.3);Side(k,(XT,0),(XT,4.2)).wall(19.5,TB);Side(k,(XT,4.2),(XB,4.2)).wall(TOP-.5,TB)
    roof(S0,Z+19.4,.3,.35);I=Q((44.1,1.2),(XO-.1,1.2),(XO-.1,33),(44.1,33));side(I,Z+19.3,Z+20.9);roof(I,Z+20.6,.3,.3)
    Side(k,(44.1,33),(44.1,1.2))
    roof(Q((XC-.6,3.9),(44.1,3.9),(44.1,34.6),(XC-.6,34.6)),Z+TOP-.35,.35,.35);J=Side(k,(44.1,3.9),(44.1,34.6));J.wall(19.3,TOP);Side(k,(44.1,34.6),(XC-.6,34.6)).wall(19.3,TOP)
# ==== главный корпус сзади и крыша
F=Side(1,(XC,38.7),(-XC,38.7));n=17;w=2*XC/n;F.wall(bt-Z,TOP,[box((i+.5)*w-.92,Z+t-WH,(i+.5)*w+.92,Z+t) for i in range(n) for t in(*T4,16.2)],.25)
for k in(1,-1):Side(k,(XC,34),(XC,38.7)).wall(bt-Z,TOP)
M=A.box(-XC-.0,VF-.55,XC+.0,38.7);roof(M,Z+TOP-.35,.35,.35)
with made(METAL):
    for u,v in((-20,31),(-8,34),(12,33),(24,30)):ext(A.box(u-.8,v-.6,u+.8,v+.6),Z+TOP-.4,Z+TOP+.8)
    x,y=A(.0,26);lathe(x,y,[(.09,Z+TOP-.4),(.05,Z+TOP+7.4),(0,Z+TOP+7.45)],8)
# ==== крыльцо: гранитная площадка во всю ширину, ступени на юг, пандус у западного края, стенки с тумбами
D0=9.8;gr=max(g(x,7.5) for x in(-8,8))+.1;n=round((Z-gr)/.155);h=(Z-gr)/n;XL,XR_=-4.3,8.0
with made(TERRACOTTA):
    ext(A.box(-8,D0,8,VF),bt,Z)
    for i in range(1,n):ext(A.box(XL,D0-.34*(n-i),XR_,D0),bt,gr+h*i)
    r0=D0-9.5;zr=g(-6,r0)+.06;p=[(-7.3,r0),(-5.0,r0),(-5.0,D0),(-7.3,D0)];cap([A(*q) for q in p],[zr,zr,Z,Z])
    for x,s in((-7.3,-1),(-5.0,1)):
        q=[A(x,r0,bt),A(x,D0,bt),A(x,D0,Z),A(x,r0,zr)];quad(*(q[::-1] if s<0 else q))
    for s in(1,-1):   # подпорные стенки и тумбы под шарами
        a,b=sorted((s*8.0,s*14.6));ext(A.box(a,8.6,b,9.1),bt,Z+.12);a,b=sorted((s*7.9,s*8.4));ext(A.box(a,D0-.34*n,b,D0+.4),bt,Z+.12)
        m=s*9.7;ext(A.box(m-.45,8.4,m+.45,9.3),Z+.1,Z+.75);ext(A.box(m-.95,8.45,m+.95,9.25),Z+.75,Z+1.0,True)
    ext(A.box(-30.6,3.2,-21.4,3.7),bt,Z+.05);ext(A.box(-30.6,3.7,-30.1,8.2),bt,Z+.05);ext(A.box(-21.9,3.7,-21.4,8.2),bt,Z+.05);ext(A.box(-30.6,7.7,-21.4,8.2),bt,Z+.05)
    ext(A.box(24,3.4,33.2,3.8),bt,Z-.45)
with made(GRAPHITE):ext(A.box(-30.4,3.3,-22.6,8.1),Z+.5,Z+.62,True);[ext(A.box(x-.06,v-.06,x+.06,v+.06),Z,Z+.5) for x in(-30,-26.5,-23) for v in(3.7,7.7)]   # навес над спуском в подвал
with made(METAL):
    def rail(p,q,k=None):
        L=math.dist(p[:2],q[:2]);k=max(1,round(L/1.3));f=lambda t,e:[p[i]+(q[i]-p[i])*t+(e if i==2 else 0) for i in range(3)]
        for e in(.95,.6,.3):beam(f(0,e),f(1,e),.045)
        for j in range(k+1):beam(f(j/k,-.03),f(j/k,.95),.05)
    for x in(-7.2,-5.1):rail(A(x,D0,Z),A(x,r0,zr))
    for x in(-3.6,-2.6):rail(A(x,D0,Z),A(x,D0-.34*n,gr))
# ==== восточный служебный вход: крыльцо с гранитной стенкой, навес
F=Side(1,(XO,.3),(XO,34));z0=g(XO+2,5)
with made(TERRACOTTA):
    ext(A.box(XO,1.0,XO+2.6,7.6),bt,Z-.05);ext(A.box(XO+2.6,3.2,XO+3.0,7.8),bt,Z+.95)
    for i in range(6):ext(A.box(XO,1.0-.32*(i+1),XO+2.6,1.0-.32*i),bt,Z-.05-.16*(i+1))
with made(METAL):
    F.box(.3,9.6,2.75,2.87,0,1.7)
    for v in(3.2,8.8):x,y=A(XO+1.6,v);ext(rect(x,y,.08,.08,4.7),bt,Z+2.75)
with made(BLACK):F.box(2.7,3.7,-.05,2.2,-.02,.06)
with made(TEAL):Side(1,(37.15,0),(XT,0)).box(3.2,4.7,4.0,4.25,.05,.1)   # адресная табличка
with made(BLACK):   # прожекторы в газоне у торцов
    for k in(1,-1):
        for x in(33.9,36.4,37.6,41):q=A.box(k*x-.16,-1.05,k*x+.16,-.8);z=g(k*x,-1);ext(q,z,z+.42)
finish('w50304651','Национальный Банк Республики Казахстан',C)
