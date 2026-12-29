"""Арбат (Жибек Жолы от Абылай хана до Назарбаева): дома 64/104, 81, 85, 98, 99 (дом Сейдалина), 72, 73 (школа № 54), 77А, основание башен 100, пристройка ЦУМа.
План — OSM, вид — панорамы Яндекса 2023–2024, ночь — вечерние фотографии. Источники — arbat.sources.json"""
import zonekit;zonekit.footprints((3900,6480,4460,6850))
from districts.kits.arbat import *
def at(i):p=orient(fp(i).simplify(.35));c=mid(p);return p,At(*c,ANG),c
# ==================== 81: девять этажей над витринами, кремовые панели, лоджии с розовой плиткой в шахматном порядке; торговая галерея к Арбату
p,A,C=at('w50652678');rose=lambda k,r:ACCENT if (k//2+r)%2 else AUTO
loggia=dict(step=3.35,cross=0,w=.5,lo=.3,hi=.82,bal=dict(cols=lambda m:[k for k in range(2,m-2) if k%5 not in(0,)],glaze=.62,alt=rose,out=.9,wide=1.))
bld(p,A,C,30.6,9,4.4,dict(step=3.35,w=.42,cross=0),{'s':loggia,'n':loggia},corn=.5,base='shop',cmat=AUTO)
g=A.box(-34.2,-24.2,60,-17.75);bt=rise(C,g);a,b=A.side('s',-34.2,-24.2,60,-17.75)
for k in 'sew':a,b=A.side(k,-34.2,-24.2,60,-17.75);z=min(base_at(C,a,b),1.6);wall(a,b,bt,z);shops(a,b,z,4.7,4.7,.5,GRAPHITE,1.1,.7,seed=5)
roof(g,4.7,.35,.3)
with made(GRAPHITE):band(g,4.3,4.75,.5)
finish('w50652678','Арбат, 81',C,['m9b57bcd52348','mce6521a0aa89'])
# ==================== 85: такой же дом вдоль Панфилова
p,A,C=at('w244071237');side_=dict(step=3.3,cross=0,bal=dict(cols=lambda m:[k for k in range(m) if k%5 in(1,2)],glaze=.6,alt=rose,out=.9,wide=1.))
bld(p,A,C,26.7,8,3.9,dict(step=3.3,w=.42),{'e':side_,'w':side_},corn=.5,base='shop',cmat=AUTO);finish('w244071237','Панфилова, 85',C)
# ==================== 64/104: серая штукатурка, редкие балконы, витрины под общим козырьком; к улице Байсеитовой — сплошные рифлёные балконы; стеклянная вставка
p,A,C=at('w166814203')
bld(p,A,C,17.7,4,4.4,dict(step=3.5,w=.4,lo=.24,hi=.78),{'n':dict(bal=dict(cols=lambda m:[k for k in range(m) if k%6==2],glaze=.1,mat=METAL,out=1.)),'w':dict(bal=dict(cols=lambda m:[k for k in range(m) if k%6==3],glaze=.1,mat=METAL)),
 'e':dict(bal=dict(cols=lambda m:range(m),glaze=.45,mat=CONCRETE,out=1.1,wide=1.))},corn=.5,base='shop',cmat=CONCRETE,pit=.3)
q=A.box(8,24,22,29.6);bt=rise(C,q);z=.6;side(q,bt,z);glass(q,z,15.4,2.3,(4.2,7.4,10.6,13.4),.14,.14)
with made(GRAPHITE):band(q,4.4,5.,.2);band(q,14.9,15.5,.25)
a,b=A.side('n',8,24,22,29.6);pan(a,b,box(1,5.3,13,8.2),.15,.35)
with made(SIGN_W):pan(a,b,box(2.2,6.2,11.8,7.2),.35,.42)
finish('w166814203','Арбат, 104',C,['m4e902e802089','w1233256964'])
# ==================== 98: двухэтажный дугой, медные пояса, янтарное стекло, буквы на крыше
p,A,C=at('w166814190');bt=rise(C,p);q=p.buffer(-1.1,join_style=2);side(p,bt,.7);flat(p,.7);glazing(q,.7,3.7,SHOP);flat(p,3.7,False)
for a,b in edges(p):
    if math.dist(a,b)>2:
        with made(WHITE):Face(a,b,.7,3.7).mull(3.1,.45,-1.,-.4)
with made(GOLD):side(p,3.7,4.7);band(p,4.55,4.75,.35);side(p,7.7,9.2);band(p,9.1,9.35,.3);slats([c for c in p.exterior.coords][:-1],3.75,4.65,.3,.07,.12)
glass(p.buffer(-.25,join_style=2),4.7,7.7,1.5,(6.2,),.1,.1,False);roof(p.buffer(-.1),9.2,.3,.3);q=A.box(-6,-10,9,3)
glass(q,9.2,12,2.2,(),.12,.1)
with made(METAL):band(q,11.8,12.1,.5)
a,b=A(-11.6,-3),A(-11.6,-3.1);E_=orient(p);c=[A(*w) for w in((-1.5,13.2),(-6.6,11.4),(-10.6,7.4),(-12.9,1.5))]
f=Face(c[0],c[-1],0,1);sign(lambda s,z,o:f.at(s/f.L,z,o),'TIROL',f.L/2,9.5,2.1,'serif',SIGN_O,.2,1.6,True)
with made(METAL):[beam(f.at(u,9.2,1.7),f.at(u,11.4,1.7),.08) for u in(.15,.35,.5,.65,.85)]
finish('w166814190','Арбат, 98',C,['mab910b54ab7e','m523ed695474f','m171c98e68665'])
# ==================== 100: терракотовое одноэтажное основание жилых башен с проездами и вход по широкой лестнице от фонтанов
p,A,C=at('w252584360');bt=rise(C,p);side(p,bt,.4);H=5.9
for a,b in edges(p):
    L=math.dist(a,b)
    if L<4:wall(a,b,.4,H);continue
    m=max(1,round(L/4.6));w=L/m;hs=[box((k+.5)*w-1.5,1.1,(k+.5)*w+1.5,4.3) for k in range(m)];wall(a,b,.4,H,hs,.5);frames(a,b,hs,.5,(.33,.66))
with made(STONE):band(p,H-.5,H,.3)
roof(p,H,.5,.4);e=A.box(-13,20,11,25.5);side(e,rise(C,e),.9);flat(e,.9);t=A.box(-11.5,18,9.5,22.5)
glazing(t,.9,4.6,SHOP);a,b=A.side('n',-11.5,18,9.5,22.5)
with made(TRAVERTINE):[ext(A.box(u-.5,22,u+.5,23.4),.9,4.8) for u in(-11.5,-6.2,-1,4.2,9.5)];ext(A.box(-13,18,11,24),4.8,6.9,True)
text(*A.side('n',-13,18,11,24),'BEELINE',5.4,.9,mat=SIGN_B)
steps(A,'n',-12,24,10,25.5,.9,7,.4,.15);finish('w252584360','Арбат, 100',C)
# ==================== 99: дом Сейдалина — охристые стены, белая резьба, фронтоны, галерея на колоннах вдоль Арбата и Панфилова
p,A,C=at('w258847861');u0,v0,u1,v1=-14.5,-16.3,14.5,16.2;Hh=8.6
bld(p,A,C,Hh,1,4.5,dict(step=3.2,w=.36,lo=.2,hi=.78,trim=.16,arch_=(0,)),{'n':dict(base='shop',shop=dict(step=4.8,pier=1.6,lit=.35,mat=AUTO)),'e':dict(base='shop',shop=dict(step=4.8,pier=1.6,lit=.2,mat=AUTO))},corn=.5,pit=.52,over=1.)
def gable(c,s,wd,ht):   # фронтон с подзорами: c — середина основания, s — сторона
    a,b=A.side(s,*c);L=math.dist(a,b);t=Polygon([(L/2-wd/2,Hh),(L/2+wd/2,Hh),(L/2,Hh+ht)]);pan(a,b,t,-2.5,.35)
    with made(WHITE):
        pan(a,b,t.buffer(.35,join_style=2).difference(t.buffer(-.25,join_style=2)).intersection(box(0,Hh-.1,L,99)),.35,.7);w=box(L/2-.55,Hh+.7,L/2+.55,Hh+2.2);pan(a,b,w.buffer(.2,join_style=2).difference(w),.35,.5)
    with made(PANE):pan(a,b,box(L/2-.5,Hh+.7,L/2+.5,Hh+2.2),.35,.4)
    m=lambda x,z,o:Face(a,b,0,1).at(x/L,z,o);x0,x1=L/2-wd/2-.5,L/2+wd/2+.5
    for x,sg in((x0,1),(x1,-1)):q=[m(x,Hh,.8),m(L/2,Hh+ht+.45,.8),m(L/2,Hh+ht+.45,-7),m(x,Hh,-7)];quad(*(q if sg<0 else q[::-1]))
for w in(-8.6,8.6):gable((u0+w+14.5-8,v0,u0+w+14.5+8,v1),'n',7.4,3.);gable((u0,v0+w+16.2-8,u1,v0+w+16.2+8),'e',7.4,3.)
with made(WHITE):   # галерея: колонны, балка с зубчатым подзором, навес
    P=[A(u,v1+2.4) for u in np.linspace(-14,16.6,8)]+[A(u1+2.2,v) for v in np.linspace(11,-15,7)]
    for x in P:z=gz(*x)-gz(*C);rd(*x,z-.3,4.2,.24,10);ext(rect(*x,.75,.75,ANG),z-.3,z+.35)
    L_=A.poly((u0,v1),(u1,v1),(u1,v0),(u1+2.6,v0),(u1+2.6,v1+2.8),(u0,v1+2.8));ext(L_,4.2,4.65,True)
    for (a,b) in((A(u1+2.6,v1+2.85),A(u0,v1+2.85)),(A(u1+2.65,v0),A(u1+2.65,v1+2.8))):
        L=math.dist(a,b);m=round(L/.7);pan(a,b,U([Polygon([(k*L/m,4.22),((k+1)*L/m,4.22),((k+.5)*L/m,3.85)]) for k in range(m)]),-.12,-.02)
    for (a,b) in((A(u1+.02,v1+.02),A(u0,v1+.02)),(A(u1+.02,v0),A(u1+.02,v1))):   # резной подзор под карнизом
        L=math.dist(a,b);m=round(L/.55);pan(a,b,U([Polygon([(k*L/m,Hh-.5),((k+1)*L/m,Hh-.5),((k+.5)*L/m,Hh-1.)]) for k in range(m)]),.02,.14)
finish('w258847861','Дом Сейдалина',C,['m4e5095ea19bc'])
# ==================== 72: шесть этажей, пилястры, широкие окна, рваный красный камень в цоколе; на углу стеклянная галерея с латунным карнизом
q=U([fp('w27482313').buffer(.6,join_style=2),fp('w27482316').buffer(.6,join_style=2)]).buffer(-.6,join_style=2);q=orient(q.simplify(.5));C=mid(q);A=At(*C,ANG)
big=dict(step=5.4,w=.74,lo=.2,hi=.76,bars=(.2,.4,.6,.8),cross=.66,extra=pilasters(5.4,.8,.3,AUTO))
bld(q,A,C,22.4,5,4.6,big,{},corn=.7,cmat=AUTO,plinth=TERRACOTTA)
x=A.bounds(q);g=(x[0]-3,x[3]-15,x[0]+17,x[3]+3)   # угол Арбата и Панфилова
r=A.box(*g).difference(q);r=orient(max(pp(r),key=lambda s:s.area));bt=rise(C,r);v=r.buffer(-.01)
with made(TERRACOTTA):side(r,bt,.9)
glazing(r,.9,3.9,SHOP);side(r,3.9,4.4);glass(r,4.4,7.4,1.7,(5.9,),.12,.12,False);flat(r,7.4)
for a,b in edges(r):
    if math.dist(a,b)>2:
        with made(GRAPHITE):Face(a,b,.9,3.9).mull(2.6,.16,0,.12)
with made(GOLD):band(r,7.2,7.9,.6);band(r,4.,4.3,.25)
for s in 'nw':
    a,b=A.side(s,*g);L=math.dist(a,b)
    with made(SIGN_R):Face(a,b,0,1).box(.12,.8,3.95,4.25,.3,.36)
finish('w27482313','Арбат, 72',C,['w27482316'])
# ==================== 73: школа № 54 — светлые стены, арочные окна третьего этажа, аттик, портик со входом
p,A,C=at('w27482801');ar=dict(step=3.35,w=.42,lo=.22,hi=.8,trim=.1,arch_=(1,))
bld(p,A,C,13.6,3,4.2,ar,corn=.7,pit=.3,over=.5)
for u0,u1,t in((-12,10.6,17.2),(-50.2,-39.2,16.2),(38,49.4,16.2)):   # приподнятые средняя и крайние части
    g=(u0,-11.7 if u0<-20 else -10.2 if u0>20 else -8.75,u1,10.9);b_=A.box(*g)
    for s in 'senw':upper(*A.side(s,*g),13.5,t,1,3.4,.36,.3,.7)
    with made(WHITE):band(b_,t-.5,t,.55)
    pitch(b_,t,.3,.5)
a,b=A.side('s',-12,-12.4,10.6,-8.8)
with made(WHITE):
    ext(A.box(-11,-12.4,9.6,-8.8),4.3,5.1,True)
    for u in(-10.4,-6.4,-2.6,1.2,5.,9.):x=A(u,-11.8);sq(*x,gz(*x)-gz(*C)-.2,4.3,.55,ANG,.2)
rail([A(-10.8,-9),A(-10.8,-12.2),A(9.4,-12.2),A(9.4,-9)],5.1,.9,1.6);steps(A,'s',-9,-12.4,8,-8.8,.45,2)
finish('w27482801','Школа № 54',C)
# ==================== 77А: каменный одноэтажный с маркизами у школы
p,A,C=at('w1240066636');b_=pp(p.difference(fp('w27482801').buffer(.15)));q=orient(max(b_,key=lambda s:s.area).simplify(.3));H=5.8;bt=rise(C,q)
for i,(a,b) in enumerate(edges(q)):
    k=way(A,a,b);z=min(base_at(C,a,b),1.8);L=math.dist(a,b)
    with made(STONE):wall(a,b,bt,z)
    if L>4 and k in 'sw':shops(a,b,z,4.4,4.6,1.3,AUTO,.9,.7,awn=1,seed=i);wall(a,b,4.4,H)
    else:wall(a,b,z,H)
with made(TRAVERTINE):band(q,H-.4,H,.4);band(q,4.35,4.6,.15)
roof(q,H,.5,.3);finish('w1240066636','Арбат, 77А',C)
# ==================== ЦУМ: стеклянная пристройка с синей кровлей к улице Байсеитовой, большой экран к Арбату, вывеска галереи
A=At(4008.7,6742.3,5.87);C=A(55,0);g=(48.7,-35.5,62,36);q=A.box(*g);bt=rise(C,q);side(q,bt,.6);glazing(q,.6,4.2,SHOP);glass(q,4.2,16.4,2.4,(8.2,12.3),.16,.16,False)
with made(GRAPHITE):band(q,3.9,4.7,.4);band(q,15.9,16.8,.25)
pitch(q,16.8,.12,.1)
a,b=A(11,-37.75),A(44,-37.75);f=Face(a,b,0,1)
with made(WHITE):f.box(0,1,6.2,16.4,0,.5)
with made(SIGN_B):f.box(.02,.98,6.6,16.,.5,.56)
with made(SIGN_W):pan(a,b,U([Point(11,11.2).buffer(3.1),Point(20,11.6).buffer(1.5),Point(24.6,10.4).buffer(2.2),box(2.5,7.4,30.5,7.9)]),.56,.6)
with made(SIGN_O):pan(a,b,U([Point(11,11.2).buffer(1.9),Point(24.6,10.4).buffer(1.2)]),.6,.64)
finish('arbat-tsum','ЦУМ, пристройка и экран',C)
