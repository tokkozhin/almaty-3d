"""Католический собор Пресвятой Троицы, Тлендиева, 9, и два монастырских корпуса той же архитектуры (9А и 9Б):
кремовые стены, крутая тёмная крыша с арочными люкарнами, фронтоны с округлым гребнем, плоская башня-колокольня с узким крестом-окном.
План — OSM, размеры — общий расчёт пяти камер панорам Яндекса 2023–2024. Север и дворовые торцы — оценка. Источники — catholic_cathedral.sources.json"""
import zonekit;zonekit.footprints((-1830,6060,-1720,6130))
from districts.kits.old_center import *
from zonetools import slabz
A=At(-1744.3,6100.95,16.8)   # начало — середина восточного фасада, u на восток (к Тлендиева), v на север
def oq(q,out):   # грань лицом в сторону out (вектор карты)
    q=[np.array(p,float) for p in q];n=np.cross(q[1]-q[0],q[2]-q[0])
    if n@np.array(out,float)<0:q=q[::-1]
    for i in range(1,len(q)-1):T([[q[0],q[i],q[i+1]]])
V=lambda s:(*(A.f*s),0)
def plate(g,u0,u1):slabz(g,lambda x,d,z:[*A(u1-d,x),z],0,u1-u0)   # плоская фигура (v, z) поперёк нефа, от u0 до u1
def gablewall(prof,lobe,W,CW,u0,u1,bt,holes=(),cap_=ACCENT):
    """торцовая стена: prof — скат [(v, z)] от карниза к гребню, lobe=(полуширина, верх) — округлый гребень, W — низ стены, CW — вынос плеч"""
    r,top=lobe;zs=top-r;R=[(W,bt),(W,prof[0][1]-1.3),(CW,prof[0][1]-1.3),(CW,prof[0][1]+.05)]+[(v,z) for v,z in prof[1:]]+[(r,zs)]+[(r*math.cos(t),zs+r*math.sin(t)) for t in np.linspace(0,math.pi/2,9)[1:]]
    P=Polygon(R+[(-v,z) for v,z in R[::-1][1:]])
    plate(P.difference(U(list(holes))) if holes else P,u0,u1)
    e=R[3:];e=e+[(-v,z) for v,z in e[::-1][1:]];n=LineString(e).buffer(.12,cap_style=2,join_style=2).difference(P)   # фартук из железа по верху
    with made(cap_):plate(n,u0-.08,u1+.08)
    return P
def roofs(prof,ridge,u0,u1):   # два ската по профилю, карниз и свес
    L=[*prof,(0,ridge)]
    with made(ACCENT):
        for s in(1,-1):
            for (a,za),(b,zb) in zip(L,L[1:]):oq([A(u0,s*a,za),A(u1,s*a,za),A(u1,s*b,zb),A(u0,s*b,zb)],(*(A.f*s*.5),1))
def dormer(s,u,w,z0,z1,v0,vin,mat=WHITE,head=.24):
    """арочная люкарна на скате s: белая рама, окно с переплётом, крыша-бочка назад до vin"""
    r=w/2;zs=z1-r;a,b=(A(u-r,s*v0),A(u+r,s*v0)) if s<0 else(A(u+r,s*v0),A(u-r,s*v0))
    O=arch(r,z0,w,z1-z0,0,8);I=arch(r,z0+.22,w-2*head,z1-z0-.22-head,0,8)
    with made(mat):pan(a,b,O.difference(I),-.1,.1)
    with made(PANE):pan(a,b,I,-.12,-.04)
    x0,y0,x1,y1=I.bounds
    with made(TIMBER):
        G=[I.difference(I.buffer(-.09)),box(r-.045,y0,r+.045,y1),box(x0,zs-.05,x1,zs+.05)]+[box(x0,y0+(zs-y0)*k-.025,x1,y0+(zs-y0)*k+.025) for k in(.33,.66)]
        pan(a,b,U(G).intersection(I),-.04,.02)
    R=r+.16;c=[(-R,z0-.35),(-R,zs)]+[(-R*math.cos(t),zs+R*math.sin(t)) for t in np.linspace(0,math.pi,11)[1:-1]]+[(R,zs),(R,z0-.35)]
    with made(ACCENT):
        for (x0,za),(x1,zb) in zip(c,c[1:]):
            m=(x0+x1)/2;k=max(0,(za+zb)/2-zs);n=A.e*(m if k else math.copysign(1,m));oq([A(u+x0,s*(v0+.22),za),A(u+x1,s*(v0+.22),zb),A(u+x1,s*vin,zb),A(u+x0,s*vin,za)],(*n,k))
        q=Polygon([(r+x,z) for x,z in c]);pan(a,b,q.difference(O),0,.22)
        pan(a,b,box(r-R,z0-.5,r+R,z0-.02),0,.12)
def panes(a,b,h,xs,zs,m,o,w=.05):   # рама и переплёт на фигуре h
    x0,z0,x1,z1=h.bounds
    with made(m):pan(a,b,U([h.difference(h.buffer(-.09,join_style=2))]+[box(x0+(x1-x0)*t-w/2,z0,x0+(x1-x0)*t+w/2,z1) for t in xs]+[box(x0,z0+(z1-z0)*t-w/2,x1,z0+(z1-z0)*t+w/2) for t in zs]).intersection(h),o,o+.05)
def wall2(s,v,u0,u1):return(A(u0,s*v),A(u1,s*v)) if s<0 else(A(u1,s*v),A(u0,s*v))   # продольная стена, лицом наружу

# ======================= собор
C=A(-10,0);g=lambda u,v:gz(*A(u,v))-gz(*C)
Y=0.;bt=min(g(u,v) for u in(-24,0,14) for v in(-11,0,11))-1.   # Y — двор, PL — паперть
PL=.9;PROF=[(9.95,6.95),(8.6,7.85),(6.4,10.9),(4,14.3)];RID=19.0;BK=-20.8
roofs(PROF,RID,BK+.2,.1)
with made(ACCENT):
    for s in(1,-1):oq([A(BK,s*9.95,6.75),A(.1,s*9.95,6.75),A(.1,s*8.6,6.75),A(BK,s*8.6,6.75)],(0,0,-1))
# ---- восточный фасад: ступенчатые витражи по сторонам башни
VIT=[Polygon([(s*x,z) for x,z in((2.5,PL),(5.5,PL),(5.5,3.4),(4.7,4.5),(4.7,6.2),(3.8,7.3),(3.8,8.6),(2.9,9.9),(2.5,9.9))]) for s in(1,-1)]
FRP=[(10.3,7.05),(9.2,7.1),(6.6,10.95),(4,14.6),(4,17.4)]
R=[(9.3,bt),(9.3,5.6),(10.3,5.6)]+FRP+[(2.5,17.4)];P=Polygon(R+[(-v,z) for v,z in R[::-1]]).difference(U(VIT))
plate(P,-.5,.5)
with made(ACCENT):
    for s in(1,-1):plate(LineString([(s*v,z) for v,z in[*FRP,(2.7,17.4)]]).buffer(.12,cap_style=2,join_style=2).difference(P),-.6,.6)
    for s in(1,-1):q=A.box(-1.6,min(s*2.7,s*4.12),-.5,max(s*2.7,s*4.12));ext(q,13.5,17.5)   # тёмные плечи у башни
a,b=A(.5,-10),A(.5,10)
for v in VIT:
    h=affinity.translate(v,10,0)
    with made(GLASS):pan(a,b,h,-.35,-.28)
    zl=(2.2,3.4,4.5,5.4,6.2,7.3,8.6)
    x=[10+(1 if v.centroid.x>0 else -1)*k for k in(3.25,3.8,4.7)]
    with made(BLACK):pan(a,b,U([h.difference(h.buffer(-.1,join_style=2))]+[box(q-.035,PL,q+.035,10) for q in x]+[box(4,z-.035,16,z+.035) for z in zl]).intersection(h),-.28,-.2)
with made(STONE):   # цоколь паперти
    for s in(1,-1):pan(a,b,box(10+min(s*5.55,s*9.32),PL-.1,10+max(s*5.55,s*9.32),PL+.28),0,.05)
with made(WHITE):pan(a,b,box(2.4,PL+2.4,3.2,PL+3.1),0,.05)   # доска
with made(SIGN_B):pan(a,b,box(17.2,PL+3.2,17.95,PL+3.4),0,.05)   # номер дома
# ---- башня: пилястры по краям, утопленная середина с крестом-окном, крыша-бочка
T0,T1,TW,SP=-1.0,3.0,2.7,23.9
side(A.box(T0,-TW,T1,TW),bt,.5)
wins=[box(u-.3,z,u+.3,z+1.15) for u,z in((1.05,21.3),(3.05,21.3))]
for s in(-1,1):
    p,q=wall2(s,TW,T0,T1);H=[box((u if s<0 else 4-u)-.32,z,(u if s<0 else 4-u)+.32,z+1.15) for u,z in((1.0,21.2),(3.0,21.2))];wall(p,q,.4,SP,H,.3)
p,q=A(T0,TW),A(T0,-TW);wall(p,q,10,SP,[box(1.35-.32,20.9,1.35+.32,22.05),box(4.05-.32,20.9,4.05+.32,22.05)],.3)
ARC=lambda r,z0:Polygon([(-r,z0),(r,z0)]+[(r*math.cos(t),SP+r*math.sin(t)) for t in np.linspace(0,math.pi,19)])
slit=U([box(-.24,8.2,.24,23.3),box(-1.25,20.9,1.25,21.4)]);door=box(-1.1,PL,1.1,PL+2.75)
plate(ARC(TW,.4).difference(ARC(TW-.62,.3)),T1,T1+.42)   # пилястры и арка сверху
plate(ARC(TW,.4).difference(U([slit,door])),T1-.35,T1)
plate(ARC(TW,SP-.02),T0,T0+.3)
a,b=A(T1,-3),A(T1,3);mv=lambda h:affinity.translate(h,3,0)
with made(GLASS):pan(a,b,mv(slit),-.34,-.2)
with made(BLACK):
    pan(a,b,mv(U([slit.difference(slit.buffer(-.06,join_style=2))]+[box(-.24,z,.24,z+.06) for z in np.arange(9.1,23,.92)]).intersection(slit)),-.2,-.1)
with made(ACCENT):   # бочка крыши и тёмный отлив
    for (x0,z0),(x1,z1) in zip(*(lambda c:(c,c[1:]))([((TW+.16)*math.cos(t),SP+(TW+.16)*math.sin(t)) for t in np.linspace(0,math.pi,19)])):
        oq([A(T0-.3,x0,z0),A(T1+.5,x0,z0),A(T1+.5,x1,z1),A(T0-.3,x1,z1)],(*(A.f*(x0+x1)),z0+z1-2*SP+.01))
    ring=ARC(TW+.16,SP-.9).difference(ARC(TW,SP-1));plate(ring,T0-.3,T1+.5)
CT=SP+TW+.1
with made(SILVER):   # ажурный крест
    x=1.0;Z=CT
    for d in(-.09,.09):beam(A(x,d,Z),A(x,d,Z+2.6),.05);beam(A(x,-.95,Z+1.75+d),A(x,.95,Z+1.75+d),.05)
    for z,k in((Z+2.6,0),):lathe(*A(x,0),[(0,z-.1),(.13,z),(0,z+.15)],8)
    for v in(-.95,.95):lathe(*A(x,v),[(0,Z+1.6),(.13,Z+1.75),(0,Z+1.9)],8)
    for v0,v1 in((-.45,-.05),(.45,.05)):
        for z in(Z+1.3,Z+2.2):beam(A(x,v0,Z+1.75),A(x,v1,z),.035)
# ---- главный вход: дверь, арка-козырёк
with made(TIMBER):
    pan(a,b,mv(door),-.3,-.22);pan(a,b,mv(U([box(-.04,PL,.04,PL+2.1),box(-1.1,PL+2.1,1.1,PL+2.2)]+[box(s*.57-.38,PL+z0,s*.57+.38,PL+z1) for s in(-1,1) for z0,z1 in((.2,.85),(1.,1.95))])),-.22,-.15)
r=1.62;zs=PL+3.35;RG=lambda r0,r1:Polygon([(r1*math.cos(t),zs+r1*math.sin(t)) for t in np.linspace(0,math.pi,17)]+[(r0*math.cos(t),zs+r0*math.sin(t)) for t in np.linspace(math.pi,0,17)])
plate(U([RG(r-.28,r),box(-r,zs-.55,-r+.28,zs+.01),box(r-.28,zs-.55,r,zs+.01)]),T1,T1+1.35)
with made(ACCENT):plate(RG(r,r+.1),T1,T1+1.5);plate(U([box(-r-.1,zs-.7,-r,zs),box(r,zs-.7,r+.1,zs)]),T1,T1+1.5)
with made(METAL):pan(a,b,box(2.85,PL+5.05,3.15,PL+5.2),0,.5)
# ---- задний фронтон с округлым гребнем и апсида
BP=[(10.3,7.05),(9.2,7.15),(6.6,11.0),(4,14.7),(2.6,17.2),(2.1,18.4)]
gablewall(BP,(2.1,21.4),9.3,10.3,BK-.4,BK+.4,bt)
c=A(BK,0);an=math.radians(16.8)
lathe(*c,[(3.7,bt),(3.7,10.9)],20,True,an+math.pi/2,0,math.pi)
with made(ACCENT):lathe(*c,[(3.95,10.75),(3.95,10.95),(0,15.6)],10,False,an+math.pi/2,0,math.pi);lathe(*c,[(3.6,10.76),(3.95,10.75)],10,False,an+math.pi/2,0,math.pi)
# ---- продольные стены: витражи между простенками, красная лента карниза, люкарны
AX=[-3.3,-7.35,-11.4,-15.45,-19.35]
for s in(-1,1):
    a,b=wall2(s,8.7,BK,0);L=20.8;pos=lambda u:(u-BK) if s<0 else -u
    dr=AX[3];H=[]
    for u in AX:
        c0=pos(u);H.append(box(c0-.95,1.2 if(s<0 and u==dr) else 1.6,c0+.95,5.2))
    wall(a,b,bt,6.75,H,.4)
    for u,h in zip(AX,H):
        x0,z0,x1,z1=h.bounds
        if s<0 and u==dr:
            with made(BLACK):pan(a,b,box(x0,z0,x1,z0+2.6),-.38,-.3)
            panes(a,b,box(x0,z0,x1,z0+2.6),(.25,.5,.75),(.33,.66),METAL,-.3);panes(a,b,box(x0,z0+2.6,x1,z1),(.5,),(),TIMBER,-.36)
        else:panes(a,b,h,(.5,),(.62,),TIMBER,-.36,.07);panes(a,b,h,(.25,.75),(.2,.4,.8),BLACK,-.37,.03)
        with made(WHITE):pan(a,b,h.buffer(.14,join_style=2).difference(h),0,.06)
    for u in[(p+q)/2 for p,q in zip(AX,AX[1:])]+[-1.1]:   # простенки и балки под свесом
        x=pos(u);pan(a,b,box(x-.42,bt,x+.42,5.3),0,.22);pan(a,b,box(x-.3,5.3,x+.3,5.75),0,1.15)
    with made(TERRACOTTA):   # красно-бурый короб с рёбрами
        pan(a,b,box(0,5.75,L,6.97),0,1.2);n=int(L/.42)
        for k in range(1,n):pan(a,b,box(L*k/n-.025,5.78,L*k/n+.025,6.9),1.2,1.24)
        pan(a,b,box(0,bt,L,.75),0,.12)
    for u in AX:dormer(s,u,2.35,7.75,11.15,8.7,5.6)
    with made(PANE):   # окна подвала
        for u in AX:pan(a,b,box(pos(u)-.6,.15,pos(u)+.6,.6),.12,.16)
    with made(ACCENT):   # черепичный скат над окнами подвала
        for u0,u1 in(((-14.0,-1.6),(-20.4,-17.3)) if s<0 else((-13.4,-1.),)):
            oq([A(u0,s*8.75,1.25),A(u1,s*8.75,1.25),A(u1,s*10.0,.72),A(u0,s*10.0,.72)],(*(A.f*s),1.5));oq([A(u0,s*8.75,1.2),A(u1,s*8.75,1.2),A(u1,s*10.0,.67),A(u0,s*10.0,.67)],(*(A.f*-s),-1.5))
            oq([A(u0,s*10,.67),A(u1,s*10,.67),A(u1,s*10,.72),A(u0,s*10,.72)],V(s))
            for u in np.arange(u0+.1,u1,2.4):beam(A(u,s*9.9,.68),A(u,s*8.75,.3),.06)
# ---- южное крыльцо: лестница, арочный навес на тонких стойках
dr=AX[3];d0,d1=dr-1.5,dr+1.5;ST=1.2
with made(TERRACOTTA):
    ext(A.box(d0,-10.9,d1,-8.7),bt,ST)
    for k in range(7):ext(A.box(d0,-10.9-.32*(k+1),d1,-10.9-.32*k),bt,ST-.15*(k+1))
r=1.55;zs=3.25;X=lambda t:(dr+r*math.cos(t),zs+r*.85*math.sin(t))
with made(ACCENT):
    for k in range(12):
        p,q=X(math.pi*k/12),X(math.pi*(k+1)/12);n=A.e*(p[0]+q[0]-2*dr);w=p[1]+q[1]-2*zs+.02
        for e in(0,.07):oq([A(p[0],-11.7,p[1]-e),A(p[0],-8.7,p[1]-e),A(q[0],-8.7,q[1]-e),A(q[0],-11.7,q[1]-e)],np.array([*n,w])*(-1 if e else 1))
        beam([*A(p[0],-11.72),p[1]-.05],[*A(q[0],-11.72),q[1]-.05],.13)
with made(BLACK):
    for u in(d0+.02,d1-.02):
        for v in(-11.65,-9.):beam(A(u,v,ST if v>-10.9 else ST-.45),A(u,v,zs),.07)
        beam(A(u,-9,ST+.95),A(u,-10.9,ST+.95),.06);beam(A(u,-10.9,ST+.95),A(u,-13.1,.95),.06)
        for k in range(6):beam(A(u,-11.05-.36*k,ST-.16*(k+1)),A(u,-11.05-.36*k,ST+.95-.16*k),.035)
# северный вход под голубым навесом (виден с дрона, 2023)
with made(CONCRETE):ext(A.box(-17.4,8.7,-13.8,11.4),bt,1.0);ext(A.box(-13.8,9.4,-12.9,11.4),bt,.55)
with made(TEAL):oq([A(-17.7,8.9,3.9),A(-13.5,8.9,3.9),A(-13.5,12.1,3.2),A(-17.7,12.1,3.2)],(0,0,1));oq([A(-17.7,8.9,3.85),A(-13.5,8.9,3.85),A(-13.5,12.1,3.15),A(-17.7,12.1,3.15)],(0,0,-1))
with made(METAL):
    for u in(-17.5,-13.7):beam(A(u,11.3,.1),A(u,11.3,3.35),.08)
# ---- паперть: площадка, лестница к Тлендиева, красные цветники с белым верхом, пандус и ступени во двор
lo=min(g(u,v) for u in(8,15) for v in(-12,0,13))-.4;SX=11.4
with made(TRAVERTINE):ext(A.box(.5,-11.6,SX,12.6),lo,PL)
gs=g(15,1.5);n=6
with made(CONCRETE):
    for k in range(n):ext(A.box(SX,-3.2,SX+.42*(n-k),6.2),lo,gs+(PL-gs)*(k+1)/(n+1))
def bed(p,z,z0=None):
    with made(TERRACOTTA):side(p,lo if z0 is None else z0,z)
    q=p.buffer(-.35,join_style=2)
    with made(WHITE):flat(p.difference(q),z);side(p.buffer(.05,join_style=2),z-.12,z);flat(p.buffer(.05,join_style=2).difference(p),z)
    with made(GRAPHITE):flat(q,z-.12)
    return p
bed(A.poly((8.2,-3.3),(8.2,-11.6),(9.4,-13.0),(13.6,-13.0),(14.0,-3.3)),PL+.5)
bed(A.poly((8.2,6.3),(14.0,6.3),(13.6,12.7),(8.2,12.7)),PL+.5)
bed(orient(disc(A(.9,-14.0),1.95,28)),PL+.35)
with made(TRAVERTINE):   # пандус
    q=[A(2.95,-11.6,PL),A(5.6,-11.6,PL),A(5.6,-17.6,g(4,-17.6)+.02),A(2.95,-17.6,g(4,-17.6)+.02)];oq(q,(0,0,1))
    for u,s in((2.95,-1),(5.6,1)):oq([A(u,-11.6,lo),A(u,-11.6,PL),A(u,-17.6,g(4,-17.6)+.02)],(*(A.e*s),0))
with made(TERRACOTTA):ext(A.box(.5,-12.2,2.95,-11.6),lo,PL)
with made(CONCRETE):
    for k in range(6):ext(A.box(5.6,-11.6-.42*(6-k),8.2,-11.6),lo,(k+1)*PL/7+g(7,-14)*(1-(k+1)/7))
with made(TERRACOTTA):   # перила цвета цветников
    def rail(p,q,h=.9):
        beam([*p[:2],p[2]+h],[*q[:2],q[2]+h],.06);m=max(1,round(math.dist(p,q)/1.3))
        for k in range(m+1):e=np.array(p)+(np.array(q)-p)*k/m;beam(e,e+[0,0,h],.05)
    for v in(-1.6,4.6):rail(np.array(A(SX-.1,v,PL)),np.array(A(SX+2.4,v,gs+.12)))
    for u in(5.75,8.05):rail(np.array(A(u,-11.7,PL)),np.array(A(u,-14.1,.12)))
finish('w695672257','Кафедральный собор Пресвятой Троицы',C)

# ======================= монастырские корпуса 9А и 9Б: один шаблон
def parish(id,name,u0,v0,u1,v1):
    global A
    keep=A;vm=(v0+v1)/2;W=(v1-v0)/2;B=At(*A((u0+u1)/2,vm),16.8);A=B;L=(u1-u0)/2;C=B(0,0);g=lambda u,v:gz(*B(u,v))-gz(*C)
    bt=min(g(u,v) for u in(-L,L) for v in(-W,W))-.8;E=6.8;RD=13.7
    prof=[(W+.45,E),(W-.4,E+.75),(W*.55,E+3.7),(0,RD)];roofs(prof,RD,-L+.2,L-.2)
    with made(ACCENT):
        for s in(1,-1):oq([A(-L,s*(W+.45),E-.15),A(L,s*(W+.45),E-.15),A(L,s*(W-.5),E-.15),A(-L,s*(W-.5),E-.15)],(0,0,-1));oq([A(-L,s*(W+.45),E-.2),A(L,s*(W+.45),E-.2),A(L,s*(W+.45),E),A(-L,s*(W+.45),E)],V(s))
    gp=[(W+.55,E+.1),(W-.3,E+.95),(W*.55,E+4.0),(1.9,E+6.2),(1.45,E+7.0)]
    for x0,x1,k in((L-.35,L+.15,1),(-L-.15,-L+.35,-1)):
        gablewall(gp,(1.45,15.9),W,W+.55,x0,x1,bt)
        a,b=(A(L+.15,-W),A(L+.15,W)) if k>0 else(A(-L-.15,W),A(-L-.15,-W))
        def pane(h):
            with made(PANE):pan(a,b,h,.01,.03)
            panes(a,b,h,(.5,),(.6,),WHITE,.03,.06)
        for s in(-1,1):
            for z in(1.0,3.9):pane(box(W+s*1.55-.42,z,W+s*1.55+.42,z+1.45))
            c=W+s*1.3;pane(Polygon([(c-.42,7.0),(c+.42,7.0),(c+.42,8.3+(.75 if s<0 else 0)),(c-.42,8.3+(.75 if s>0 else 0))]))
        pan(a,b,U([box(W-.11,7.2,W+.11,12.4),box(W-1.1,11.0,W+1.1,11.22)]),0,.12)   # крест
        with made(WHITE):x=arch(W,13.3,.55,.55,0,8);pan(a,b,affinity.scale(x,1.25,1.25).difference(x),0,.06)
        with made(PANE):pan(a,b,x,.01,.03)
    ax=[(-L+2.6)+(2*L-5.2)*k/3 for k in range(4)]
    for s in(-1,1):
        a,b=wall2(s,W,-L,L);H=[box((u+L if s<0 else L-u)-.55,z,(u+L if s<0 else L-u)+.55,z+1.55) for u in ax for z in(1.0,3.95)];wall(a,b,bt,E-.15,H,.25)
        for h in H:panes(a,b,h,(.5,),(.7,),WHITE,-.24,.06)
        for u in ax:dormer(s,u,1.9,E+.75,E+3.35,W-.25,W*.42,mat=TRAVERTINE,head=.18)
        with made(GRAPHITE):pan(a,b,box(0,bt,2*L,.55),0,.08)
    with made(ACCENT):   # навес над входом в подвал у восточного торца
        x,y=L+.15,-W+.3;oq([A(x,y,2.3),A(x,y+4.4,2.3),A(x+2.3,y+4.4,1.2),A(x+2.3,y,1.2)],(*(A.e),2));oq([A(x,y,2.2),A(x,y+4.4,2.2),A(x+2.3,y+4.4,1.1),A(x+2.3,y,1.1)],(*(-A.e),-2))
        for p in(y,y+4.4):beam(A(x,p,2.25),A(x+2.3,p,1.15),.12)
        beam(A(x+2.3,y,1.15),A(x+2.3,y+4.4,1.15),.14)
    side(A.box(x,y+.2,x+2.0,y+4.2),bt,1.2)
    # низкая пристройка под красной крышей с запада (спутник 2025)
    q=A.box(-L-5.2,-W+.3,-L-.1,W-.3);side(q,bt,2.9)
    with made(ACCENT):z=(-L-5.6,-L-.1);oq([A(z[0],-W,2.8),A(z[0],W,2.8),A(z[1],W,4.0),A(z[1],-W,4.0)],(*(-A.e),3));oq([A(z[0],-W,2.65),A(z[0],W,2.65),A(z[0],W,2.8),A(z[0],-W,2.8)],(*(-A.e),0));[oq([A(z[0],s*W,2.65),A(z[1],s*W,2.65),A(z[1],s*W,4.0),A(z[0],s*W,2.8)],V(s)) for s in(1,-1)]
    finish(id,name,C);A=keep
parish('w695672258','Монастырь школьных францисканок',-57.5,-17.05,-39.2,-4.3)
parish('w695672259','Монастырь францисканцев',-57.2,5.0,-38.9,18.4)
