"""Высокие дома: гостиница «Алматы», ЖК «Столичный центр», Exclusive Residence, Park View.
Контуры — OSM; этажность и рисунок фасадов — на глаз по фотографиям, сами фотографии в проект не копировались."""
import zonekit;zonekit.footprints('old-center')
from districts.kits.old_center import *
def poly_ring(p,z0,z1,i,o=0.):   # плита по контуру: наружу на o, внутрь на i
    q=p.buffer(o,join_style=2) if o else p;r=q.difference(p.buffer(-i,join_style=2));side(q,z0,z1);flat(r,z1);flat(r,z0,False)
# ==================== гостиница «Алматы»: изогнутая пластина, восемь лент балконов, козырёк с колоннами, низкие корпуса во дворе
g=fp('w51008099');p=orient(max(pp(g.buffer(-3.3,join_style=2).buffer(3.3,join_style=2)),key=lambda q:q.area).simplify(.15));C=mid(p);bt=-3.4;n=8;Z=4.6;f_=2.8;H=Z+n*f_
sd=p.buffer(-1.3,join_style=2);side(p,bt,.2);glazing(sd,.2,H);E_=[e for e in edges(p)];ends=lambda a,b:abs((b[0]-a[0]))<abs(b[1]-a[1])*1.0 and False
for k in range(n):
    z=Z+k*f_;poly_ring(p,z-.3,z+.95,1.3,.15)
poly_ring(p,H-.3,H+.7,1.3,.3);flat(p,H)
with made(TERRACOTTA):flat(orient(p.buffer(-.35,join_style=2)),H+.12)   # красная кровля (съёмка с дрона, ролик 4K, 1:19)
for a,b in E_:
    L=math.dist(a,b)
    if L<2.5:continue
    f=Face(a,b,0,H);d=np.array(b)-a;az=abs(math.degrees(math.atan2(d[1],d[0]))%180)
    if 60<az<150:f.box(0,1,-2,H,-1.3,.2);continue   # глухие торцы
    m=max(1,round(L/3.5))
    for j in range(m):
        u=(j+.5)/m;f.box((j+.0)/m,(j+.0)/m+.14/L,Z,H,-1.3,-.05)
        for k in range(n):z=Z+k*f_;f.box(u-.06/L,u+.06/L,z+.95,z+f_-.3,-1.3,-1.12)
    m=max(1,round(L/5));[f.box(j/m,j/m+.45/L,-1,Z-.3,-.6,0) for j in range(m)]
q=orient(fp('p628').buffer(.1));ext(q,H,H+3.4);boxes(p.intersection(box(4200,5380,4258,5420)),H,3,4)
for i in('p632','p631'):   # козырёк входа
    q=orient(fp(i));ext(q,3.6,4.9,True)
q=orient(fp('p632'));a,b=max(edges(q),key=lambda e:math.dist(*e)*(1 if e[1][0]>e[0][0] else 0));[lathe(*(np.array(a)+(np.array(b)-a)*t+np.array([.1,1.])),[(.35,-1.6),(.35,3.6)],12) for t in np.linspace(.04,.96,9)]
q=orient(fp('p631').buffer(-.9,join_style=2));side(q,bt,.2);glass(q,.2,3.6,2.,(2.7,),.12,.1,False)
q=orient(fp('p633').difference(p.buffer(.1)));q=orient(max(pp(q),key=lambda s:s.area).simplify(.3));block(q,bt,.4,4.2,1,3.4,.6,w=.6)
for i,h in(('p630',7.),('p629',10.)):q=orient(fp(i));side(Polygon(q.exterior),4,h);roof(Polygon(q.exterior),h,.5,.3)
def red(*a):
    with made(SIGN_R):beam(*a)
GL={'A':[((0,0),(.5,1)),((.5,1),(1,0)),((.2,.4),(.8,.4))],'L':[((0,1),(0,0)),((0,0),(.8,0))],'M':[((0,0),(0,1)),((0,1),(.5,.3)),((.5,.3),(1,1)),((1,1),(1,0))],'T':[((.5,0),(.5,1)),((0,1),(1,1))],'Y':[((0,1),(.5,.5)),((1,1),(.5,.5)),((.5,.5),(.5,0))]}
a,b=max((e for e in E_ if e[1][0]>e[0][0]),key=lambda e:math.dist(*e));f=Face(a,b,0,H);u0=f.L*.5-10
for k,ch in enumerate('ALMATY'):
    for s,t in GL[ch]:red(f.at((u0+k*3.4+s[0]*2.2)/f.L,H+1.1+s[1]*2.4,-.4),f.at((u0+k*3.4+t[0]*2.2)/f.L,H+1.1+t[1]*2.4,-.4),.32)
f.box(u0/f.L,(u0+20)/f.L,H+.7,H+.95,-.5,-.3)
finish('w51008099','Гостиница «Алматы»',C,['p628','p629','p630','p631','p632','p633','p634'])
def tip(m,x,y,pr):
    with made(m):lathe(x,y,pr,12)
# ==================== ЖК «Столичный центр»: три башни дугой, стеклянные эркеры, каменный низ, волнистые короны и шпили
p0=orient(fp('w51008101'));p=orient(p0.simplify(.7));C=mid(p);bt=-3.;H=62.;fl=3.05;Z=10.4
gl=p.buffer(-.4,join_style=2);glazing(gl,Z,H,TEAL)
bs=p.buffer(.35,join_style=2);side(bs,bt,.6)
with made(STONE):[win(a,b,.6,Z,3,3.3,.42,.24,.78,.3) for a,b in edges(orient(bs))]   # каменный цоколь в три этажа
poly_ring(p,Z-.1,Z+.5,1,.8)
N=int((H-Z)/fl);spire=lambda x,y:(tip(ACCENT,x,y,[(1.9,H+7.4),(1.8,H+8.2),(.9,H+9.6),(.35,H+10.6)]),tip(SILVER,x,y,[(.35,H+10.6),(.16,H+17),(0,H+18.5)]));tw=[(4170,5372),(4128,5408),(4160,5453)]
def bowed(a,b):   # короткие грани выступов — стеклянные эркеры
    L=math.dist(a,b);return 3.9<L<5.6
for a,b in edges(p):
    L=math.dist(a,b)
    if L<1.2:Face(a,b,Z,H).pane(m=AUTO);continue
    f=Face(a,b,Z,H)
    if bowed(a,b):
        f.mull(1.25,.1,-.4,.12)
        for k in range(N):z=Z+.5+k*fl;f.box(0,1,z,z+.3,-.4,.08)
        continue
    m=max(1,round(L/3.3))
    for k in range(m+1):w=.62 if 0<k<m else .7;u=min(max(k/m,w/2/L),1-w/2/L);f.box(u-w/2/L,u+w/2/L,Z,H,-.4,.05)
    for k in range(N+1):z=Z+k*fl;f.box(0,1,z,min(z+1.25,H),-.4,0)
with made(PLASTER):poly_ring(p,H-.4,H+.2,1.2,.9)
flat(p,H+.1)
for a,b in edges(p):   # волна короны над длинными фасадами
    L=math.dist(a,b)
    if L>9:
        t=np.linspace(0,math.pi,11)
        with made(PLASTER):pan(a,b,Polygon([(0,H),(L,H),*[(L/2+L/2*math.cos(x),H+1.3+2.*math.sin(x)) for x in t]]),-.5,.3)
for c in tw:
    q=p.buffer(-3.4,join_style=2).intersection(disc(c,15,28));q=orient(max(pp(q),key=lambda s:s.area));glass(q,H,H+4,2.4,(),.16,.14,False);poly_ring(q,H+4,H+4.7,2,1.4);flat(q,H+4.6)
    q2=q.buffer(-3.5);ext(max(pp(q2),key=lambda s:s.area),H+4.6,H+7.4);x_,y_=mid(q2);spire(x_,y_)
q=orient(rect(4120,5389,11,9,45));ext(q,4,5,True);[ext(rect(4120+x,5389+y,.7,.7,45),bt,4) for x,y in((-6,0),(0,-6))]   # козырёк входа
finish('w51008101','ЖК «Столичный центр»',C)
# ==================== Exclusive Residence: кирпичные простенки, белые плиты этажей, балконы, тонкая корона; 12 этажей по фотографиям (в OSM ошибочно 30)
def excl(id,name):
    p=orient(fp(id).simplify(.3));C=mid(p);bt=-2.8;fl=3.1;n=11;Z=4.4;H=Z+n*fl
    side(p,bt,.4);q=p.buffer(-.7,join_style=2);side(q,.4,Z);glass(q,.4,Z-.4,2.,(3.,),.14,.1,False);glazing(p.buffer(-.45,join_style=2),Z-.3,H)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,Z,H);m=max(2,round(L/4.4))
        for k in range(m+1):w=1.3;u=min(max(k/m,w/2/L),1-w/2/L);f.box(u-w/2/L,u+w/2/L,-1,H,-.7,.0)
        for k in range(n):
            z=Z+k*fl;f.box(0,1,z-.3,z+.05,-.45,.18);f.box(0,1,z+.05,z+.75,-.45,-.12)
            for j in range(m):
                u=(j+.5)/m;f.box(u-.07/L,u+.07/L,z+.75,z+fl-.3,-.45,-.25)
                if j%3==1:f.box((j+.16)/m,(j+.84)/m,z-.3,z-.1,0,1.35);f.box((j+.16)/m,(j+.84)/m,z-.1,z+.95,1.22,1.35);[f.box(u0,u0+.1/L,z-.1,z+.95,0,1.3) for u0 in((j+.16)/m,(j+.84)/m-.1/L)]
    flat(p,H);poly_ring(p,H-.3,H+.9,.5,.2);q=orient(p.buffer(-3.2,join_style=2));glass(q,H,H+3.2,2.4,(),.2,.16,False);poly_ring(q,H+3.2,H+3.6,3,2.6);flat(q,H+3.55)
    for a,b in edges(p.buffer(-.9,join_style=2)):m=round(math.dist(a,b)/6);[beam([*(np.array(a)+(np.array(b)-a)*k/m),H],[*(np.array(a)+(np.array(b)-a)*k/m),H+3.3],.2) for k in range(m)]
    ext(q.buffer(-4,join_style=2),H+3.5,H+5.6);finish(id,name,C)
excl('w403930054','ЖК Exclusive Residence');excl('w403930060','ЖК Exclusive Residence, второй корпус')
# ==================== Park View: складчатая стеклянная башня на тёмном цоколе с зигзагом ферм
p=orient(fp('w250146242').simplify(.5));C=mid(p);bt=-2.6;Z=9.6;H=53.6;bs=orient(p.buffer(1.3,join_style=2));fl=3.67;r=np.random.default_rng(77)
side(bs,bt,3.8);glazing(bs.buffer(-.5,join_style=2),3.8,5.);ext(bs,5,Z,True)
for a,b in edges(bs):
    L=math.dist(a,b);f=Face(a,b,0,Z)
    f.rows((1.2,2.5,6.5,8.),.06,0,.05)
    if L>8:
        m=round(L/2.6);P=[f.at(k/m,3.9 if k%2 else 7.4,1.1) for k in range(m+1)];[beam(s,t,.16) for s,t in zip(P[:-1],P[1:])]
        for z in(3.9,7.4):beam(f.at(0,z,1.1),f.at(1,z,1.1),.16)
        [beam(f.at(k/m,7.4,0),f.at(k/m,7.4,1.1),.12) for k in range(0,m+1,2)]
flat(bs,Z);glazing(p,Z,H,GLASS);solid=0
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,Z,H)
    if L<2:continue
    if L<7:   # светлые боковые стены: плиты и узкие окна
        f.box(0,1,Z,H+.8,0,.25);[f.box(.12,.88,z,z+.08,.25,.3) for z in np.arange(Z+fl,H,fl)];continue
    f.mull(1.45,.09,0,.13);f.rows([Z+k*fl+d for k in range(12) for d in(0,1.0)],.1,0,.12);m=round(L/1.45)
    for k in range(12):   # выдвинутые панели складки
        for j in range(m):
            if r.random()<.16:z=Z+k*fl;f.box((j+.04)/m,(j+.96)/m,z+1.1,z+fl,0,.42)
roof(p,H,1.4,.35);q=orient(max(pp(p.buffer(-5)),key=lambda s:s.area));ext(q,H,H+3.2);boxes(p,H,2,5)
finish('w250146242','Park View',C)
