"""Самал и проспект Достык: жилые башни, Teniz Towers, «Ритц-Палас», «Коктем Гранд», «Хан Тенгри»."""
import zonekit;zonekit.footprints('alfarabi-east')
from zonekit import *
low=lambda C,p:min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)-1.5
mid=lambda p:tuple(round(v,1) for v in p.centroid.coords[0])
def windows(p,z0,z1,n,step=3.3,w=.5,lo=.26,hi=.84,d=.35,odd=None,skip=2.):
    """стены с окнами по осям; odd — ширина окна в каждой второй оси (лоджии)"""
    p=orient(p);glazing(p.buffer(-.9,join_style=2),z0,z1-.1);fl=(z1-z0)/n
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<skip:wall(a,b,z0,z1);continue
        m=max(1,round(L/step));st=L/m;W=lambda k:odd if odd and k%2 else w
        wall(a,b,z0,z1,[box((k+.5-W(k)/2)*st,z0+(r+(lo if W(k)==w else .1))*fl,(k+.5+W(k)/2)*st,z0+(r+hi)*fl) for k in range(m) for r in range(n)],d)
def belt(p,z,h=.5,o=.35):q=p.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(p.buffer(-.05));flat(r,z+h);flat(r,z,False)
def glass(p,z0,z1,step=2.,fl=3.5,o=.2):
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.4:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,.13,0,o);f.rows(np.arange(z0+fl,z1-.4,fl),.3,0,o)
def tent(q,z0,z1,k=0.):
    """зелёный шатёр над прямоугольником: k — доля верхней площадки, на ней светлый фонарик"""
    c=np.array(q.centroid.coords[0]);e=[np.array(t) for t in ccw(q.exterior.coords[:-1])];h=[c+(t-c)*k for t in e]
    with made(ACCENT):
        for i in range(len(e)):
            j=(i+1)%len(e)
            if k:quad([*e[i],z0],[*e[j],z0],[*h[j],z1],[*h[i],z1])
            else:T([[[*e[i],z0],[*e[j],z0],[*c,z1]]])
        flat(Polygon(e),z0,False)
    if k:
        r=orient(Polygon(h));ext(r,z1-.1,z1+1.7);tent(r.buffer(.5,join_style=2),z1+1.7,z1+3.2)
# ==================== Samal Tower: трёхлучевая башня, стеклянные ленты и вертикальные белые полосы, острый стеклянный вход
p=orient(fp('w51215810').simplify(1.2));C=mid(p);b=low(C,p);H=64.;glazing(p.buffer(-.5,join_style=2),b,H-1);fl=(H-5)/19
for a,q in edges(p):
    L=math.dist(a,q);f=Face(a,q,b,H);f.box(0,1,b,4.6,-.5,.15)
    for r in range(1,20):z=5+(r-1)*fl;f.box(0,1,z,z+.75,-.5,0)
    m=max(1,round(L/3.6))
    for k in range(m+1):u=min(max(k/m,.3/L),1-.3/L);w=(.95 if k%3==0 else .22);f.box(max(0,u-w/2/L),min(1,u+w/2/L),b,H,-.5,.28 if k%3==0 else .1)
    for k in range(1,m,3):
        for r in range(0,19,2):z=5+(r+(k%2))*fl;z<H-4 and f.box((k+.1)/m,(k+.9)/m,z,z+1.05,0,.7)
roof(p,H,1.3,.5);[hvac(x,y,2.4,4.6,2.2,0,H) for x,y in((5146,3185),(5130,3135),(5172,3138))];ext(rect(5148,3150,9,9,20),H,H+4.5)
x,y=5149,3146;t=[(x-7,y-9,b),(x+7,y-8,b),(x,y-2,11.)];T([t]);T([[(x-7,y-9,b),(x,y-2,11.),(x-9,y-3,b)],[(x+7,y-8,b),(x+9,y-2,b),(x,y-2,11.)]]);[beam(t[i],t[2],.3) for i in(0,1)]
done('w51215810','ЖК Samal Tower',*C)
# ==================== «Самал Де Люкс»: ступенчатая башня и дугообразный корпус
def deluxe(id,parts,name):
    U=shapely.union_all([fp(i) for i,_ in parts]);C=mid(U);out=[]
    for i,h in parts:
        p=orient(fp(i).simplify(.5));b=low(C,p);wall_top=h-1.4;side(p,b,1.);windows(p,1.,5.2,1,4.2,.7,.08,.86,.4);windows(p,5.2,wall_top,round((wall_top-5.2)/3.1),3.4,.42,.24,.84,.35,.78);belt(p,4.9,.5,.5);belt(p,wall_top-6.6,.4,.4);belt(p,wall_top-.3,.6,.7);roof(p,wall_top,1.2,.4);c=p.representative_point()
        lathe(c.x,c.y,[(5.2,wall_top),(5.2,wall_top+3.6),(5.7,wall_top+3.6),(5.7,wall_top+4.1),(3.6,wall_top+6.2),(.8,wall_top+7.4),(0,wall_top+7.5)],20,False)
        e=p.buffer(-3.2)
        for q in(e.exterior.coords[::max(1,len(e.exterior.coords)//4)] if e.geom_type=='Polygon' else []):lathe(*q[:2],[(1.7,wall_top),(1.7,wall_top+2.6),(1.2,wall_top+3.6),(0,wall_top+4)],12,False)
    done(id,name,*C,also=[i for i,_ in parts if i!=id])
deluxe('w103098380',[('w103098380',64.)],'ЖК «Самал Де Люкс», башня')
deluxe('w51214861',[('w51214861',53.5),('p983',44.5)],'ЖК «Самал Де Люкс», Достык, 97')
# ==================== аль-Фараби, 25: три одинаковые башни. Дуги на запад и восток — белые пояса и зелёное стекло, торцы — светлая плитка, вверху зелёные фонари
# (фасад — съёмка с дрона, ролик 4K, 0:13–0:21; рекламные буквы на крышах временные и не перенесены)
for i,n in(('r18844819',1),('p93',2),('p92',3)):
    p=orient(fp(i).simplify(.12));C=mid(p);b=low(C,p);H=62.5;N=18;G=5.;T1=H-3.4;fl=(T1-G)/N;x,y=p.centroid.coords[0];bow=[e for e in edges(p) if abs(e[1][1]-e[0][1])>1.45*abs(e[1][0]-e[0][0]) and abs((e[0][1]+e[1][1])/2-y)<10.2];ends=[e for e in edges(p) if e not in bow]
    with made(STONE):side(p,b,.8)
    glazing(p.buffer(-.5,join_style=2),.8,G,SHOP);[ext(Point(*q[:2]).buffer(.4,quad_segs=2),.8,G) for q in p.exterior.coords[:-1:3]];belt(p,G-.7,.9,.5)
    for a,q in bow:
        f=Face(a,q,G,H)
        with made(TEAL):quad(f.at(0,G,0),f.at(1,G,0),f.at(1,T1,0),f.at(0,T1,0))
        with made(METAL):f.mull(.9,.07,0,.06,G)
        f.box(0,1,T1,H,0,.75);u=.5
        with made(PANE):f.box(u-.18,u+.18,T1+1.5,T1+2.2,.7,.78)
    g=shapely.union_all([LineString([a,q]).buffer(.75,quad_segs=3) for a,q in bow])
    with made(WHITE):
        for r in range(N+1):z=G+r*fl;ext(g,z-.35,z+.85,True)
    for a,q in ends:
        L=math.dist(a,q);f=Face(a,q,G,H)
        if L<2.6:f.pane(m=AUTO);continue
        if L>5.5:   # лоджии в глубине между плиточными пилонами
            wall(a,q,G,H,[box(L*.34,G+r*fl+.2,L*.86,G+r*fl+fl-.35) for r in range(N)]+[box(L*.1,G+r*fl+1.1,L*.1+.8,G+r*fl+2.2) for r in range(N)],.7)
            with made(WHITE):[f.box(.34,.86,G+r*fl+.2,G+r*fl+1.15,-.2,.25) for r in range(N)]
        else:wall(a,q,G,H,[box(L/2-.4,G+r*fl+1.1,L/2+.4,G+r*fl+2.1) for r in range(N)],.3)
    roof(p,H,.8,.35)
    for a,q in ends:   # зелёные угловые фонари у северного торца
        L=math.dist(a,q)
        if L>5.5 and (a[1]+q[1])/2>y:
            f=Face(a,q,H-7,H+3.2)
            with made(TEAL):f.box(.02,.3,H-7,H+3.2,-1.6,.7)
            with made(METAL):[f.box(.02,.3,z,z+.2,.6,.78) for z in np.arange(H-7,H+3,2.5)]
    ext(rect(x,y+2,8,6,5),H,H+3.4);hvac(x-3,y-5,1.8,3.4,1.6,5,H);hvac(x+3,y-5,1.8,3.4,1.6,5,H)
    done(i,f'Жилая башня, аль-Фараби, 25, корпус {n}',*C)
# ==================== Teniz Towers: четыре стеклянных лепестка, круглая кровля, каменный козырёк
p=fp('w1464915034');p=orient(p.buffer(-1.5).buffer(3,quad_segs=5).buffer(-1.5,quad_segs=4).simplify(.12));C=mid(p);b=low(C,p);H=31.2;glass(p,b,H-1.4,2.6);belt(p,5.6,1.4,2.2);belt(p,H-2.,.9,.5);roof(p,H-1.4,1.3,.5)
x,y=C;lathe(x,y,[(12.6,H-1.4),(12.6,H+3.2),(13.3,H+3.2),(13.3,H+3.9),(8,H+5.2),(0,H+5.9)],40,False);[ext(rect(x+12.6*math.cos(t),y+12.6*math.sin(t),.4,.4,math.degrees(t)),H-1.4,H+3.2) for t in np.linspace(0,2*np.pi,25)[:-1]]
for s in np.arange(0,p.length,4.2):q=p.buffer(1.7).exterior.interpolate(s*1.08).coords[0];ext(Point(*q[:2]).buffer(.35,quad_segs=2),b,5.6)
done('w1464915034','Teniz Towers',*C)
# ==================== «Ритц-Палас»: зелёное стекло квадратной плиткой и тёмный волнистый фасад со стороны входа
p=orient(fp('w193284413').simplify(.5));C=(5446.,2920.);b=low(C,p);H=14.;side(p,b,H)
for a,q in edges(p):
    L=math.dist(a,q)
    if L>3:f=Face(a,q,b,H);f.mull(1.9,.1,0,.1);f.rows(np.arange(b+1.9,H-.4,1.9),.1,0,.1)
roof(p,H,1.1,.4);A=np.array([5480.5,2905.]);B=np.array([5478.5,2939.]);d=(B-A)/np.hypot(*(B-A));n=np.array([d[1],-d[0]]);L=np.hypot(*(B-A));N=34
W=lambda u,z:[*(A+d*(u*(L+6)-3)+n*(2.6+1.5*math.sin(z/19*math.pi*1.7+.5))),z]
Zs=np.linspace(4.2,19,13)
for k in range(12):
    for j in range(N):quad(W(j/N,Zs[k]),W((j+1)/N,Zs[k]),W((j+1)/N,Zs[k+1]),W(j/N,Zs[k+1]))
    for j in range(0,N+1,2):e0,e1=np.array(W(j/N,Zs[k])),np.array(W(j/N,Zs[k+1]));beam(e0,e1,.18)
bk=lambda u,z:[*(A+d*(u*(L+6)-3)-n*12),z]
quad(W(0,19),W(1,19),bk(1,17.4),bk(0,17.4));quad(bk(0,4.2),bk(1,4.2),W(1,4.2),W(0,4.2));quad(bk(1,H),bk(0,H),bk(0,17.4),bk(1,17.4))
for u in(0,1):
    r=[W(u,z) for z in Zs];h=lambda z:bk(u,min(z,17.4))
    for k in range(12):q=[r[k],h(Zs[k]),h(Zs[k+1]),r[k+1]];quad(*(q[::-1] if u else q))
q=Point(*(A+d*L/2+n*3)).buffer(6.5,quad_segs=8);ext(q,4.4,5.4,True);glazing(q.buffer(-1.6),b,4.4);[ext(Point(*(A+d*(L*s)+n*2.8)).buffer(.35,quad_segs=2),b,4.2) for s in(.02,.16,.84,.98)]
for x,y in((5430,2925),(5445,2918),(5460,2928),(5425,2910)):hvac(x,y,2.4,5,1.8,5,H)
done('w193284413','ТРЦ «Ритц-Палас»',*C)
# ==================== «Коктем Гранд»: классика уступами, карнизы, угловые башенки
P=[('p167',38.5),('p165',41.5),('p164',44.5),('p162',53.5),('p163',44.5),('p166',41.5),('p168',38.5)];C=(5591.,3155.);K=P[:]
at=lambda q,j:fp(j).buffer(.1).contains(Point(*q))
for i,h in P:
    p=orient(fp(i).simplify(.4));b=low(C,p)
    if i in('p165','p166'):side(p,38,h);belt(p,h-.8,.8,.5);roof(p,h,.9,.4);continue
    base=6.4;side(p,b,.8);n=round((h-base-1.4)/3.5);windows(p,.8,base,1,4.4,.6,.1,.84,.5);windows(p,base,h-1.4,n,3.3,.44,.2,.82,.4)
    for z,t,o in((base-.4,.8,.7),(h-9.,.5,.5),(h-1.7,1.,1.1)):belt(p,z,t,o)
    for a,q in edges(p):
        L=math.dist(a,q)
        if L<8:continue
        f=Face(a,q,b,h);m=max(2,round(L/6.6))
        for k in range(m+1):u=min(max(k/m,.55/L),1-.55/L);f.box(u-.5/L,u+.5/L,base+.4,h-9,0,.45)
    roof(p,h-1.4,1.4,.5)
    if i in('p167','p168'):
        for q in p.exterior.coords[:-1]:
            c=np.array(p.centroid.coords[0]);e=np.array(q[:2])+(c-q[:2])/np.hypot(*(c-q[:2]))*3.2;r=rect(*e,4.4,4.4,16);ext(r,h-1.4,h+2.4);belt(r,h+2.1,.5,.5);tent(r.buffer(.5,join_style=2),h+2.6,h+4.6)
for i,z0,z1 in(('w403451554',53.,59.5),('p161',59.,62.5)):
    p=orient(fp(i));side(p,z0-1,z1);belt(p,z1-.7,.7,.6);flat(p,z1);tent(p.minimum_rotated_rectangle.buffer(-.4,join_style=2),z1,z1+4.4,.35)
    for a,q in edges(p):Face(a,q,z0,z1-1).mull(2.2,.5,0,.3)
t=np.array([math.cos(math.radians(16)),math.sin(math.radians(16))]);v=np.array([t[1],-t[0]]);c=np.array([5606.,3107.])+v*5;r=rect(*c,13,10,16);b=low(C,r);ext(r,5.4,7.2,True);belt(r,7.,.5,.6)      # портик въезда
for s in(-5.4,-1.8,1.8,5.4):q=c+t*s+v*4;lathe(*q,[(.6,b),(.5,5),(.75,5.4)],12)
done('w403451554','Бизнес-центр «Коктем Гранд»',*C,also=[i for i,_ in P]+['p161'])
# ==================== «Хан Тенгри»: каменный фасад с квадратными окнами, два стеклянных цилиндра у входа
p=orient(fp('w50117489').simplify(.4));C=(5266.,2461.);b=low(C,p);H=24.6;side(p,b,.6);windows(p,.6,H-1,7,3.2,.44,.28,.78,.35);belt(p,.4,.5,.3);belt(p,H-1.6,.9,.6);roof(p,H-1,1.1,.4)
a,q=max(((a,q) for a,q in edges(p) if (a[1]+q[1])/2<2452+(((a[0]+q[0])/2-5266)*.24)),key=lambda e:math.dist(*e));d=np.array([.966,.258]);n=np.array([.258,-.966]);o=np.array([5268.,2450.])
for s in(-9,9):
    c=o+d*s-n*.4;lathe(*c,[(2.9,b),(2.9,H+2.4),(3.7,H+2.4),(3.7,H+3.3),(3.2,H+3.3),(0,H+3.9)],24,False)
    for g in np.linspace(0,2*np.pi,17)[:-1]:beam([*(c+np.array([math.cos(g),math.sin(g)])*2.95),b],[*(c+np.array([math.cos(g),math.sin(g)])*2.95),H+2.4],.14)
    for z in np.arange(3.6,H+2,3.5):lathe(*c,[(2.9,z),(3.05,z),(3.05,z+.3),(2.9,z+.3)],24,False)
r=Point(*(o+n*2)).buffer(8.6,quad_segs=8);ext(r,4.3,4.8,True);[ext(Point(*(o+n*2+7.6*np.array([math.cos(g),math.sin(g)]))).buffer(.25,quad_segs=2),b,4.3) for g in np.linspace(-2.7,.1,6)]
[hvac(5250+k*11,2458+k*2.8,2,4,1.6,15,H-1) for k in range(5)]
done('w50117489','Бизнес-центр «Хан Тенгри»',*C)
# ==================== жилые дома рядом: Козыбаева, 223; «Сатти»; четыре корпуса на аль-Фараби, 1Б
def block(id,name,parts,step=3.3,odd=.8,also=()):
    U=shapely.union_all([fp(i) for i,_ in parts]);C=mid(U)
    for i,h in parts:
        p=orient(fp(i).simplify(.5));b=low(C,p);t=h-1.2;side(p,b,.8);windows(p,.8,4.4,1,4.,.66,.08,.86,.4);windows(p,4.4,t,max(1,round((t-4.4)/3.05)),step,.42,.26,.82,.35,odd);belt(p,4.1,.5,.45);belt(p,t-.3,.6,.6);roof(p,t,1.2,.4);q=p.buffer(-3)
        c=(max(pp(q),key=lambda g:g.area) if pp(q) else p).representative_point();ext(rect(c.x,c.y,5,3.6,8),t,t+3);belt(rect(c.x,c.y,5,3.6,8),t+2.8,.3,.3)
    done(id,name,*C,also=[i for i,_ in parts if i!=id]+list(also))
block('w762854097','Жилой дом, улица Козыбаева, 223',[('w762854097',64.)])
block('w240947863','ЖК «Сатти»',[('w240947863',53.5),('p984',47.5),('p985',44.5)])
for k in range(4):   # белые дома под зелёными шатрами (съёмка с дрона, ролик 4K, 0:40)
    q=f'p{(158,157,159,160)[k]}';p=orient(fp(q).simplify(.5));C=mid(p);lo=low(C,p);H=40.2;G=4.6;n=11;fl=(H-G)/n
    with made(STONE):side(p,lo,.8)
    windows(p,.8,G,1,4.2,.62,.08,.86,.4);belt(p,G-.4,.6,.5)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,G,H)
        if L<3:f.pane(m=AUTO);continue
        m=max(1,round(L/3.4));dark={m//2} if L>9 else set();st=L/m
        wall(a,b,G,H,[box((j+.27)*st,G+r*fl+.95,(j+.73)*st,G+r*fl+2.5) for j in range(m) if j not in dark for r in range(n)],.3)
        with made(GLASS):[f.box((j+.1)/m,(j+.9)/m,G+.6,H-1.6,0,.3) for j in dark]
        with made(METAL):[f.box((j+.1)/m,(j+.9)/m,G+r*fl,G+r*fl+.35,.28,.4) for j in dark for r in range(1,n)]
    for z,h,o in((G+3*fl-.2,.35,.22),(H-3.4,.4,.3),(H-.5,.9,.8)):belt(p,z,h,o)
    flat(p,H);R=p.minimum_rotated_rectangle;e=R.buffer(-1.1,join_style=2);tent(e,H+2.4,H+6.4,.36);side(e.buffer(-.6,join_style=2),H,H+2.5)
    for a,b in edges(orient(e)):   # щипец посередине каждой стороны
        f=Face(a,b,H,H+5.4);u=2.6/f.L;w0,w1=f.at(.5-u,H,.35),f.at(.5+u,H,.35);t0,t1=f.at(.5-u,H+3.,.35),f.at(.5+u,H+3.,.35);t=f.at(.5,H+4.9,.35);r=f.at(.5,H+4.9,-2.9);quad(w0,w1,t1,t0);T([[t0,t1,t]])
        with made(PANE):quad(f.at(.5-u*.55,H+.6,.4),f.at(.5+u*.55,H+.6,.4),f.at(.5+u*.55,H+2.5,.4),f.at(.5-u*.55,H+2.5,.4))
        with made(ACCENT):quad(t0,t,r,f.at(.5-u,H+3.,-.9));quad(t,t1,f.at(.5+u,H+3.,-.9),r)
    done(f'w131601220{k+1}',f'Жилой дом, аль-Фараби, 1Б, корпус {k+1}',*C,also=[q])
