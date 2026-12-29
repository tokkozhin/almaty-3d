"""Достык, 128–140, восточная сторона проспекта: дугообразный дом 132, белый с голубыми балконами 128, БЦ «Пионер-2» и «Пионер-3», дома 138, офис «HUB».
Контуры и высоты — OSM, крыши — снимок Esri, фасады — панорамы Яндекса 2024 (dostyk_pioneer.sources.json)."""
import zonekit;zonekit.footprints((5360,3660,5560,3980))
from districts.kits.bays import *
def crown(p,H,h=1.1,b=True):
    if b:belt(p,H-.45,.5,.4)
    roof(p,H,h,.35)
def hall(p,a,H,w=5,l=4,h=2.8):c=p.representative_point();q=rect(c.x,c.y,w,l,a);ext(q,H,H+h);belt(q,H+h-.3,.3,.3)
# ==================== дом 132: пять секций дугой, стеклянные эркеры с ротондами, цоколь из коричневого камня; крыши ступенями вниз к северу
S=[('w1458785469',31.2),('p796',28.2),('p797',25.2),('p798',22.2)];Q={i:fp(i) for i,_ in S};C=mid(shapely.union_all(list(Q.values())));zc=gz(*C);Z=dict(S)
tops={};z0c=gz(*Q['w1458785469'].centroid.coords[0])-zc
for i,h in S:g=Q[i].centroid;tops[i]=gz(g.x,g.y)-zc+h-1.4
for i,h in S:
    p=Q[i];T1=tops[i];c=p.centroid;B=gz(c.x,c.y)-zc+7.4;n=round((T1-B)/3.05);lo=low(C,p)
    for a,b in edges(p):
        L=math.dist(a,b);nb=[j for j in Q if j!=i and inside(Q[j],a,b,.6)]
        if nb:
            z=tops[nb[0]]
            if z<T1:wall(a,b,z-.1,T1)
            continue
        f=Face(a,b,lo,T1);g=Face(a,b,lo,B);k=max(1,round(L/4))
        with made(STONE):wall(a,b,lo,B,[box((j+.14)*L/k,B-7.2,(j+.86)*L/k,B-4.3) for j in range(k)]+[box((j+.2)*L/k,B-3.2,(j+.8)*L/k,B-.9) for j in range(k)] if L>3 else [],.3)
        with made(PLASTER):f.box(0,1,B-4.1,B-3.6,0,.5);f.box(0,1,B-.5,B+.25,0,.7)
        spec='w w' if L<9 else 'w C4 w w' if L<15 else 'w C4 w w C4 w' if L<21 else 'w C4 w w w C4 w'
        facade(a,b,B+.25,T1,n,spec,AUTO,GLASS,PLASTER)
        for t,u0,u1,_ in tokens(spec,L):   # охристые ротонды над эркерами
            if t=='C':
                P=[tuple(q) for q in bow(f,u0-.1,u1+.1,1.15,8)];ledge(f,P,T1,T1+1.6,ACCENT);x=f.at((u0+u1)/2/L,0,-.8);x=x[:2]
                with made(ACCENT):lathe(*x,[(1.8,T1),(1.8,T1+1.6),(2.05,T1+1.7),(2.05,T1+1.95),(1.1,T1+2.4),(0,T1+2.5)],20)
        with made(ACCENT):f.box(0,1,T1-.35,T1+.1,0,.35)
    roof(p,T1,1.,.35);r=p.minimum_rotated_rectangle.exterior.coords;hall(p,math.degrees(math.atan2(r[1][1]-r[0][1],r[1][0]-r[0][0])),T1)
g=fp('p799');lo=low(C,g)   # терраса у подножия: гранит, балюстрада; следует за рельефом
for a,b in edges(g.simplify(.3)):
    za,zb=(gz(*q)-zc+3.1 for q in(a,b));L=math.dist(a,b)
    with made(STONE):quad([*a,lo],[*b,lo],[*b,zb],[*a,za])
    if L>2:
        f=Face(a,b,lo,za,zb)
        with made(PLASTER):quad([*a,za-.3],[*b,zb-.3],[*b,zb+.05],[*a,za+.05])
        with made(METAL):beam([*a,za+1.],[*b,zb+1.],.08);[beam(f.at(u,za+(zb-za)*u,-.1),f.at(u,za+(zb-za)*u+1.,-.1),.06) for u in np.arange(.5,L,1.8)/L]
for t in cut(g):T([[[*q,gz(*q)-zc+3.1] for q in t]])
done('w1458785469','Достык, 132',*C,also=['p796','p797','p798','p799'])
# ==================== дом 128: белая плитка, голубые балконы, секции 16–19 этажей на гранитном стилобате
S=[('p794',47.5),('p793',50.5),('p791',53.5),('w1458785454',56.5),('p792',53.5)];Q={i:fp(i) for i,_ in S};C=mid(shapely.union_all(list(Q.values())));lo=low(C,fp('w1458785460'));POD=5.9
for i,h in S:
    p=Q[i];T1=h-1.4;n=round((T1-POD)/3.);top=dict(S)
    for a,b in edges(p.simplify(.25)):
        L=math.dist(a,b);nb=[j for j in Q if j!=i and inside(Q[j],a,b,.5)]
        if nb:
            z=top[nb[0]]-1.4
            if z<T1:wall(a,b,z-.1,T1)
            continue
        spec='c' if L<1.6 else 'w' if L<3.2 else 'O' if L<5.6 else 'w O3.6' if L<8.5 else 'w O3.8 w' if L<13 else 'w O3.8 w w O3.8 w' if L<20 else 'w O3.6 w W w O3.6 w W w O3.6 w'
        with made(STONE):wall(a,b,lo,POD)
        facade(a,b,POD,T1,n,spec,AUTO,GLASS,PLASTER)
    crown(p,T1);c=p.representative_point();R=3.4;r=rect(c.x,c.y,7.4,7.4,0).intersection(p.buffer(-1));ext(r,T1,T1+3.4);belt(orient(max(pp(r),key=lambda q:q.area)),T1+3.,.4,.35)
    if i!='p792':   # решётчатые венцы на лестничных башнях
        x,y=r.centroid.coords[0]
        with made(METAL):
            for z in(4.6,5.7):[beam([x+R*math.cos(t),y+R*math.sin(t),T1+z],[x+R*math.cos(t+.35),y+R*math.sin(t+.35),T1+z],.1) for t in np.arange(0,6.28,.3491)]
            [beam([x+R*math.cos(t),y+R*math.sin(t),T1+3.4],[x+R*math.cos(t),y+R*math.sin(t),T1+5.7],.1) for t in np.arange(0,6.28,.6981)]
p=orient(fp('w1458785460').simplify(.2));body=shapely.union_all(list(Q.values()))
for a,b in edges(p):
    if inside(body,a,b,.4):continue
    L=math.dist(a,b);k=max(1,round(L/5));f=Face(a,b,lo,POD)
    with made(TRAVERTINE):wall(a,b,lo,POD,[box((j+.25)*L/k,2.9,(j+.75)*L/k,4.2) for j in range(k)] if L>3 else [],.25)
    with made(TERRACOTTA):f.box(0,1,POD-.9,POD+.1,0,.3);[f.box(max(0,j/k-.3/L),min(1,j/k+.3/L),lo,POD-.9,0,.22) for j in range(k+1)] if L>3 else None
q=p.difference(body.buffer(.02));flat(q,POD);rail(ccw(p.buffer(-.3).simplify(.3).exterior.coords[:-1]) if p.buffer(-.3).geom_type=='Polygon' else [],POD,1.1,2.4,True)
done('w1458785454','Достык, 128',*C,also=['p791','p792','p793','p794','w1458785460'])
# ==================== «Пионер-2» и «Пионер-3»: стеклянные углы, между ними каменная стена с двумя осями окон
for i,name,H,n in(('w1458785471','БЦ «Пионер-2»',38.6,11),('w1458785470','БЦ «Пионер-3»',42.,12)):   # высота — по панораме: корпус 134 ниже соседа на этаж
    p=orient(fp(i).simplify(.35));C=mid(p);lo=low(C,p)
    for a,b in edges(p):
        L=math.dist(a,b);facade(a,b,lo,4.,1,'F' if L>1.6 else 'c',STONE,GLASS)
        if L>9:facade(a,b,4.,H,n-1,'F2.2 c.7 w w c.7 F2.2',AUTO,GLASS)
        elif L>1.6:facade(a,b,4.,H,n-1,'F',AUTO,GLASS)
        else:wall(a,b,4.,H)
    with made(SILVER):belt(p,H-.5,.6,.25);belt(p,3.7,.5,.5)
    roof(p,H,1.2,.35);hall(p,0,H,9,6,3.4);vents(p,H,3,7,0);done(i,name,*C)
# ==================== дом 138: песчаник, зелёные витражи между окнами, цоколь из бурого гранита с галереей
def sand(i,name,H,n,pick,simp,hold=.2):
    p=orient(fp(i).simplify(simp));C=mid(p);lo=low(C,p);B=7.6
    for a,b in edges(p):
        L=math.dist(a,b);s=pick(L);k=max(1,round(L/4))
        with made(STONE):wall(a,b,lo,B,[box((j+.2)*L/k,z,(j+.8)*L/k,z+h) for j in range(k) for z,h in((.6,2.5),(4.8,2.))] if L>3 else [],.25)
        facade(a,b,B,H,n,s,AUTO,TEAL,METAL,(1.5,1.35))
    q=p.buffer(1.3,join_style=2)
    with made(STONE):ext(q,3.7,4.1,True)
    rail(ccw(q.buffer(-.1,join_style=2).simplify(.2).exterior.coords[:-1]),4.1,1.,2.4,True);belt(p,B-.1,.45,.3);belt(p,B+(H-B)*.18,.25,.08);crown(p,H,1.2);hall(p,0 if n>13 else 18,H,8,5,3.2);vents(p,H,4,5,0);done(i,name,*C)
sand('w1458785472','Достык, 138, блок 1',53.4,15,lambda L:'c' if L<2 else 'w' if L<5 else 'w F2.4 w',.3)
sand('w1458785473','Достык, 138, блок 2',41.8,11,lambda L:'c' if L<2 else 'w' if L<4 else 'w w' if L<8 else 'w w w w' if L<20 else 'w F2.3 '*round(L/6.6)+'w w',1.2)
# ==================== офис на Достыке, 140: три этажа синего витража нависают над двумя этажами бетонных рам
p=orient(fp('w1458785483').simplify(.5));C=mid(p);lo=low(C,p);H=19.4;q=p.buffer(1.1,join_style=2)
for a,b in edges(p):
    L=math.dist(a,b);k=max(1,round(L/4.2));f=Face(a,b,lo,7.8)
    with made(CONCRETE):wall(a,b,lo,7.8,[box((j+.13)*L/k,1.,(j+.87)*L/k,7.2) for j in range(k)] if L>3 else [],.6)
    with made(METAL):[f.box((j+.13)/k,(j+.87)/k,z,z+.12,-.55,-.4) for j in range(k) for z in(3.,4.2,5.6)] if L>3 else None
for a,b in edges(orient(q)):facade(a,b,7.8,H,3,'F',AUTO,GLASS,SILVER)
flat(orient(q),7.8,False);belt(orient(q),H-.4,.45,.2);roof(orient(q),H,.9,.3)
W=max((e for e in edges(p) if e[0][0]+e[1][0]<2*C[0]),key=lambda e:math.dist(*e));f=Face(*W,lo,H);L=f.L   # вход: белый портал и каменная рама над ним
with made(WHITE):f.box(.40,.64,4.6,7.6,.2,3.2)
with made(CONCRETE):f.box(.44,.6,17.,H+2.4,.8,1.9);f.box(.44,.46,7.6,17.,1.,1.8);f.box(.58,.6,7.6,17.,1.,1.8)
with made(STONE):[f.box(.42,.62,lo,.9-.3*s,0,3+.45*s) for s in range(3)]
from zone_signs import sign
sign(lambda u,z,o:f.at(u/L,z,o),'HUB',L*.52,5.2,1.7,mat=ACCENT,off=3.2,center=True)
vents(p,H,4,6,15);hall(p,15,H,8,6,2.6);done('w1458785483','Бизнес-центр HUB, Достык, 140',*C)
