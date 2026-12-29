"""Школы, университет и дома вдоль Розыбакиева рядом с MEGA. Контуры — OSM, крыши — мозаика Esri 17.12.2026, фасады — панорамы Яндекса 2024 года
(mega_quarter.sources.json). Стены без материала берут цвет дома из walls.json."""
import zonekit;zonekit.footprints((-60,-520,560,600))
from districts.kits.alfarabi_west import *
from zone_signs import sign,on
def low(p,C):return min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)-1.2
def part(p,*b):return orient(max(pp(p.intersection(box(*b))),key=lambda g:g.area).simplify(.3))
def gable(p,z,h,along=None,o=.7,m=METAL,end=AUTO):
    """двускатная крыша над прямоугольной частью: along — 'x' или 'y', направление конька"""
    x0,y0,x1,y1=p.bounds;along=along or('x' if x1-x0>y1-y0 else 'y')
    F=(lambda u,v,q:[u,v,q]) if along=='x' else (lambda u,v,q:[-v,u,q])
    u0,u1,v0,v1=(x0,x1,y0,y1) if along=='x' else (y0,y1,-x1,-x0);c=(v0+v1)/2;k=h/(c-v0)
    with made(m):
        for s in(0,.18):
            A=[F(u0-o,v0-o,z-o*k+s),F(u1+o,v0-o,z-o*k+s),F(u1+o,c,z+h+s),F(u0-o,c,z+h+s)];B=[F(u1+o,v1+o,z-o*k+s),F(u0-o,v1+o,z-o*k+s),F(u0-o,c,z+h+s),F(u1+o,c,z+h+s)]
            for q in(A,B):quad(*(q if s else q[::-1]))
    with made(end):T([[F(u1,v0,z),F(u1,v1,z),F(u1,c,z+h)],[F(u0,v1,z),F(u0,v0,z),F(u0,c,z+h)]])
def floors(p,C,H,n,step=3.4,w=(.62,.28,.82,.3),wall_=AUTO,plinth=TERRACOTTA,deco=None,skip=2.4):
    """корпус в n этажей от цоколя до H: окна с рамами, цоколь; deco(f,L,m,z0,fl) — своё на стене"""
    b=low(p,C);z0=.7;fl=(H-z0)/n;glazing(p.buffer(-.7,join_style=2),b,H-.1)
    for a,q in edges(p):
        L=math.dist(a,q);m=max(1,round(L/step));f=Face(a,q,b,H)
        with made(plinth):wall(a,q,b,z0)
        with made(wall_):bays(a,q,z0,H,n,step,[w],skip)
        if L<skip:continue
        with made(WHITE):   # белые переплёты
            for k in range(m):
                for r in range(n):
                    z=z0+r*fl;u=(k+.5)/m;h=w[0]/2/m;f.box(u-.045/L,u+.045/L,z+w[1]*fl,z+w[2]*fl,-w[3],-w[3]+.08);f.box(u-h,u+h,z+w[1]*fl-.08,z+w[1]*fl,-.05,.1)
        if deco:deco(f,L,m,z0,fl)
def stripes(every,w,o=.18,mt=TERRACOTTA):   # вертикальные цветные полосы на простенках
    def go(f,L,m,z0,fl):
        with made(mt):
            for k in range(0,m+1,every):u=min(max(k/m,w/2/L),1-w/2/L);f.box(u-w/2/L,u+w/2/L,z0,f.za,0,o)
    return go
# ==================== гимназия № 38 им. Ломоносова: жёлтые стены, оранжевые полосы, фронтон над входом с Левитана, спортзал с витражом к Розыбакиева
p=fp('w196855110');C=mid=(p.centroid.x,p.centroid.y);OR=stripes(3,.9)
south=part(p,200,260,360,286.5);floors(south,C,10.6,3,3.3,deco=OR);roof(south,10.5,.5,.3)
g=Polygon([(286,263),(308,261.6),(308.6,276),(287,277)]);g=orient(g);floors(g,C,11.4,3,3.6,deco=stripes(2,1.));gable(orient(box(285.6,262,308.8,277)),11.4,2.6,'y',1.,GRAPHITE,TRAVERTINE)
a,b=(286,262.9),(308,261.5);f=Face(a,b,.7,11.4);f.box(.34,.66,4.4,10.6,0,.35)
with made(GLASS):f.box(.35,.65,4.5,10.5,.35,.4)
with made(WHITE):[f.box(.35+.3*k/4-.004,.35+.3*k/4+.004,4.5,10.5,.4,.5) for k in range(5)];[f.box(.35,.65,z,z+.12,.4,.5) for z in(4.5,6.5,8.5,10.4)]
with made(TRAVERTINE):f.box(.18,.98,3.7,4.6,0,2.6);[f.box(u,u+.03,-1.2,3.7,2.,2.5) for u in(.19,.42,.72,.94)]
sign(on(a,b),'ГИМНАЗИЯ № 38',12.5,3.95,.45,'bold',GRAPHITE,off=2.65,center=True)
west=part(p,200,286.4,266,316);b0=low(west,C);floors(west,C,9.2,2,4.,deco=stripes(99,1.));roof(west,9.1,.9,.4)
for q in edges(west):   # витраж спортзала на всю западную стену
    if abs(q[0][0]-q[1][0])<2.5 and q[0][0]<233 and math.dist(*q)>8:
        f=Face(*q,1.2,7.4);f.pane(.25);f.mull(1.9,.14,.25,.4);f.rows([3.2,5.2],.12,.25,.4)
tower=orient(box(224.6,272.6,233,288.6));floors(tower,C,12.6,3,4.,deco=stripes(1,1.1));roof(tower,12.5,.8,.4)   # угловой объём с наклонным парапетом
with made(TRAVERTINE):f=Face((224.6,288.6),(224.6,272.6),12.6,13.4,14.8);f.pane(.05,m=TRAVERTINE)
for q,H,al in((box(280,278,304,322),7.6,'y'),(box(303.4,299.6,341,318.4),7.6,'x'),(box(324.4,284,356,300.4),7.6,'x'),(box(339,300,356.4,335.4),7.6,'y'),(box(306.8,318,325.4,336.4),7.6,'y'),(box(249,319.4,297.4,344),7.6,'x')):
    q=part(p.buffer(.05),*q.bounds);floors(q,C,H,2,3.6);gable(orient(box(*q.bounds)),H,2.2,al,.5,SILVER)
done('w196855110','Гимназия № 38',*C)
# ==================== школа 1980-х на Серкебаева 311: панельные корпуса в три этажа, двускатные крыши с рыжими торцами
p=fp('r7382774');C=(p.centroid.x,p.centroid.y)
for q,H,al in((box(437,-11,466,86),10.4,'y'),(box(488.4,-17,518,95),10.4,'y'),(box(464,52.6,490,74),7.4,'x'),(box(464,6,490,25),7.4,'x')):
    q=part(p.buffer(.05),*q.bounds);floors(q,C,H,3 if H>9 else 2,3.1,(.7,.3,.8,.25),plinth=STONE)
    with made(GRAPHITE):[belt(q,.7+r*(H-.7)/(3 if H>9 else 2)-.05,.09,.03) for r in range(1,3 if H>9 else 2)]
    if H>9:
        x0,y0,x1,y1=q.bounds   # широкие корпуса: конёк по середине узкой части
        flat(q,H);w=min(x1-x0,17.);gable(orient(box((x0+x1)/2-w/2-4.5,y0,(x0+x1)/2+w/2+4.5,y1)),H,3.,'y',.6,SILVER,TERRACOTTA)
    else:roof(q,H-.1,.5,.3)
with made(METAL):   # железная лестница к боковому входу с Могилевского
    for k in range(12):ext(box(495+.45*k,94.6,495.4+.45*k,96),.25*k-.3,.25*k-.2)
rail([(495,96),(500.4,96)],2.6,1.1,1.2)
done('r7382774','Школа на Серкебаева, 311',*C)
# ==================== новая школа между Левитана и Могилевского: три корпуса с переходами, четыре этажа. Сетка окон — панорама 2024 (стройка), отделка — оценка по снимку
p=fp('w1431695234').simplify(.4);C=(p.centroid.x,p.centroid.y)
def fins(f,L,m,z0,fl):
    with made(GRAPHITE):[f.box(k/m+.33/m,k/m+.67/m,z0+(r+1)*fl-.5,z0+(r+1)*fl-.12,0,.08) for k in range(m) for r in range(3)]
for q,H,n in((box(239,123,260,203),14.4,4),(box(282.6,122,316,205),14.4,4),(box(334,123,359,205),14.4,4),(box(259,183,277.5,203),8.,2),(box(323,182.6,335,204),8.,2),(box(258,148.4,284,159.6),7.6,2),(box(313,148.4,336,159.6),7.6,2)):
    q=part(p.buffer(.02),*q.bounds);floors(q,C,H,n,3.6,(.66,.22,.84,.35),wall_=PLASTER,plinth=GRAPHITE,deco=fins if n==4 else None)
    with made(GRAPHITE):flat(q,H-.1)
    with made(PLASTER):ext(q.difference(q.buffer(-.35,join_style=2)),H-.15,H+.8)
    if n==4:
        x0,y0,x1,y1=q.bounds;x=(x0+x1)/2
        ext(rect(x,y0+14,6,5),H,H+2.8);hvac(x,y0+24,2.4,5,1.8,0,H);hvac(x,y1-8,2.4,5,1.8,0,H)
with made(CLEAR):flat(box(291,166,306,186),14.6)   # световой фонарь среднего корпуса
belt(orient(box(291,166,306,186)),14.4,.5,.3)
done('w1431695234','Школа на Левитана',*C)
# ==================== AlmaU: бежевый корпус, синее остекление лентами, наклонный верхний этаж
p=fp('w196855080').simplify(.5);C=(p.centroid.x,p.centroid.y);b=low(p,C);H=15.2;fl=3.6
glazing(p.buffer(-.4,join_style=2),b,11.6,CLEAR)
for a,q in edges(p):
    L=math.dist(a,q);f=Face(a,q,b,H)
    with made(TERRACOTTA):f.box(0,1,b,.6,-.4,.15)
    for r in range(3):f.box(0,1,.6+r*fl,.6+r*fl+1.35,-.4,.1)
    if L>3:
        m=max(1,round(L/6))
        for k in range(m+1):u=min(max(k/m,.5/L),1-.5/L);f.box(u-.5/L,u+.5/L,.6,11.4,-.4,.25)
        f.mull(1.5,.1,-.4,-.25,.6)
belt(p,11.3,.5,.5);t=p.buffer(-2.6,join_style=2);flat(p,11.6)
o=orient(p.simplify(1.2).convex_hull);i=orient(o.buffer(-2.6,join_style=2));O_,I_=ccw(o.exterior.coords[:-1]),ccw(i.exterior.coords[:-1])
if len(O_)==len(I_):
    s=min(range(len(I_)),key=lambda k:math.dist(I_[k],O_[0]));I_=I_[s:]+I_[:s]
    with made(CLEAR):loft(O_,I_,11.8,H)
    with made(WHITE):[beam([*a,11.9],[*q,H+.05],.18) for a,q in zip(O_,I_)]
else:glazing(i,11.6,H,CLEAR)
roof(i,H-.1,.5,.35);boxes(i,H,38,5)
f=on((118.2,560),(120.2,504));sign(on((121.2,506),(119.2,558)),'ALMATY MANAGEMENT UNIVERSITY',26,H+.4,1.5,'bold',SIGN_B,center=True)
done('w196855080','AlmaU',*C)
# ==================== Розыбакиева 281, «Уют»: девять этажей жёлтой плитки с синими лоджиями, перед ними торговый ряд
p=fp('w51917615').simplify(.4);C=(p.centroid.x,p.centroid.y);slab=orient(box(145.4,-491.6,157.6,-386.4));shop=orient(box(157.6,-489,168.6,-389))
def blue(f,L,m,z0,fl):
    if L<20:return
    for c in np.arange(.1,1,.2):   # остеклённые лоджии столбами
        h=3.3/L
        with made(CLEAR):f.box(c-h,c+h,5.6,f.za-.4,0,1.1)
        with made(SIGN_B if 0 else WHITE):[f.box(c-h,c+h,z0+r*fl-.1,z0+r*fl+.12,1.1,1.18) for r in range(2,10)];[f.box(c+h*s-.06/L,c+h*s+.06/L,5.6,f.za-.4,1.1,1.18) for s in(-1,-.5,0,.5,1)]
    with made(TRAVERTINE):
        for c in np.arange(.2,.95,.2):[f.box(c-.9/L,c+.9/L,z0+r*fl-.55,z0+r*fl+.25,0,.12) for r in range(2,10)]
floors(slab,C,29.4,9,3.2,(.5,.28,.8,.25),deco=blue);roof(slab,29.3,1.2,.4);boxes(slab,29.3,281,7)
b=low(shop,C);glazing(shop.buffer(-.5,join_style=2),b,4.2,SHOP);a,q=(168.6,-489),(168.6,-389);f=Face(a,q,b,6.2)
with made(TERRACOTTA):
    f.box(0,1,b,.5,-.5,.6);[f.box(k/14-.006,k/14+.006,.5,4.2,-.5,.3) for k in range(1,14)];ext(shop,4.2,5.6)
mat(PLASTER);roof(shop,5.5,.5,.3);mat()
with made(SIGN_B):f.box(.8,.999,4.1,6.3,0,.35)
with made(GRAPHITE):f.box(.0,.4,4.1,6.,0,.35)
sign(on(a,q),'УЮТ',90,4.6,1.2,'bold',SIGN_O,off=.4,center=True);sign(on(a,q),'HALYK BANK',52,4.5,.8,'bold',SIGN_W,off=.1,center=True)
for y in(-470,-437):lathe(164,y,[(2.4,5.6),(2.4,6.6),(2.7,6.7)]+[(2.4*math.cos(t),6.7+1.6*math.sin(t)) for t in np.linspace(0,np.pi/2,7)],20)
done('w51917615','Розыбакиева, 281',*C)
# ==================== Mechta: рыжий торговый короб с большим навесом-вывеской
p=fp('w51917502').simplify(.4);C=(p.centroid.x,p.centroid.y);b=low(p,C);mat(TERRACOTTA);side(p,b,8.6);mat();roof(p,8.5,.8,.4);vx=[(165.8,-377.6),(164.2,-329.4)];f=Face(*vx,b,9.)
with made(SHOP):f.box(.08,.92,.4,4.4,0,.2)
f.mull(2.4,.14,.2,.35)
with made(SIGN_O):f.box(.02,.98,5.2,9.2,0,.7)
sign(on(*vx),'MECHTA',24,6.2,1.9,'bold',SIGN_W,off=.72,center=True)
for x,y in((140,-345),(152,-352),(142,-366)):hvac(x,y,2.6,6,2.1,0,8.6)
done('w51917502','Mechta, Розыбакиева 275А',*C)
# ==================== Розыбакиева 285А: жёлтая десятиэтажка с полукруглыми эркерами и белыми лоджиями
p=orient(fp('w250285186').simplify(.6));C=(p.centroid.x,p.centroid.y);H=31.;n=10;fl=(H-3.6)/n
def bow(f,L,m,z0,fl_):
    if L<14:return
    q=max(2,round(L/9.5))
    for k in range(q):
        c=f.at((k+.5)/q,0);r=2.3;lathe(c[0],c[1],[(r*.5,2.6),(r,3.6),(r,H),(0,H+.8)],14)
        for j in range(n):
            z=3.6+j*fl
            with made(PANE):lathe(c[0],c[1],[(r+.04,z+1.),(r+.04,z+2.3)],14)
            with made(WHITE):lathe(c[0],c[1],[(r+.07,z+1.6),(r+.07,z+1.68)],14);[ext(rect(c[0]+(r+.05)*math.cos(t),c[1]+(r+.05)*math.sin(t),.1,.1),z+1.,z+2.3) for t in np.arange(0,6.2,.52)]
    with made(WHITE):
        for k in range(1,q):[f.box((k-.17)/q,(k+.17)/q,3.6+j*fl,3.6+j*fl+1.05,0,.9) for j in range(n)]
    with made(PANE):
        for k in range(1,q):[f.box((k-.16)/q,(k+.16)/q,3.6+j*fl+1.05,3.6+(j+1)*fl-.1,0,.8) for j in range(n)]
floors(p,C,H,n,3.2,(.45,.3,.8,.25),plinth=STONE,deco=bow);roof(p,H-.1,1.1,.35);boxes(p,H,285,3)
done('w250285186','Розыбакиева, 285А',*C)
# ==================== панельные девятиэтажки Розыбакиева 279 и 283: глухие торцы, сплошные лоджии
def panel9(i,name):
    p=orient(fp(i).simplify(.4));C=(p.centroid.x,p.centroid.y);H=28.4;fl=(H-.7)/9;b=low(p,C);glazing(p.buffer(-.9,join_style=2),b,H-.1)
    for a,q in edges(p):
        L=math.dist(a,q);f=Face(a,q,b,H);m=max(1,round(L/3.2))
        if L<20:
            wall(a,q,b,H)
            with made(GRAPHITE):f.rows([.7+r*fl for r in range(1,9)],.07,0,.02);[f.box(u-.03/L,u+.03/L,.7,H,0,.02) for u in(.33,.66)]
            continue
        with made(STONE):wall(a,q,b,.7)
        bays(a,q,.7,H,9,3.2,[(.5,.28,.8,.25),(.5,.28,.8,.25),(.86,.36,.94,.8)])
        for k in range(m):
            if int(abs(k-(m-1)/2))%3==2:[f.box((k+.06)/m,(k+.94)/m,.7+r*fl-.1,.7+r*fl+1.05,0,.75) for r in range(1,9)]
        with made(GRAPHITE):f.rows([.7+r*fl for r in range(1,9)],.06,0,.02)
    roof(p,H-.1,.9,.35);boxes(p,H,int(L*10),6);done(i,name,*C)
panel9('w51917566','Розыбакиева, 283');panel9('w51917565','Розыбакиева, 279')
