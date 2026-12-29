"""Дома у перекрёстка Достык — Абая: Достык 85 (ракушечник, «Дом социальных услуг») и корпус КИМЭП, Абая 2. Стеклянные павильоны площади Абая.
Контуры — OSM, фасады — панорамы Яндекса 2024 (dostyk.sources.json)."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
def sheet(f,u0,u1,z0,z1,o,m):
    with made(m):quad(f.at(u0,z0,o),f.at(u1,z0,o),f.at(u1,z1,o),f.at(u0,z1,o))
# ==================== Достык 85: частые узкие простенки, над тремя этажами тёмная лента, выше выступающий глухой ярус
p=orient(fp('w1420967930').simplify(.6));C=mid(p);lo=low(C,p);Z=[(1.,2.9),(4.3,6.9),(7.7,10.3)];HB=11.2;HT=13.;H=17.8
glazing(orient(p.buffer(-.55,join_style=2)),lo,HB);glazing(orient(p.buffer(-1.6,join_style=2)),HB,HT)
for a,b in edges(p):
    f=Face(a,b,lo,H);L=f.L
    if L<3:wall(a,b,lo,HB);wall(a,b,HT,H);continue
    m=max(2,round(L/1.85));st=L/m
    wall(a,b,lo,HB,[box((k+.27)*st,z0,(k+.73)*st,z1) for k in range(m) for z0,z1 in Z],.5)
    for k in range(m+1):   # простенки шире книзу
        u=min(max(k/m,.3/L),1-.3/L);f.box(u-.28/L,u+.28/L,.6,HB,0,.22)
    f.box(0,1,HB-.25,HB+.05,0,.45)
    wall(a,b,HT,H,[box((k+.27)*st,HT+2.2,(k+.73)*st,HT+3.9) for k in range(m)],.5)
    for k in range(m+1):u=min(max(k/m,.2/L),1-.2/L);f.box(u-.2/L,u+.2/L,HT+1.9,H-.2,0,.3)
    with made(METAL):f.box(0,1,HT-.75,HT-.65,-1.2,-1.1)
with made(STONE):side(orient(p.buffer(.12,join_style=2)),lo,.5);flat(orient(p.buffer(.12,join_style=2).difference(p)),.5)
glazing(orient(p.buffer(-.55,join_style=2)),HT,H-.2);flat(orient(p),HT,False);flat(p,HB);roof(p,H,.7,.35)
f=max((Face(a,b,lo,H) for a,b in edges(p)),key=lambda f:f.L*(f.n[0]>.8));L=f.L   # вход со ступенями и пандусом
y0=4704;u=(f.a[1]-y0)/(f.a[1]-f.b[1]) if abs(f.a[1]-f.b[1])>1 else .5
with made(CONCRETE):
    for k in range(6):f.box(u-(3+k*.05)/L,u+3/L,lo,.6-k*.16,0,2+k*.4)
    f.box(u-2.6/L,u+2.6/L,3.5,3.75,0,2.4)
sheet(f,u-1.9/L,u+1.9/L,.6,3.3,.26,SHOP)
with made(BLACK):[f.box(u+e/L-.05/L,u+e/L+.05/L,.6,3.3,.2,.36) for e in(-1.9,-.6,.6,1.9)]
c=p.centroid
for k in(-34,-12,9,30):hvac(c.x-.1*k,c.y+k,3,5,1.6,-5,H)
done('w1420967930','Достык 85, «Дом социальных услуг»',*C)
# ==================== КИМЭП, Абая 2: белые пилястры, верхний ряд окон арочный, зелёный цоколь, на углу лоджия с аркой
p=orient(fp('w1459001135').simplify(.6));C=mid(p);lo=low(C,p);H=17.;B=2.6
glazing(orient(p.buffer(-.5,join_style=2)),lo,H-.4);V=[(3.3,5.3),(6.9,9.1),(10.,12.2)]
with made(ACCENT):side(orient(p.buffer(.15,join_style=2)),lo,B);flat(orient(p.buffer(.15,join_style=2).difference(p)),B)
corner=min(edges(p),key=lambda e:math.dist(e[0],(5247,4571)))
for a,b in edges(p):
    f=Face(a,b,lo,H);L=f.L
    if L<4.5:wall(a,b,lo,H);continue
    m=max(1,round(L/3.4));st=L/m;holes=[]
    near=[k for k in range(m) if math.dist(f.at((k+.5)/m,0)[:2],(5246.7,4570.6))<3.4 and L>20]
    for k in range(m):
        x=(k+.5)*st
        if k in near:holes+=[arch(x,7.3,2.4,8.2,0.),box(x-1.2,3.2,x+1.2,5.8)];continue
        holes+=[box(x-.62,z0,x+.62,z1) for z0,z1 in V]+[arch(x,12.9,1.24,2.3,0.)]
    wall(a,b,lo,H,holes,.42)
    with made(WHITE):
        for k in range(m+1):u=min(max(k/m,.45/L),1-.45/L);f.box(u-.42/L,u+.42/L,6.4,15.6,0,.3)
        for z,h,o in((6.,.4,.35),(15.6,.45,.4),(H-.4,.4,.8)):f.box(0,1,z,z+h,0,o)
    with made(ACCENT):
        for k in range(m+1):u=min(max(k/m,.45/L),1-.45/L);f.box(u-.44/L,u+.44/L,14.6,15.2,.02,.34)
    r=np.random.default_rng(int(L*10))
    with made(METAL):   # наружные блоки кондиционеров
        for k in range(m):
            for z in(5.2,8.9,12.):
                if k not in near and r.random()<.3:f.box((k+.93)/m-.42/L,(k+.93)/m+.42/L,z,z+.6,.3,.65)
eave=orient(p.buffer(.8,join_style=2));sk=orient(p.buffer(-2.6,join_style=2))
ext(eave,H-.05,H+.2,True)
e0=orient(p.buffer(.5,join_style=2))
for k in range(3):   # скатная металлическая кровля ступенями сечений
    q0,q1=[pp(p.buffer(d,join_style=2)) for d in(.5-k*1.6,.5-(k+1)*1.6)]
    for a,b in[e for h in q0 for e in edges(orient(h))]:
        if math.dist(a,b)<1:continue
        g=[min((v[:2] for h in q1 for v in h.exterior.coords),key=lambda v:math.dist(v,t)) for t in(a,b)];quad([*a,H+.2+k*.75],[*b,H+.2+k*.75],[*g[1],H+.95+k*.75],[*g[0],H+.95+k*.75])
flat(p.buffer(-4.3,join_style=2),H+2.45)
rail(ccw(e0),H+.2,.9,2.4,True)
for a,b in edges(p):
    L=math.dist(a,b)
    for k in range(1,int(L/9)):x,y=A2(a)+(A2(b)-A2(a))*k*9/L-Face(a,b,0,1).n*1.2;ext(rect(x,y,.9,1.2,-5),H,H+1.9)
done('w1459001135','Университет КИМЭП, Абая 2',*C)
# ==================== стеклянные павильоны с двускатной крышей на площади Абая
for i in sorted(k for k in FP if 12<fp(k).area<60 and any(math.dist(fp(k).centroid.coords[0],v)<7 for v in((5345.8,4574),(5389,4574)))):
    q=ccw(fp(i).minimum_rotated_rectangle);C=mid(fp(i))
    if math.dist(q[0],q[1])<math.dist(q[1],q[2]):q=q[1:]+q[:1]
    p=orient(Polygon(q));lo=low(C,p);glazed(p,lo,2.7,1.3,2,.09,.08);a,b,c,d=map(A2,q);m,n=(a+d)/2,(b+c)/2;P=lambda v,z:[v[0],v[1],z]
    with made(CLEAR):quad(P(a,2.7),P(b,2.7),P(n,4.1),P(m,4.1));quad(P(c,2.7),P(d,2.7),P(m,4.1),P(n,4.1));T([[P(b,2.7),P(c,2.7),P(n,4.1)],[P(d,2.7),P(a,2.7),P(m,4.1)]])
    with made(WHITE):
        beam(P(m,4.12),P(n,4.12),.14)
        for t in np.linspace(0,1,5):[beam(P(s+(e-s)*t,2.72),P(m+(n-m)*t,4.12),.09) for s,e in((a,b),(d,c))]
        belt(p,2.6,.16,.08)
    done(i,'Павильон на площади Абая',*C)
