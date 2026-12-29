"""Район Esentai: молл, башня, резиденции, DENIZ PARK и павильоны. Только геометрия и материалы, цвет даёт режим карты."""
import zonekit;zonekit.footprints('esentai')
from zonekit import *
from zone_signs import sign,on
NOW[:]=[WHITE]   # облицовка комплекса белая и светло-серая, у остального материал указан явно
# ==================== Esentai Mall
# s вдоль аль-Фараби от южного угла к восточному, d вглубь квартала
CM=(2914,1884);p0=np.array([2904.2,1801.]);es=np.array([.7533,.6577]);ed=np.array([-.6577,.7533]);P=lambda s,d:tuple(p0+es*s+ed*d);gf=g0(CM,(2950,1841));Z=lambda h:h+gf;AM=np.degrees(np.arctan2(es[1],es[0]))
PG=lambda *q:orient(Polygon([P(*a) for a in q]));pts=lambda *q:ccw([P(*a) for a in q])
def pr(q,z0,z1,bottom=False):ext(PG(*q),Z(z0),Z(z1),bottom)
bx=lambda s0,s1,d0,d1,z0,z1,bottom=False:pr([(s0,d0),(s1,d0),(s1,d1),(s0,d1)],z0,z1,bottom)
LOW=-8.
body=[(0,.6),(127,.6),(125.7,124),(96,117.5),(3,94)];deck=27.6
flat(PG((0,7),(127,5),(125.7,124),(96,117.5),(3,94)),Z(deck))
# --- фасад на проспект: гранёная белая панель с диагональным врезом
q=lambda s,z,o:[*P(s,-o),Z(z)];U0,U1,B0,B1=q(0,25.2,.3),q(57,25.2,.3),q(0,18.6,1.7),q(61,7.4,1.7);quads((B0,B1,U1,U0));C0,C1=q(0,16.,.1),q(61,6.9,.1);quads((C0,C1,B1,B0))
D0,D1,D2=q(0,5.2,.8),q(63,5.2,.2),q(63,25.2,0);T([[D0,D1,C1],[D0,C1,C0],[U1,B1,D2],[B1,D1,D2],[C1,D1,B1]])
# --- тело здания за навесными панелями: кровля за парапетом, уступ к крыше и торцы углов — иначе между фасадом и залом видно насквозь
ext(PG((.4,2.6),(125.9,2.6),(124.6,123.4),(96,117),(3.4,93.6)),Z(LOW-3),Z(25.12));side(PG((.02,7),(126.3,5),(125.,123.9),(96,117.4),(3.02,93.9)),Z(25),Z(deck))
flat(PG((62.9,-.5),(96.4,-.5),(96.4,5.7),(62.9,5.7)),Z(25.18))
bx(.02,.5,.02,2.7,LOW-3,25.1);bx(126.45,126.98,-.88,5.1,4.4,25.38,True);bx(126.45,126.98,.02,2.7,LOW-3,4.42);bx(126.4,126.7,.05,5.1,25.3,30.95)
bx(96.4,96.9,-.5,2.6,8.2,25.18,True);bx(104.1,104.6,-.88,2.6,LOW,25.38,True)
for k in range(1,40):   # вертикальные фальцы верхней грани
    s=k*1.5
    if s<57:zb=18.6+(7.4-18.6)*s/61;o=lambda z:.3+1.4*(25.2-z)/(25.2-zb);beam(q(s,zb+.05,1.7),q(s,25.15,.3),.09)
for k in range(1,9):    # горизонтальные швы нижней грани
    z=5.2+k*1.3;s1=min(61,(16-z)/(16-6.9)*61)
    if s1>2:beam(q(.1,z,.8-.7*(z-5.2)/10.8),q(s1,z,.12+.3*(1-s1/61)*(16-z)/10.8),.07)
for k in range(1,25):
    s=k*2.5;zt=16-(16-6.9)*s/61
    if zt>5.6:beam(q(s,5.2,.8-.6*s/63),q(s,zt,.1),.05)
quads((q(0,5.2,-1),q(63,5.2,-1),D1,D0))                                               # низ панели
flat(PG((0,-.3),(63,0),(63,.9),(0,.9)),Z(25.2));beam(q(0,25.3,0),q(63,25.3,-.1),.7,.3)
# --- стеклянная секция, три ленты окон
a,b=P(63,0),P(82.4,0);L=19.4;R3=[(17.6,20.9),(11.6,15.),(6.1,9.4)];wall(a,b,Z(5.2),Z(25.2),[box(.15,Z(z0),L-.15,Z(z1)) for z0,z1 in R3],.9)
F1=Face(a,b,Z(5.2),Z(25.2));F1.pane(-.8,1,CLEAR);F1.mull(.97,.13,0,.28)
for z0,z1 in R3:F1.box(0,1,Z(z0)-.16,Z(z0),0,.42);F1.box(0,1,Z(z1),Z(z1)+.16,0,.42)
for k in range(1,20):beam([*P(63+k*.97,.75),Z(17.6)],[*P(63+k*.97,.75),Z(20.9)],.16);beam([*P(63+k*.97,.75),Z(6.1)],[*P(63+k*.97,.75),Z(15)],.16)
# --- панель Saks: рама, поле и выпуклая табличка
bx(82.4,96.4,-.55,1,8.2,25.2,True);bx(82.4,96.4,.1,1,5.2,8.2);bx(86,92.3,-.75,-.5,11.6,17.9,True)
for s0,s1,z0,z1 in((82.4,96.4,8.2,8.5),(82.4,96.4,24.9,25.2),(82.4,82.7,8.2,25.2),(96.1,96.4,8.2,25.2)):bx(s0,s1,-.72,-.5,z0,z1,True)
for k in range(1,6):Fk=Face(P(82.4,-.55),P(96.4,-.55),Z(8.2),Z(25.2));Fk.box(0,1,Z(8.2+k*2.8),Z(8.24+k*2.8),0,.04)
with made(BLACK):
    bx(86.1,92.2,-.79,-.74,11.7,17.8,True);rs=np.random.RandomState(4)   # чёрная табличка и буквенный узор
    W_=on(P(82.4,-.55),P(96.4,-.55))
    for k in range(34):
        u,z=rs.uniform(.6,12.4),rs.uniform(8.9,23.4)
        if not(2.6<u<10.4 and 10.4<z<18.4):sign(W_,'SFA&'[k%4],u,Z(z),rs.uniform(.7,1.5),'serif',BLACK,.02,.17)
for t,z in(('Saks',16.),('Fifth',14.2),('Avenue',12.5)):sign(on(P(82.4,-.79),P(96.4,-.79)),t,6.75,Z(z),1.05,'serif',SIGN_W,.05,.02,True)
# --- заглублённое стекло с семью поясами
wall(P(96.4,2.2),P(104.6,2.2),Z(LOW),Z(25.2),[box(.1,Z(1.5+k*3.35),8.1,Z(4.5+k*3.35)) for k in range(7)],.25);F2=Face(P(96.4,2.2),P(104.6,2.2),Z(1.2),Z(25.2));F2.pane(-.2,1,TEAL);F2.rows([Z(1.2+k*3.35) for k in range(8)],.3,0,.45);F2.mull(2.05,.1,-.2,.12)
quads(([*P(96.4,2.2),Z(LOW)],[*P(96.4,-.5),Z(LOW)],[*P(96.4,-.5),Z(25.2)],[*P(96.4,2.2),Z(25.2)])) if 0 else None
bx(95.9,96.4,-3.6,2.2,LOW,8.2)                                                     # белая вертикальная складка у входа
flat(PG((96.4,.1),(104.6,.1),(104.6,2.4),(96.4,2.4)),Z(25.2))
# --- короб Prada: сетка, лента окна, белый парапет
a,b=P(104.6,-.9),P(127,-.9);L=22.4;wall(a,b,Z(4.4),Z(25.4),[box(.9,Z(17.6),L-.7,Z(20.2))],.7);F3=Face(a,b,Z(4.4),Z(25.4))
bx(104.6,127,-.88,3,4.38,4.42,True)
for s0 in(104.6,):quad([*P(s0,2.4),Z(4.4)],[*P(s0,-.9),Z(4.4)],[*P(s0,-.9),Z(25.4)],[*P(s0,2.4),Z(25.4)])
Fm=Face(a,b,Z(4.6),Z(17.2))
for z0,z1,m in((4.4,10.,GOLD),(10.,13.2,TRAVERTINE),(13.2,17.2,GOLD)):   # золотая сетка со светлой полосой
    with made(m):Fm.box(0,1,Z(z0),Z(z1),0,.16)
sign(on(a,b),'PRADA',9.2,Z(12.1),.95,'serif',SIGN_W,.1,.2);F3.pane(-.65,1,TEAL)
for k in range(1,19):Fm.box(0,1,Z(4.6+k*.68),Z(4.64+k*.68),.16,.22)
for k in range(1,14):u=k/14;Fm.box(u-.0012,u+.0012,Z(4.4),Z(17.2),.16,.22)
for k in range(1,22):u=.04+k*.93/22;F3.box(u-.003,u+.003,Z(17.6),Z(20.2),-.62,-.35)
F3.box(0,1,Z(20.2),Z(20.5),0,.25);F3.box(0,1,Z(25.1),Z(25.4),0,.3);flat(PG((104.6,-.9),(127,-.9),(127,5),(104.6,5)),Z(25.4))
with made(SHOP):   # вечером витрины светятся
    for s in np.arange(1,62,7):Face(P(s,1.66),P(s+6.1,1.66),Z(.15),Z(4.5)).box(0,1,Z(.15),Z(4.5),0,.02)
    for s in(64.5,69.7,74.9):Face(P(s,1.66),P(s+4.4,1.66),Z(.1),Z(4.7)).box(0,1,Z(.1),Z(4.7),0,.02)
    for k in range(4):Face(P(105.4+k*5.4,1.76),P(110+k*5.4,1.76),Z(.15),Z(3.9)).box(0,1,Z(.15),Z(3.9),0,.02)
# --- первый этаж: витрины под нависающим фасадом
SH=[box(s,Z(.15),s+6.1,Z(4.5)) for s in np.arange(1,62,7)]+[box(s,Z(.1),s+4.4,Z(4.7)) for s in(64.5,69.7,74.9)]+[box(83,Z(.1),95,Z(4.6))]
wall(P(0,1),P(96.4,1),Z(LOW),Z(5.2),SH,.7)
for s in np.arange(1,62,7):Face(P(s,1.7),P(s+6.1,1.7),Z(.15),Z(4.5)).mull(2.03,.09,0,.12)
for s in(64.5,69.7,74.9):   # вход: двери с импостом
    f=Face(P(s,1.7),P(s+4.4,1.7),Z(.1),Z(4.7));f.mull(1.1,.09,0,.14);f.box(0,1,Z(2.6),Z(2.75),0,.18)
wall(P(104.6,1.2),P(127,1.2),Z(LOW),Z(4.4),[box(.8+k*5.4,Z(.15),5.4+k*5.4,Z(3.9)) for k in range(4)],.6)
for k in range(4):Face(P(105.4+k*5.4,1.8),P(110+k*5.4,1.8),Z(.15),Z(3.9)).mull(1.5,.09,0,.12)
cn=[(0,-1.6),(62,-3.),(96,-5.2),(96.3,1),(0,1)];pr(cn,4.95,5.35,True);pr([(62,-3.4),(83,-4.9),(83,-4.6),(62,-3.1)],5.35,6.3,True)      # козырёк и вывеска над входом
for s in np.arange(6,96,6):beam([*P(s,.9),Z(5.45)],[*P(s,-1.5-max(0,s-30)*.045),Z(5.45)],.18)
for s in(4,17,33.5,49.5,63,81,101):   # вертикальные баннеры на мачтах
    x,y=P(s,-8.2);zb=gz(x,y)-gz(*CM);beam([x,y,zb-.3],[x,y,zb+6.4],.13);n=np.array(P(s+1.15,-8.2));ext(orient(Polygon([(x,y),tuple(n),tuple(n+ed*.06),(x+ed[0]*.06,y+ed[1]*.06)])),zb+1.7,zb+6.2,True)
# --- терраса над проспектом: пергола, стеклянный павильон, экран
tz=25.2;flat(PG((0,0),(66,0),(66,7),(0,7)),Z(tz-.05));rail([P(16,.35),P(65.5,.35)],Z(tz),1.15)
for s0,s1 in((2.2,7.6),(7.6,13)):   # высокие белые экраны
    f=Face(P(s0,.8),P(s1,.8),Z(tz),Z(28.7));wall(P(s0,.8),P(s1,.8),Z(tz),Z(28.7),[],.2);wall(P(s1,1.),P(s0,1.),Z(tz),Z(28.7),[],.2);f.mull(1.35,.12,0,.2)
bx(1.9,2.2,.6,7,tz,29.6);bx(15.,22.,1.2,7,tz,28.);cap([P(14.7,.9),P(22.3,.9),P(22.3,7),P(14.7,7)],[Z(28.),Z(28.),Z(29),Z(29)])
for s0,s1 in((15.,22.),):Face(P(s0,1.2),P(s1,1.2),Z(tz),Z(28)).mull(.8,.09,0,.16)
for s in np.arange(23.5,45,3.05):   # пергола
    for d in(1.,6.6):beam([*P(s,d),Z(tz)],[*P(s,d),Z(28.6)],.2)
    beam([*P(s,.4),Z(28.7)],[*P(s,7),Z(28.7)],.22,.3)
for d in np.arange(.7,7,.62):beam([*P(23.2,d),Z(28.95)],[*P(44.5,d),Z(28.95)],.32,.07)
for k in range(5):bx(24+k*4.1,27.2+k*4.1,2.2,5.4,28.98,29.06,True)
for s in np.arange(46.5,64,2.5):   # зонты и лежаки
    for d in(2.2,4.9):x,y=P(s,d);beam([x,y,Z(tz)],[x,y,Z(27.5)],.07);lathe(x,y,[(1.1,Z(27.15)),(.06,Z(27.75))],8,False,.4);bx(s-.95,s-.35,d-.9,d+.9,tz+.25,tz+.4,True)
# --- большой зал: четыре ступени кровли, 36 → 41 м
NOW[:]=[SILVER]
def shed(s0,s1,d0,d1,e0,e1,z0,z1):
    c=[P(s0,d0),P(s1,d0),P(s1+e1,d1),P(s0+e0,d1)];h=[Z(z0),Z(z0),Z(z1),Z(z1)];cap(c,h)
    for i in range(4):
        j=(i+1)%4;f=Face(c[i],c[j],Z(deck),h[i],h[j]);f.pane(0,1,SILVER)
        if f.L>3:f.mull(1.15,.08,0,.08);f.box(0,1,h[i]-.35,h[i]+.02,0,.16,h[j]+.02) if abs(h[i]-h[j])<.01 else beam([*c[i],h[i]],[*c[j],h[j]],.34)
    for k in range(1,int((s1-s0)/3.2)):   # фальцы кровли вдоль ската
        u=k/int((s1-s0)/3.2);a=A2(c[0])*(1-u)+A2(c[1])*u;b=A2(c[3])*(1-u)+A2(c[2])*u;beam([*a,Z(z0)+.03],[*b,Z(z1)+.03],.09,.08)
shed(.6,67,7,30,.7,0,36.,37.5);shed(6,74,30,54,1,0,37.8,39.3);shed(7,75,54,79,1,0,39.6,41.);shed(8,95,79,85,0,0,41.1,41.3)
c=[P(8,85),P(95,85),P(95,106.5)];cap(c,[Z(41.3)]*3)
for a,b in((c[1],c[2]),(c[2],c[0])):f=Face(a,b,Z(deck),Z(41.3));f.pane(0,1,SILVER);f.mull(1.15,.08,0,.08);f.box(0,1,Z(41.),Z(41.35),0,.16)
# --- синий плоский короб, площадка оборудования, фонарь
bx(67,96.5,5.6,30,deck,30.);bx(66.9,96.6,5.4,30.1,29.7,30.05,True);ribs([P(67,5.6),P(96.5,5.6),P(96.5,30),P(67,30)],Z(25.2),Z(29.7),.75);bx(67,96.5,5.6,6,25.2,deck)
for k in range(1,20):beam([*P(67+k*1.5,5.7),Z(30.08)],[*P(67+k*1.5,29.9),Z(30.08)],.07)
rs=np.random.RandomState(7)
for s,d,w,l,h in((77,33,3,6,2.3),(82,33,3,6,2.3),(87.5,34,3.4,7,2.6),(92.5,33,2.4,5,2.),(78,41,2.4,4,1.8),(84,42.5,3,4.6,2.1),(90.5,43,3.2,6,2.4),(79,49,2.2,3.4,1.6),(84.5,51,2.4,3.4,1.6),(91,52,3,4,2)):hvac(*P(s,d),w,l,h,AM,Z(deck))
for s0,s1,d,z in((76,95,37.6,28.4),(76,94,46.8,28.3),(81,95,55.5,28.4)):   # трубы
    for o in(0,.55):beam([*P(s0,d+o),Z(z)],[*P(s1,d+o),Z(z)],.32)
    for s in np.arange(s0,s1,3):beam([*P(s,d),Z(deck)],[*P(s,d+.6),Z(z)],.12)
for s,d in((86.8,46.4),(88.6,30.9),(82,45.9)):x,y=P(s,d);beam([x,y,Z(deck)],[x,y,Z(29.4)],.16);lathe(x,y,[(0,Z(29.4)),(.6,Z(29.55)),(1.05,Z(30.)),(1.,Z(30.)),(.5,Z(29.65)),(0,Z(29.5))],16)
x,y=2915.2,1909.3;lathe(x,y,[(7.5,Z(deck)),(7.5,Z(28.1)),(5.1,Z(28.1)),(5.1,Z(28.7)),(4.7,Z(28.75))],48,False);lathe(x,y,[(4.7,Z(28.7)),(3.6,Z(29.2)),(2,Z(29.55)),(0,Z(29.7))],48)
for k in range(12):t=k*np.pi/6;c0=lambda r,h:[x+r*np.cos(t),y+r*np.sin(t),Z(h)];beam(c0(4.7,28.8),c0(3.6,29.25),.13);beam(c0(3.6,29.25),c0(2,29.6),.13);beam(c0(2,29.6),c0(0,29.75),.13)
# --- решётчатый короб и бетонное основание
bx(96,126.4,5,45,deck-2.4,31.);bx(96,127.2,4.6,5.2,30.7,31.2,True);core=[P(97,8.5),P(117,8.5),P(117,44),P(97,44)];ext(orient(Polygon(core)),Z(31.),Z(37.7));sl=[P(96,7.5),P(118,7.5),P(118,45),P(96,45)];slats(sl,Z(31.9),Z(38),.42,.2,.0);ext(orient(Polygon(sl)).difference(orient(Polygon(core))),Z(37.8),Z(38.05),True)
for s in np.arange(96,118.1,3.65):beam([*P(s,7.45),Z(31)],[*P(s,7.45),Z(38)],.2);beam([*P(s,45),Z(31)],[*P(s,45),Z(38)],.2)
for d in np.arange(7.5,45.1,3.75):beam([*P(96,d),Z(31)],[*P(96,d),Z(38)],.2);beam([*P(118,d),Z(31)],[*P(118,d),Z(38)],.2)
for k in range(1,9):bx(97+k*2.4,97.12+k*2.4,8.4,44.2,38.05,38.2)
for z in(26.6,28.9):Face(P(96,5),P(127,5),Z(25.4),Z(31)).box(0,1,Z(z),Z(z+.12),0,.1)
fr=[(118.4,5.4),(126.8,5.4),(126.8,44.6),(118.4,44.6)]   # северо-восточная кромка: рама с четырьмя проёмами
W_=PG(*fr);H4=[PG((120,8+k*9.2),(125.6,8+k*9.2),(125.6,15.4+k*9.2),(120,15.4+k*9.2)) for k in range(4)];ext(W_.difference(unary_union(H4)),Z(31.8),Z(32.5),True)
for k in range(5):
    for s in(119,126.3):bx(s-.35,s+.35,5.6+k*9.4,6.6+k*9.4,31,31.8)
# --- крыло фитнес-клуба со скатной кровлей
gy=[P(103.6,45),P(127,45),P(125.7,123.6),P(103.6,119)];rz=[Z(38.6),Z(34.6),Z(34.6),Z(36.9)];cap(gy,rz)
for i in range(4):
    j=(i+1)%4;f=Face(gy[i],gy[j],Z(deck),rz[i],rz[j])
    if i!=1:f.pane(0,1,TEAL)   # сторону площади закрывает plaza()
    if i!=1:f.mull(1.2,.08,0,.08)
    beam([*gy[i],rz[i]],[*gy[j],rz[j]],.4)
for k in range(1,40):u=k/40;a=A2(gy[0])*(1-u)+A2(gy[3])*u;b=A2(gy[1])*(1-u)+A2(gy[2])*u;beam([*a,rz[0]+.03],[*b,rz[1]+.03],.09,.08)
for d in np.arange(50,112,5.2):hvac(*P(100.6,d),2.4,3.4,1.9,AM,Z(deck)) if int(d)%3 else None
for s in(97.2,98.):beam([*P(s,47),Z(28.5)],[*P(s,112),Z(28.5)],.45)
# --- вывески на западном торце (панорама 2024)
Wm=lambda s:on(P(s,60),P(s,0))
sign(Wm(.6),'IMAX',32.5,Z(32.2),3.1,'bold',SIGN_B,.35,.2,stretch=1.12);sign(Wm(6.5),'KINOPARK',9,Z(33.6),2.1,'bold',SIGN_R,.3,.2)
w=sign(Wm(.9),'esentai',32.5,Z(37.),3.3,'sans',SIGN_O,.35,0);sign(Wm(.9),'mall',32.9+w,Z(37.),3.3,'sans',GRAPHITE,.35,0)
for k in range(9):beam([*P(.9,27+-k*2.1),Z(36.)],[*P(.9,27+-k*2.1),Z(37.3)],.14)
# --- стеклянный фасад на площадь: пояса, стойки и наклонные белые раскосы
EA,NA=P(127,0),P(125.7,124)
def plaza(d0,d1,zt):
    a,b=P(127-1.3*d0/124,d0),P(127-1.3*d1/124,d1);f=Face(a,b,Z(5),Z(zt));f.pane(-.25,1,TEAL);m=max(1,int(round(f.L/1.55)))
    with made(STONE):   # панорама 2026: сплошное тёмное стекло, тонкая сетка профилей почти вровень с ним
        for k in range(m+1):u=min(max(k/m,.035/f.L),1-.035/f.L);f.box(u-.035/f.L,u+.035/f.L,Z(5),Z(zt),-.25,-.17)
        for k in range(int((zt-5)/4.3)+1):
            for h in(5,6.15):
                if h+k*4.3<zt-.6:f.box(0,1,Z(h+k*4.3),Z(h+.07+k*4.3),-.25,-.17)
        f.box(0,1,Z(zt-.4),Z(zt),-.3,.1)
    m=int(round(f.L/7.75));w=.42/m*(1 if (A2(b)-A2(a))@np.array([-.669,.743])>0 else -1)
    with made(METAL):   # рамы: через 7,75 м вертикаль, рядом раскос, верх всегда наклонён к павильону
      for k in range(m+1):u=min(max(k/m,.2/f.L),1-.2/f.L);beam(f.at(u,Z(4.7),.6),f.at(u,Z(zt+.2),.6),.22,.4)
      for k in range(m):u=(k+(.2 if w>0 else .8))/m;beam(f.at(u,Z(4.7),.6),f.at(u+w,Z(zt+.2),.6),.2,.36)
plaza(0,45,31.);plaza(45,124,34.6);quad([*P(126.5,45),Z(31)],[*P(127,45),Z(31)],[*P(127,45),Z(34.6)],[*P(126.5,45),Z(34.6)])
f=Face(EA,NA,Z(LOW),Z(5));wall(EA,NA,Z(LOW),Z(5),[box(1.1+k*7.75,Z(-3.4 if k>9 else -1.2 if k>5 else 0),7.6+k*7.75,Z(4.1)) for k in range(16)],.8)
for k in range(16):
    lo=-3.4 if k>9 else -1.2 if k>5 else 0;g=Face(f.at((1.1+k*7.75)/f.L,0,-.8),f.at((7.6+k*7.75)/f.L,0,-.8),Z(lo),Z(4.1));g.pane(.03,1,SHOP);g.mull(1.62,.08,.03,.1);g.box(0,1,Z(3.),Z(3.12),0,.18)
o=lambda u,k:tuple(A2(f.at(u,0,k)));ext(orient(Polygon([o(0,.1),o(1,.1),o(1,5.6),o(0,5.6)])),Z(4.35),Z(4.6),True)   # стеклянный навес над витринами
for k in range(41):beam([*o(k/40,.2),Z(4.66)],[*o(k/40,5.6),Z(4.66)],.12)
for k in range(17):x,y=o(.003+k*.994/16,5.1);beam([x,y,gz(x,y)-gz(*CM)-.4],[x,y,Z(4.4)],.2)
# --- вход на площадь: портал, козырёк, вывеска (панорама 2026, ночь): d 30,8…40,5
EN=on(EA,NA);zg=float(gz(*P(130,35.6)))-gz(*CM);EF=lambda u0,u1,z0,z1,o0,o1:ext(orient(Polygon([EN(u,0,o)[:2] for u,o in((u0,o0),(u1,o0),(u1,o1),(u0,o1))])),z0,z1,True)
with made(SHOP):EF(30.9,40.4,zg-.3,zg+5.2,-.4,.95)
with made(SILVER):
    EF(28.8,42.2,zg+6.7,zg+6.95,.3,5.4);EF(28.8,42.2,zg+6.95,zg+7.2,5.1,5.4);EF(30.6,40.7,zg+5.2,zg+5.6,-.4,1.15)
    for u in(30.7,33.,38.3,40.5):EF(u-.09,u+.09,zg-.3,zg+5.4,.9,1.1)
    for u in(33.,38.3):EF(33.,38.3,zg+2.7,zg+2.95,.9,1.1)
    x,y=EN(35.6,0,1.1)[:2];lathe(x,y,[(2.05,zg-.2),(2.05,zg+2.7),(0,zg+2.8)],20,False)
with made(SHOP):lathe(*EN(35.6,0,1.2)[:2],[(2.03,zg+.1),(2.03,zg+2.5)],20,False)
with made(LIGHT):EF(30.9,40.4,zg+5.05,zg+5.15,.96,1.12);EF(28.9,42.1,zg+6.62,zg+6.7,5.2,5.36)
w=sign(EN,'esentai',34.2,zg+7.3,.62,'sans',SIGN_O,.1,5.0);sign(EN,'mall',34.25+w,zg+7.3,.62,'sans',SIGN_W,.1,5.0)
NOW[:]=[CONCRETE]
# --- тыльные стены
for a,b in((NA,P(96,117.5)),(P(96,117.5),P(3,94)),(P(3,94),P(0,0))):
    L=np.hypot(*(A2(b)-A2(a)));wall(a,b,Z(LOW-3),Z(deck),[box(6+k*11,Z(-3),11+k*11,Z(1.6)) for k in range(int((L-8)/11))],.6);f=Face(a,b,Z(LOW-3),Z(deck));f.mull(3.6,.1,0,.1)
    for z in(3,9,15,21):f.box(0,1,Z(z),Z(z+.12),0,.1)
quads(([*P(0,1),Z(5.2)],[*P(0,0.),Z(5.2)],[*P(0,0),Z(25.2)],[*P(0,1),Z(25.2)]));T([[q(0,5.2,-1),D0,C0],[q(0,5.2,-1),C0,B0],[q(0,5.2,-1),B0,U0],[q(0,5.2,-1),U0,q(0,25.2,-1)]]);T([[q(0,5.2,-1),C0,D0],[q(0,5.2,-1),B0,C0],[q(0,5.2,-1),U0,B0],[q(0,5.2,-1),q(0,25.2,-1),U0]])
tw=on(P(3,94),P(0,0));LT=float(np.hypot(*(A2(P(3,94))-A2(P(0,0)))))
with made(SILVER):T([[tw(LT-47,Z(13.),.13),tw(LT,Z(16.),.13),tw(LT,Z(19.6),.13)]])
# крыло на въезде: каменный низ, ниша с деревянной обшивкой и четырнадцатью поворотными пластинами (панорама 2024)
lb=[(2842.2,1870.5),(2866.8,1842.8),(2855,1832.5),(2830.8,1856.2)];pl=orient(Polygon(lb));L0,L1=(2830.8,1856.2),(2855.,1832.5);lw=on(L0,L1);LL=33.87;back=orient(Polygon([lb[0],lb[1],lw(LL,0,-2.2)[:2],lw(0,0,-2.2)[:2]]))
lbx=lambda u0,u1,z0,z1,o0,o1:ext(orient(Polygon([lw(u,0,o)[:2] for u,o in((u0,o0),(u1,o0),(u1,o1),(u0,o1))])),Z(z0),Z(z1),True)
with made(TRAVERTINE):ext(pl,Z(-9),Z(2.4))
with made(SILVER):
    ext(back,Z(2.4),Z(11.2));lbx(0,LL,2.4,3.1,-2.3,.25);lbx(0,LL,10.6,11.3,-2.3,.35);lbx(0,.7,2.4,11.3,-2.3,.35);lbx(LL-.5,LL,2.4,11.3,-2.3,.35)
    for k in range(14):   # пластины стоят под углом к фасаду
        NOW.append(METAL)
        u=2.6+k*2.3;q=[lw(u-.09,0,-1.9)[:2],lw(u+.09,0,-1.9)[:2],lw(u+.95,0,.1)[:2],lw(u+.77,0,.1)[:2]];ext(orient(Polygon(q)),Z(3.1),Z(10.6));NOW.pop()
        if k%2==0:lbx(u+.6,min(u+2.6,LL-.6),6.2,6.4,-1.2,.1)
with made(TIMBER):lbx(.7,LL-.5,3.1,10.6,-2.25,-2.1);lbx(.7,LL-.5,10.45,10.6,-2.2,.2);lbx(.7,.85,3.1,10.6,-2.2,.1)
with made(CLEAR):
    for k in range(13):lbx(3.1+k*2.3,4.5+k*2.3,3.4,9.6,-2.1,-2.05)
with made(GRAPHITE):
    for u in(3.,13.):lbx(u,u+8.,-1.8,.4,0,.08)
hvac(2850,1853,3,6,1.8,45,Z(11.2))
NOW[:]=[WHITE]
# --- рекламный пилон у въезда
py=np.array(ccw([p for p in[(a,b) for a,b in F.get('w1458250212',[])][:4]])) if 'w1458250212' in F else None
c=np.array([2892.7,1796.2]);u=np.array([.66,-.75]);u/=np.hypot(*u);v=np.array([-u[1],u[0]]);zb=gz(*c)-gz(*CM);R4=lambda l,w:orient(Polygon([tuple(c+u*a*l+v*b*w) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]))
ext(R4(3.9,.55),zb-1,zb+16,True);
for s in(-1,1):   # белая рама вокруг утопленного поля с четырьмя строками арендаторов
    f=Face(c-s*u*3.9+0*v,c+s*u*3.9,zb+2,zb+16);f.box(0,.09,zb-1,zb+16,.55,.95);f.box(.91,1,zb-1,zb+16,.55,.95);f.box(0,1,zb+15.1,zb+16,.55,.95);f.box(0,1,zb+1.2,zb+2,.55,.95)
    with made(BLACK):f.box(.09,.91,zb+2,zb+15.1,.55,.6)
    pa=on(c-s*u*3.9,c+s*u*3.9)
    for t,k,h,fo,m in(('esentaimall',4,.62,'sans',SIGN_O),('DIOR',3,1.,'serif',SIGN_W),('BORK',2,.85,'bold',SIGN_W),('Sulpak',1,.9,'round',SIGN_W),('ESENTAI',.35,.6,'times',SIGN_W),('GOURMET',.05,.6,'times',SIGN_W)):sign(pa,t,3.9,zb+3.+k*2.6,h,fo,m,.05,.62,True)
done('w1458250211','Esentai Mall',*CM,also=['w1458250212','p742x'][:1])
# ==================== Esentai Tower
NOW[:]=[SILVER]
CT=(3020,1945);gt=g0(CT,(3040,1922));Z=lambda h:h+gt;Sx,Ex=np.array([3027.3,1910.9]),np.array([3049.4,1931.6]);fr=lambda t:Sx+(Ex-Sx)*t
WL,WI=np.array([2990.5,1950.]),np.array([3001.5,1960.4]);TW,TN,TE=np.array([3004.5,1961.]),np.array([3012.6,1970.7]),np.array([3035.2,1951.6]);TOP=161.;WT=np.array([3000.2,1953.9]);ts=lambda h:.68+(.30-.68)*h/TOP   # линия белого ребра на юго-восточном фасаде
FL=3.9;tech=(65.6,73.9)
def glaze(f,zmax,skip=None,step=1.5):
    """навесной фасад: стекло в глубине, пояса перекрытий, стойки, открытые створки"""
    f.pane(0,1,CLEAR);f.mull(step,.11,0,.24,big=4)
    for k in range(-1,int(zmax/FL)+1):
        z=Z(5+k*FL)
        if skip and skip[0]-1<5+k*FL<skip[1]-.5:continue
        if z+.95<min(f.za,f.zb) and z>f.z0:   # пояса тоже стеклянные (панорама 2026), видна только тонкая линия
            with made(CLEAR):f.box(0,1,z,z+.95,0,.06)
            with made(SILVER):f.box(0,1,z+.95,z+1.03,0,.12)
# передний, низкий объём: 117–122 м, его юго-восточная грань сужается кверху вдоль ребра
b0,b1=fr(.68),fr(ts(122.4));B=Z(-7)
f=Face(Sx,b0,B,Z(122.4),Z(123.6),Sx,b1);glaze(f,114,tech)
for k in range(1,5):f.box(0,1,Z(tech[0]+k*1.75),Z(tech[0]+.06+k*1.75),0,.06)
f.box(0,1,Z(tech[0]),Z(tech[1]),0,.1);f.box(0,1,Z(tech[1]),Z(tech[1]+.25),0,.3);f.box(0,1,Z(tech[0]-.25),Z(tech[0]),0,.3)
f=Face(WL,Sx,B,Z(117),Z(122.4));f.pane(0,1,CLEAR);f.mull(1.05,.1,0,.34,big=0)                 # юго-западная грань: частые вертикальные рёбра
for k in range(int(112/FL)+1):f.box(0,1,Z(5+k*FL),Z(5.35+k*FL),0,.1)
f=Face(WI,WL,B,Z(118),Z(117));glaze(f,112)
f=Face(b1,WI,Z(100),Z(123.6),Z(118));f.pane(0,1,CLEAR);cap([WL,Sx,b1,WI],[Z(116.2),Z(121.2),Z(121.8),Z(116.6)]);
for a,b,h0,h1 in((WL,Sx,117,122.4),(Sx,b1,122.4,123.6),(WI,WL,118,117)):beam([*a,Z(h0)],[*b,Z(h1)],.35,.3)
# высокий объём: юго-западная грань наклонена, поэтому кверху он шире
hE,hS,hW=164.5,TOP,155.;e1=TE*0+Ex+(Sx-Ex)/np.hypot(*(Sx-Ex))*2.4+(TE-Ex)/np.hypot(*(TE-Ex))*0;s1=fr(.30);w1=WI+(np.array([2.,-2.]))*0
M=np.array([[*s1,1],[*Ex,1],[*WT,1]]);ab=np.linalg.solve(M,[hS,hE,hW]);hp=lambda p:float(np.r_[p,1]@ab)
hN,hT=hp(TE),hp(TN)
fSE=Face(b0,Ex,B,Z(hS),Z(hE),s1,e1);glaze(fSE,146);fNE=Face(Ex,TE,B,Z(hE),Z(hN),e1,TE);glaze(fNE,143);fNN=Face(TE,TN,B,Z(hN),Z(hT));glaze(fNN,140);fNW=Face(TN,TW,B,Z(hT),Z(hW),TN,WT);glaze(fNW,138)
fSW=Face(TW,b0,B,Z(hW),Z(hS),WT,s1);fSW.pane(0,1,CLEAR);fSW.mull(1.6,.1,0,.2,big=4)
for z in np.arange(121,147,FL):fSW.box(0,1,Z(z),Z(z+.3),0,.1)
cap([WT,s1,e1,TE,TN],[Z(h-3.2) for h in(hW,hS,hE,hN,hT)]);tp=[(WT,hW),(s1,hS),(e1,hE),(TE,hN),(TN,hT)]
for (a,h),(b,g) in loop(tp):
    beam([*a,Z(h)],[*b,Z(g)],.4,.35);quad([*b,Z(g-3.3)],[*a,Z(h-3.3)],[*a,Z(h)],[*b,Z(g)])
for k in range(7):q=TW*(1-k/7)+TE*k/7;hvac(*(q*.8+np.array([3022,1942])*.2),2.4,5,2.2,-45,Z(hp(q)-3.1))
def blade(p,za,q_,zb,w0,w1,n,o0,o1):   # клин ребра: ширина и вынос меняются по высоте
    p,q_,n=map(np.array,(p,q_,n));d=np.array([n[1],-n[0]])*-1;P8=[]
    for c,z,w,o in((p,za,w0,o0),(q_,zb,w1,o1)):P8+= [[*(c-d*w/2-n*.2),z],[*(c-d*w/2+n*o),z],[*(c+d*w/2+n*o),z],[*(c+d*w/2-n*.2),z]]
    m=np.mean(P8,0)
    for i,j,k,l in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,2,3),(4,5,6,7)):
        t=[P8[a] for a in(i,j,k,l)];s=np.cross(np.subtract(t[1],t[0]),np.subtract(t[2],t[0]))@(np.mean(t,0)-m);quad(*(t if s>0 else t[::-1]))
NOW.append(WHITE);blade(b0,Z(-7),s1,Z(hS+.6),1.15,.95,fSE.n,1.15,.85)
w2=TW*.22+b0*.78 if 0 else None;fl=Face(WL,Sx,B,Z(120));wa=fl.at(.40,Z(0));wb=fl.at(.085,Z(118.2));blade(wa[:2],Z(-7),wb[:2],Z(118.4),2.6,.7,fl.n,2.2,.45);NOW.pop()
with made(LIGHT):   # белая линия: по ребру вниз и вдоль низа к проспекту (панорама 2026, ночь)
    e=lambda k,o:np.array(fl.at(.40+.026+(.085-.40-.018)*k,0,o)[:2]);beam([*e(.055,2.2),Z(6.3)],[*e(1,.5),Z(118.)],.32,.2);beam([*e(.055,2.2),Z(6.3)],[*fl.at(.995,0,2.2)[:2],Z(6.6)],.3,.2)
for k in range(6):   # балконы у восточного угла и у западного торца
    z=Z(122.6+k*FL)
    for f,u0,u1 in((fNE,.0,.34),(fNW,.55,1.)):f.box(u0,u1,z,z+.22,0,1.9);f.box(u0,u1,z+.22,z+1.25,1.82,1.9);f.box(u0,u0+.012,z+.22,z+1.25,0,1.9);f.box(u1-.012,u1,z+.22,z+1.25,0,1.9)
for f in(fSW,fNE):sign(lambda u,z,o,f=f:f.at(u/f.L,z,o),'THE RITZ-CARLTON',f.L*(.55 if f is fSW else .06),Z(149.4 if f is fNE else 146.6),1.5,'times',SIGN_W,.12,.25)
with made(SHOP):
    for q0,q1 in((Sx,b0),(WL,Sx)):Face(q0,q1,Z(.2),Z(4.5)).box(.02,.98,Z(.2),Z(4.5),0,.1)
sign(on(Sx,b0),'STARBUCKS',3.5,Z(4.6),.6,'futura',SIGN_W,.08,.5);sign(on(WL,Sx),'STARBUCKS COFFEE',36,Z(4.75),.6,'futura',SIGN_W,.08,.75)
# входы: сложенный навес вокруг основания, белый стеклянный тамбур
w=Polygon([tuple(p) for p in(WL,Sx,Ex,TE,TN,WI)]);nn,ns=fl.n,fSE.n
a,b,c,d=WL+nn*.1,Sx+nn*.1,Sx+nn*4.2+ns*3.2,WL+nn*3.4;quads(([*a,Z(6.4)],[*d,Z(5.)],[*c,Z(6.2)],[*b,Z(7.2)]),([*a,Z(5.9)],[*b,Z(6.7)],[*c,Z(5.8)],[*d,Z(4.6)]),([*d,Z(4.6)],[*c,Z(5.8)],[*c,Z(6.2)],[*d,Z(5.)]))
a,b,c,d=Sx+ns*.1,b0+ns*.1,b0+ns*2.6,Sx+nn*4.2+ns*3.2;quads(([*a,Z(7.2)],[*d,Z(6.2)],[*c,Z(5.4)],[*b,Z(6.2)]),([*a,Z(6.7)],[*b,Z(5.8)],[*c,Z(5.)],[*d,Z(5.8)]),([*d,Z(5.8)],[*c,Z(5.)],[*c,Z(5.4)],[*d,Z(6.2)]))
g=Face(fr(.74),fr(.98),Z(-3),Z(5.2));g.box(0,1,Z(-3),Z(.2),0,4.6);g.box(0,1,Z(4.7),Z(5.2),0,5.);
for u in np.linspace(.004,.996,8):g.box(u-.006,u+.006,Z(.2),Z(4.7),4.3,4.42)
for o in(1.1,2.2,3.3,4.35):
    for u in(.004,.996):g.box(u-.008,u+.008,Z(.2),Z(4.7),o,o+.1)
g.box(.04,.96,Z(.2),Z(4.7),0,4.3)
# подиум отеля: плоская кровля с тремя рёбрами, стекло наклонено наружу
pd_=ccw([(3011.3,1974.2),(3039.6,1947.4),(3081.3,1993.8),(3053.7,2012.7)]);Pt=orient(Polygon(pd_));bs_=[(3013.5,1972.8),(3037.6,1950.2),(3073.6,1995.2),(3053.9,2009.6)];tp=[(3011.3,1974.2),(3039.6,1947.4),(3081.3,1993.8),(3053.7,2012.7)]
for i in range(4):
    j=(i+1)%4;f=Face(bs_[i],bs_[j],Z(-7),Z(11.4),None,tp[i],tp[j]);f.pane(0,1,CLEAR);f.mull(2.4 if i==1 else 3,.12,0,.22,big=4)
    for z in(0.3,2.6,4.9,7.2,9.4):f.box(0,1,Z(z),Z(z+.14),0,.16)
rf=Pt.buffer(.5,join_style=2);ext(rf,Z(11.3),Z(12.),True)
for u in(.25,.5,.75):a=A2(tp[0])*(1-u)+A2(tp[3])*u;b=A2(tp[1])*(1-u)+A2(tp[2])*u;beam([*a,Z(12.15)],[*b,Z(12.15)],.45,.35)
for a,b in loop(ccw(tp)):beam([*a,Z(12.05)],[*b,Z(12.05)],.3,.3)
# навес для машин: пять скошенных балок и ламели
cv=[np.array(p) for p in((3043,1953.5),(3067.5,1975.5),(3076.4,1968.9),(3049.7,1942.8))]
for k in range(5):u=.02+k*.24;a=cv[0]*(1-u)+cv[1]*u;b=cv[3]*(1-u)+cv[2]*u;blade(a,Z(5.7),b,Z(5.),.5,.5,[0,1],0,0) if 0 else beam([*a,Z(5.7)],[*b,Z(5.1)],.45,.8);x,y=b*.93+a*.07;beam([x,y,Z(-1.5)],[x,y,Z(4.8)],.35)
for k in range(24):u=k/23;a=cv[0]*(1-u)+cv[3]*u;b=cv[1]*(1-u)+cv[2]*u;beam([*a,Z(6.15-.6*u)],[*b,Z(6.15-.6*u)],.22,.1)
quads(([*cv[3],Z(5.55)],[*cv[2],Z(5.55)],[*cv[1],Z(6.1)],[*cv[0],Z(6.1)]),([*cv[0],Z(6.06)],[*cv[1],Z(6.06)],[*cv[2],Z(5.51)],[*cv[3],Z(5.51)]))
done('w1458250144','Esentai Tower',*CT,also=['w1458250142'])
# ==================== Резиденции A, B, C
def fp(i):return Polygon(FT[i]).buffer(0)
FT={}
for l in open('dataset/buildings.geojsonl'):
    if '"w14582501' not in l and '"w438148789"' not in l and '"p7' not in l and '"w293218297"' not in l:continue
    f=json.loads(l)
    if f['id'] in('w1458250158','p750','p751','w1458250159','p746','p747','w1458250160','p748','p749','w293218297','w1458250196','w1458250141','w438148789'):FT[f['id']]=[loc(b,a) for a,b in f['geometry']['coordinates'][0]]
NOW[:]=[WHITE]
FLR,H1,H2,H3=3.4,68.,78.2,81.6
def residence(name,outer,pent,court,ends):
    O,N_,K=(fp(i) for i in(outer,pent,court));clean=lambda g:max(pp(g.buffer(.25,join_style=2).buffer(-.25,join_style=2).simplify(.25)),key=lambda p:p.area)
    G=orient(clean(unary_union([O,N_,K])));up=orient(clean(O));c=G.representative_point().coords[0];c=(round(c[0],1),round(c[1],1));z=lambda h:h
    def tower(g0_,h0,h1):
        n=int(round((h1-max(h0,0))/FLR));SH=[0,.75,.2,.95]
        for b0 in range(0,n,6):
            g=orient(g0_.buffer(SH[(b0//6+(h0>0))%4],join_style=2));e0,e1=max(h0,0)+b0*FLR,max(h0,0)+min(n,b0+6)*FLR;lo=h0 if b0==0 else e0;stone=b0==0 and h0<0
            if stone:   # цоколь из светлого травертина
                with made(TRAVERTINE):side(orient(g.buffer(.12,join_style=2)),h0,.9);flat(g.buffer(.12,join_style=2),.9)
            glazing(g,lo,e1,CLEAR)
            top=b0+6>=n   # над последним поясом — светлая кровля; чёрная плита на той же высоте мерцала бы сквозь неё
            with made(BLACK):
                if not top:flat(g,e1)
                flat(g,lo+.01,False)
            if top:flat(g,e1)
            r=orient(g.buffer(.42,join_style=2));q=r.difference(g.buffer(-.05))
            for k in range(b0,min(n,b0+6)+1):
                a=max(h0,0)+k*FLR-.45
                if a+.9<h0 or a+.5>e1+.06 and h1!=e1:continue
                a=max(a,lo);side(r,a,a+.5);flat(q,a+.5);flat(q,a,False)
            for a,b in loop(ccw(list(g.exterior.coords)[:-1])):
                if np.hypot(*(A2(b)-A2(a)))>1.2:
                    f=Face(a,b,lo,e1)
                    with made(SILVER):
                        f.mull(1.7,.08,0,.14)
                        for k in range(b0,min(n,b0+6)):f.box(0,1,max(h0,0)+k*FLR+1.02,max(h0,0)+k*FLR+1.08,.34,.42)     # поручни вдоль плит
    tower(G,-7,H1);tower(up,H1,H2);rail([tuple(p) for p in np.array(G.buffer(.3,join_style=2).exterior.coords)[:-1]],H1+.3,1.1,2.4,True)
    ext(up.buffer(.5,join_style=2).difference(up.buffer(-.3,join_style=2)),H2+.2,H2+1.1,True);NOW.append(SILVER)
    n=orient(clean(N_));cn=np.array(n.exterior.coords);e=max(zip(cn[:-1],cn[1:]),key=lambda s:np.hypot(*(s[1]-s[0]))if n.exterior.distance(G.exterior)>=0 and K.distance(Point((s[0]+s[1])/2))<.4 else 0)   # грань надстройки над двором
    for a,b in zip(cn[:-1],cn[1:]):
        L=np.hypot(*(b-a));big=np.allclose(a,e[0]) and np.allclose(b,e[1]);wall(a,b,H1,H3,[box(L*.45,H1+4.6,L*.45+4.2,H1+9.8)] if big else [],2.2)
        if big:beam([*(a+(b-a)*(.45+2.1/L)),H1+4.6],[*(a+(b-a)*(.45+2.1/L)),H1+9.8],.25)
    flat(n,H3-1.2);ext(n.difference(n.buffer(-.4,join_style=2)),H3-1.2,H3+.02)
    d=(e[1]-e[0])/np.hypot(*(e[1]-e[0]));an=np.degrees(np.arctan2(d[1],d[0]));m=np.array(n.centroid.coords[0]);w=np.array([-d[1],d[0]])
    for k in(-1.,.0,1.):
        o=m+d*k*9.5;hvac(*o,2.6,7,2.,an+90,H3-1.2);ext(rect(*(o+d*4.6),1.2,5,an),H3-1.2,H3-.1)
    o=np.array(up.centroid.coords[0])
    for k in(-1,1):hvac(*(o+d*k*8),2.4,5,1.7,an+90,H2)
    for x,y in ends:   # торцы: столб белых ламелей и тёмная щель рядом с ним
        P_=Point(x,y);j=G.exterior.project(P_);t0,t1=(np.array(G.exterior.interpolate((j+s)%G.exterior.length).coords[0]) for s in(-1.7,1.7));f=Face(t0,t1,-5,H2+1.1)
        f.box(0,1,-5,H2+1.1,-.3,.3)
        for k in range(int(H2/.62)):f.box(.04,.62,k*.62,k*.62+.3,.3,.78)
        f.box(-.04,.04,-5,H2+1.4,-.2,.95);f.box(.62,.7,-5,H2+1.4,-.2,.95);f.box(.96,1.04,-5,H2+1.4,-.2,.95)
    NOW.pop();en=e;q=np.array(G.exterior.interpolate(0).coords[0])
    A=np.concatenate(OUT);done(outer,name,*c,also=[pent,court]);return c
residence('Esentai Apartments, блок A','w1458250158','p750','p751',[(3003.3,1991.3),(2963.4,2025.6)])
residence('Esentai Apartments, блок B','w1458250159','p746','p747',[(2954.5,2068.5),(2990.2,2107.0)])
residence('Esentai Apartments, блок C','w1458250160','p748','p749',[(3073.0,2068.5),(3035.9,2105.8)])
# ==================== DENIZ PARK: монолитный каркас, нижние этажи остеклены
g=orient(fp('w293218297').simplify(.1));NOW[:]=[CONCRETE];CD=(2787,1787);zd=g0(CD,(2812,1780));Z=lambda h:h+zd;H0,FD,ND=6.4,4.5,10
for k in range(ND):   # плиты перекрытий
    h=H0+k*FD;s=g.buffer(1.1,join_style=2);ext(s,Z(h-.35),Z(h),True)
RT=H0+(ND-1)*FD;ax=np.array([-.50,.866]);an=np.degrees(np.arctan2(ax[1],ax[0]));ay=np.array([ax[1],-ax[0]])
gc=np.array(g.centroid.coords[0]);inn=g.buffer(-.8,join_style=2)
for i in range(-9,10):
    for j in range(-6,7):
        q=gc+ax*i*7.6+ay*j*7.6
        if inn.contains(Point(q)):ext(rect(*q,.75,.75,an),Z(-4),Z(RT))
r=orient(inn);L=r.exterior.length
for s in np.arange(0,L,7.6):q=r.exterior.interpolate(s);ext(rect(q.x,q.y,.75,.75,an),Z(-4),Z(RT))
for o in(-14,13):ext(rect(*(gc+ax*o),7,8,an),Z(-4),Z(RT+3.4))                               # лифтовые ядра
for a,b in loop(ccw(list(g.exterior.coords)[:-1])):   # остекление второго–пятого этажей
    if np.hypot(*(A2(b)-A2(a)))<2:continue
    f=Face(a,b,Z(H0),Z(H0+4*FD));f.pane(.2);f.mull(1.5,.12,.2,.42,big=5)
    for k in range(5):f.box(0,1,Z(H0+k*FD-.5),Z(H0+k*FD+.35),.2,1.2)
    for k in range(4):f.box(0,1,Z(H0+k*FD+3.),Z(H0+k*FD+3.1),.2,.36)
b_=g.buffer(-3.5,join_style=2);glazing(b_,Z(-4),Z(H0))
top=[tuple(gc+ax*u+ay*v) for u,v in((-17,-7),(24,-7),(24,6),(-17,6))];tpo=orient(Polygon(top)).intersection(g.buffer(-2));ext(tpo,Z(RT),Z(RT+5.6));ext(tpo.buffer(.3,join_style=2).difference(tpo.buffer(-.4)),Z(RT+5.3),Z(RT+6.4),True)
rail([tuple(p) for p in np.array(g.buffer(.8,join_style=2).exterior.coords)[:-1]],Z(RT),1.2,1.6,True)
for k in range(8):q=gc+ax*(-12+k*4.4)+ay*1.5;hvac(*q,2.6,3.6,1.7,an,Z(RT+5.6)) if tpo.buffer(-2).contains(Point(q)) else None
done('w293218297','DENIZ PARK (стройка)',*CD)
# ==================== Павильоны у отеля и двора
NOW[:]=[WHITE]
def pavilion(i,name,h,over,slat):
    g=orient(fp(i));c=np.array(g.centroid.coords[0]).round(1);glazing(g.buffer(-.1),-4,h,PANE if slat else CLEAR)
    for a,b in loop(ccw(list(g.exterior.coords)[:-1])):f=Face(a,b,-4,h);f.mull(1.6 if slat else 3.4,.1,-.1,.14);f.box(0,1,2.55,2.67,-.1,.12);f.box(0,1,.0,.35,-.1,.2)
    r=g.buffer(over,join_style=2)
    with made(AUTO if slat else STONE):ext(r,h,h+(.55 if slat else .2),True);ext(r.difference(r.buffer(-.3,join_style=2)),h+.2,h+(.9 if slat else .4))
    cc=np.array(orient(g).exterior.coords);a,b=max(zip(cc[:-1],cc[1:]),key=lambda s:np.hypot(*(s[1]-s[0])));L=np.hypot(*(b-a));d=(b-a)/L;n=np.array([-d[1],d[0]]);w=g.area/L
    if slat:
        for k in range(int(L/1.1)):beam([*(a+d*(k+.5)*1.1+n*.5),h+.95],[*(a+d*(k+.5)*1.1+n*(w-.5)),h+.95],.3,.22)
    else:hvac(*(a+d*L*.5+n*w*.5),2.2,4,1.5,np.degrees(np.arctan2(d[1],d[0])),h+.55)
    done(i,name,*c)
pavilion('w1458250141','Павильон в саду',3.6,1.2,True);pavilion('w1458250196','Павильон Cafeteria',10.2,.05,False)

pavilion('w438148789','Стеклянный павильон у въезда',5.4,.05,False)
