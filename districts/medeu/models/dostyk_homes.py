"""Жилые дома вокруг гостиницы «Казахстан»: Достык 48, 50, 69, 71, Курмангазы 11, Зенкова 96, Абая 15, ЖК «Эксклюзив Стар» и магазины у их стен.
Контуры — OSM, крыши — снимок Esri, фасады — панорамы Яндекса 2024 (dostyk_homes.sources.json)."""
import zonekit;zonekit.footprints((5080,4600,5700,5120))
from districts.kits.bays import *
from districts.kits.republic import pan
from zone_signs import sign
def side_of(a,b):   # куда смотрит стена: s n w e
    d=np.subtract(b,a);n=(d[1],-d[0]);return('e' if n[0]>0 else 'w') if abs(n[0])>abs(n[1]) else('n' if n[1]>0 else 's')
def times(s,L,step):return ' '.join([s]*max(1,round(L/step)))   # секция повторяется вдоль стены
def text(a,b,t,u,z,h,font,m,o=.1):f=Face(a,b,0,1);sign(lambda x,y,q:f.at(x/f.L,y,q),t,u*f.L,z,h,font,m,.12,o,center=True)
def top(p,H,par=.8,hut=22):   # кровля с парапетом и будками выходов вдоль длинной оси
    roof(p,H,par,.3);r=np.array(p.minimum_rotated_rectangle.exterior.coords);k=int(np.argmax(np.hypot(*(r[1:]-r[:-1]).T)));e=r[k+1]-r[k];L=np.hypot(*e);d=e/L;an=math.degrees(math.atan2(d[1],d[0]));c=np.array(p.centroid.coords[0]);m=max(1,round(L/hut))
    for i in range(m):
        q=rect(*(c+d*((i+.5)/m-.5)*L),4.2,3.2,an)
        if p.buffer(-1).contains(q):ext(q,H,H+2.3);flat(orient(q.buffer(.2,join_style=2)),H+2.32)
def slab(i,name,G,H,n,spec,shop=(),win=(1.7,1.45),joints=0,also=()):
    """прямой корпус: spec — строка на каждую сторону света; shop — стороны с витринами внизу; joints — шаг швов на глухих торцах"""
    p=orient(fp(i).simplify(.3));C=mid(p);lo=low(C,p);zs=max(gz(*q[:2]) for q in p.exterior.coords)-gz(*C);G+=max(0,min(zs,1.5))
    for a,b in edges(p):
        L=math.dist(a,b);s=side_of(a,b);t=spec.get(s,'c');t=t if isinstance(t,str) else times(t[0],L,t[1])
        if s in shop and L>6:
            f=Face(a,b,lo,G);k=max(2,round(L/3.4))
            with made(SHOP):f.pane(m=SHOP)
            with made(GRAPHITE):f.mull(L/k,.3,0,.25);f.box(0,1,G-1.1,G-.05,0,.7)
        else:
            with made(STONE):wall(a,b,lo,G)
        facade(a,b,G,H,n,t if L>2.5 else 'c',win=win)
        if joints and t[0]=='c' and ' ' not in t and L>6:
            f=Face(a,b,G,H)
            with made(CONCRETE):
                for z in np.arange(G+joints,H,joints):f.box(0,1,z,z+.03,0,.012)
                for u in np.arange(joints,L-.5,joints):f.box((u-.015)/L,(u+.015)/L,G,H,0,.012)
    top(p,H)
    return p,C,lo,G
# ==================== девятиэтажки Достык 48 и 50: светлая панель, ряды остеклённых лоджий, внизу магазины
def nine(i,name,spec,**k):p,C,lo,G=slab(i,name,1.4,28.2,9,spec,win=(2.2,1.5),joints=2.98,**k);return p,C,lo,G
LONG=('W A6 W w A3.4 w',22.8);YARD=('w w B3.4 w d w',19)
p,C,lo,G=nine('w1454669210','Достык 48',{'w':LONG,'e':YARD})
# аркада «Navat» и низкие магазины вдоль проспекта
q=orient(fp('w1454669320'));zq=gz(*mid(q))-gz(*C)
with made(TRAVERTINE):
    ext(q,zq+3.9,zq+5.4,True);belt(q,zq+5.3,.35,.3);flat(q,zq+5.62)
glazing(orient(q.buffer(-2,join_style=2)),zq-1.5,zq+3.9,SHOP)
for a,b in edges(q):
    L=math.dist(a,b);m=max(1,round(L/3.9));f=Face(a,b,0,1)
    for j in range(m):
        x,y,_=f.at((j+.5)/m,0,-.5)
        with made(TRAVERTINE):lathe(x,y,[(.34,zq-1),(.34,zq+.3),(.27,zq+.4),(.24,zq+3.5),(.38,zq+3.9)],12)
    if side_of(a,b)=='w':text(a,b,'NAVAT',.3,zq+4.2,.8,'serif',SIGN_O);text(a,b,'ЧАЙХАНА',.72,zq+4.25,.65,'times',SIGN_O)
q=orient(fp('w752515252'));zq=gz(*mid(q))-gz(*C);shops(q,zq-1.5,zq+3.7,3.4,GRAPHITE);ext(orient(q.buffer(.5,join_style=2)),zq+3.7,zq+4.5,True);flat(q,zq+4.52)
a,b=max(edges(q),key=lambda e:math.dist(*e)*(side_of(*e)=='w'));text(a,b,'HALYK BANK',.5,zq+3.8,.5,'bold',SIGN_W,.6)
e=max(edges(p),key=lambda e:math.dist(*e)*(side_of(*e)=='w'));f=Face(*e,lo,4.6)   # чёрная витрина MonAmie у южного конца
with made(BLACK):f.box(.74,.995,lo,4.4,0,2.6)
with made(SHOP):quad(f.at(.745,.3,2.62),f.at(.99,.3,2.62),f.at(.99,3.3,2.62),f.at(.745,3.3,2.62))
text(*e,'MonAmie',.87,3.55,.55,'serif',SIGN_W,2.65)
done('w1454669210','Достык 48',*C,also=['w1454669320','w752515252'])
p,C,lo,G=nine('w51155809','Достык 50',{'s':('A6 w A3.4 W w',18.4),'n':YARD,'w':'c.5 O O c.5','e':'c'})
f=Face(*max(edges(p),key=lambda e:math.dist(*e)*(side_of(*e)=='w')),lo,28)   # углы балконов в торце соединены боковыми стенками
with made(PLASTER):f.box(-.02,.02,4.4,28.2,0,1.05);f.box(.485,.515,4.4,28.2,0,1.0)
for i,z,h,m,t in(('w1454669209',0,4.2,GRAPHITE,'PARADISE'),('w886135558',0,4.6,TIMBER,'SHECKER')):   # кафе вдоль Курмангазы
    q=orient(fp(i));zq=gz(*mid(q))-gz(*C);shops(q,zq-1.5,zq+h-.9,3.3,m)
    with made(m):ext(q,zq+h-.9,zq+h,True)
    flat(q,zq+h+.02);a,b=max(edges(q),key=lambda e:math.dist(*e)*(side_of(*e)=='s'));text(a,b,t,.5,zq+h-.75,.6,'bold',SIGN_W)
x,y=5270.5,4903;zq=gz(x,y)-gz(*C);q=rect(x,y,6,9.5,5)   # куб Möte из ржавой стали
glazing(orient(q.buffer(-.7,join_style=2)),zq-.5,zq+6.6,SHOP)
with made(TERRACOTTA):
    for z,h in((-.6,.9),(3.1,.5),(6.3,.6)):ext(q,zq+z,zq+z+h,True)
    [ext(rect(*v,.7,.7,5),zq-.5,zq+6.6) for v in ccw(orient(q.buffer(-.35,join_style=2)))]
done('w51155809','Достык 50',*C,also=['w1454669209','w886135558'])
# ==================== шестиэтажки Достык 71 и Курмангазы 11: плитка, балконы-коробки, первый этаж — магазины
SIX=('W w B3.2 w W d B3.2 w',22)
p,C,lo,G=slab('w51155804','Достык 71',4.,20.4,5,{'e':SIX,'w':SIX},shop='e',win=(1.75,1.45),joints=1.2)
a,b=max(edges(p),key=lambda e:math.dist(*e)*(side_of(*e)=='e'));f=Face(a,b,lo,G)
for u0,u1,t,m,g,h in((.04,.3,'PERFECT PAIRS',TRAVERTINE,GOLD,.6),(.32,.58,'SMALL',GRAPHITE,SIGN_R,.7),(.62,.92,'GUINNESS PUB',BLACK,SIGN_O,.55)):
    with made(m):f.box(u0,u1,G-1.5,G+.25,0,1.3)
    text(a,b,t,(u0+u1)/2,G-1.,h,'serif',g,1.35)
    with made(CONCRETE):[f.box(u0+.02,u1-.02,lo,.75-k*.17,0,1.8+k*.4) for k in range(5)]
done('w51155804','Достык 71',*C)
p,C,lo,G=slab('w51155801','Курмангазы 11',4.,20.4,5,{'s':'w w B3.2 w W B3.2 w w W w O3.2 W w B3.2 c.6','n':'w w O3 w w d w','w':'c','e':'c'},shop='s',win=(1.75,1.45),joints=1.2)
a,b=max(edges(p),key=lambda e:math.dist(*e)*(side_of(*e)=='s'));text(a,b,'ДАРЕДЖАНИ',.8,G-.85,.5,'times',SIGN_W,.75);text(a,b,'КОСМЕТИКА',.3,G-.85,.5,'bold',SIGN_B,.75)
a,b=max(edges(p),key=lambda e:math.dist(*e)*(side_of(*e)=='e'));f=Face(a,b,lo,4)
with made(METAL):   # щит на крыше над перекрёстком
    f.box(.2,.62,21.6,25.6,-1.1,-.9);[beam(f.at(u,20.4,-2.6),f.at(u,25.4,-1.1),.12) for u in(.22,.41,.6)]
q=orient(Polygon([f.at(u,0,o)[:2] for u,o in((.02,0),(.02,5.5),(.36,5.5),(.36,0))]));shops(q,lo,3.2,2.6,GRAPHITE)   # ресторан Luckee Yu на углу
with made(STONE):ext(orient(q.buffer(.5,join_style=2)),3.2,4.2,True)
with made(SIGN_R):
    for a_,b_ in edges(q):
        g=Face(a_,b_,3,4.2)
        if g.L>4:[g.box((k+.5)/3-.35/g.L,(k+.5)/3+.35/g.L,3.4,4.05,.5,.58) for k in range(3)]
done('w51155801','Курмангазы 11',*C)
# ==================== Достык 69: двенадцать этажей, серый бетон, в срезанных углах белые балконы дугой
p=orient(fp('w1454671184').simplify(.2));C=mid(p);lo=low(C,p);G=1.6;H=39.4
for a,b in edges(p):
    L=math.dist(a,b);n=Face(a,b,0,1).n;skew=min(abs(n[0]),abs(n[1]))
    with made(STONE):wall(a,b,lo,G)
    facade(a,b,G,H,12,'Y' if skew>.17 and L>2.9 else 'd w' if L>4.7 else 'd' if L>2.7 and skew<.15 else 'c',win=(1.35,1.45),glass=PANE)
roof(p,H,1.1,.35);q=orient(rect(*p.representative_point().coords[0],7,6,5));side(q,H,H+3.2);roof(q,H+3.2,.4,.25)
done('w1454671184','Достык 69',*C)
# ==================== Зенкова 96: бежевые горизонтальные пояса, длинные лоджии, глухая башня лестницы, свес кровли
p=orient(fp('w249953479').simplify(.3));C=mid(p);lo=low(C,p);G=.8;H=17.6
for a,b in edges(p):
    L=math.dist(a,b);s=side_of(a,b);f=Face(a,b,lo,H)
    with made(STONE):wall(a,b,lo,G)
    t='c' if L<3.5 else 'w' if L<6 else times('A5 w',L,8.2) if s in'se' and L>12 else times('w w A3',L,9.5)
    facade(a,b,G,H,5,'c.3 A5 A5 A5 c3.8 A5 w A5 w A5 w' if s=='s' and L>40 else t,win=(1.7,1.45))
    for r in range(1,6):
        if L>5:f.box(0,1,G+r*(H-G)/5-.18,G+r*(H-G)/5+.12,0,.35)
    if s=='s' and L>40:
        u0,u1=[(v-f.a[0])/(f.b[0]-f.a[0]) for v in(5424,5428.4)];f.box(u0,u1,lo,H+2.6,0,1.3);um=(u0+u1)/2
        with made(GRAPHITE):[f.box(um+k/L-.18/L,um+k/L+.18/L,H-.2,H+1.5,1.28,1.34) for k in(-1,0,1)]
        with made(PANE):[f.box(um-.8/L,um+.8/L,G+r*3.36+1.,G+r*3.36+2.4,1.28,1.34) for r in range(4)]
        with made(GRAPHITE):f.box(.02,u0-.01,-.2,2.9,0,.05)   # проход под домом
ext(orient(p.buffer(.9,join_style=2)),H,H+.35,True);flat(orient(p.buffer(.9,join_style=2)),H,False)
P0=[pp(p.buffer(.9-1.7*k,join_style=2)) for k in range(4)]   # пологая металлическая кровля
for k in range(3):
    for h in P0[k]:
        for a,b in edges(orient(h)):
            if math.dist(a,b)<.8 or not P0[k+1]:continue
            g=[min((v[:2] for q in P0[k+1] for v in q.exterior.coords),key=lambda v:math.dist(v,t)) for t in(a,b)];quad([*a,H+.35+k*.7],[*b,H+.35+k*.7],[*g[1],H+1.05+k*.7],[*g[0],H+1.05+k*.7])
flat(p.buffer(.9-5.1,join_style=2),H+2.45)
done('w249953479','Зенкова 96',*C)
# ==================== Абая 15: три этажа, жёлтая штукатурка, белые выступы лестниц с фронтонами, вальмовая крыша
p=orient(fp('w51155793').simplify(.3));C=mid(p);lo=low(C,p);G=1.;H=11.6
for a,b in edges(p):
    L=math.dist(a,b);s=side_of(a,b);f=Face(a,b,lo,H)
    with made(STONE):wall(a,b,lo,G)
    facade(a,b,G,H,3,'w w O2.6 w c3 w w O2.6 w w c3 w w O2.6 w w c3 w w O2.6 w c3 w w' if L>40 else 'w w w w',win=(1.25,1.65),skip=1)
    with made(PLASTER):f.box(0,1,H-.35,H,0,.45);f.box(0,1,G+3.4,G+3.6,0,.12)
    if L>40:
        for u0,u1 in[(u0,u1) for t,u0,u1,_ in tokens('w w O2.6 w c3 w w O2.6 w w c3 w w O2.6 w w c3 w w O2.6 w c3 w w',L) if t=='c']:
            with made(WHITE):
                f.box(u0/L,u1/L,lo,H+1.6,0,.5);pan(a,b,Polygon([(u0-.35,H+1.6),(u1+.35,H+1.6),((u0+u1)/2,H+2.7)]),0,.7)
            c=(u0+u1)/2
            with made(PANE):
                for z in(5.2,8.6):f.box((c-.5)/L,(c+.5)/L,z,z+1.6,.48,.53)
                f.box((c-.4)/L,(c+.4)/L,H-.1,H+1.1,.48,.53)
            with made(GRAPHITE):f.box((c-.7)/L,(c+.7)/L,G-.2,G+2.1,.48,.55)
r=ccw(p.minimum_rotated_rectangle);r=[A2(v) for v in ccw(orient(Polygon(r)).buffer(.6,join_style=2))]
if math.dist(r[0],r[1])<math.dist(r[1],r[2]):r=r[1:]+r[:1]
a,b,c,d=r;t=(b-a)/math.dist(a,b)*math.dist(b,c)*.5;m,n=(a+d)/2+t,(b+c)/2-t;Z=lambda v,e:[v[0],v[1],H+e]
quad(Z(a,0),Z(b,0),Z(n,3.4),Z(m,3.4));quad(Z(c,0),Z(d,0),Z(m,3.4),Z(n,3.4));T([[Z(b,0),Z(c,0),Z(n,3.4)],[Z(d,0),Z(a,0),Z(m,3.4)]]);flat(orient(Polygon([tuple(v) for v in r])),H,False)
done('w51155793','Абая 15',*C)
# ==================== ЖК «Эксклюзив Стар»: белые стены с узкими высокими окнами, синие стеклянные стояки лоджий. Этажность — по панораме
for i,no in(('w1164322011',5),('w1164322012',2),('w1164322013',3),('w1164322014',4),('w1164322015',1)):
    p=orient(fp(i).simplify(.3));C=mid(p);lo=low(C,p);G=1.2;H=45.6;n=14
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,G,H)
        with made(STONE):wall(a,b,lo,G)
        facade(a,b,G,H,n,'d w c1 F3.2 c.4 F3.2 w d F3.2 c.4 F3.2 c1 w d' if L>25 else 'F2.6 c.6 w d w d c.6',win=(1.3,2.),glass=GLASS)
        with made(ACCENT):   # тёмные вставки рядом с окнами, вразбежку по этажам
            for t,u0,u1,_ in tokens('d w c1 F3.2 c.4 F3.2 w d F3.2 c.4 F3.2 c1 w d' if L>25 else 'F2.6 c.6 w d w d c.6',L):
                if t=='d':[f.box((u0+.12+(r%2)*(u1-u0-.75))/L,(u0+.6+(r%2)*(u1-u0-.75))/L,G+r*3.17+.9,G+r*3.17+2.9,0,.04) for r in range(n)]
    top(p,H,1.,16)
    if no==1:text(*max(edges(p),key=lambda e:(side_of(*e)=='n')*math.dist(*e)),'Exclusive',.5,H+1.3,2.2,'sans',SIGN_W,-.2)
    done(i,f'ЖК «Эксклюзив Стар», корпус {no}',*C)
