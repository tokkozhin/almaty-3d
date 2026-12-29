"""Самал-1: восемь двенадцатиэтажек с гранёными балконами, длинные девятиэтажки с арками у Достыка, ЖК «Тау Самал», «Евразия» и дом 9/2.
Контуры — OSM, крыши — снимок Esri, фасады — панорамы Яндекса 2024 (samal_1.sources.json)."""
import zonekit;zonekit.footprints((4800,3620,5350,4060))
from districts.kits.bays import *
def side_of(a,b):   # куда смотрит стена: s n w e
    d=np.subtract(b,a);n=(d[1],-d[0]);return ('e' if n[0]>0 else 'w') if abs(n[0])>abs(n[1]) else('n' if n[1]>0 else 's')
# ==================== двенадцатиэтажки: белые панели, розоватые экраны балконов, розовый верх
def twelve(i,no):
    p=orient(fp(i).simplify(.05));C=mid(p);lo=low(C,p);G=1.2;H=G+12*3.;hull=p.convex_hull
    for a,b in edges(p):
        L=math.dist(a,b);s=side_of(a,b);out=min(Point(*a).distance(hull.exterior),Point(*b).distance(hull.exterior))<2.2
        with made(STONE):wall(a,b,lo,G)
        if L<2.6:spec='c'
        elif L<5.2:spec='d'
        elif s in'we':spec='c.4 B c.4' if out else 'w w'
        else:spec='w w' if out else 'A3 w'
        facade(a,b,G,H,12,spec,AUTO,win=(1.4,1.4))
        with made(ACCENT):wall(a,b,H,H+1.9)
    roof(p,H+1.9,.3,.3);c=p.centroid
    for u,w,l in((0,6,5),(6.5,3,3)):q=rect(c.x+u*.2,c.y+u,w,l,4);ext(q,H+1.9,H+4.4);flat(q,H+4.4)
    done(i,f'Самал-1, дом {no}',*C)
for i,no in(('w1368357302',18),('w1370482470',19),('w1370482471',23),('w1370482472',24),('w1370482473',31),('w1370482474',32),('w1370482476',33),('w1370482475',34)):twelve(i,no)
# ==================== девятиэтажки 1, 4, 6: белые вертикальные рёбра, охристые экраны лоджий, арки под белым верхним ярусом
def nine(i,no,also=()):
    P=[orient(fp(k).simplify(.2)) for k in(i,*also)];U=shapely.union_all([q.buffer(.4,join_style=2) for q in P]).buffer(-.4,join_style=2);U=[orient(q) for q in pp(U)];C=mid(P[0]);H=29.;A=H-3.6
    for p in U:
        lo=low(C,p);G=1.4;fl=(A-G)/8
        for a,b in edges(p):
            L=math.dist(a,b)
            with made(STONE):wall(a,b,lo,G)
            if L<3:wall(a,b,G,H);continue
            m=max(1,round(L/20.4));spec=('w w '+'A3.3 '*4)*m+'w w' if L>30 else 'w w w' if L>9 else 'w w'
            facade(a,b,G,A,8,spec,AUTO,arch_at=7,win=(1.7,1.45))
            with made(PLASTER):
                k=round(L/3.3);wall(a,b,A,H,[box((j+.25)*L/k,A+.9,(j+.75)*L/k,A+2.3) for j in range(k)] if L>9 else [],.2);f=Face(a,b,G,H)
                if L>30:
                    for t,u0,u1,_ in tokens(spec,L):
                        if t=='A':f.box((u0-.18)/L,(u0+.18)/L,G+2.6,H,0,.4)
        roof(p,H,.6,.3)
        r=p.minimum_rotated_rectangle.exterior.coords;e=max(zip(r[:-1],r[1:]),key=lambda q:math.dist(*q));d=np.subtract(e[1],e[0])/math.dist(*e);an=math.degrees(math.atan2(d[1],d[0]));c=np.array(p.centroid.coords[0])
        for u in np.arange(-math.dist(*e)/2+10,math.dist(*e)/2-6,20):
            x,y=c+d*u
            if p.buffer(-2).contains(Point(x,y)):ext(rect(x,y,5,4,an),H,H+2.6);flat(rect(x,y,5.4,4.4,an),H+2.6)
    done(i,f'Самал-1, дом {no}',*C,also=list(also))
nine('w112965011',1,['w444588860']);nine('w189199952',4,['w112965025']);nine('w189199959',6,['w189199956'])
# ==================== «Тау Самал»: трилистник, скруглённые лоджии с белыми поясами и зелёным стеклом, жёлтый кирпич между ними
core=fp('w252584392');ARMS=['p180','p181','p182'];C=mid(core);U=orient(shapely.union_all([core.buffer(.3,join_style=2)]+[fp(i).buffer(.3,join_style=2) for i in ARMS]).buffer(-.3,join_style=2));lo=low(C,U);B=7.2;H=54.;n=15;fl=(H-B)/n
for a,b in edges(orient(U.simplify(.3))):
    L=math.dist(a,b);k=max(1,round(L/4))
    with made(STONE):wall(a,b,lo,B,[box((j+.2)*L/k,.8,(j+.8)*L/k,3.2) for j in range(k)] if L>3 else [],.25)
    facade(a,b,B,H,n,'c' if L<1.8 else 'w' if L<4.4 else 'w w',AUTO)
belt(U,B-.2,.5,.8);roof(U,H,1.2,.4)
for i in ARMS:   # каждый лепесток обведён дугами лоджий с трёх сторон
    g=fp(i);v=np.subtract(g.centroid.coords[0],C);v=v/np.hypot(*v);w=np.array([-v[1],v[0]]);rad=max((np.array(q)-C)@v for q in g.exterior.coords)
    c=np.array(C)+v*(rad-5.6);lobe=Polygon([tuple(c+v*x+w*y) for x,y in((-3.,-5.6),(3.6,-5.6),(6.9,-2.6),(6.9,2.6),(3.6,5.6),(-3.,5.6))]).buffer(-1.6).buffer(1.6,8).simplify(.12);lobe=orient(lobe);out=lobe.buffer(.28)
    glazing(lobe,B,H-3,TEAL)
    with made(ACCENT):
        for r in range(n):
            z=B+r*fl
            if z<H-4:side(out,z-.3,z+.85);flat(out.difference(lobe.buffer(-.02)),z+.85);flat(out.difference(lobe.buffer(-.02)),z-.3,False)
        ext(out,H-3.2,H-1.9,True)
    with made(PLASTER):
        e=lobe.exterior
        for s in np.arange(0,e.length,1.5):q=e.interpolate(s);ext(rect(q.x,q.y,.12,.12),B,H-3.2)
    q=rect(*(np.array(C)+v*4),4.6,4.6,math.degrees(math.atan2(v[1],v[0])));ext(q,H,H+3.4);belt(orient(q),H+3.,.45,.5)
with made(ACCENT):lathe(*C,[(3.6,H),(3.6,H+5),(4.,H+5.1),(4.,H+5.6),(0,H+6.8)],24)
done('w252584392','ЖК «Тау Самал»',*C,also=ARMS)
# ==================== дом 9/2: красно-коричневый гранит, светлые полосы окон, балконы на торцах
p=orient(fp('w444588869'));C=mid(p);lo=low(C,p);G=1.;H=51.
for a,b in edges(p):
    L=math.dist(a,b);wall(a,b,lo,G)
    facade(a,b,G,H,16,'c.6 O3.2 w@P w@P d@P c.6' if L<25 else 'w w w@P w@P w w O3.2 w w@P w@P w w O3.2 w w@P w@P w w',AUTO,win=(1.6,1.4),skip=2)
belt(p,H-.3,.6,.4);roof(p,H,1.2,.35);[(ext(rect(x,y,7,5,5),H,H+3.2),belt(rect(x,y,7,5,5),H+2.9,.35,.3)) for x,y in((5146,3728.5),(5177,3731.5))];done('w444588869','Самал-1, дом 9/2',*C)
# ==================== «Евразия»: травертиновые карнизы и пилоны, синие витражи, верхний ярус отступом
p=orient(fp('w444483687').simplify(.25));w=fp('p837');C=mid(p);lo=low(C,p);H=19.6
def eur(p,H,cor,skip=None):
    for a,b in edges(p):
        if skip is not None and inside(skip,a,b,.6):continue
        L=math.dist(a,b);f=Face(a,b,lo,H);k=max(1,round(L/7.5))
        with made(TRAVERTINE):wall(a,b,lo,.5) if L>1 else None
        if L<3:
            with made(TRAVERTINE):wall(a,b,.5,H)
            continue
        facade(a,b,.5,4.4,1,'c.9 F '*k+'c.9',TERRACOTTA,SHOP,METAL);facade(a,b,4.4,H,3 if H<16 else 4,'c.9 F '*k+'c.9',TRAVERTINE,GLASS,METAL)
        with made(TRAVERTINE):[f.box(0,1,z,z+h,0,o) for z,h,o in cor]
eur(p,H,((4.2,.7,.6),(8.1,.5,.3),(14.6,1.3,.9),(14.2,.4,.5),(H-.9,1.2,1.)),shapely.union_all([w,fp('w444588869')]));roof(p,H,.6,.4)
w=orient(w);eur(w,14.4,((4.2,.7,.6),(8.1,.5,.3),(13.,1.4,.8)),shapely.union_all([p,fp('w444588869')]));roof(w,14.4,.6,.4)
S_=min((e for e in edges(p) if math.dist(*e)>5),key=lambda e:e[0][1]+e[1][1]);f=Face(S_[0],S_[1],lo,H)
from zone_signs import sign
g=p.minimum_rotated_rectangle;q=[(a,b) for a,b in edges(orient(g)) if side_of(a,b)=='s'][0];f=Face(*q,lo,H);sign(lambda u,z,o:f.at(u/f.L,z,o),'EURASIA',f.L*.55,H+.5,1.5,mat=SIGN_B,off=-.2,center=True)
q=affinity.scale(Point(5172,3690).buffer(1,24),9,20);q=affinity.rotate(q,6);ext(q,H,H+1.4);flat(q,H+1.4)
vents(p,H,4,3,5);done('w444483687','Торговый дом «Евразия»',*C,also=['p837'])
