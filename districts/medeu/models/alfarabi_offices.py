"""Аль-Фараби, 12–17: деловые корпуса с лентами синего стекла и скошенными южными фасадами, низкие павильоны между ними, жёлто-синий дом 12; БЦ Venus.
Контуры и высоты — OSM, крыши — снимок Esri, фасады — съёмка с дрона (ролик 4K, 0:19 и 0:40) и панорама Яндекса 2024 (alfarabi_offices.sources.json)."""
import zonekit;zonekit.footprints((5080,2840,5790,3020))
from zonetools import *
def ribbons(p,z0,z1,n,sill=.46,d=.22,mu=2.6,glassy=lambda a,b,L:False,pier=.9,blue=GLASS):
    """светлые пояса и ленты стекла; glassy — грани, которые стеклянные целиком"""
    p=orient(p);fl=(z1-z0)/n
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,z0,z1)
        if glassy(a,b,L):
            f.pane(m=blue);f.mull(1.5 if L>1.6 else L,.09,0,.1)
            with made(METAL):f.rows(np.arange(z0+fl,z1-.2,fl),.16,0,.1)
            continue
        if L<2.4:f.pane(m=AUTO);continue
        with made(blue):quad(f.at(0,z0,-d),f.at(1,z0,-d),f.at(1,z1,-d),f.at(0,z1,-d))
        for k in range(n):f.box(0,1,z0+k*fl,z0+(k+sill)*fl,-d,0)
        f.box(0,1,z1-.3,z1,-d,0);w=pier/L;f.box(0,w,z0,z1,-d,.04);f.box(1-w,1,z0,z1,-d,.04);m=max(1,round(L/mu))
        with made(METAL):[f.box(k/m-.05/L,k/m+.05/L,z0,z1-.3,-d,-d+.1) for k in range(1,m)]
def pent(p,z,h=3.2,k=9):   # надстройка с техникой
    c=p.representative_point();q=orient(p.buffer(-k,join_style=2)) if not p.buffer(-k).is_empty else rect(c.x,c.y,7,6,5);q=max(pp(q),key=lambda s:s.area);ext(q,z,z+h);belt(q,z+h-.3,.35,.3);hvac(c.x+3,c.y-3,2.2,4,1.8,5,z+h)
# ==================== башни 15 и 17: скруглённый угол к проспекту — сплошное синее стекло в светлой раме
def corner(id,name,H,n):
    p=orient(fp(id).simplify(.25));C=mid(p);lo=low(C,p);t=H-1.6;G=5.;curved=lambda a,b,L:.6<L<6.2 and b[1]+a[1]>2*C[1]+6
    with made(STONE):side(p,lo,.5)
    ribbons(p,.5,G,1,.12,glassy=curved);ribbons(p,G,t,n-1,glassy=curved);belt(p,G-.35,.6,.35);belt(p,t-.4,1.,.45);roof(p,t,1.6,.4);pent(p,t,3.4,7);done(id,name,*C)
corner('w51215801','Бизнес-центр, аль-Фараби, 17, северный корпус',46.,14);corner('w51215800','Бизнес-центр, аль-Фараби, 15, северный корпус',46.,14)
# ==================== корпуса 15А и 17А: этажи отступают на юге, поэтому торцы скошены
def slope(id,name,H,n,step=1.25,free=2):
    p=orient(fp(id));C=mid(p);lo=low(C,p);G=4.8;fl=(H-1.4-G)/(n-1);q=ccw(p);k=min(range(4),key=lambda i:q[i][1]+q[(i+1)%4][1]);s=[np.array(q[(k+i)%4]) for i in range(4)]   # s0→s1 — южная сторона
    e1=s[2]-s[1];e1=e1/np.hypot(*e1);e0=s[3]-s[0];e0=e0/np.hypot(*e0)
    plan=lambda r:orient(Polygon([s[0]+e0*max(0,r-free)*step,s[1]+e1*max(0,r-free)*step,s[2],s[3]]))
    with made(STONE):side(p,lo,.4)
    ribbons(p,.4,G,1,.14)
    for r in range(n-1):
        z=G+r*fl;ribbons(plan(r),z,z+fl,1,.46);nx=plan(r+1) if r<n-2 else None
        if nx is not None and nx.area<plan(r).area-1:flat(plan(r).difference(nx),z+fl)
    top=plan(n-2);t=G+(n-1)*fl;belt(top,t-.3,.8,.4);roof(top,t,1.4,.4);pent(top,t,3.6,8)
    b,c=s[3],s[0];f=Face(b,c,G,t);u0,u1=.06,.2   # стеклянная вертикаль на западном торце
    with made(GLASS):f.box(u0,u1,G,t,-.1,.35)
    with made(METAL):[f.box(u0,u1,G+r*fl,G+r*fl+.18,.3,.42) for r in range(n)]
    done(id,name,*C)
slope('w51215803','Бизнес-центр, аль-Фараби, 17А',40.,12);slope('w51215798','Бизнес-центр, аль-Фараби, 15А',40.,12)
# ==================== павильоны между корпусами: светлые панели, широкие витражи, белая кровля
for id,no in(('w1320415752','западный'),('w1320415753','восточный'),('w1320415754','южный')):
    p=orient(fp(id).simplify(.2));C=mid(p);lo=low(C,p);H=12.4;side(p,lo,.4)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,.4,H)
        if L<3:f.pane(m=AUTO);continue
        with made(SHOP):quad(f.at(0,.4,-.3),f.at(1,.4,-.3),f.at(1,4.2,-.3),f.at(0,4.2,-.3))
        with made(GLASS):quad(f.at(0,4.2,-.3),f.at(1,4.2,-.3),f.at(1,H,-.3),f.at(0,H,-.3))
        f.box(0,1,4.,5.,-.3,.1);f.box(0,1,8.3,9.,-.3,0);f.box(0,1,H-1.3,H,-.3,.1);m=max(1,round(L/4.4));[f.box(max(0,k/m-.35/L),min(1,k/m+.35/L),.4,H,-.3,.05) for k in range(m+1)]
        with made(METAL):[f.box((k+.5)/m-.05/L,(k+.5)/m+.05/L,.4,H-1.3,-.3,-.2) for k in range(m)]
    roof(p,H,.8,.35);rail(ccw(p.buffer(-.5,join_style=2)),H+.8,.5,2.4,True);vents(p,H,3,int(id[-1]),5);done(id,f'Павильон, аль-Фараби, 15/1, {no}',*C)
# ==================== дом 12: жёлтые и синие вертикальные полосы
p=orient(fp('w51215797').simplify(.3));C=mid(p);lo=low(C,p);H=40.;side(p,lo,.8);n=12;fl=(H-1.2-.8)/n
for j,(a,b) in enumerate(edges(p)):
    L=math.dist(a,b)
    with made(ACCENT if L<8.2 else AUTO):wall(a,b,.8,H-1.2,[box((k+.27)*L/max(1,round(L/3.4)),.8+r*fl+.95,(k+.73)*L/max(1,round(L/3.4)),.8+r*fl+2.5) for k in range(max(1,round(L/3.4))) for r in range(n)] if L>2.4 else [],.3)
    if L>12:
        f=Face(a,b,.8,H)
        with made(ACCENT):[f.box(.42,.58,.8+r*fl+.1,.8+r*fl+1.1,0,1.1) for r in range(1,n)]
belt(p,H-1.5,.5,.45);roof(p,H-1.2,1.2,.4);lifts([p],H-1.2);done('w51215797','Жилой дом, Самал-2, 12',*C)
# ==================== БЦ Venus: белые рамы, витражи во всю высоту, жёлтые и рыжие вставки, белая кровля уступами
p=orient(fp('r20035019').simplify(.3));C=mid(p);lo=low(C,p);H=12.6;i=0
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,lo,H)
    if L<3:
        with made(WHITE):f.pane(m=WHITE)
        continue
    i+=1;f.pane(-.35,m=GLASS)
    with made(WHITE):f.box(0,1,H-1.5,H,-.35,.25);f.box(0,1,4.1,4.7,-.35,.05);f.box(0,.7/L,lo,H,-.35,.25);f.box(1-.7/L,1,lo,H,-.35,.25)
    f.mull(1.6,.08,-.35,-.22);f.rows((1.2,7.4,8.2),.08,-.35,-.25)
    if L>11:
        with made(ACCENT if i%2 else SIGN_O):f.box(.04,min(.3,.04+2.6/L),lo,H-1.5,-.3,.3)
with made(WHITE):flat(p,H);ext(p.difference(p.buffer(-.45,join_style=2)),H-.05,H+.9)
for x,y in((5712.,2989.),(5748.,2966.)):
    q=rect(x,y,9,7,-15)
    with made(WHITE):ext(q,H,H+2.6)
    hvac(x+8,y-4,2,4,1.7,-15,H)
done('r20035019','Бизнес-центр Venus',*C)
