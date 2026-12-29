"""ЖК Diamond (Kusto Home, ул. Брауна 24/4): 9 этажей, периметр вокруг двора и два корпуса внутри. Контуры — OSM, фасады — рендеры застройщика.
Угловые корпуса: сетка гранёных пилонов на два этажа и тонкая крыша с большим выносом; между ними белая аркада и стеклянные этажи с балконами вразбежку."""
import zonekit;zonekit.footprints('alfarabi-west')
from districts.kits.alfarabi_west import *
mat(PLASTER)   # камень светлый, крыша-козырёк бронзовая: рендеры Kusto Home, дом строится
bush=lambda *a:None   # кусты — в extra/mega.js
I=lambda n:'w15767777'+str(n);C=(281,25);G,FL,N=6.2,3.4,8;HT=G+FL*N;LO=-6.5;Z=[G+FL*k for k in range(N+1)];rng=np.random.default_rng(24)
J=lambda *k:orient(max(pp(U([fp(I(n)).buffer(.25,join_style=2) for n in k]).buffer(-.25,join_style=2).simplify(.6)),key=lambda q:q.area))
def tri(f,u,z0,z1,w,o):   # гранёный пилон: треугольная призма со срезанным ребром
    a=f.a+f.d*(u-w/2);b=f.a+f.d*(u+w/2);c=f.a+f.d*(u-w*.12)+f.n*o;d=f.a+f.d*(u+w*.2)+f.n*o*.8;ext(orient(Polygon([a,b,d,c])),z0,z1)
def grid(a,b,sp=4.1,top=True):
    """угловой корпус: стекло утоплено на 0,9; пилоны через два этажа, пояса, стеклянный верхний этаж"""
    L=math.dist(a,b);f=Face(a,b,LO,HT)
    if L<2.5:f.pane(m=AUTO);return
    n=max(1,round(L/sp));tz=[LO,Z[1],Z[3],Z[5],Z[7]]
    for i in range(4):
        z0,z1=tz[i],tz[i+1]
        for k in range(n+1):
            u=min(max(k*L/n,.6),L-.6)
            if (k+i)%3==1 and 0<k<n:tri(f,u,z0,z1-.4,1.25,.35);f.box((u-.45)/L,(u+.45)/L,z0,z1,-.9,0)
            else:f.box((u-.5)/L,(u+.5)/L,z0,z1,-.9,.12)
        f.box(0,1,z1-.55,z1,-.9,.22)
        zm=(max(z0,0)+G)/2 if i==0 else z0+FL
        if i:f.box(0,1,zm-.38,zm,-.9,-.25)
        else:f.box(0,1,G-.6,G,-.9,-.1)
        for k in range(n):   # стойки окон и ограждения
            u0,u1=k*L/n+.55,(k+1)*L/n-.55
            for t in(.34,.67):q=u0+(u1-u0)*t;f.box((q-.05)/L,(q+.05)/L,z0,z1-.4,-.9,-.72)
            if i:
                for z in(z0,zm):f.box(u0/L,u1/L,z,z+1.,-.35,-.28)
    f.box(0,1,Z[7],Z[7]+1.05,-.12,-.05)   # терраса верхнего этажа
def balc(a,b,z0,n,sp=6.2):
    """стеклянные этажи: перекрытия, тёмные ниши через три пролёта, балконы-ящики вразбежку"""
    L=math.dist(a,b);f=Face(a,b,z0,z0+n*FL);m=max(1,round(L/sp));f.mull(1.55,.09,0,.12)
    for r in range(n+1):f.box(0,1,z0+r*FL-.2,z0+r*FL+.18,0,.3)
    for k in range(m):
        if k%3==2:
            for z in np.arange(z0,z0+n*FL,.55):f.box((k+.42)/m,(k+.58)/m,z,z+.16,0,.42)
            f.box((k+.40)/m,(k+.42)/m,z0,z0+n*FL,0,.55);f.box((k+.58)/m,(k+.6)/m,z0,z0+n*FL,0,.55)
        for r in range(n):
            s=.12*((r*2+k)%3)-.08;u0,u1=(k+.1+s)/m,(k+.74+s)/m
            if (r+k)%4==3 or k%3==2:continue
            u0,u1=max(u0,0),min(u1,1);z=z0+r*FL;f.box(u0,u1,z-.25,z+.12,0,1.75);f.box(u0,u1,z+.12,z+1.08,1.66,1.74);f.box(u0,u0+.07/L,z+.12,z+1.08,.0,1.7);f.box(u1-.07/L,u1,z+.12,z+1.08,0,1.7)
def yard(a,b,sp=3.7):
    """фасад во двор: ровная сетка рам, балкон в каждом третьем пролёте"""
    L=math.dist(a,b);f=Face(a,b,LO,HT)
    if L<2.5:f.pane(m=AUTO);return
    n=max(1,round(L/sp));f.box(0,1,LO,1.,-.9,0)
    for k in range(n+1):u=min(max(k*L/n,.42),L-.42);f.box((u-.42)/L,(u+.42)/L,LO,Z[7],-.9,.05)
    for r in range(N):
        z=Z[r];r<8 and f.box(0,1,z-.45,z+.35,-.9,.05)
        for k in range(n):
            u0,u1=(k*L/n+.4)/L,((k+1)*L/n-.4)/L;um=(u0*.6+u1*.4)
            if r<7:f.box(um-.06/L,um+.06/L,z,z+FL-.4,-.9,-.7)
            if r<7 and (k+(r//2))%3==1:f.box(u0,u1,z-.2,z+.1,0,1.45);f.box(u0,u1,z+.1,z+1.08,1.36,1.44);f.box(u0,u0+.07/L,z+.1,z+1.08,0,1.4);f.box(u1-.07/L,u1,z+.1,z+1.08,0,1.4)
def facet(a,b):
    """внутренние корпуса: ромбический рельеф панелей, между полосами — балконы"""
    L=math.dist(a,b);f=Face(a,b,LO,HT)
    if L<7:yard(a,b);return
    m=max(2,round(L/4.6));w=L/m;f.box(0,1,LO,G-1.6,-.9,0)
    for k in range(m):
        u0,u1=k*w,(k+1)*w
        if k%2==0:
            f.box(u0/L,u1/L,G-1.6,Z[7],-.9,0)
            for r in range(-1,7,2):
                zc=min(G+(r+1)*FL,Z[7]-FL);P=lambda u,z,o:f.at(u/L,z,o);um=(u0+u1)/2;q=[(u0+.1,zc),(um,zc-FL+.1),(u1-.1,zc),(um,zc+FL-.1)]
                if zc-FL<G-1.7:continue
                T([[P(*q[i],.02),P(*q[(i+1)%4],.02),P(um,zc,.62)] for i in range(4)])
        else:
            for r in range(N-1):z=Z[r];f.box(u0/L,u1/L,z-.35,z+.1,-.9,1.2);f.box(u0/L,u1/L,z+.1,z+1.08,1.12,1.2);f.box((um:=(u0+u1)/2)/L-.05/L,um/L+.05/L,z,z+FL-.35,-.9,-.7)
def shell(p,kind):
    glazing(p.buffer(-.9,join_style=2),LO,HT)
    ext(p.difference(p.buffer(-2.4,join_style=2)),Z[7]-.12,Z[7]);glazing(p.buffer(-2.3,join_style=2),Z[7],HT)
    for a,b in edges(p):kind(a,b)
def plate(p,z=HT,o=2.4,h=.42):
    with made(GOLD):ext(p.buffer(o,join_style=2),z,z+h,True)
    q=p.buffer(-1.6,join_style=2);ext(q,z+h,z+h+.35)
def lids(p,k):   # лестничные выходы и агрегаты
    c=p.representative_point();[hvac(c.x+dx,c.y+dy,2.2,4.6,1.7,0,HT+.7) for dx,dy in((-4,-6),(3,6))[:k]];ext(rect(c.x,c.y,4.6,5.4),HT+.7,HT+3.1)
W=J(42,43,49,50);E=J(44,45,46,47,48)
# ---- западная сторона: углы-сетки, посередине аркада
YA,YB=-8.4,42.3;SW=orient(max(pp(W.intersection(box(200,-60,400,YA))),key=lambda q:q.area));NW=orient(max(pp(W.intersection(box(200,YB,400,120))),key=lambda q:q.area));MID=orient(max(pp(W.intersection(box(200,YA,400,YB))),key=lambda q:q.area))
def corner(a,b):
    x,y=(a[0]+b[0])/2,(a[1]+b[1])/2;inner=W.buffer(-1).contains(Point(x,y)) or (E if x<270 else W).buffer(.5).contains(Point(x,y)) and abs(b[0]-a[0])<1;d=np.array(b)-a;n=np.array([d[1],-d[0]])/np.hypot(*d);toC=(C[0]-x)*n[0]+(C[1]-y)*n[1]
    if inner:Face(a,b,LO,HT).pane()
    elif toC>8:yard(a,b)
    else:grid(a,b)
for p in(SW,NW,E):shell(p,corner);plate(p)
x0,y0,x1,y1=MID.bounds;PZ=11.6;i=box(x0+3.4,y0,x1-.9,y1);side(orient(i),LO,HT-1.6);ext(box(x0+.6,y0+.02,x1+1.2,y1-.02),HT-1.6,HT-1.2,True);a,b=(x0+3.4,y1),(x0+3.4,y0);balc(a,b,PZ,6,6.3)
yard((x1,y0),(x1,y1))
a,b=(x0,y1),(x0,y0);L=y1-y0;m=11;w=L/m;H=[]   # белый трёхэтажный цоколь с высокими арками
for k in range(m):
    u=(k+.5)*w;H.append(orient(Polygon([(u-1.25,-1.2),(u+1.25,-1.2),(u+1.25,8.2)]+[(u+1.25*math.cos(t),8.2+1.25*math.sin(t)) for t in np.linspace(0,np.pi,11)[1:-1]]+[(u-1.25,8.2)])))
wall(a,b,LO,PZ,H,.7);side(orient(box(x0+1.,y0+.1,x0+3.4,y1-.1)),LO,PZ-.8);flat(box(x0,y0,x0+3.5,y1),PZ-.02);f=Face(a,b,LO,PZ);f.box(0,1,PZ-.5,PZ+.15,0,.4);f.box(0,1,PZ+.15,PZ+1.05,-.2,-.1);f.box(0,1,3.4,3.7,-.7,-.45)
for k in range(1,m):f.box((k*w-.16)/L,(k*w+.16)/L,1,9.4,0,.22)
for y in np.arange(y0+3,y1,4.6):bush(x0+1.6,y,PZ,.8,1.5)
for x,y in((x0,y0-9),(x0,y1+9)):   # порталы подъездов на два этажа
    for d in(-2.4,2.4):ext(box(x-1.6,y+d-.5,x+.1,y+d+.5),LO,7.4)
    ext(box(x-1.7,y-3,x+.1,y+3),6.6,7.7,True)
for p in(SW,NW):lids(p,1)
for x,y in((317.5,-31.5),(332.5,18),(332.4,45),(337.4,72),(312,76),(262,82)):ext(rect(x,y,4.2,5.2),HT+.6,HT+3.);hvac(x+(4.6 if y in(-31.5,76,82) else 0),y+(6.4 if y not in(-31.5,76,82) else 0),2.2,4.,1.6,0,HT+.7)
# ---- корпуса во дворе
V=J(51,52);glazing(V.buffer(-.9,join_style=2),LO,HT);ext(V.difference(V.buffer(-2.4,join_style=2)),Z[7]-.12,Z[7])
for a,b in edges(V):facet(a,b)
plate(V,HT,1.6);lids(V,2)
# ---- двор: дорожки, площадки, изогнутая пергола, вазоны
zz=lambda x,y:gz(x,y)-gz(*C)
def pad(p,h):
    for q in pp(p):c=q.centroid;P=ccw(q.simplify(.05));Zs=[zz(*v)+h for v in P];cap(P,Zs);[quad([*a,za-.6],[*b,zb-.6],[*b,zb],[*a,za]) for (a,b),(za,zb) in zip(loop(P),loop(Zs))]
for cx in(256,307.5):
    pad(orient(Point(cx,30).buffer(7.4,quad_segs=8)),.16);pad(orient(affinity.scale(Point(cx,5).buffer(1,quad_segs=8),6.4,9)),.16);pad(orient(affinity.scale(Point(cx,52).buffer(1,quad_segs=8),6,7)),.16)
    A=[(cx-5.6+7*math.sin(t*.9)*.35,12+t*7.) for t in np.linspace(0,3.4,12)]   # пергола
    for (a,b) in zip(A[:-1],A[1:]):
        h=zz(*a)+2.9
        for d in(0,2.6):beam([a[0]+d,a[1],h],[b[0]+d,b[1],zz(*b)+2.9],.14,.22)
        for t in(0,.33,.66):q=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);beam([q[0]-.4,q[1],h+.2],[q[0]+3,q[1],h+.2],.09,.16)
    for a in A[::3]:[ext(rect(a[0]+d,a[1],.18,.18),zz(*a)-.3,zz(*a)+2.9) for d in(0,2.6)]
    for x,y,a in((cx+1.5,30,0),(cx-1,4,0),(cx+1,52,0)):
        h=zz(x,y)+.16;lathe(x,y,[(1.5,h),(1.5,h+.25),(0,h+.3)],16);[ext(rect(x+u,y+3.4+v,.16,.16),h,h+2.9) for u in(-.9,.9) for v in(-.9,.9)];ext(rect(x,y+3.4,2.2,2.2),h+1.4,h+1.55,True);loft(ccw(rect(x,y+3.4,2.5,2.5)),[(x,y+3.4)]*4,h+2.9,h+4.2);beam([x+1.1,y+3.4,h+1.5],[x+4,y+3.4,h+.3],.6,.07)
    for y in np.arange(-14,62,5.4):
        for d in(-9.6,9.6):h=zz(cx+d,y);bush(cx+d,y,h,.9,1.4);bush(cx+d,y+1.7,h,.75,1.1)
    for y in(-10,18,42):ext(rect(cx+7,y,.6,2.4),zz(cx+7,y)+.35,zz(cx+7,y)+.5,True);[ext(rect(cx+7,y+v,.5,.15),zz(cx+7,y),zz(cx+7,y)+.4) for v in(-.9,.9)]
done(I(43),'ЖК Diamond',*C,also=[I(k) for k in(42,44,45,46,47,48,49,50,51,52)])
