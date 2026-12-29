"""MEGA Alma-Ata после обновления 2025–2026 (проект Chapman Taylor) и всё вокруг: двухуровневый паркинг, площадь с фонтаном, колесо, амфитеатр, парк, Fitnation.
План — OSM и снимки Esri 2025-10-23, 2026-09-24; фасады — рендеры и фотографии. Высоты здесь почти абсолютные: земля в (0,0) — ноль карты."""
import zonekit;zonekit.footprints('alfarabi-west')
from districts.kits.alfarabi_west import *
bush=car=lambda *a:None   # кусты зелёные — в extra/mega.js; машины ставит слой «Машины» по stalls.json района
me=fp('w207798752');m1=me.intersection(box(-120,5.2,120,220));m2=me.intersection(box(-120,-210,120,5.2));CUT=lambda g,*b:orient(max(pp(g.intersection(box(*b))),key=lambda q:q.area))
VY0,VY1=77.,124.;VM=(VY0+VY1)/2;VR=(VY1-VY0)/2;zv=lambda y:17.2+7.2*(1-((y-VM)/VR)**2)
# ==================== Mega-1: корпус
mat(WHITE)   # после ремонта корпус, рамы и кровля белые, подшивка рыжая (рендеры на bes.media, 10.09.2026)
RT=14.;TOP=lambda y:15.+max(0,(y-140)/66)*4.6   # белая рама поднимается к северу
S=lambda k:CUT(m1.buffer(-k),46,36,120,156);east=S(0)
body=m1.difference(box(46,36,120,156)).difference(box(-120,VY0,-78,VY1)).buffer(0)
for p in pp(body):
    p=orient(p.simplify(.3));side(p,-13,RT)
    for a,b in edges(p):
        L=math.dist(a,b);x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        if L<3 or x>45 or me.buffer(-1).contains(Point(x,y)):continue
        f=Face(a,b,-13,RT);f.box(0,1,-13,-4.5,0,.35);f.rows([-.6,4.2,9.,13.4],.35,0,.22);f.mull(6.2,.5,0,.3)   # запад и юг: панели, пилястры, лента окон второго этажа
        for k in range(max(1,int(L/6.2))):u=(k+.5)/max(1,round(L/6.2));w=2.3/L;f.box(max(0,u-w),min(1,u+w),5.2,8.2,0,.12)
    roof(p,RT-.8,1.7,.5)
# ---- восточная дуга: две изогнутые ленты террас, между ними стекло, под нижней — витрины и колонны
G0=-12.
glazed(S(2.2),G0,.2,2.4,2,.14,.22,SHOP);flat(S(2),.2,False)
def band(o,i,z0,z1,hole=None):   # hole — разрыв ленты: перед витражом входа верхней террасы нет, стекло сплошное (ночные фото)
    p,q=S(o),S(i);g=p.difference(q)
    if hole is None:side(p,z0,z1);flat(g,z1);flat(g,z0,False);return
    for h in pp(g.difference(hole)):h=orient(h);side(h,z0,z1);flat(h,z1);flat(h,z0,False)
LENS=box(60,VY0+2.5,130,VY1-2.5)
band(-1.6,4,.2,1.9);rail([q for q in S(-1.3).exterior.coords if q[0]>62],1.9,1.1,2.4)
glazed(S(4),1.9,6.2,2.4,1,.14,.25,CLEAR);band(.4,8,6.2,7.5,LENS);band(-.6,5,6.9,7.5,LENS)
side(S(9),7.5,RT);flat(S(1),7.5);roof(S(9),RT-.8,1.6,.5);ribs(list(S(9).exterior.coords)[:-1],7.5,RT,3.,.14,.12)
c=[q for q in S(-.3).exterior.segmentize(5.5).coords if q[0]>63]
for x,y in c[::1]:
    if abs(y-VM)>7:
        with made(TERRACOTTA):lathe(x,y,[(.42,gz(x,y)-1),(.42,.2)],10)
# ---- главный вход: стеклянная линза от земли до арки, козырёк и двери
arc=CUT(me.buffer(-1.4),70,VY0+2.5,120,VY1-2.5);ln=[q for q in arc.exterior.segmentize(1.9).coords if q[0]>78];ln.sort(key=lambda q:q[1])
for a,b in zip(ln[:-1],ln[1:]):
    if math.dist(a,b)<.2:continue
    with made(SHOP):quad([*a,G0],[*b,G0],[*b,zv(b[1])-1],[*a,zv(a[1])-1])   # вечером светится целиком (ночные фото, Google Картинки)
    beam([*a,G0],[*a,zv(a[1])-1],.2,.34)
    for k in range(9):z=G0+5+k*2.7;z<min(zv(a[1]),zv(b[1]))-1.2 and beam([*a,z],[*b,z],.13,.2)
L_=[q for q in ln if abs(q[1]-VM)<8.5]
for a,b in [e for e in zip(L_[:-1],L_[1:]) if math.dist(*e)>.2]:n=np.array([b[1]-a[1],a[0]-b[0]]);n/=np.hypot(*n);p=orient(Polygon([a,b,tuple(np.array(b)+n*4.6),tuple(np.array(a)+n*4.6)]));ext(p,-1.6,-1.,True)
for y in np.linspace(VM-7.5,VM+7.5,5):x=float(np.interp(y,[q[1] for q in ln],[q[0] for q in ln]))+4;lathe(x,y,[(.22,-7),(.22,-1.6)],8)
gx=lambda y:float(np.interp(y,[q[1] for q in ln],[q[0] for q in ln]))
A_,B_=(gx(VM-7)+.95,VM-7),(gx(VM+7)+.95,VM+7);logo(A_,B_,.0,.35,(7,13.1,3.1),(1.8,5.4,3.),ACCENT)   # знак перед витражом, параллельно ему; сзади короткие кронштейны вместо балки
for y,z in((VM-4,6.9),(VM-1.4,6.9),(VM+1.4,6.9),(VM+4,6.9),(VM,13.1)):beam([gx(y)+.1,y,z],[gx(y)+.95,y,z],.12)
# ---- сводчатая крыша через всё здание
V=me.buffer(3.4).intersection(box(-120,VY0,120,VY1));Y=np.linspace(VY0,VY1,25);X=[]
for y in Y:q=V.intersection(LineString([(-130,min(max(y,VY0+.05),VY1-.05)),(130,min(max(y,VY0+.05),VY1-.05))])).bounds;X.append((q[0]+(9 if y else 0),q[2]))
N=64;G=np.array([[(l+(r-l)*k/N,y,zv(y)) for k in range(N+1)] for y,(l,r) in zip(Y,X)])
for j in range(24):
    for k in range(N):
        a,b,c,d=G[j,k],G[j,k+1],G[j+1,k+1],G[j+1,k];o=np.array([0,0,.16*(k%2)]);quad(a+o,b+o,c+o,d+o)
        with made(TIMBER):quad(*[q-[0,0,1.1] for q in(d,c,b,a)])
        if k and k%2:quad(d,a,a+o,d+o)
        elif k:quad(a,d,d+[0,0,.16],a+[0,0,.16])
    for k,s in((0,-1),(N,1)):
        a,b=G[j,k],G[j+1,k];e=[0,0,1.1];quad(a-e,b-e,b,a) if s>0 else quad(b-e,a-e,a,b)
for j in(0,24):
    for k in range(N):
        a,b=G[j,k],G[j,k+1];e=[0,0,1.1];quad(a-e,b-e,b,a) if j==0 else quad(b-e,a-e,a,b)
for y,s in((VY0+1.6,-1),(VY1-1.6,1)):   # световая лента под сводом
    a,b=((-88,y),(78,y)) if s<0 else((78,y),(-88,y));f=Face(a,b,RT-1,zv(y)-1);f.pane();f.mull(3,.25,0,.25);f.rows([RT+.4],.2,0,.2)
lathe(2.,VM,[(6.4,zv(VM)-.8),(6.4,zv(VM)+1.6),(6.9,zv(VM)+1.7),(6.9,zv(VM)+2.1),(6.2,zv(VM)+2.1)]+[(6.2*math.cos(t),zv(VM)+2.1+2.3*math.sin(t)) for t in np.linspace(.1,np.pi/2,7)],32)
for k in range(16):t=k*np.pi/8;beam([2+6.2*math.cos(t),VM+6.2*math.sin(t),zv(VM)+2.2],[2,VM,zv(VM)+4.5],.14)
# ---- западная дуга к парку: аркада, полосатая стена, лента окон, терраса
wst=CUT(m1,-120,72,-74,128);glazing(wst.buffer(-3),-12,-2.6);flat(wst,-2.6,False);side(wst,-2.6,9);roof(wst,8.2,1.5,.5)
w=[(a,b) for a,b in edges(orient(wst.segmentize(3.4))) if (a[0]+b[0])/2<-79.5]
for i,(a,b) in enumerate(w):
    f=Face(a,b,-2.6,9);f.rows([-2.6,-.9,.8,7.4],.3,0,.16)
    if 2.4<f.L and i%9>1:f.box(0,1,2.7,2.95,0,.3);f.box(0,1,6.3,6.55,0,.3);f.box(0,.05,2.7,6.4,0,.25);f.box(.47,.53,2.7,6.4,0,.25)
    if i%2==0:lathe(*a,[(.85,-12),(.85,-10.4),(.55,-10.3),(.5,-3.6),(.8,-3.2),(.8,-2.6)],12)
inn=CUT(m1.buffer(-9),-120,VY0+2,-70,VY1-2);glazed(inn,8.2,15.5,2.5,2);flat(inn,15.5)
# ---- белые рамы главного фасада: к северу от входа высокая, к югу пониже
def frame(a,b,zt,zb=-.2,o=3.4,r=2.6,sg=None,left=False):
    """полая рама: нижняя полка, верх по функции zt(u), скруглённый угол справа (left — слева); внутри панельная стена"""
    L=math.dist(a,b);hi=Polygon([(0,zb),(L,zb),(L,zt(L)),(0,zt(0))]);h=hi.buffer(-r).buffer(r,quad_segs=8);keep=box(0,-50,L/2,60) if not left else box(L/2,-50,L,60);g=h.union(hi.intersection(keep));cav=g.buffer(-.95,join_style=2).union(g.buffer(-.95,join_style=2).intersection(keep));
    with made(WHITE):pan(a,b,g.difference(cav),0,o)
    pan(b,a,affinity.scale(g,-1,1,origin=(L/2,0)),0,.06);pan(a,b,cav,-.1,.5)
    for z in np.arange(zb+2.2,60,1.9):
        l=cav.intersection(LineString([(0,z),(L,z)]))
        if not l.is_empty:pan(a,b,l.buffer(.05,cap_style=2),.5,.6)
    for u in np.arange(3.6,L,3.6):
        l=cav.intersection(LineString([(u,-50),(u,60)]))
        if not l.is_empty:pan(a,b,l.buffer(.04,cap_style=2),.5,.6)
    if sg:u,z,s=sg;logo(a,b,.6,1.,(u,z+s*.5,s*.95),(u+s*1.3,z,s),ACCENT)
xn=62.5;A,B=(xn,151.),(xn,206.6);frame(A,B,lambda u:TOP(151+u),sg=(21,7.2,3.4))

with made(TIMBER):flat(poly((xn-1,151),(xn+3.4,151),(xn+3.4,206.6),(xn-1,206.6)),-.2,False)
g=Face(A,B,-13,-.2);g.pane(m=SHOP);g.mull(2.7,.14,0,.2);g.rows([-3.6],.2,0,.3)
mat(TERRACOTTA)
for y in np.arange(153,206,6.6):ext(box(xn+1.5,y,xn+2.6,y+1.),-13,-.2);ext(box(xn+.2,y+1.6,xn+.7,y+2.),-13,-.2)
mat(WHITE)
A2_,B2_=(61.8,5.6),(61.,31.);frame(A2_,B2_,lambda u:15.6+u*.02,left=True);g=Face(A2_,B2_,-10,-.2);g.pane(m=SHOP);g.mull(2.5,.14,0,.2)
# ---- кровля: приподнятые поля, ряд зенитных куполов, фонари, агрегаты
for x0,y0,x1,y1,h in((-52,9,-6,40,3.6),(-78,44,-50,74,1.1),(-46,44,-8,74,1.4),(16,8,56,36,1.3),(18,40,44,74,1.),(-40,152,-4,202,1.),(0,152,56,176,1.2),(0,180,56,203,.9),(-78,127,-46,145,1.)):p=box(x0,y0,x1,y1);ext(p,RT-.8,RT-.8+h);h>3 and roof(p,RT-.8+h,.6,.4)
for y,r in((66,4.4),(44,4.),(27,5.6),(12,4.2)):lathe(5.8,y,[(r+.5,RT-.8),(r+.5,RT+1),(r,RT+1.2)]+[(r*math.cos(t),RT+1.2+r*.42*math.sin(t)) for t in np.linspace(.1,np.pi/2,6)],24);[beam([5.8+r*math.cos(t),y+r*math.sin(t),RT+1.3],[5.8,y,RT+1.3+r*.42],.1) for t in np.arange(0,6.2,np.pi/5)]
for x0,x1 in((-30,-6),(26,49)):
    p=box(x0,136.5,x1,142.5);side(p,RT-.8,RT+.8);loft([(x0,136.5),(x1,136.5),(x1,142.5),(x0,142.5)],[(x0+1,139.5),(x1-1,139.5),(x1-1,139.5),(x0+1,139.5)],RT+.8,RT+2.6);[beam([x,136.5,RT+.85],[x,139.5,RT+2.65],.12) or beam([x,142.5,RT+.85],[x,139.5,RT+2.65],.12) for x in np.arange(x0+1,x1,2.3)]
for x,y,w,l,h,a in((-14,165,3,7,2.2,0),(-14,186,3,7,2.2,0),(18,168,2.6,6,2,0),(38,170,2.6,6,2,0),(30,190,3,8,2.4,90),(-60,54,2.4,5,2,0),(-60,63,2.4,5,2,0),(30,56,2.6,6,2,90),(30,20,2.6,6,2,0),(44,22,2.6,6,2,0),(-68,28,2.4,5,2,0),(-68,20,2.4,5,2,0),(-66,136,2.6,6,2,90)):hvac(x,y,w,l,h,a,RT+.3)
for c in([(-34,130),(-34,134.5),(-12,134.5)],[(20,130),(20,146),(24,146)],[(-22,76),(-22,60)],[(34,76),(34,58),(46,58)],[(8,150),(8,176)]):
    for a,b in zip(c[:-1],c[1:]):beam([*a,RT+1.2],[*b,RT+1.2],1.,.8)
# ==================== кинотеатр и куб с волнистыми рёбрами на северном торце
p=orient(Polygon(FP['w1165307927'][0]));side(p,-16,17.5);roof(p,16.6,1.7,.5)
for a,b in edges(p):
    f=Face(a,b,-16,17.5);f.mull(3.,.22,0,.22);f.box(0,1,-16,-6,0,.4);f.box(0,1,-6,-4.6,0,.12);f.box(0,1,-4.6,-4.1,0,.5)
for x in(-34,-22,-10,2,14):hvac(x,222,3,8,2.4,0,16.6)
q=orient(Polygon(FP['w1165307928'][0]));c0=q.buffer(1.6,join_style=2);ZB,ZT=-4.6,22.6
glazing(q.buffer(-1.2,join_style=2),-16,ZB-1.6);glazed(q.buffer(-1.4,join_style=2),ZB-1.7,ZB,2.1,1,.14,.2);flat(c0,ZB,False)
with made(TERRACOTTA):side(c0,ZB,ZT)
roof(c0,ZT-1.3,1.3,.5)
rng=np.random.default_rng(7)
for n_,(a,b) in enumerate(edges(orient(c0))):   # белые складчатые щиты с волнистыми красными просветами
    L=math.dist(a,b);H=np.linspace(ZB,ZT,15);m=round(L/2.15);wv=lambda k:np.array([(.62*math.sin(z*.42+k*.55)+.38*math.sin(z*.95+k*1.7)) for z in H])
    for k in range(m):
        st=L/m;u0,u1=k*st+.3,(k+1)*st-.35;l=np.clip(u0+(wv(k) if k else H*0)*.62,0,L);r=np.clip(u1+(wv(k+1) if k<m-1 else H*0)*.62,0,L);r=np.maximum(r,l+.35);o=.42+.12*(k%2);pan(a,b,Polygon([*zip(l,H),*zip(r[::-1],H[::-1])]),0,o)
for x,y in((38,216),(38,228),(52,222)):hvac(x,y,3,6,2.2,0,ZT-1.3)
# ==================== Mega-2: длинный корпус с навесом, белая рама поднимается к юго-востоку
mat(PLASTER)
yN,yS=-3.,-193.;RZ=lambda y:18.+(yN-y)/190*4.2   # кромка крыши по фасаду
p2=orient(m2.simplify(.4));TR=16.8;ter=box(-20,-113,64,-15);side(p2,-6,TR)
for a,b in edges(p2):
    L=math.dist(a,b);x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
    if L<8:continue
    f=Face(a,b,-6,TR);
    with made(TRAVERTINE):f.box(0,1,-6,5.2 if x>70 else 5.45 if y<-185 else 4.,0,.4)
    if y<-185:[f.box(u/L-.15/L,u/L+.15/L,.6,4.4,.4,.5) for u in np.arange(3,L-1,4.)]   # щели цоколя
    if x<0:f.mull(8,.6,0,.35,4);f.rows([4,9.2,14.6],.4,0,.3);[f.box((k+.18)*8/L,(k+.82)*8/L,10.6,13.2,0,.14) for k in range(int(L/8))]
mat()
rf=p2.difference(ter);flat(rf,TR);[ext(g,TR-.05,TR+.9) for g in pp(p2.difference(p2.buffer(-.6,join_style=2)))]
mat(WHITE)
e2=[(82.6,-3.),(82.3,-38.),(84.,-122.),(87.,-192.6)]
P2=LineString(e2);at=lambda t:P2.interpolate(t,normalized=True)
for (x0,y0),(x1,y1) in zip(e2[:-1],e2[1:]):   # фасад к площади; a→b с юга на север
    a,b=(x1,y1),(x0,y0);L=math.dist(a,b);f=Face(a,b,5.2,TR)
    for u in np.arange(2.5,L,5.2):f.box(u/L-.25/L,u/L+.25/L,.8,4.2,.35,.6)   # щели каменного цоколя
    if y1<-190:
        f.mull(2.6,.16,0,.35);f.rows([8.4,11.6],.2,0,.3);W=box(L-17,5.6,L-3,14.6);pan(a,b,W,0,1.1);logo(a,b,1.1,1.4,(L-10,12,2.1),(L-14.7,6.7,2.7),ACCENT)
    elif y1<-100:   # белая стена над амфитеатром: экран и вывески
        pan(a,b,box(0,5.4,L,14.8),0,.5);
        with made(GRAPHITE):pan(a,b,box(L*.42-9,6.4,L*.42+9,13.6).difference(box(L*.42-8.5,6.9,L*.42+8.5,13.1)),.5,1.1)
        with made(GLASS):pan(a,b,box(L*.42-8.5,6.9,L*.42+8.5,13.1),.5,.7)
        for k,(u,z,l) in enumerate([(6,11.6,7),(6,8.8,5),(16,11.6,6),(16,8.8,8),(56,11.6,7),(56,8.8,6),(67,11.6,6),(67,8.8,8)]):
            with made((GRAPHITE,SIGN_R,SIGN_B)[k%3 if k%4==1 else 0]):pan(a,b,box(u,z,u+l,z+1.),.5,.75)
        for z in np.arange(6.6,14.6,1.6):pan(a,b,box(0,z,L,z+.06),.5,.56)
    else:   # северный вход в стеклянном портале
        f.mull(2.5,.16,0,.35);f.rows([8.8,12],.2,0,.3);pan(a,b,box(3,5.4,14,14.4),0,1.4);logo(a,b,1.4,1.7,(8.5,12,1.9),(4.6,6.9,2.2),ACCENT);pan(a,b,box(17,.2,31,.6),0,4.);f.box(17.5/L,30.5/L,-3,.2,0,.5)
        for u in(17.6,30):q=np.array(a)+f.d*u+f.n*3.6;lathe(*q,[(.18,-3),(.18,.3)],8)
# ---- крыша-навес: выступает на 5 м, снизу деревянная подшивка, белый кант
oe=5.;E_=[(x+oe*(.6+.4*k/3),y) for k,(x,y) in enumerate(e2)]
for k in range(3):
    (x0,y0),(x1,y1)=e2[k],e2[k+1];(u0,v0),(u1,v1)=E_[k],E_[k+1];h0,h1=RZ(y0),RZ(y1);ib=22.
    quad([x1-ib,y1,TR+.9],[u1,v1,h1],[u0,v0,h0],[x0-ib,y0,TR+.9]);
    with made(TIMBER):quad([x1-1,y1,h1-2.4],[x0-1,y0,h0-2.4],[u0,v0,h0-1.1],[u1,v1,h1-1.1])
    quad([u1,v1,h1-1.1],[u0,v0,h0-1.1],[u0,v0,h0],[u1,v1,h1]);quad([x1,y1,TR-1],[x0,y0,TR-1],[x0,y0,h0-2.2],[x1,y1,h1-2.2])
    for s in np.arange(1,math.dist((u0,v0),(u1,v1)),1.5):t=s/math.dist((u0,v0),(u1,v1));beam([x0+(x1-x0)*t,y0+(y1-y0)*t,(h0+(h1-h0)*t)-2.3],[u0+(u1-u0)*t,v0+(v1-v0)*t,(h0+(h1-h0)*t)-1.15],.12)
mat(SILVER)
# ---- южная сторона: цельный металлический «рукав» вдоль Малахова, на восточном углу — козырёк-раковина перед витражом
def prism(X,prof):   # тело вдоль x: prof(x) — контур (y,z) против часовой; торцы закрыты
    R=[orient(Polygon(prof(x))) for x in X];P=[np.array(r.exterior.coords)[:-1] for r in R]
    for x0,x1,p,q in zip(X[:-1],X[1:],P[:-1],P[1:]):
        for i in range(len(p)):j=(i+1)%len(p);quad([x0,*p[i]],[x0,*p[j]],[x1,*q[j]],[x1,*q[i]])
    for x,r,s in((X[0],R[0],-1),(X[-1],R[-1],1)):t=cut(r);T([[[x,*v] for v in(w if s>0 else w[::-1])] for w in t])
yb=lambda x:-194+(x+36.7)/123.6*1.6;yo=lambda x:yb(x)-4.4;zt=lambda x:TR+.95+max(0,x-65)/26.9*(RZ(-192.6)-TR-.95)
def rnd(x,z0,z1,r0,r1,o=0.):   # контур: слева внешняя сторона, r0 и r1 — радиусы нижнего и верхнего угла
    y,b=yo(x)+o,yb(x)+.3;r0,r1=max(r0-o,.01),max(r1-o,.01);t=np.linspace(0,np.pi/2,8)
    return[(b,z0),*[(y+r0-r0*math.sin(e),z0+r0-r0*math.cos(e)) for e in t],*[(y+r1-r1*math.cos(e),z1-r1+r1*math.sin(e)) for e in t],(b,z1)]
XE=87.;xs=91.9;XM=46.;st=lambda a,b,n:list(np.linspace(a,b,n))
prism(st(-37.,XM,9),lambda x:rnd(x,5.4,7.2,1.5,.05));prism(st(-37.,XM,9),lambda x:rnd(x,10.6,zt(x),.05,2.4));prism([XM,65.,76.,XE],lambda x:rnd(x,5.4,zt(x),1.6,2.4))
f=Face((-36.6,yo(-36.6)+1.5),(XM,yo(XM)+1.5),7.1,10.7);f.pane();f.mull(3.2,.16,0,.25);f.rows([8.5],.1,0,.15)
quad([-37.,yb(-37),7.1],[-37.,yo(-37)+1.5,7.1],[-37.,yo(-37)+1.5,10.7],[-37.,yb(-37),10.7])
f=Face((-36.,yo(-36)),(XE,yo(XE)),7.2,14)
for x in np.arange(-34,XE,2.4):u=(x+36)/123.;f.box(u-.0004,u+.0004,10.7 if x<XM else 7.2,14.2,0,.07)   # швы обшивки
for x0,x1 in((-32,-8),(2,40),(58,64)):f.box((x0+36)/123,(x1+36)/123,12.3,12.45,0,.16);f.box((x0+36)/123,(x1+36)/123,13.5,13.65,0,.16);[f.box((x+36)/123-.001,(x+36)/123+.001,12.4,13.5,0,.12) for x in np.arange(x0,x1+.1,2.)]
prism([XE,xs],lambda x:rnd(x,5.4,zt(x),1.6,2.4)+rnd(x,6.4,zt(x)-1.1,1.6,2.4,1.)[::-1])
f=Face((XE+.05,yo(XE)+1.),(XE+.05,yb(XE)+.2),6.4,zt(XE)-1.1);f.mull(1.1,.14,0,.25);f.rows([9.4,12.6,15.6],.16,0,.2)
quad([82.4,-3,TR+.9],[60,-3,TR+.9],[60,-3,TR],[82.4,-3,TR])
mat()
# ---- кровля Mega-2: заглублённая терраса со световыми фонарями и два полукруглых зенитных окна
TZ=12.6;t=orient(ter);flat(t,TZ);[quad([*b,TZ],[*a,TZ],[*a,TR+.9],[*b,TR+.9]) for a,b in edges(t)];ext(ter.buffer(.5,join_style=2).difference(ter),TR-.05,TR+.9)
def half(cx,y,r,h,up,z0,z1,n=28):
    A=[(cx+r*math.cos(t),y+(1 if up else -1)*h*math.sin(t)) for t in np.linspace(0,np.pi,n+1)];p=orient(Polygon(A));q=p.buffer(-1.);ext(p.difference(q),z0,z1)
    with made(CLEAR):flat(q,z1-.7)
    for k in range(1,n):x=cx-r+2*r*k/n;l=q.intersection(LineString([(x,y-60),(x,y+60)]));l.is_empty or beam([x,l.bounds[1],z1-.62],[x,l.bounds[3],z1-.62],.14)
    beam([cx-r+3,y+(1 if up else -1)*h*.45,z1-.6],[cx+r-3,y+(1 if up else -1)*h*.45,z1-.6],.14)
half(21.7,-36.5,29.7,18.5,True,TZ,TZ+3.4);half(24,-137.5,28,26.4,False,TR,TR+1.7)
for x0,x1,ya,yb in((-6,2.5,-86,-40),(42.5,51,-86,-40),(-6,2.5,-113,-90),(42.5,51,-113,-90)):
    p=box(x0,ya,x1,yb);ext(p,TZ,TZ+1);xm=(x0+x1)/2;mat(CLEAR);quad([x0,yb,TZ+1],[x0,ya,TZ+1],[xm,ya,TZ+3],[xm,yb,TZ+3]);quad([x1,ya,TZ+1],[x1,yb,TZ+1],[xm,yb,TZ+3],[xm,ya,TZ+3]);T([[[x0,ya,TZ+1],[x1,ya,TZ+1],[xm,ya,TZ+3]],[[x1,yb,TZ+1],[x0,yb,TZ+1],[xm,yb,TZ+3]]])
    for y in np.arange(ya+.8,yb,1.5):beam([x0,y,TZ+1.05],[xm,y,TZ+3.05],.12);beam([x1,y,TZ+1.05],[xm,y,TZ+3.05],.12)
    mat()
p=box(14,-107,32,-38);side(p,TZ,TZ+2.4);[quad([32,-107,TZ+2.4],[32,-38,TZ+2.4],[23,-38,TZ+3.8],[23,-107,TZ+3.8]),quad([14,-38,TZ+2.4],[14,-107,TZ+2.4],[23,-107,TZ+3.8],[23,-38,TZ+3.8])];T([[[14,-107,TZ+2.4],[32,-107,TZ+2.4],[23,-107,TZ+3.8]],[[32,-38,TZ+2.4],[14,-38,TZ+2.4],[23,-38,TZ+3.8]]])
for k in range(7):hvac(-13,-46-k*7.4,2.6,6,2.1,90,TZ)
ext(box(53,-112,62,-102),TZ,TZ+3.6);ext(box(-18,-112,-8,-101),TZ,TZ+3.6)
done('w207798752','MEGA Alma-Ata',0,0,also=['w1165307927','w1165307928'])
mat(GRAPHITE)
# ==================== двухуровневый паркинг на углу Розыбакиева и Левитана: одна сплошная плита от корпуса до улицы, снаружи стена из ламелей.
# План — мозаика Esri 2026-12-17, стена, въезд и пандус — снимок с дрона пресс-службы (bes.media, 2026-09-10); места по рядам — оценка
C=(133,190);Z0=gz(*C);X1,YB=162.5,238.;XN,YN=106.5,206.8;gr=lambda x,y:gz(x,y)-Z0
D=lambda x,y:max(-6.6-1.4*max(0,x-105)/57.5-(y-146)/90,gz(x,y)+.34)-Z0   # у корпуса плита выходит на землю
DK=Polygon([(66.6,YN),(66.6,164),(73,161),(86,149.5),(93,144.5),(X1,144.5),(X1,YB),(XN,YB),(XN,YN)])
def drape(g,f,up=True,st=6.):   # поверхность по функции высоты
    x0,y0,x1,y1=g.bounds
    for x in np.arange(x0,x1,st):
        for y in np.arange(y0,y1,st):
            for p in pp(g.intersection(box(x,y,x+st,y+st))):t=cut(p);t=[[[*v[:2],f(*v[:2])] for v in(w if up else w[::-1])] for w in t];T(t)
drape(DK,D,st=3.);drape(DK,lambda x,y:D(x,y)-.6,False)
def cuts(a,b,st):n=max(1,round(math.dist(a,b)/st));return[((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n),(a[0]+(b[0]-a[0])*(k+1)/n,a[1]+(b[1]-a[1])*(k+1)/n)) for k in range(n)]
for a,b in edges(orient(DK)):   # кромка плиты и стена под ней
    for p,q in cuts(a,b,5.8):
        dp,dq=D(*p),D(*q);m=((p[0]+q[0])/2,(p[1]+q[1])/2);street=m[0]>X1-.1 or m[1]>YB-.1;lo=min(gr(*p),gr(*q))-.6
        if not street:
            if m[1]>YN-.1 and not(m[0]>99 and m[0]<XN):   # к двору и к пандусу: ровный парапет
                beam([*p,dp+.45],[*q,dq+.45],.3,1.1)
            if not(m[0]>XN-.1 and 209<m[1]<215.5 or m[0]>99 and m[1]>YN-.1):quad([*p,lo],[*q,lo],[*q,dq],[*p,dp])
            else:quad([*p,dp-.6],[*q,dq-.6],[*q,dq],[*p,dp])
            continue
        z=min(dp,dq);F=Face(p,q,z-1.6,z+1.15);F.box(0,1,z-1.6,z+1.05,-.3,.12);
        with made(TIMBER):F.mull(.62,.34,.12,.42)
        F.box(0,1,z+1.05,z+1.2,-.35,.5);quad(*[F.at(u,v,-.3) for u,v in((1,F.z0),(0,F.z0),(0,F.za),(1,F.za))])
        up=z-2.3;gate=m[1]>YB-.1 and 112<m[0]<130   # широкий въезд под плиту с Левитана
        if up-lo>1.2 and not gate:F=Face(p,q,lo,up);F.box(0,1,lo,up,-.5,-.2);mat(TIMBER);F.mull(.62,.34,-.2,.1);mat(GRAPHITE)
        if not(gate and 113<p[0]<129):ext(rect(*p,.7,.7),lo-.5,z-1.5)
side(box(74,168,X1-8,YN-1).union(box(131,200,X1-8,YB-8)),-13-Z0,D(X1,YB)-.65)   # тёмная глубина нижнего яруса
for x in(114,131):
    for y in(214,220,226,232):ext(rect(x,y,.7,.7),gr(x,y)-.5,D(x,y)-.5)
def isle(x0,y0,x1,y1,h=.3):
    with made(CONCRETE):_isle(x0,y0,x1,y1,h)
def _isle(x0,y0,x1,y1,h):
    r=min(.8,(y1-y0)*.4,(x1-x0)*.4);g=box(x0,y0,x1,y1).buffer(-r).buffer(r,quad_segs=3);f=lambda x,y:D(x,y)+h;drape(g,f,st=8.)
    for a,b in edges(orient(g)):quad([*a,D(*a)-.1],[*b,D(*b)-.1],[*b,f(*b)],[*a,f(*a)])
rng=np.random.default_rng(3);
def line(p,q,w=.1):
    with made(WHITE):beam([*p,D(*p)+.04],[*q,D(*q)+.04],w,.05)
def bays_x(x0,x1,y,fill=.62):   # ряд мест вдоль x, машины стоят поперёк
    n=int((x1-x0)/2.6)
    for k in range(n+1):line((x0+k*2.6,y-2.4),(x0+k*2.6,y+2.4))
    for k in range(n):x=x0+(k+.5)*2.6;rng.random()<fill and car(x,y,90 if rng.random()<.5 else 270,D(x,y)+.04,rng.random()<.3)
def bays_y(y0,y1,x,fill=.62):
    n=int((y1-y0)/2.6)
    for k in range(n+1):line((x-2.4,y0+k*2.6),(x+2.4,y0+k*2.6))
    for k in range(n):y=y0+(k+.5)*2.6;rng.random()<fill and car(x,y,0 if rng.random()<.5 else 180,D(x,y)+.04,rng.random()<.3)
ISL=(160.7,176.2,191.7,207.2,222.7);AX=126.8   # острова между проездами; ось пешеходной дорожки
for yy in ISL:
    for x0,x1 in((108.8,124.6),(129.,144.8)):
        isle(x0-1.2,yy-.55,x1+1.2,yy+.55);[bays_x(x0+.1,x1,yy+s*3.05) for s in(-1,1)]
        for x in np.arange(x0+1.2,x1,3.6):bush(x,yy,D(x,yy)+.28,.5,1.+.4*rng.random())
        e=x0-.2 if x0<120 else x1+.2;bush(e,yy,D(e,yy)+.28,.8,2.6)
for x0,x1 in((108.9,124.6),(129.1,152.6)):bays_x(x0,x1,148.4);isle(x0,144.9,x1,145.8);[bush(x,145.35,D(x,145.4)+.25,.7,2.2+.7*rng.random()) for x in np.arange(x0+1,x1,2.6)]
for x0,x1 in((108.9,124.6),(129.1,152.)):bays_x(x0,x1,232.6)
bays_y(152.5,230,155.2)
for y0,y1 in((151.5,155.),(166.2,170.7),(181.7,186.2),(197.2,201.7),(212.7,217.2),(228.3,229.8)):   # зебра через проезды, между рядами — дорожка
    for y in np.arange(y0,y1,1.):line((AX-1.5,y),(AX+1.5,y),.5)
for k,yy in enumerate(ISL):isle(AX-1.5,yy-5.3,AX+1.5,yy+4.9,.1)
# ряды у корпуса: петля вокруг среднего острова
isle(83.,163,84.,200);[bays_y(163,200,x) for x in(80.4,86.6)];bays_y(169,203,70.2);bays_y(158,203,96.2)
for y in np.arange(165,200,6.):bush(83.5,y,D(83.5,y)+.28,.5,1.2)
for x,y in((83.5,161.6),(83.5,201.4),(96.2,156.4),(96.2,204.6)):isle(x-2.4,y-.9,x+2.4,y+.9);bush(x,y,D(x,y)+.28,.7,2.4)
# зелень по северной кромке и навес над спуском вдоль Розыбакиева
isle(108,235.3,161.8,237.3,.5);[bush(x,236.3,D(x,236.3)+.45,.65,2.2+1.1*rng.random()) for x in np.arange(116,161,2.1)]
isle(158.6,180,161.9,235,.5);[bush(160.2,y,D(160.2,y)+.45,.7,(2.6 if y>220 else 1.)+.5*rng.random()) for y in np.arange(181.5,234,2.4)]
for p,q in cuts((160.3,146),(160.3,178),4.):z=D(*p);ext(box(158.3,p[1],162.2,q[1]),z+2.3,z+2.5,True);[ext(rect(x,p[1]+.2,.18,.18),z,z+2.3) for x in(158.5,162.)];ext(box(158.4,p[1],158.55,q[1]),z,z+1.)
for x,y in((AX+2.6,160.7),(AX+2.6,191.7),(AX+2.6,222.7),(152.4,176.2),(152.4,207.2),(106.6,176.2),(83.5,181)):z=D(x,y);lathe(x,y,[(.4,z),(.4,z+.6),(.13,z+.7),(.09,z+11.8)],8);ext(rect(x,y,2.4,.35),z+11.7,z+11.95,True);ext(rect(x,y,.35,2.4),z+11.7,z+11.95,True)
quad(*[[x,y,z] for x,y,z in((100.6,140.5,gr(100.6,140.5)+.08),(107.4,140.5,gr(107.4,140.5)+.08),(107.4,144.6,D(107.4,144.6)),(100.6,144.6,D(100.6,144.6)))])   # въезд со стороны площади
# ---- пандус: от плиты на север, поворот вдоль Левитана и вниз во двор у куба
R=LineString([(102.8,YN),(102.8,229.5),(102.2,233.2),(100.2,236.4),(96.6,238.4),(80,238.8),(76.4,237.2),(74.2,234.4),(70.4,224.)]).segmentize(3.);LR=R.length
def off(o):   # край полотна: равномерные точки со сдвигом вправо
    c=np.array(R.coords);t=np.gradient(c,axis=0);t/=np.hypot(*t.T)[:,None];return c+np.c_[t[:,1],-t[:,0]]*o
W=3.1;e0,e1=off(W),off(-W);s=np.array([R.project(Point(p)) for p in R.coords])/LR;zs=D(102.8,YN)+(gr(70.4,224)+.1-D(102.8,YN))*s
for k in range(len(s)-1):
    (r0,r1),(l0,l1)=e0[k:k+2],e1[k:k+2];h0,h1=zs[k:k+2];y=R.coords[k][1];open_=209<y<215.5 and s[k]<.3
    quad([*r0,h0],[*r1,h1],[*l1,h1],[*l0,h0]);quad([*l0,h0-.6],[*l1,h1-.6],[*r1,h1-.6],[*r0,h0-.6])
    for a,b,f in((r0,r1,1),(l1,l0,0)):
        ha,hb=(h0,h1) if f else(h1,h0);g=lambda p:min(gr(*p)-.4,min(ha,hb)-.6)
        beam([*a,ha+.4],[*b,hb+.4],.3,1.3)
        za,zb=(ha-.7,hb-.7) if open_ else(g(a),g(b));quad([*a,za],[*b,zb],[*b,hb],[*a,ha])
        if not f and s[k]>.3:   # наружная сторона к улице обшита ламелями
            F=Face(a,b,max(za,zb),min(ha,hb)+.9);mat(TIMBER);F.mull(.62,.34,.1,.32);mat(GRAPHITE)
for r,h in((3.5,.7),(2.5,1.4),(1.5,2.1)):ext(Point(68.2,238.4).buffer(r),gr(68,238)-1,gr(68,238)+h)   # круглые ступенчатые цветники у куба
bush(68.2,238.4,gr(68,238)+2.1,1.3,3.2);[bush(68.2+3*math.cos(t),238.4+3*math.sin(t),gr(68,238)+.7,.35,.7) for t in np.arange(0,6.2,.7)]
for y in np.arange(149,233,3.7):x=164.2+max(0,y-200)*.05;bush(x,y,gr(x,y)-.1,1.+.5*rng.random(),2.2+1.8*rng.random())   # кусты под стеной
x,y=169.2,231.;z=gr(x,y);[ext(rect(x+u,y,.2,.2),z-.4,z+2.4) for u in(-1.4,1.4)];ext(rect(x,y,4.4,.35),z+2.3,z+5.1,True)   # щит на газоне
done('mega-parking','Двухуровневый паркинг MEGA',*C)
mat(TRAVERTINE)
# ==================== площадь у входа: ступенчатый фонтан, белые шатры, стела
C=(127,98);z=lambda x,y:gz(x,y)-gz(*C)
P0=box(122,92.5,131.6,103.5).buffer(1.6).union(Point(121.5,98).buffer(4.6)).union(Point(133,98).buffer(3.6)).union(box(131,94.6,138,101.4).buffer(1))
for k,(o,h) in enumerate(((0,.35),(-.9,.8),(-1.8,1.15))):q=P0.buffer(o);ext(q,-1.2,h)
q=P0.buffer(-2.6);ext(P0.buffer(-1.8).difference(q),1.1,1.55)
with made(TEAL):flat(q,1.3)
for k in range(9):e=k*2*np.pi/9;lathe(125.8+2.6*math.cos(e),98+2.6*math.sin(e),[(.16,1.2),(.1,2.4+.8*(k%2)),(0,2.6+.8*(k%2))],6)
lathe(125.8,98,[(.7,1.2),(.7,1.9),(.2,2.),(.12,5.2),(0,5.6)],12)
mat(WHITE)
for x in(122.4,135.5,146.4,153.2,160):   # шатры летних кафе
    h=z(x,109.5);Q=[(x-3.1,106.4),(x+3.1,106.4),(x+3.1,112.6),(x-3.1,112.6)]
    for k in range(4):lathe(*Q[k],[(.08,h),(.08,h+2.7)],6);a,b=Q[k],Q[(k+1)%4];m0,m1_=(x+(a[0]-x)*.35,109.5+(a[1]-109.5)*.35),(x+(b[0]-x)*.35,109.5+(b[1]-109.5)*.35);quad([*a,h+2.6],[*b,h+2.6],[*m1_,h+3.5],[*m0,h+3.5]);T([[[*m0,h+3.5],[*m1_,h+3.5],[x,109.5,h+5.2]]]);quad([*b,h+2.6],[*a,h+2.6],[*m0,h+3.45],[*m1_,h+3.45]);quad([*a,h+2.3],[*b,h+2.3],[*b,h+2.6],[*a,h+2.6])
mat(METAL)
for x,y in((108,88),(108,108),(143,88),(143,117),(160,88)):h=z(x,y);lathe(x,y,[(.35,h),(.35,h+.5),(.09,h+.6),(.07,h+7)],8);lathe(x,y,[(.05,h+7),(.55,h+7.1),(.35,h+7.5),(0,h+7.6)],10)
for x in np.arange(112,160,9):
    mat(TIMBER)
    for y in(89.5,):h=z(x,y);ext(rect(x,y,2.2,.6),h+.35,h+.5,True);ext(rect(x-.8,y,.15,.5),h,h+.4);ext(rect(x+.8,y,.15,.5),h,h+.4)
done('mega-plaza','Площадь у MEGA, фонтан',*C)
mat(WHITE)
# ==================== колесо обозрения: 60 м, 42 кабины, спаренный обод на фермах, наклонные трубчатые опоры
C=(146,-67);R=26.4;HZ=32.6;hub=np.array([146.,-67.,HZ]);P=lambda r,o,k,n:hub+np.array([r*math.cos(2*np.pi*k/n),o,r*math.sin(2*np.pi*k/n)]);N=42;W=1.35
for o in(-W,W):
    for k in range(N):
        beam(P(R,o,k,N),P(R,o,k+1,N),.34);beam(P(R-2.2,o*.8,k,N),P(R-2.2,o*.8,k+1,N),.18);beam(P(R,o,k,N),P(R-2.2,o*.8,k+(1 if k%2 else -1)*1,N),.12);k%2 or beam(P(R*.62,o*1.2,k,N),P(R*.62,o*1.2,k+2,N),.13)
for k in range(N):beam(P(R,-W,k,N),P(R,W,k,N),.14);beam(P(R,-W,k,N),P(R,W,k+1,N),.09)
for k in range(21):   # спицы-фермы: два пояса сходятся к широкой втулке
    for s in(-1,1):beam(P(2.,s*3.1,k,21),P(R-2.2,s*W*.8,k,21),.24)
    for j in range(1,6):
        t=j/6;r=2+(R-4.2)*t;w=3.1+(W*.8-3.1)*t;beam(P(r,-w,k,21),P(r,w,k,21),.09);r2=2+(R-4.2)*(t+1/6);w2=3.1+(W*.8-3.1)*(t+1/6);beam(P(r,-w,k,21),P(r2,w2,k,21),.08)
def drum(r,y0,y1,n=20):
    A=[(hub[0]+r*math.cos(2*np.pi*k/n),HZ+r*math.sin(2*np.pi*k/n)) for k in range(n)]
    for a,b in loop(A):quad([a[0],y1,a[1]],[b[0],y1,b[1]],[b[0],y0,b[1]],[a[0],y0,a[1]]);T([[[hub[0],y0,HZ],[a[0],y0,a[1]],[b[0],y0,b[1]]],[[hub[0],y1,HZ],[b[0],y1,b[1]],[a[0],y1,a[1]]]])
drum(2.,-70.6,-63.4);drum(2.9,-71.,-70.4);drum(2.9,-63.6,-63.);drum(1.1,-71.8,-62.2)
for k in range(N):   # кабины висят на внешней стороне обода всегда вертикально
    x,_,zc=P(R+1.7,0,k,N);p=rect(x,-67,2.1,2.3);ext(p,zc-1.2,zc-.55,True);ext(p,zc+.75,zc+.98,True);ext(rect(x,-67,1.5,1.7),zc+.98,zc+1.2);glazing(rect(x,-67,1.95,2.15),zc-.55,zc+.75);beam([x,-67,zc+1.1],P(R,0,k,N),.14)
    for u,v in((-1,-1.1),(1,-1.1),(1,1.1),(-1,1.1),(0,-1.1),(0,1.1)):ext(rect(x+u,-67+v,.12,.12),zc-.55,zc+.75)
def tube(a,b,r,n=12):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);s=np.cross(d,[0,1,0]);s/=np.linalg.norm(s);t=np.cross(d,s);q=lambda o,k:o+(s*math.cos(2*np.pi*k/n)+t*math.sin(2*np.pi*k/n))*r
    for k in range(n):quad(q(a,k),q(a,k+1),q(b,k+1),q(b,k))
for s in(-1,1):   # по две опоры с каждой стороны, внутренние решётчатые стойки
    for u in(-1,1):tube([146+u*17.1,-67+s*8.2,.4],[146+u*1.2,-67+s*3.9,HZ-.6],.72);ext(rect(146+u*17.1,-67+s*8.2,2.8,2.8),-1.5,.7)
    for u in(-1,1):
        a,b=np.array([146+u*7,-67+s*7.4,1.]),np.array([146+u*.6,-67+s*3.7,HZ-1.6]);e=np.array([.9*u,0,.1]);beam(a,b,.26);beam(a+e*2,b+e*.4,.26);[beam(a+(b-a)*j/12+e*(2 if j%2 else 0),a+(b-a)*(j+1)/12+e*(0 if j%2 else 2),.1) for j in range(12)]
ext(box(125,-79.5,166.5,-56.5).buffer(1.2),-2.4,.4);ext(box(133,-77,157,-58).buffer(.8),.3,.85)
L=10.3;n=18;A=[(-5.7*math.cos(t),5.4*math.sin(t)) for t in np.linspace(0,np.pi,n+1)]   # белый шатёр посадки
for (y0,h0),(y1,h1) in zip(A[:-1],A[1:]):
    for j in range(12):x=lambda k:144-L+2*L*k/12;q=lambda k:math.sqrt(max(0,1-(abs(2*k/12-1))**5));quad([x(j),-71+y0*q(j),.8+h0*q(j)],[x(j+1),-71+y0*q(j+1),.8+h0*q(j+1)],[x(j+1),-71+y1*q(j+1),.8+h1*q(j+1)],[x(j),-71+y1*q(j),.8+h1*q(j)])
ext(box(121.2,-85.2,126.4,-80.8),-1.5,3.4);ext(box(120.7,-85.7,126.9,-80.3),3.4,3.75,True);rail([(127,-80),(166,-80),(166,-56),(126,-56)],.4,1.1,2.4)
done('mega-wheel','Колесо обозрения',*C)
mat(TRAVERTINE)
# ==================== амфитеатр, сцена и аллея к улице
C=(104,-93);zz=lambda x,y:gz(x,y)-gz(*C);O=(84.4,-94.8);AR=lambda r0,r1,a0,a1:orient(Polygon([(O[0]+r1*math.cos(t),O[1]+r1*math.sin(t)) for t in np.radians(np.linspace(a0,a1,max(3,int(abs(a1-a0)/4)+1)))]+[(O[0]+r0*math.cos(t),O[1]+r0*math.sin(t)) for t in np.radians(np.linspace(a1,a0,max(3,int(abs(a1-a0)/4)+1)))]))
seg_=((-74,-44),(-41,-10),(-7,24),(27,72))
for k,(r,h) in enumerate(((13.4,.45),(15.1,.8),(16.8,1.15),(18.5,1.5))):
    for a0,a1 in seg_:ext(AR(r,r+1.7,a0,a1),-1.6,h)
    with made(TIMBER):[ext(AR(r+.1,r+1.,a0+.6,a1-.6),h+.06,h+.2,True) for a0,a1 in seg_]
for a in(-42.5,-8.5,25.5):   # лестницы с поручнями между секторами
    for k in range(8):ext(AR(12.4+k,20.2,a-1.5,a+1.5),-1.6,.19*(k+1))
    for s in(-1.4,1.4):e=math.radians(a+s);p=lambda r:[O[0]+r*math.cos(e),O[1]+r*math.sin(e)];beam([*p(12.6),1.2],[*p(20),2.5],.08);beam([*p(12.6),0],[*p(12.6),1.2],.08);beam([*p(20),1.4],[*p(20),2.5],.08)
for a0,a1 in((-73,-58),(-56,-40),(-37,-22),(-20,-9),(12,24),(27,40),(43,57),(60,74)):   # каменные вазоны по внешнему кругу
    g=AR(27.6,30.3,a0,a1);i=g.buffer(-.4)
    with made(TERRACOTTA):ext(g.difference(i),-1.8,.95)
    with made(STONE):flat(i,.7)
    m=max(2,int((a1-a0)/4.5))
    for k in range(m):e=math.radians(a0+(k+.5)*(a1-a0)/m);bush(O[0]+28.95*math.cos(e),O[1]+28.95*math.sin(e),.7,.95,1.2)
ext(Polygon([(O[0]+7.2*math.cos(t)+4,O[1]+7.2*math.sin(t)) for t in np.linspace(0,2*np.pi,40)]),-1.,.12)
mat(TIMBER);ext(box(85,-103,92,-85),-1.2,.95);mat(METAL)   # сцена под рамным навесом
for x in(86,92.4):
    for y in(-103,-94,-85):lathe(x,y,[(.16,0),(.16,6.4)],8)
for y in np.linspace(-103,-85,7):beam([85.2,y,6.5],[93.4,y,6.2],.22)
for x in(85.4,89.2,93.2):beam([x,-103.4,6.5],[x,-84.6,6.5],.26)
for k in range(9):   # лучи-растяжки с гирляндами от стены к мачтам
    e=math.radians(-48+k*12);q=(O[0]+22.6*math.cos(e),O[1]+22.6*math.sin(e));lathe(*q,[(.14,-1.4),(.12,5.4)],8);beam([86.5,O[1]+13*math.sin(e),9.2],[*q,5.3],.16)
for y0,xs in((-83.6,np.arange(121,164,7.2)),(-98.4,np.arange(121,164,7.2))):   # аллея с вазонами
    for x in xs:
        h=zz(x,y0);p=box(x,y0-1.2,x+5.8,y0+1.2);
        with made(TERRACOTTA):ext(p.difference(p.buffer(-.35)),h-.6,h+.85)
        with made(STONE):flat(p.buffer(-.35),h+.65)
        [bush(x+u,y0,h+.65,.8,1.3) for u in(1.4,2.9,4.4)]
        mat(TIMBER);ext(box(x+.6,y0+(1.25 if y0<-90 else -1.75),x+5.2,y0+(1.75 if y0<-90 else -1.25)),h+.35,h+.5,True)
mat(METAL)
for x,y in((108,-76),(108,-112),(118,-91)):h=zz(x,y);lathe(x,y,[(.4,h-.4),(.4,h+.6),(.12,h+.7),(.09,h+12)],8);[ext(rect(x+dx,y,.7,.5),h+10.6+q,h+11.1+q,True) for dx in(-.7,.7) for q in(0,.9)]
done('mega-amphi','Амфитеатр MEGA',*C)
mat(TERRACOTTA)
# ==================== южная парковка: ряды туй, машины, стела у перекрёстка
C=(130,-150);zz=lambda x,y:gz(x,y)-gz(*C)
for k,y in enumerate((-111,-127.5,-144.,-160.5,-176.5)):
    for x0,x1 in((106 if k else 116,133),(139.5,165)):
        for x in np.arange(x0+1.2,x1,3.6):z=zz(x,y);bush(x,y,z+.25,.62,2.6+.7*rng.random())
        a=zz(x0,y);b=zz(x1,y);p=[(x0,y-.8),(x1,y-.8),(x1,y+.8),(x0,y+.8)];quad([*p[0],a+.28],[*p[1],b+.28],[*p[2],b+.28],[*p[3],a+.28]);[quad([*p[i],h0-.3],[*p[j],h1-.3],[*p[j],h1+.28],[*p[i],h0+.28]) for i,j,h0,h1 in((0,1,a,b),(2,3,b,a),(1,2,b,b),(3,0,a,a))]
        for s in(-3.3,3.3):
            for x in np.arange(x0+1.3,x1,2.7):
                z=zz(x,y+s);mat(WHITE);beam([x-1.35,y+s-2.3,zz(x-1.35,y+s-2.3)+.05],[x-1.35,y+s+2.3,zz(x-1.35,y+s+2.3)+.05],.1,.05)
                if rng.random()<.5:car(x,y+s,90 if s<0 else 270,z+.04,rng.random()<.3)
for x in(136.2,):
    mat(WHITE)
    for y in np.arange(-184,-104,1.6):z=zz(x,y);beam([x-1.4,y,z+.05],[x+1.4,y,z+.05],.75,.05)
mat(METAL)
for x,y in((136.2,-119),(136.2,-152),(136.2,-184),(100,-135),(100,-168)):z=zz(x,y);lathe(x,y,[(.4,z-.3),(.4,z+.6),(.12,z+.7),(.09,z+10)],8);ext(rect(x,y,2.2,.35),z+9.9,z+10.2,True)
z=zz(166,-96);ext(rect(166,-187,3.6,1.1,0),zz(166,-187)-.5,zz(166,-187)+1);ext(rect(166,-187,3.2,.8),zz(166,-187)+1,zz(166,-187)+11);logo((167.6,-186.6),(164.4,-186.6),-.5,-.1,(1.6,zz(166,-187)+12.8,1.7))
done('mega-south-parking','Южная парковка MEGA',*C,also=['mb707786c28e3'])
mat(CONCRETE)
# ==================== парк за торговым центром: игровая площадка на месте пруда, пергола, горка, карусель
C=(-122,75);zz=lambda x,y:gz(x,y)-gz(*C);px=lambda *c:[(-185+.15*u,115-.15*v) for u,v in c]
B=Polygon(px((335,100),(370,70),(403,82),(405,105),(385,150),(375,200),(400,262),(445,305),(470,355),(455,395),(420,405),(395,378),(350,330),(322,262),(313,190),(320,135))).buffer(1).buffer(-1,quad_segs=6)
ext(B.buffer(.9).difference(B),-2.5,.45);ext(B.buffer(1.6).difference(B.buffer(.9)),-2.5,.2);
mat(GOLD)
for x,y,r in((-132,86,2.6),(-128.5,74,3.2),(-122.5,65,3.4),(-131,96,1.8),(-119,60,2.2)):lathe(x,y,[(r,.1),(r*.8,.28),(r*.45,.42),(0,.46)],16)
mat(SIGN_O)
def slide(x,y,a,z):
    e=math.radians(a);d=np.array([math.cos(e),math.sin(e)]);q=np.array([x,y])
    for u in(-1,1):
        for v in(-1,1):ext(rect(*(q+[u,v]),.16,.16),z-.4,z+3.4)
    ext(rect(x,y,2.3,2.3),z+1.5,z+1.65,True);loft([(x-1.4,y-1.4),(x+1.4,y-1.4),(x+1.4,y+1.4),(x-1.4,y+1.4)],[(x,y)]*4,z+3.4,z+5);p=q+d*1.1;w=q+d*4.8
    for o in(-.35,.35):n=np.array([-d[1],d[0]])*o;beam([*(p+n),z+1.8],[*(w+n),z+.35],.08,.35)
    beam([*p,z+1.6],[*w,z+.2],.7,.06)
slide(-129.5,80.5,-60,.12);slide(-124,69,200,.12);slide(-133,91,80,.12)
mat(METAL)
O=(-108.,77.);z=zz(*O);lathe(*O,[(2.2,z),(2.2,z+.3),(0,z+.32)],20,False);lathe(*O,[(.12,z+.3),(.12,z+1.4)],8)   # карусель с поручнем
for k in range(8):e=k*np.pi/4;p=(O[0]+1.9*math.cos(e),O[1]+1.9*math.sin(e));q=(O[0]+1.9*math.cos(e+np.pi/4),O[1]+1.9*math.sin(e+np.pi/4));beam([*p,z+.3],[*p,z+1.2],.07);beam([*p,z+1.2],[*q,z+1.2],.07);beam([*p,z+1.2],[*O,z+1.3],.05)
O=(-117.,83.);z=zz(*O);top=[*O,z+6];lathe(*O,[(.12,z),(.12,z+6.1)],8)   # канатная пирамида
for k in range(8):
    e=k*np.pi/4;f=e+np.pi/4;r=3.6;P=lambda g,t:[O[0]+r*(1-t)*math.cos(g),O[1]+r*(1-t)*math.sin(g),z+.2+5.7*t];beam(P(e,0),top,.06);[beam(P(e,t),P(f,t),.05) for t in(0,.2,.4,.6,.8)]
mat(TIMBER)
ox,oy=-94.,72.   # веерная пергола
for k in range(9):
    e=math.radians(198+k*7.2);d=np.array([math.cos(e),math.sin(e)]);a,b=np.array([ox,oy])+d*7,np.array([ox,oy])+d*15;h=zz(*a);beam([*a,h+3.1],[*b,h+3.1],.3,.4);[ext(rect(*q,.35,.35,math.degrees(e)),zz(*q)-.4,h+3.) for q in(a+d*.6,b-d*.6)]
for r in(8,10,12,14):
    q=[(ox+r*math.cos(math.radians(t)),oy+r*math.sin(math.radians(t)),zz(ox-10,oy-6)+3.35) for t in range(196,259,6)];[beam(a,b,.14) for a,b in zip(q[:-1],q[1:])]
x,y=-115.7,97.;z=zz(x,y);ext(rect(x,y,4.4,4.4,12),z-.5,z+2.9);loft(*[[tuple(q) for q in np.array(rect(x,y,w,w,12).exterior.coords)[:4]] for w in(5.6,.4)],z+2.9,z+4.9)   # киоск
mat(STONE)
g=Point(-103,38).buffer(1,quad_segs=10);g=affinity.scale(g,8,11);h=zz(-103,38);[ext(affinity.scale(g,1-k*.17,1-k*.17),h-1.5,h+.35+k*.38) for k in range(5)]   # зелёный холм с дорожкой
rail([(-112,22),(-112,54),(-96,56),(-94.5,24)],zz(-103,38),1.2,2.2)
mat(TIMBER)
for x,y,a in((-139,96,75),(-138,78,100),(-128,56,140),(-112,64,40),(-106,90,60),(-120,104,10),(-141,62,95),(-126,44,120)):
    z=zz(x,y);ext(rect(x,y,2.1,.55,a),z+.38,z+.5,True);e=math.radians(a);[ext(rect(x+u*math.cos(e),y+u*math.sin(e),.14,.5,a),z-.2,z+.4) for u in(-.8,.8)];n=(-math.sin(e)*.3,math.cos(e)*.3);ext(rect(x+n[0],y+n[1],2.1,.1,a),z+.55,z+1.,True)
for x,y in((-141,88),(-136,104),(-112,98),(-121,54),(-113,70),(-133,60)):z=zz(x,y);lathe(x,y,[(.12,z-.3),(.07,z+3.8)],8);lathe(x,y,[(.06,z+3.8),(.42,z+3.9),(.3,z+4.2),(0,z+4.3)],10)
done('mega-park','Парк MEGA',*C)
mat()
# ==================== Fitnation: двухэтажный блок, трёхэтажный корпус и стеклянный цилиндр под карнизом
p=fp('w250274802').simplify(.3);c=(148,-8);h=lambda z:z
cyl=Point(158.6,-13.8).buffer(11.4,quad_segs=14);main=box(137.6,-20,163.6,13.4).intersection(p.buffer(.1));low=box(124,-31,137.8,13.4).intersection(p.buffer(.1));low=orient(max(pp(low),key=lambda g:g.area));main=orient(max(pp(main),key=lambda g:g.area))
side(low,-3,7.4);roof(low,6.6,1.3,.4);link=orient(max(pp(p.intersection(box(137,-31,148,-19))),key=lambda g:g.area));side(link,-3,7.4);roof(link,6.6,1.2,.4)
for a,b in edges(low):f=Face(a,b,-3,7.4);mat(TERRACOTTA);f.box(0,1,-3,1.2,0,.25);mat();f.rows([3.4,5.4],.12,0,.1)
bays(*[(163.6,-6),(163.6,13.3)],-3,14.5,3,4.8,[(.45,.4,.75,.4),(.3,.4,.75,.4)]) if 0 else None
for a,b in edges(main):
    L=math.dist(a,b);f=Face(a,b,-3,14.6);wall(a,b,-3,14.6,[box(u-1.1,z,u+1.1,z+1.9) for u in np.arange(4,L-2.5,5.4) for z in(3.,7.2)]+([box(.8,6.2,3.2,13)] if L>12 else []),.4)
    mat(TERRACOTTA);f.box(0,1,-3,1.4,0,.3);mat(TEAL);f.rows([13.2],.5,0,.55);mat();f.rows([5.6,10.4],.1,0,.08)
flat(main,13.8);[ext(g,13.8,14.7) for g in pp(main.difference(main.buffer(-.5,join_style=2)))]
gl=cyl.intersection(p.buffer(1.4));cyl2=orient(max(pp(gl),key=lambda g:g.area));glazed(cyl2,-3,9.6,2.3,4,.14,.2,TEAL);mat(TEAL);cr=cyl2.buffer(1.7);side(cr,9.6,10.9);flat(cr,10.9);flat(cr,9.6,False);side(cyl2.buffer(.9),10.9,11.8);flat(cyl2.buffer(.9),11.8)
mat(CONCRETE);ext(cyl2.buffer(2.6),-3,.6);[ext(rect(169+.55*k,-23+.0*k,1.1*(4-k)+1,8,-38),-3,.5-.15*k) for k in range(4)]
from zone_signs import sign,on
sign(on((164.2,-6),(164.2,13)),'FITNATION',9.5,15.1,2.1,'bold',SIGN_R,center=True);mat()
for x,y in((144,4),(152,4),(158,0),(146,-10)):hvac(x,y,2.6,5,2,0,13.8)
beam([137,3,7.4],[137,3,16.6],.12);ext(box(127,-4,133,2),6.6,8.4)
done('w250274802','Fitnation',*c)
