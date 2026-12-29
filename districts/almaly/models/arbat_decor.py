"""Знаки и малые формы Арбата и Панфилова: арка-кольцо «Жібек Жолы», буквы OQY с книгой, расписные яблоки, многогранники и горка,
стеклянные навесы метро «Алмалы», каскад у башен. Места — засечки с панорам Яндекса 2024 и спутник 23.10.2025. Источники — arbat.sources.json"""
import zonekit;zonekit.footprints((4100,5480,4120,5490))
from districts.kits.arbat import *
from zonetools import slabz
Z=lambda x,y,C:gz(x,y)-gz(*C)
# ==================== кольцо «Жібек Жолы» на углу Панфилова
C=(4236.,6695.5);A=At(*C,20.);a,b=A(-2.4,-.3),A(2.4,-.3);f=Face(a,b,0,1);P=[(2.4+1.95*math.cos(t),1.75+1.95*math.sin(t)) for t in np.linspace(math.radians(-58),math.radians(238),33)]
g=Polygon(P+[(2.4+1.35*math.cos(t),1.75+1.35*math.sin(t)) for t in np.linspace(math.radians(238),math.radians(-58),33)])
with made(TERRACOTTA):slabz(g,lambda u,v,z:[*A(u-2.4,v),z],-.3,.3)
with made(TEAL):slabz(box(.1,1.55,4.7,2.75),lambda u,v,z:[*A(u-2.4,v),z],-.38,.38)
sign(lambda s,z,o:f.at(s/f.L,z,o),'Жібек Жолы',2.4,1.98,.5,'times',SIGN_W,.05,.1,True);a,b=A(2.4,.3),A(-2.4,.3);f=Face(a,b,0,1);sign(lambda s,z,o:f.at(s/f.L,z,o),'Жібек Жолы',2.4,1.98,.5,'times',SIGN_W,.05,.1,True)
with made(CONCRETE):ext(A.box(-1.6,-.5,1.6,.5),-.5,.14)
finish('arbat-ring','Знак «Жібек Жолы»',C)
# ==================== OQY: гранитные буквы с узором и раскрытая книга на деревянном подиуме
C=(4325.,6719.6);A=At(*C,5.8)
with made(TIMBER):ext(A.box(-4.9,-.9,4.9,.9),-.6,.55)
a,b=A(-4.7,-.25),A(4.7,-.25);f=Face(a,b,0,1);sign(lambda s,z,o:f.at(s/f.L,z,o),'OQY',6.4,.6,1.75,'black' if 'black' in __import__('zone_signs').FONTS else 'bold',CONCRETE,.45,-.4,True,1.15)
with made(GOLD):
    for s in(-1,1):
        X=[A(-3.4+s*u,-.5+.45*(u/1.2)**.5) for u in np.linspace(0,1.25,7)]
        for p,q in zip(X,X[1:]):quad([*p,.6],[*q,.6],[*q,2.2],[*p,2.2]);quad([*q,.6],[*p,.6],[*p,2.2],[*q,2.2])
finish('arbat-oqy','Буквы OQY и книга',C)
# ==================== яблоки: гранёные шары с ямкой и хвостиком, пояс узора
for i,x,y,r in(('panfilov-apple-1',4337.5,5516.,1.25),('panfilov-apple-2',4328.5,5666.,1.1),('panfilov-apple-3',4322.,5757.,1.15)):
    C=(x,y);pr=[(r*.35,.02),(r*.72,r*.22),(r*.97,r*.75),(r,r*1.15),(r*.86,r*1.6),(r*.5,r*1.83),(r*.2,r*1.74),(0,r*1.62)];lathe(x,y,pr,28)
    with made(ACCENT):
        for k in range(14):t=k*TAU/14;lathe(*pol(C,r*.985,t),[(0,r*.85),(.13,r*.98),(0,r*1.12)],5,False);lathe(*pol(C,r*.88,t+.22),[(0,r*1.42),(.1,r*1.52),(0,r*1.6)],4,False);lathe(*pol(C,r*.82,t+.22),[(0,r*.3),(.1,r*.4),(0,r*.5)],4,False)
    with made(TIMBER):beam([x,y,r*1.6],[x+.12,y,r*2.15],.09)
    with made(CONCRETE):ext(disc(C,r*.62,16),-.4,.05)
    finish(i,'Яблоко',C)
# ==================== игровые многогранники из металлических пятиугольников и скалодром с горкой
def dodeca(x,y,z,r):
    g=(1+5**.5)/2;V=np.array([(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)]+[p for a in(-1/g,1/g) for b in(-g,g) for p in((0,a,b),(a,b,0),(b,0,a))],float)/3**.5
    from scipy.spatial import ConvexHull
    h=ConvexHull(V);G={}
    for s,e in zip(h.simplices,h.equations):G.setdefault(tuple(np.round(e[:3],3)),set()).update(s)
    for j,(n,s) in enumerate(G.items()):
        n=np.array(n);q=V[list(s)];c=q.mean(0);u=q[0]-c;u/=np.linalg.norm(u);w=np.cross(n,u);q=q[np.argsort([math.atan2((v-c)@w,(v-c)@u) for v in q])]
        with made(SIGN_B if j%6==2 else SILVER):[T([[c*r+(x,y,z),q[k]*r+(x,y,z),q[(k+1)%5]*r+(x,y,z)]]) for k in range(5)]
        with made(BLACK):[beam(q[k]*r*1.01+(x,y,z),q[(k+1)%5]*r*1.01+(x,y,z),.07) for k in range(5)]
def den(i,C,A,slide):
    for u,v,z,r in((0,0,1.05,1.25),(2.2,.3,1.05,1.25),(1.,.4,2.75,1.2)):x=A(u,v);dodeca(*x,z,r)
    if slide:
        D=lambda u,v,z=None:A(u,v,z)
        with made(GRAPHITE):
            [ext(Point(*A(u,v)).buffer(.08,quad_segs=2),-.3,3.4) for u in(-7,-5.6) for v in(-.8,.8)];ext(A.box(-7,-.8,-5.6,.8),1.7,1.8,True);[ext(Point(*A(u,.2)).buffer(.08,quad_segs=2),-.3,3.) for u in(-3.8,-3.2)];beam(A(-5.6,.2,3.),A(-3.2,.2,3.),.1);beam(A(-5.6,-.4,3.),A(-3.2,.2,3.),.1)
        with made(SIGN_B):ext(A.box(-7.05,-.85,-5.55,.85),3.2,3.45,True)
        with made(SIGN_R):ext(A.box(-6.9,-.86,-5.7,-.8),1.8,2.6)
        with made(SILVER):
            for p,q in((A(-7,0,1.8),A(-9.6,0,.35)),):beam(p,q,.75,.06);[beam([*A(-7,s)[:2],2.],[*A(-9.6,s)[:2],.55],.07,.3) for s in(-.4,.4)]
        lathe(*A(-12,.3),[(1.5,.35),(1.65,.42),(1.5,.5),(1.38,.42),(1.5,.35)],20)
    finish(i,'Игровой комплекс',C)
C=(4278.,6694.6);den('arbat-play',C,At(*C,5.8),True);C=(4329.,5653.);den('panfilov-play',C,At(*C,ANG),False)
# ==================== стеклянные навесы над входами метро «Алмалы»: наклонная кровля на стальных рёбрах, гранитный борт
for i,C,s in(('almaly-canopy-1',(4354.,5568.),1),('almaly-canopy-2',(4351.,5505.),-1)):
    A=At(*C,ANG);w,l=2.8,10.5;zt=lambda v:2.1+1.5*(s*v/l+1)/2;b0=-2.
    with made(STONE):
        for u in(-w,w):ext(A.box(u-.2,-l,u+.2,l),b0,.75,True)
        ext(A.box(-w,-s*l-.2 if s>0 else l-.2,w,-s*l+.2 if s>0 else l+.2),b0,.75,True)
    with made(TEAL):
        for u in(-w,w):
            q=[A(u,-l,.75),A(u,l,.75),A(u,l,zt(l)),A(u,-l,zt(-l))];quad(*q);quad(*q[::-1])
        q=[A(-w-.3,-l-.4,zt(-l)),A(w+.3,-l-.4,zt(-l)),A(w+.3,l+.4,zt(l)),A(-w-.3,l+.4,zt(l))];quad(*q);quad(*q[::-1])
    with made(METAL):
        for v in np.linspace(-l,l,9):[beam(A(u,v,.7),A(u,v,zt(v)),.1) for u in(-w,w)];beam(A(-w-.3,v,zt(v)),A(w+.3,v,zt(v)),.12)
        for u in(-w,0,w):beam(A(u,-l,zt(-l)),A(u,l,zt(l)),.1)
    a,b=(A(w,l+.2),A(-w,l+.2)) if s>0 else(A(-w,-l-.2),A(w,-l-.2));f=Face(a,b,0,1)
    with made(SIGN_R):f.box(.38,.62,zt(s*l)+.1,zt(s*l)+1.,-.1,.1)
    with made(SIGN_W):sign(lambda q,z,o:f.at(q/f.L,z,o),'M',w,zt(s*l)+.28,.55,'bold',SIGN_W,.05,.14,True)
    finish(i,'Вход в метро «Алмалы»',C)
# ==================== каскады у башен: три белые чаши и ступенчатый лабиринт из светлого камня
C=(4140.5,6669.);A=At(*C,4.9)
with made(TRAVERTINE):
    for k,u in enumerate((-6.6,0,6.6)):
        q=A.box(u-3.1,-3,u+3.1,3);z=.75-.2*k;r=q.difference(q.buffer(-.35,join_style=2));side(r,-1.,z);flat(r,z);
        with made(CLEAR):flat(q.buffer(-.3,join_style=2),z-.15)
finish('arbat-cascade-1','Фонтан, три чаши',C)
C=(4174.6,6670.3);A=At(*C,4.9)
with made(TRAVERTINE):
    for k,(u0,v0,u1,v1) in enumerate(((-8.4,-8.8,8.4,8.6),(-8.4,-8.8,8.4,5.4),(-8.4,-8.8,3.,2.),(-8.4,-8.8,-1,-1.6))):q=A.box(u0,v0,u1,v1);ext(q,-1.,.25+.32*k);c=q.difference(q.buffer(-.3,join_style=2));ext(c,.25+.32*k,.42+.32*k)
    with made(CLEAR):flat(disc(A(3.6,-4.4),3.1,28),.85);flat(A.box(-8,2.2,8,5.),.72)
    for r in(3.4,2.5):q=disc(A(3.6,-4.4),r,28);ext(q.difference(disc(A(3.6,-4.4),r-.3,28)),.4,1.05+(3.4-r)*.3)
    for j in range(5):ext(A.box(-6.8+j*2.2,-3+(j%2)*1.6,-6.4+j*2.2,1.8+(j%2)*1.6),.8,1.25)
finish('arbat-cascade-2','Фонтан, каменный лабиринт',C)
# ==================== красный купольный киоск с кофе у дома 102
C=(4300.5,5984.)
lathe(*C,[(1.9,-.3),(1.95,.2),(2.05,1.),(1.95,1.9),(1.55,2.7),(.9,3.2),(0,3.4)],24)
A=At(*C,ANG)
with made(SHOP):ext(A.box(1.2,-1.,2.12,1.),1.,2.1)
with made(METAL):ext(A.box(1.1,-1.15,2.5,1.15),2.1,2.2,True)
finish('panfilov-kiosk','Киоск',C)
