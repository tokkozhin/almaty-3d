"""Панельные девятиэтажки и общественные здания в 500 м от MEGA. Контуры — OSM, крыши — мозаика Esri, фасады — панорамы Яндекса 2024 года
(mega_panels.sources.json; там же дома, которые остались на общем шаблоне, и почему)."""
import zonekit;zonekit.footprints((-600,-690,580,680))
from districts.kits.alfarabi_west import *
from zone_signs import sign,on
def low(p,C):return min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)-1.2
def lattice9(i,name,n=9,step=3.2,every=4,crown=None,infill=AUTO):
    """девятиэтажка с решётками на лоджиях: два светлых раскоса накрест, под ними глухой экран infill; crown — цвет аттика"""
    p=orient(fp(i).simplify(.5));C=(p.centroid.x,p.centroid.y);H=.9+n*2.95;fl=2.95;b=low(p,C);z=lambda r:.9+r*fl;glazing(p.buffer(-1.1,join_style=2),b,H-.1)
    for a,q in edges(p):
        L=math.dist(a,q);f=Face(a,q,b,H);m=max(1,round(L/step));w=L/m
        with made(STONE):wall(a,q,b,.9)
        if L<20:   # торец: панели со швами
            wall(a,q,.9,H)
            with made(PLASTER):f.rows([z(r)-.05 for r in range(1,n)],.1,0,.03);[f.box(u-.05/L,u+.05/L,.9,H,0,.03) for u in(.33,.66)]
        else:
            G=[k for k in range(m) if k%every in(1,2)];H_=[]
            for k in range(m):
                for r in range(n):H_.append(box(k*w+.12,z(r)+.95,(k+1)*w-.12,z(r+1)-.2) if k in G else box((k+.5)*w-.8,z(r)+.85,(k+.5)*w+.8,z(r)+2.3))
            wall(a,q,.9,H,H_,.3)
            for k in G:
                with made(infill):[f.box((k*w+.1)/L,((k+1)*w-.1)/L,z(r)+.05,z(r)+.95,0,.1) for r in range(n)]
                with made(PLASTER):
                    for u in(k*w,(k+1)*w):f.box((u-.12)/L,(u+.12)/L,.9,H,0,.2)
                    for r in range(n):
                        P=lambda u,h:f.at((k*w+u)/L,h,.12)
                        for u0,u1 in((.15,w-.15),(w-.15,.15)):beam(P(u0,z(r)+.3),P(u1,z(r+1)-.15),.12,.2)
            with made(WHITE):   # переплёты
                for k in range(m):
                    if k not in G:[f.box(((k+.5)*w-.04)/L,((k+.5)*w+.04)/L,z(r)+.85,z(r)+2.3,-.28,-.2) for r in range(n)]
            with made(PLASTER):f.rows([z(r)-.05 for r in range(1,n)],.1,0,.03)
    if crown:
        with made(crown):side(p.buffer(.05,join_style=2),H,H+1.1);flat(p.buffer(.05,join_style=2).difference(p.buffer(-.4,join_style=2)),H+1.1);side(orient(p.buffer(-.4,join_style=2)),H,H+1.1)
        flat(p,H)
    else:roof(p,H-.1,.9,.35)
    boxes(p.buffer(-2),H,int(p.area),4);done(i,name,*C)
lattice9('w51917610','Розыбакиева, 291');lattice9('w51917611','Розыбакиева, 293')
lattice9('w51917852','Девятиэтажка, дом 10',crown=TERRACOTTA,infill=STONE);lattice9('w51917856','Восьмиэтажка, дом 1',8,infill=TERRACOTTA)
def office(p,C,H,n,step,wall_=AUTO,plinth=STONE,w=(.5,.28,.78,.3),blank=lambda a,b:False):
    """невысокий корпус: ряды окон с белыми переплётами, глухие стены по условию blank"""
    p=orient(p);b=low(p,C);z0=.8;fl=(H-z0)/n;glazing(p.buffer(-.7,join_style=2),b,H-.1)
    for a,q in edges(p):
        L=math.dist(a,q);f=Face(a,q,b,H);m=max(1,round(L/step))
        with made(plinth):wall(a,q,b,z0)
        with made(wall_):
            if blank(a,q) or L<3:wall(a,q,z0,H);continue
            bays(a,q,z0,H,n,step,[w])
        with made(WHITE):[f.box((k+.5)/m-.04/L,(k+.5)/m+.04/L,z0+(r+w[1])*fl,z0+(r+w[2])*fl,-.28,-.2) for k in range(m) for r in range(n)]
# ==================== художественная школа: корпуса вокруг двора в травертиновой плитке, глухой зал к Кекилбайулы
g=fp('r445019');p=orient(g.simplify(.6));C=(p.centroid.x,p.centroid.y);hall=lambda a,b:(a[0]+b[0])/2>-266 and abs(a[1]-b[1])>20
office(Polygon(p.exterior),C,11.2,3,3.6,TRAVERTINE,TERRACOTTA,blank=hall);roof(p,11.1,.8,.35)
for r in p.interiors:   # стены двора: окна наружу двора
    c=orient(Polygon(r)).exterior.coords
    for a,q in zip(c[1:],c[:-1]):
        if math.dist(a,q)>3:
            with made(TRAVERTINE):bays(a[:2],q[:2],-1,11.2,3,3.6,[(.5,.35,.8,.3)])
with made(METAL):rail([(-262,592),(-259,648)],11.9,1.3,2.)
done('r445019','Художественная школа',*C)
# ==================== Кекилбайулы, 187: торгово-складской корпус из красного кирпича, ленты окон под карнизом
p=orient(fp('w51917503').simplify(.6));C=(p.centroid.x,p.centroid.y);b=low(p,C);H=11.2
for a,q in edges(p):
    L=math.dist(a,q);m=max(1,round(L/11));w=L/m;f=Face(a,q,b,H)
    with made(CONCRETE):wall(a,q,b,1.4)
    wall(a,q,1.4,H,[box((k+.2)*w,6.6,(k+.8)*w,8.8) for k in range(m)] if L>9 else [],.25)
    with made(METAL):[f.box((k*w+.4)/L,(k*w+.55)/L,1.,H,0,.15) for k in range(m)];[f.box((k+.2+.15*t)/m-.04/L,(k+.2+.15*t)/m+.04/L,6.6,8.8,-.2,-.1) for k in range(m) for t in range(1,4)]
with made(SILVER):belt(p,H-.1,.35,.4)
roof(p,H-.1,.3,.3);done('w51917503','Кекилбайулы, 187',*C)
# ==================== спорткомплекс Champion: стеклянный фасад к Кожабекова, тёмный портал, серые стеновые панели, графитовая кровля
p=orient(fp('w1120792303').simplify(.5));C=(p.centroid.x,p.centroid.y);b=low(p,C);H=11.4
for a,q in edges(p):
    L=math.dist(a,q);f=Face(a,q,b,H)
    if (a[1]+q[1])/2>-180:
        glazing_h=9.2
        with made(CLEAR):wall(a,q,b,glazing_h)
        f.mull(2.1,.1,0,.12);f.rows([2.6,4.8,7.],.1,0,.12)
        with made(SILVER):f.box(0,1,glazing_h,H,-.1,.15)
        with made(BLACK):f.box(.38,.62,3.4,H+1.,.0,1.6);[f.box(u,u+.02,b,3.4,.9,1.5) for u in(.385,.595)]
        with made(TEAL):f.box(.41,.59,4.4,9.4,1.6,1.65)
        sign(on(a,q),'CHAMPION',30,9.7,1.1,'bold',SIGN_W,off=.2,center=True)
    else:
        with made(SILVER):wall(a,q,b,H)
        with made(METAL):f.rows([2.,5.,8.],.08,0,.05);f.mull(6.,.1,0,.05)
with made(GRAPHITE):roof(p,H-.1,.5,.3)
for x,y in((484,-190),(478,-186),(490,-186)):hvac(x,y,2.4,5,1.8,0,H)
done('w1120792303','Спорткомплекс Champion',*C)
# ==================== Дунаевского, 1: кремовый корпус в три этажа, светлая двускатная кровля
p=orient(fp('w253315399').simplify(.6));C=(p.centroid.x,p.centroid.y);H=11.8
office(p,C,H,3,3.4);belt(p,H-.3,.4,.6);x0,y0,x1,y1=p.bounds
def hipped(q,z,h):   # вальмовая крыша над прямоугольником
    x0,y0,x1,y1=q;t=min(x1-x0,y1-y0)/2-.05;e=ccw(box(x0,y0,x1,y1));i=ccw(box(x0+t,y0+t,x1-t,y1-t));s=min(range(4),key=lambda k:math.dist(i[k],e[0]));loft(e,i[s:]+i[:s],z,z+h);flat(box(*q),z,False)
with made(SILVER):hipped((x0-.6,525.4,x1+.6,y1+.6),H+.1,3.4);hipped((-68.8,y0-.6,-54,540),H+.1,2.6)
done('w253315399','Дунаевского, 1',*C)
# ==================== ясли-сад № 113: два этажа, кремовые стены с зелёными простенками, красная кровля
p=orient(fp('w51917607').simplify(.6));C=(p.centroid.x,p.centroid.y);H=7.2;office(p,C,H,2,3.3,w=(.6,.28,.8,.3))
for a,q in edges(p):
    L=math.dist(a,q);m=max(1,round(L/3.3));f=Face(a,q,0,H)
    if L>6:
        with made(ACCENT):[f.box(k/m-.45/L,k/m+.45/L,.8,H-.3,0,.06) for k in range(1,m,2)]
o=orient(p.buffer(.7,join_style=2));ext(o,H-.05,H+.2,True)
for k in range(5):ext(orient(max(pp(o.buffer(-1.05*k,join_style=2)),key=lambda g:g.area)),H+.2+.42*k,H+.62+.42*k)
done('w51917607','Ясли-сад № 113',*C)
