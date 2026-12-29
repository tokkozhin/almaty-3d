"""Достык, 160–162: шесть башен с ротондами против Dostyk Plaza и стеклянный магазин между ними.
Контуры и высоты — OSM, крыши — снимок Esri, фасады — панорамы Яндекса 2024 (dostyk_162.sources.json)."""
import zonekit;zonekit.footprints((5400,3530,5620,3670))
from districts.kits.bays import *
BASE,H,N=10.6,61.,16   # три нижних этажа магазинов, верх стены, жилых этажей
def tower(ids,no):
    core=fp(ids[0]);U=shapely.union_all([fp(i).buffer(.4,join_style=2) for i in ids]).buffer(-.4,join_style=2).minimum_rotated_rectangle
    c=np.array(U.exterior.coords);e=c[1]-c[0];s=c[2]-c[1];a=math.degrees(math.atan2(e[1],e[0]))%90;a=a-90 if a>45 else a;C=mid(U);F=Fr(C,a)
    lu,lv=(np.hypot(*e),np.hypot(*s)) if abs((math.degrees(math.atan2(e[1],e[0]))-a+45)%180-45)<5 else (np.hypot(*s),np.hypot(*e));u,v=lu/2-.8,lv/2-.8
    def plan(k,q=0):x,y=u-q,v-q;return orient(Polygon([F(*t) for t in((-x+k,-y),(x-k,-y),(x,-y+k),(x,y-k),(x-k,y),(-x+k,y),(-x,y-k),(-x,-y+k))]))
    lo=low(C,plan(.1));fl=(H-BASE)/N;mids=BASE+5*fl
    # нижние этажи: тёмный камень, витрины, светлые ленты галерей
    b=plan(.2,-.3);shops(b,lo,3.4,4.2);zs=(3.4,7.)
    for z0,z1 in((4.1,7.),(7.7,BASE)):
        g=plan(.2,.5)
        for p,q in edges(g):
            L=math.dist(p,q)
            if L>2:facade(p,q,z0,z1,1,'c1.2 F c2 F c1.2',STONE,GLASS,PLASTER)
            else:
                with made(STONE):wall(p,q,z0,z1)
    for z in(3.4,7.,BASE-.1):
        q=plan(.2,-1.1 if z<BASE-1 else -.35)
        with made(PLASTER):ext(q,z,z+.75,True)
        if z<BASE-1:rail(ccw(q.buffer(-.12,join_style=2).exterior.coords[:-1]),z+.75,.55,2.6,True)
    # пять этажей с каменными углами, выше углы срезаны бирюзовым стеклом
    for z0,z1,n,k in((BASE+.65,mids,5,.05),(mids,H,N-5,2.7)):
        g=plan(k)
        for p,q in edges(g):
            L=math.dist(p,q)
            if L<1:wall(p,q,z0,z1)
            elif L<5:facade(p,q,z0,z1,n,'d' if k>1 else 'F',ACCENT,TEAL,PLASTER)
            else:facade(p,q,z0,z1,n,('c.9 w2.6 ' if k<1 else '')+'w w C4.6 w w'+(' w2.6 c.9' if k<1 else ''),AUTO,TEAL,PLASTER,(1.55,1.35))
        if k<1:flat(g.difference(plan(2.7)),z1)
    g=plan(2.7);belt(g,H-.4,.5,.4);roof(g,H,1.3,.4)
    # надстройка: ступени, круглый барабан и купол
    r=orient(core.convex_hull.simplify(.3));r=affinity.translate(r,C[0]-r.centroid.x,C[1]-r.centroid.y);pc=affinity.scale(r,.95,.95);windows(orient(pc),H,H+4.2,1,3.4,.4);belt(pc,H+3.9,.45,.45);flat(pc,H+4.2)
    q=affinity.scale(r,.62,.62);ext(q,H+4.2,H+5.6);belt(q,H+5.2,.4,.3)
    for x,y in list(pc.exterior.coords)[:-1]:lathe(x*.92+C[0]*.08,y*.92+C[1]*.08,[(.45,H+4.2),(.45,H+5.2),(0,H+5.7)],8,False)
    with made(CONCRETE):lathe(*C,[(3.1,H+5.6),(3.1,H+7.2),(3.35,H+7.3),(3.35,H+7.6)],20,False)
    with made(SILVER):lathe(*C,[(3.1,H+7.6),(2.95,H+8.5),(2.4,H+9.5),(1.4,H+10.2),(0,H+10.5)],20)
    for t,w in((-.32,3),(.34,2.4)):x,y=F(u*t*2,v*t);hvac(x,y,w,3.6,1.7,a,H)
    done(ids[0],f'Достык, 162, башня {no}',*C,also=ids[1:])
for no,k in enumerate((188,193,183,198,203,208),1):tower([f'p{j}' for j in range(k,k+5)],no)
# магазин между первой и второй башнями: бирюзовый витраж, красный портал
p=orient(fp('w1460019380').simplify(.3));C=mid(p);lo=low(C,p);H2=11.4
for a,b in edges(p):
    L=math.dist(a,b)
    if L<2:wall(a,b,lo,H2);continue
    facade(a,b,3.9,H2,2,'c.4 F c.4',STONE,TEAL,PLASTER);f=Face(a,b,lo,3.9)
    with made(SHOP):f.pane(m=SHOP)
    m=max(2,round(L/5))
    with made(STONE):[f.box(max(0,k/m-.35/L),min(1,k/m+.35/L),lo,3.9,0,.35) for k in range(m+1)]
W=min(edges(p),key=lambda e:(e[0][0]+e[1][0])+(0 if math.dist(*e)>6 else 1e5));f=Face(*W,lo,H2);L=f.L
with made(SIGN_R):f.box(.03,.97,3.7,5.2,0,1.6);[f.box(u-.4/L,u+.4/L,lo,3.7,1.,1.6) for u in(.05,.33,.67,.95)]
roof(p,H2,.8,.35);vents(p,H2,2,4,15);done('w1460019380','Магазин на Достыке, 160',*C)
