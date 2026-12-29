"""Казанский собор (Малая станица), Халиуллина, 45А: голубые стены с белой лепниной, большой золотой купол на восьмерике и четыре главки,
колокольня, белые крыльца с килевидными фронтонами, вход в пещерный храм, поклонный крест. Храмовая часть — контур OSM; колокольню, притвор и крыльца
OSM не знает, их место — спутник 2025 и фото 2026 года. Источники — kazan_cathedral.sources.json"""
import zonekit;zonekit.footprints((6780,9180,6880,9270))
from districts.kits.old_center import *
from zonetools import slabz
WHITE=ACCENT   # белый декор — второй цвет дома в walls.json: у материала WHITE швы панелей
A=At(6827.46,9224.9,-26.5);C=A(0,0)   # начало — главный купол, u к алтарю (на восток-юго-восток), v на север; колокольня и вход — в минус по u
g=lambda u,v:gz(*A(u,v))-gz(*C)
G=g(-26,0);F=G+2.05;bt=min(g(u,v) for u in(-30,0,15) for v in(-12,0,12))-1.2
TW=-14.6;OCT=[math.radians(45*k) for k in range(8)]
seg=lambda c:list(zip(c[:-1],c[1:]))
# ==== приёмы
def octo(c,ap,cut=None):   # восьмигранник: ap — до главных граней, cut — полуширина главной грани
    h=ap*math.tan(math.pi/8) if cut is None else cut
    return A.poly(*[(c[0]+x,c[1]+y) for x,y in((ap,-h),(ap,h),(h,ap),(-h,ap),(-ap,h),(-ap,-h),(-h,-ap),(h,-ap))])
def ring(p,z0,z1,o,m=WHITE):   # пояс вокруг контура
    with made(m):q=p.buffer(o,join_style=2);side(q,z0,z1);r=q.difference(p.buffer(-.1));flat(r,z1);flat(r,z0,False)
def onion(c,z,r,h,n=16):   # гранёная луковица
    with made(GOLD):lathe(*A(*c),[(r*a,z+h*b) for a,b in((.74,0),(.9,.07),(1.,.19),(1.01,.3),(.92,.44),(.72,.58),(.47,.7),(.26,.8),(.13,.9),(.07,1.))],n,False)
def cross(c,z,h):   # восьмиконечный крест, плоскостью на запад, снизу шар
    x,y=c;s=h/3;P=lambda v,zz:A(x,y+v,zz)
    with made(GOLD):
        lathe(*A(x,y),[(.02,z-.02),(.26*s,z+.1*s),(.34*s,z+.32*s),(.26*s,z+.54*s),(.05*s,z+.66*s)],6)
        beam(P(0,z),P(0,z+h),.11*s);beam(P(-.78*s,z+h*.68),P(.78*s,z+h*.68),.11*s);beam(P(-.36*s,z+h*.84),P(.36*s,z+h*.84),.09*s);beam(P(-.42*s,z+h*.46),P(.42*s,z+h*.36),.09*s)
        for v,zz in((-.78*s,z+h*.68),(.78*s,z+h*.68),(0,z+h)):beam(P(v-.13*s,zz),P(v+.13*s,zz),.2*s)
def arc(u,z,r,t=.2,h=None,n=5):   # белая дужка над окном
    h=h or r;c=lambda R,H:[(u+R*math.cos(a),z+H*math.sin(a)) for a in np.linspace(0,math.pi,n+1)];return Polygon(c(r,h)+c(r-t,h-t)[::-1])
def rnd(u,z0,w,h,n=5):r=w/2;return Polygon([(u-r,z0),(u+r,z0)]+[(u+r*math.cos(a),z0+h-r+r*math.sin(a)) for a in np.linspace(0,math.pi,n+1)])
def keel(w,h,s,n=9):   # килевидная арка: ширина w, прямая щека s, полная высота h, середина в нуле
    W=w/2;R=[]
    for t in np.linspace(0,math.pi*.40,n):R.append((W*(.94+.06*math.cos(t))*math.cos(t)**.72,s+(h-s)*.62*math.sin(t)/math.sin(math.pi*.40)))
    x0,y0=R[-1]
    for t in(.35,.65,.85,1):R.append((x0*(1-t)**1.25,y0+(h-y0)*t**1.35))
    return [(W,0)]+R+[(-x,z) for x,z in R[:-1][::-1]]+[(-W,0)]
def window(a,b,u,z,w=1.,h=2.2,n=1):
    """окно с белым наличником: колонки, карниз с дужками, подоконный пояс; n — створок рядом"""
    s=w+.34;c=[u+(k-(n-1)/2)*s for k in range(n)];x0,x1=c[0]-w/2,c[-1]+w/2
    with made(WHITE):
        for q in c:
            pan(a,b,U([box(q-.03,z,q+.03,z+h),box(q-w/2,z+h*.62,q+w/2,z+h*.62+.06),box(q-w/2,z,q-w/2+.06,z+h),box(q+w/2-.06,z,q+w/2,z+h),box(q-w/2,z+h-.06,q+w/2,z+h),box(q-w/2,z+h*.3,q+w/2,z+h*.3+.04)]),-.2,-.14)
            pan(a,b,arc(q,z+h+.42,w/2+.13,.17,w/2+.05),0,.13)
        for q in[x0-.17]+[(p+q)/2 for p,q in seg(c)]+[x1+.17]:
            pan(a,b,box(q-.13,z-.1,q+.13,z+h+.08),0,.16);pan(a,b,box(q-.19,z+h-.25,q+.19,z+h+.08),0,.22);pan(a,b,box(q-.19,z-.1,q+.19,z+.12),0,.22)
        pan(a,b,box(x0-.42,z+h+.1,x1+.42,z+h+.4),0,.24);pan(a,b,box(x0-.5,z+h+.32,x1+.5,z+h+.44),0,.32)
        pan(a,b,box(x0-.42,z-.26,x1+.42,z-.08),0,.26);pan(a,b,box(x0-.3,z-.62,x1+.3,z-.5),0,.1)
    return [box(q-w/2,z,q+w/2,z+h) for q in c]
def cornice(a,b,E,big=True):   # венчающий карниз: сухарики, кронштейны, свес
    L=math.dist(a,b)
    with made(WHITE):
        pan(a,b,box(0,E-.42,L,E-.16),0,.16);pan(a,b,box(-.35,E-.16,L+.35,E+.02),0,.42)
        n=max(1,round(L/.46));s=L/n
        for k in range(n):pan(a,b,box(k*s+s*.25,E-.58,k*s+s*.75,E-.42),0,.13)
        if big and L>2.4:
            pan(a,b,box(.75,E-1.12,L-.75,E-.98),0,.2);m=max(1,round((L-1.6)/.66));s=(L-1.6)/m
            for k in range(m):pan(a,b,box(.8+k*s+s*.2,E-1.42,.8+k*s+s*.72,E-1.12),0,.17)
def corner(a,b,u,E,w=.74,z=None):   # угловая лопатка в два яруса: снизу полуколонка, сверху филёнка
    z=F if z is None else z;m=z+(E-z)*.62
    with made(WHITE):
        pan(a,b,box(u-w/2,z,u+w/2,E-.16),0,.12);pan(a,b,box(u-w/2-.05,z,u+w/2+.05,z+.75),0,.2)
        pan(a,b,box(u-w/2-.07,m,u+w/2+.07,m+.42),0,.24);pan(a,b,box(u-w*.22,z+.75,u+w*.22,m),.1,.24)
        pan(a,b,box(u-w*.3,m+.6,u+w*.3,E-.75),.1,.17)
def wing(a,b,E,wins=(),pil=True,big=True,z=None,low=True,holes=()):
    """стена a→b: серый цоколь с продухами, белый пояс, голубая плоскость с окнами, лопатки, карниз; wins — [(u, створок, ширина, высота)]"""
    L=math.dist(a,b);z=F if z is None else z
    with made(CONCRETE):
        wall(a,b,bt,z-.1);pan(a,b,box(0,z-.42,L,z-.32),0,.05)
    with made(WHITE):pan(a,b,box(-.1,z-.12,L+.1,z+.08),0,.2)
    H=[]
    for u,n,w,h in wins:
        H+=window(a,b,u,z+1.05,w,h,n)
        if low:
            with made(PANE):pan(a,b,box(u-.5,z-1.25,u+.5,z-.75),0,.03)
            with made(WHITE):pan(a,b,box(u-.58,z-1.33,u+.58,z-.67).difference(box(u-.5,z-1.25,u+.5,z-.75)),0,.07)
    wall(a,b,z-.1,E,H+list(holes),.32);cornice(a,b,E,big)
    if pil:
        for u in(.42,L-.42):corner(a,b,u,E,z=z)
def icongable(a,b,u,E,w=1.7):   # киот на карнизе: белая килевидная рама с иконой
    q=Polygon([(u+x,E-1.75+y) for x,y in keel(w,3.15,2.05)])
    with made(WHITE):pan(a,b,q,-.5,.36);pan(a,b,box(u-w/2-.12,E+.1,u+w/2+.12,E+.26),0,.46);pan(a,b,box(u-w/2-.1,E-1.95,u+w/2+.1,E-1.75),0,.5)
    with made(GOLD):pan(a,b,rnd(u,E-1.3,.82,1.75),.36,.4)
    with made(TEAL):pan(a,b,rnd(u,E-1.2,.62,1.55),.4,.42)
    with made(TERRACOTTA):pan(a,b,U([Point(u,E-.15).buffer(.15,8),box(u-.17,E-1.05,u+.17,E-.35)]),.42,.44)
def box4(u0,v0,u1,v1,E,wins,skip='',**k):   # объём: стороны по списку
    for s in'senw':
        if s in skip:continue
        a,b=A.side(s,u0,v0,u1,v1);wing(a,b,E,[(u*math.dist(a,b),n,w,h) for u,n,w,h in wins.get(s,())],**k)
def rail(p,q,z0,z1,h=.95):   # кованые перила: поручень, прутья с кольцами
    L=math.dist(p,q);n=max(2,round(L/.6));at=lambda t,d=0:A(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,z0+(z1-z0)*t+d)
    with made(BLACK):
        beam(at(0,.12),at(1,.12),.035)
        for k in range(n+1):beam(at(k/n),at(k/n,h),.035 if k%4 else .07)
        for k in range(n):
            for s in(0,1):beam(at((k+s)/n,.2),at((k+1-s)/n,h-.1),.022)
    with made(TIMBER):beam(at(-.02,h),at(1.02,h),.08)
def column(u,v,z0,z1,r=.19,ped=None):   # белая колонна на тумбе, на тумбе золотой крест
    if ped is not None:
        with made(WHITE):
            c=A(u,v);ext(rect(*c,.72,.72,A.a),bt,ped);ext(rect(*c,.9,.9,A.a),z0-.02,z0+.22);ext(rect(*c,.86,.86,A.a),ped-.16,ped)
        a,b=A.side('w',u-.36,v-.36,u+.36,v+.36)
        with made(GOLD):pan(a,b,U([box(.31,z0+.4,.41,ped-.3),box(.2,(z0+ped)/2-.03,.52,(z0+ped)/2+.07)]),0,.03)
        z0=ped
    with made(WHITE):
        x,y=A(u,v);lathe(x,y,[(r*1.6,z0),(r*1.6,z0+.12),(r*1.15,z0+.2),(r,z0+.5),(r*.9,z1-.62),(r*1.3,z1-.56),(r*.95,z1-.5),(r*1.45,z1-.32)],10);ext(rect(x,y,r*3.4,r*3.4,A.a),z1-.32,z1,True)
def canopy(u0,u1,v,w,z,h,back,s=.85):
    """навес крыльца: белая плита, спереди щит с килевидной аркой, за щитом зелёная бочка кровли глубиной back"""
    K=[(y,z+q) for y,q in keel(w,h,s)];pl=A.box(u0,v-w/2+.12,u1,v+w/2-.12)
    with made(WHITE):
        side(pl,z,z+.62);flat(pl,z,False);ring(pl,z+.5,z+.62,.12)
        a,b=A(u0,v+w/2),A(u0,v-w/2);q=Polygon([(w/2-y,q) for y,q in K]);pan(a,b,q,-.28,.0)
        i=q.buffer(-.3);pan(a,b,q.difference(i),0,.1);pan(a,b,q.buffer(.09).difference(q.buffer(-.1)).intersection(box(-1,z+.3,w+1,z+h+1)),0,.18)   # щит, валик по краю
    with made(GRAPHITE):
     for (y0,z0),(y1,z1) in seg(K[1:-1]):quad(A(u0+.2,v+y1,z1),A(u0+back,v+y1,z1),A(u0+back,v+y0,z0),A(u0+.2,v+y0,z0))   # бочка
    c=[A(u0+back,v+y,q) for y,q in K]
    for k in range(1,len(c)-1):T([[c[0],c[k],c[k+1]]]);T([[c[0],c[k+1],c[k]]])
    flat(pl,z+.62)
def door(a,b,u,z,w=1.5,h=2.5,m=TIMBER,n=2):
    with made(WHITE):pan(a,b,box(u-w/2-.2,z,u+w/2+.2,z+h+.2).difference(box(u-w/2,z,u+w/2,z+h)),0,.12)
    with made(m):
        pan(a,b,box(u-w/2,z,u+w/2,z+h),0,.05);s=w/n
        for k in range(n):
            for c,d in((.12,.36),(.42,.92)):pan(a,b,box(u-w/2+k*s+.12,z+h*c,u-w/2+(k+1)*s-.12,z+h*d),.05,.09)
def stairs(u0,u1,v0,v1,z0,z1,n):   # ступени поднимаются от u0 к u1
    with made(STONE):
        for k in range(n):t=u0+(u1-u0)*k/n;ext(A.box(t,v0,u1,v1),bt,z0+(z1-z0)*(k+1)/n)
# ==== храмовая часть: средокрестие с северным и южным рукавами, алтарь, трапезная
ET=G+7.5;EA=G+7.2;EN=G+7.0;EB=G+8.9
W1=(1.,2.25)
box4(-5.4,-9.8,5.3,9.8,ET,dict(n=[(.5,3,*W1)],s=[(.5,3,*W1)]),'ew')
for s in'ns':
    a,b=A.side(s,-5.4,-9.8,5.3,9.8);icongable(a,b,math.dist(a,b)/2,ET)
for v0,v1 in((5.9,9.8),(-9.8,-5.9)):
    L=v1-v0
    wing(A(5.3,v0),A(5.3,v1),ET,[(L/2,1,*W1)]);wing(A(-5.4,v1),A(-5.4,v0),ET,[],big=False)
box4(5.3,-5.9,14.6,5.9,EA,dict(n=[(.3,1,*W1),(.7,1,*W1)],s=[(.3,1,*W1),(.7,1,*W1)],e=[(.22,1,*W1),(.78,1,*W1)]),'w')
a,b=A.side('e',5.3,-5.9,14.6,5.9);icongable(a,b,5.9,EA)
box4(-11.2,-4.7,-5.4,4.7,EN,dict(n=[(.76,1,*W1)],s=[(.5,1,*W1)]),'ew')
# крыши: вальмы на рукавах, скаты к барабану
hip(A,-5.4,-9.8,5.3,9.8,ET+.02,2.5,.4);hip(A,-5.,-5.9,14.6,5.9,EA+.02,2.6,.4);hip(A,-12.,-4.7,-2,4.7,EN+.02,2.2,.35,(0,0))
for t in np.arange(-4.8,5.,1.2):   # фальцы кровли
    for s in(-1,1):
        z=lambda v:ET+2.55-max(0,abs(v)-4.85)*2.5/5.75;e=9.9;k=max(5.0,4.6+abs(t)*.9);beam(A(t,s*k,ET+.06+2.5*(1-abs(t)/5.75) if k<=4.7 else ET+.08+min(2.5*(1-abs(t)/5.75),2.5*(10.2-k)/5.75)),A(t,s*10.1,ET+.1),.05)
# ==== главный купол: восьмерик с окнами, карниз, гранёная золотая луковица, крест
D0=G+8.6;D1=G+13.2;dr=octo((0,0),3.45)
for a,b in edges(dr):
    L=math.dist(a,b);wall(a,b,D0,D1,[box(L/2-.5,D0+1.75,L/2+.5,D0+3.55)],.3)
    with made(WHITE):
        pan(a,b,box(L/2-.72,D0+1.6,L/2+.72,D0+3.72).difference(box(L/2-.5,D0+1.75,L/2+.5,D0+3.55)),0,.12);pan(a,b,U([box(L/2-.03,D0+1.75,L/2+.03,D0+3.55),box(L/2-.5,D0+2.9,L/2+.5,D0+2.96)]),-.2,-.15)
        pan(a,b,box(L/2-.9,D0+3.72,L/2+.9,D0+3.9),0,.2)
        for u in(.17,L-.17):pan(a,b,box(u-.17,D0,u+.17,D1-.3),0,.14)
        n=8
        for k in range(n):pan(a,b,box((k+.25)*L/n,D1-.62,(k+.75)*L/n,D1-.42),0,.12)
ring(dr,D1-.42,D1-.2,.2);ring(dr,D1-.2,D1,.42);ring(dr,D0+1.1,D0+1.3,.16);ring(dr,D0+.0,D0+1.1,.1,CONCRETE)
with made(GOLD):flat(dr.buffer(.4,join_style=2),D1+.01)
onion((0,0),D1,4.05,5.5,32);cross((0,0),D1+5.4,2.7)
def turret(c,z0,z1,r,h,cr,win=True,n=12):   # главка на белом восьмерике с арочными прорезями
    p=octo(c,r*.74)
    for a,b in edges(p):
        L=math.dist(a,b);wall(a,b,z0,z1)
        if win:
            with made(PANE):pan(a,b,rnd(L/2,z0+(z1-z0)*.36,L*.46,(z1-z0)*.46),0,.03)
        with made(WHITE):
            pan(a,b,box(-.06,z0,.07,z1),0,.05)
    ring(p,z1-.14,z1,.14);ring(p,z0+(z1-z0)*.24,z0+(z1-z0)*.3,.08) if win else None;flat(p.buffer(.1),z1);onion(c,z1,r,h,n);cross(c,z1+h*.97,cr)
for u in(-4.7,4.7):
    for v in(-4.7,4.7):turret((u,v),G+8.0,G+11.1,.98,1.75,1.25)
# ==== четверик колокольни: два яруса, глухие филёнки на запад
B=(-18.,-5.7,-11.2,5.7)
box4(*B,EB,dict(n=[(.5,1,*W1)]),'e')
a,b=A.side('e',*B)
wall(a,b,EN-.4,EB);cornice(a,b,EB,False)
a,b=A.side('w',*B)
hip(A,*B,EB+.02,1.5,.35)
# ==== колокольня: четверик с угловыми главками, восьмерик звона, золотая кровля с полукруглыми фронтонами, главка
T0=G+8.9;T1=G+12.1;sq_=A.box(TW-2.85,-2.85,TW+2.85,2.85)
for k in'senw':
    a,b=A.side(k,TW-2.85,-2.85,TW+2.85,2.85);L=5.7;wall(a,b,T0-.4,T1)
    with made(WHITE):
        pan(a,b,box(0,T1-.8,L,T1-.62),0,.12)
        for q in range(11):pan(a,b,box(.3+q*.48,T1-.62,.52+q*.48,T1-.42),0,.12)
        for u in(.35,L-.35):pan(a,b,box(u-.35,T0,u+.35,T1-.3),0,.1)
        pan(a,b,arc(L/2,T0+1.5,1.15,.2,.95),0,.12)
ring(sq_,T1-.3,T1-.12,.14);ring(sq_,T1-.12,T1+.04,.32);flat(sq_,T1+.02)
for u in(-1,1):
    for v in(-1,1):turret((TW+u*2.62,v*2.62),T1,T1+1.55,.62,1.15,1.2,False,10)
B0,B1=T1+.02,G+16.8;bl=octo((TW,0),2.62,1.62);bi=octo((TW,0),2.3,1.5);Z=B0+.75
for a,b in edges(bl):
    L=math.dist(a,b);m=L/2
    if L>2.5:
        H=[rnd(m,Z,1.62,2.95,10),Point(m,B1+.3).buffer(.32,6)];wall(a,b,B0,B1,H[:1],.34,False)
        with made(WHITE):
            pan(a,b,arc(m,Z+2.14,1.08,.24),0,.18);pan(a,b,H[1].buffer(.14).difference(H[1]),.3,.4)
            for u in(m-1.0,m+1.0):pan(a,b,box(u-.13,Z,u+.13,Z+2.2),0,.18);pan(a,b,box(u-.18,Z+1.98,u+.18,Z+2.2),0,.25)
            pan(a,b,box(m-.05,Z,m+.05,Z+2.2),-.24,-.14);pan(a,b,U([arc(m-.405,Z+2.1,.405,.08),arc(m+.405,Z+2.1,.405,.08)]),-.24,-.14)
            pan(a,b,Polygon([(m+1.36*math.cos(t),B1-.45+1.5*math.sin(t)) for t in np.linspace(0,math.pi,15)]),-.3,.3)   # полукруглый фронтон
            pan(a,b,U([arc(m,B1-.45,1.5,.2,1.62,14)]),-.3,.5)
        with made(TERRACOTTA):pan(a,b,H[1],.3,.34)
        with made(GOLD):   # золочёный крест в проёме и решётка
            pan(a,b,U([box(m-.06,Z+.1,m+.06,Z+2.45),box(m-.42,Z+1.55,m+.42,Z+1.67),box(m-.22,Z+2.0,m+.22,Z+2.1)]),-.12,-.06);pan(a,b,box(m-.81,Z+.78,m+.81,Z+.84),-.1,-.05)
        with made(BLACK):
            for q in range(7):pan(a,b,box(m-.76+q*.25,Z,m-.73+q*.25,Z+.8),-.1,-.07)
        c=np.array(b)-np.array(a);e=c/np.linalg.norm(c);n_=np.array([e[1],-e[0]]);M=(np.array(a)+np.array(b))/2   # бочка кровли за фронтоном
        with made(GOLD):
            P=[(M+e*(1.5*math.cos(t)),B1-.45+1.62*math.sin(t)) for t in np.linspace(0,math.pi,15)]
            for (p,z0),(q,z1) in seg(P):quad([*(p+n_*.42),z0],[*(p-n_*1.6),z0],[*(q-n_*1.6),z1],[*(q+n_*.42),z1]);quad([*(q+n_*.42),z1],[*(q-n_*1.6),z1],[*(p-n_*1.6),z0],[*(p+n_*.42),z0])
    else:
        wall(a,b,B0,B1)
        with made(WHITE):pan(a,b,box(.12,Z+.1,L-.12,B1-1.1),0,.08);pan(a,b,box(.3,Z+.5,L-.3,B1-1.6),.08,.14)
    with made(WHITE):
        for u in(.12,L-.12):pan(a,b,box(u-.12,B0,u+.12,B1-.4),0,.16)
for a,b in edges(bi):   # изнанка звона, видна в проёмы
    L=math.dist(a,b)
    with made(WHITE):wall(b,a,B0,B1-.6,[rnd(L/2,Z,1.62,2.95,10)] if L>2.5 else [],.02,False)
flat(bi,B0+.7);flat(bi,B1-.6,False)
ring(bl,B0,B0+.62,.12);ring(bl,B0+.62,B0+.76,.24);ring(bl,B1-.62,B1-.42,.12);ring(bl,B1-.42,B1-.2,.24);ring(bl,B1-.2,B1,.46)
with made(GOLD):
    p0,p1=[np.array(octo((TW,0),r,c).exterior.coords)[:-1] for r,c in((3.05,1.85),(.62,.26))]
    q0=np.array(octo((TW,0),1.55,.7).exterior.coords)[:-1];loft(p0,q0,B1+.01,B1+1.35);loft(q0,p1,B1+1.35,B1+2.25)
    for u,v,r in((0,0,.5),(.95,.9,.27),(-.95,.9,.27),(.95,-.9,.27),(-.95,-.9,.27)):   # колокола
        z=Z+1.35 if r>.4 else Z+1.7;lathe(*A(TW+u,v),[(r,z),(r*.8,z+r*.35),(r*.6,z+r),(r*.5,z+r*1.4),(.03,z+r*1.6)],12)
with made(BLACK):beam(A(TW-2.2,0,Z+2.2),A(TW+2.2,0,Z+2.2),.14);beam(A(TW-1,-1.9,Z+2.2),A(TW-1,1.9,Z+2.2),.1);beam(A(TW+1,-1.9,Z+2.2),A(TW+1,1.9,Z+2.2),.1)
turret((TW,0),B1+2.1,B1+3.35,1.02,2.0,2.5,True,14)
# ==== притвор и главное крыльцо
N=(-21.8,-4.1,-18.,4.1);EP=G+6.35
box4(*N,EP,dict(n=[(.5,2,.9,1.9)],s=[(.5,2,.9,1.9)]),'ew',big=False)
a,b=A.side('w',*N);wing(a,b,EP,[],False,False,low=False);door(a,b,4.1,F+.08,1.9,2.6)
with made(PANE):
    for u in(2.1,6.1):pan(a,b,box(u-.5,F+.7,u+.5,F+2.6),0,.04)
with made(GOLD):pan(a,b,box(3.65,F+2.95,4.55,F+3.75),0,.06)
hip(A,-22,-4.1,-18,4.1,EP+.02,.9,.3,(0,1))
turret((-20.,0),EP+.3,G+8.95,1.32,2.05,1.9,True,16)   # большая главка над притвором
CZ=F+3.35;canopy(-27.6,-21.7,0,7.4,CZ,3.75,3.6)
a,b=A(-27.6,3.7),A(-27.6,-3.7)   # полукруглая икона Казанской Богоматери на щите
R_=lambda k:Polygon([(3.7+k*1.02*math.cos(t),CZ+1.0-(k-1)*.4+k*1.35*math.sin(t)) for t in np.linspace(0,math.pi,15)])
with made(GOLD):pan(a,b,R_(1.1),0,.07)
with made(TEAL):pan(a,b,R_(1.),.07,.09)
with made(TERRACOTTA):pan(a,b,U([Point(3.6,CZ+1.65).buffer(.32,8),Polygon([(3.0,CZ+1.),(4.3,CZ+1.),(4.0,CZ+1.6),(3.3,CZ+1.6)])]),.09,.11)
with made(GOLD):pan(a,b,U([Point(3.6,CZ+1.67).buffer(.43,10).difference(Point(3.6,CZ+1.67).buffer(.33,10)),Point(4.12,CZ+1.42).buffer(.17,8)]),.09,.12)
with made(STONE):ext(A.box(-23.2,-3.3,-21.8,3.3),bt,F)
stairs(-27.0,-23.2,-2.5,2.5,G+.48,F,10)
with made(STONE):
    for k,r in enumerate((3.9,3.45,3.0)):   # нижние полукруглые ступени
        c=[(-26.2-r*.72*math.sin(t),r*1.02*math.cos(t)) for t in np.linspace(0,math.pi,17)];ext(A.poly(*c),bt,G+.16*(k+1))
    for s in(-1,1):   # щёки лестницы
        v0,v1=sorted((s*2.5,s*2.85))
        q=[(-26.5,bt),(-23.2,bt),(-23.2,F+.02),(-26.5,G+.75)];slabz(Polygon(q),lambda x,v,z:A(x,v,z),v1,v0)
for v in(-2.95,2.95):
    column(-26.6,v,G+.0,CZ,.2,G+1.55);column(-22.7,v,F,CZ,.2,F+.75)
    rail((-26.3,v*.92),(-23.1,v*.92),G+.75,F);rail((-29.2,v*1.05),(-26.95,v*.98),G+.05,G+.62)
    rail((-23.0,v),(-21.9,v),F,F)
# ==== южная пристройка с малым крыльцом
S=(-16.8,-10.5,-11.2,-5.7);ES=G+6.2
box4(*S,ES,dict(s=[(.5,1,*W1)]),'nw',big=False);a,b=A.side('w',*S);wing(a,b,ES,[],False,False,low=False);door(a,b,2.4,F+.08,1.35,2.45,TERRACOTTA)
door(a,b,3.95,G+.12,.8,1.55,TERRACOTTA,1)
hip(A,*S,ES+.02,1.5,.3)
SZ=F+3.05;canopy(-20.4,-16.8,-8.1,4.7,SZ,2.6,2.2,.6);a,b=A(-20.4,-5.75),A(-20.4,-10.45)
with made(TIMBER):pan(a,b,box(2.0,SZ+.95,2.7,SZ+1.7),0,.08)
with made(GOLD):pan(a,b,box(2.1,SZ+1.05,2.6,SZ+1.6),.08,.1)
with made(STONE):ext(A.box(-18.1,-9.4,-16.8,-6.4),bt,F)
stairs(-20.9,-18.1,-9.1,-7.1,G,F,12)
for v in(-6.35,-9.85):column(-19.95,v,G,SZ,.17,G+1.5);rail((-18.1,v*.99),(-16.9,v*.99),F,F)
rail((-20.6,-7.05),(-18.1,-7.05),G+.15,F);rail((-20.6,-9.15),(-18.1,-9.15),G+.15,F)
# ==== вход в пещерный храм под северной стеной колокольни: полукруглый навес на колоннах
q=A.poly(*[(TW+4.3*math.cos(t),5.7+3.5*math.sin(t)) for t in np.linspace(0,math.pi,21)]);KZ=G+2.75
with made(WHITE):side(q,KZ,KZ+.42);flat(q,KZ,False);ring(q,KZ+.3,KZ+.42,.12)
flat(q,KZ+.42)
a,b=A.side('n',*B)
with made(GRAPHITE):pan(a,b,rnd(3.4,G-.3,4.6,2.7),0,.12)
with made(BLACK):pan(a,b,rnd(3.4,G-.3,2.0,2.4),.12,.16)
a,b=A(TW+1.6,9.2),A(TW-1.6,9.2)   # килевидный щиток с крестом
with made(WHITE):pan(a,b,Polygon([(1.6+x,KZ+.3+z) for x,z in keel(2.6,1.25,.05)]),-.25,.02)
with made(BLACK):pan(a,b,U([box(1.56,KZ+.55,1.64,KZ+1.25),box(1.36,KZ+.98,1.84,KZ+1.05)]),.02,.05)
for t in(25,65,115,155):t=math.radians(t);column(TW+3.95*math.cos(t),5.7+3.15*math.sin(t),g(TW,8),KZ,.14)
# ==== северное крыльцо в углу трапезной: гранитная площадка, дверь, навес на кронштейнах
a,b=A.side('n',-11.2,-4.7,-5.4,4.7);door(a,b,1.45,F+.08,1.4,2.5)
NG=g(-8,8);pf=A.box(-9.0,4.7,-5.4,8.3)
with made(STONE):
    ext(pf,bt,F)
    for k in range(11):ext(A.box(-9.0-.31*(k+1),6.3,-9.0,8.3),bt,F-(F-NG)*(k+1)/12)
rail((-5.6,8.2),(-9.0,8.2),F,F);rail((-9.0,8.2),(-12.3,8.2),F,NG+.1);rail((-9.0,6.4),(-12.3,6.4),F,NG+.1);rail((-9.0,4.8),(-9.0,6.3),F,F)
ap=A.poly((-9.6,4.7),(-5.4,4.7),(-5.4,8.6),(-7.4,8.6),(-9.6,6.6));AZ=F+3.35
with made(WHITE):side(ap,AZ,AZ+.45);flat(ap,AZ,False);ring(ap,AZ+.35,AZ+.45,.1)
flat(ap,AZ+.45);a,b=A(-7.4,8.6),A(-9.6,6.6);L=math.dist(a,b)
with made(WHITE):pan(a,b,arc(L/2,AZ+.4,1.35,.26,1.3,12),-.5,.1);beam(A(-5.6,7.9,AZ-1.2),A(-6.8,8.2,AZ),.16);beam(A(-9.3,4.8,AZ-1.2),A(-9.4,6.2,AZ),.16)
pan(a,b,arc(L/2,AZ+.4,1.1,1.05,1.05,12),-.4,0)
with made(TIMBER):pan(a,b,box(L/2-.3,AZ+.65,L/2+.3,AZ+1.35),0,.06)
for v in(5.0,):quad(A(-9.6,6.6,AZ+.5),A(-7.4,8.6,AZ+.5),A(-5.4,6.4,AZ+1.3),A(-7.4,4.7,AZ+1.3))
# ==== поклонный крест иерею Парфению: белый мрамор на гранитной площадке, пояснительная доска
x0,y0=-1.7,15.2;Z0=g(x0,y0)
with made(STONE):ext(A.box(-6.2,12.2,2.2,18.4),bt,Z0+.12)
with made(WHITE):
    ext(rect(*A(x0,y0),2.3,1.7,A.a),Z0,Z0+.3);p0=np.array(rect(*A(x0,y0),2.1,1.5,A.a).exterior.coords)[:-1];p1=np.array(rect(*A(x0,y0),1.35,.9,A.a).exterior.coords)[:-1]
    if Polygon(p0).exterior.is_ccw:pass
    else:p0,p1=p0[::-1],p1[::-1]
    loft(p0,p1,Z0+.3,Z0+1.3);flat(Polygon(p1),Z0+1.3)
    ext(rect(*A(x0,y0),.5,.36,A.a),Z0+1.3,Z0+4.4);ext(rect(*A(x0,y0),1.75,.36,A.a),Z0+2.85,Z0+3.4,True)
    a,b=A(x0+.9,y0+.18),A(x0-.9,y0+.18);pan(a,b,U([Point(.9,Z0+3.32).buffer(.11,8),box(.79,Z0+2.1,1.01,Z0+3.2),box(.3,Z0+3.02,1.5,Z0+3.14)]),0,.09)
# ==== деревянная беседка с источником: столбы, двухъярусная шатровая кровля, главка. Вид — фото, место — рыжая крыша на снимке (оценка)
x1,y1=A.inv((6838,9254.5));Q=g(x1,y1)
with made(TIMBER):
    ext(A.box(x1-2.2,y1-2.2,x1+2.2,y1+2.2),Q-.6,Q+.35)
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1):ext(rect(*A(x1-2+2*i,y1-2+2*j),.18,.18,A.a),Q+.35,Q+2.9)
    for k in'enw':
        a,b=A.side(k,x1-2,y1-2,x1+2,y1+2);pan(a,b,U([box(0,Q+1.15,4,Q+1.27),*[box(q*.4+.1,Q+.45,q*.4+.18,Q+1.2) for q in range(10)]]),-.03,.03)
    for k in'senw':
        a,b=A.side(k,x1-2,y1-2,x1+2,y1+2);pan(a,b,box(0,Q+2.75,4,Q+2.95).union(U([arc(1,Q+2.2,.95,.14,.6),arc(3,Q+2.2,.95,.14,.6)])),-.05,.05)
    q=lambda r:[A(x1+r*c,y1+r*d) for c,d in((-1,-1),(1,-1),(1,1),(-1,1))]
    loft(q(2.9),q(1.1),Q+2.9,Q+4.0);loft(q(1.1),q(1.1),Q+4.0,Q+4.4);loft(q(1.45),q(.3),Q+4.35,Q+5.3);flat(Polygon(q(2.9)),Q+2.9,False);flat(Polygon(q(1.45)),Q+4.35,False)
onion((x1,y1),Q+5.25,.42,.8,10);cross((x1,y1),Q+6.0,.8)
finish('w389067729','Казанский собор',C,['mab7795e2e43c'])   # заглушка из базы стоит на месте главного крыльца
