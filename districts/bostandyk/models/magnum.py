"""Magnum Cash&Carry на Радостовца 292: одноэтажный гипермаркет, вход с паркинга на востоке. Контур — OSM, фасад — панорамы и фото, кровля — снимок Esri.
Стены кремовые (AUTO), пояс и рамы порталов бордовые (ACCENT): walls.json, панорамы 2023–2024 годов."""
import zonekit;zonekit.footprints('alfarabi-west')
import json,os
from districts.kits.alfarabi_west import *
from zone_signs import sign,on
SE,NE,NW,SW=[np.array(q) for q in((499.4,461.2),(489.5,549.9),(394.5,539.3),(404.4,450.6))];C=(447,500);H=11.6;LO=-5.;zz=lambda x,y:gz(x,y)-gz(*C)
p=orient(Polygon([SE,NE,NW,SW]));W=math.dist(SE,NE);D=math.dist(NE,NW);ex=(NE-SE)/W;nx=np.array([ex[1],-ex[0]]);P=lambda u,o:tuple(SE+ex*u+nx*o)   # u — вдоль входного фасада с юга на север, o — наружу
B=lambda u0,u1,o0,o1:orient(Polygon([P(u0,o0),P(u0,o1),P(u1,o1),P(u1,o0)]))
g=zz(*P(W/2,6))
# ---- северная, западная и южная стены: сэндвич-панели, лента окон под карнизом
for a,b in edges(p):
    L=math.dist(a,b);f=Face(a,b,LO,H)
    if abs(L-W)<1 and a[0]>450:continue
    west=a[0]<450 and b[0]<450
    f.pane(m=AUTO);f.mull(6.,.16,0,.14)
    with made(CONCRETE):f.box(0,1,LO,g+.4,0,.22)
    with made(PLASTER):f.rows(list(np.arange(g+2.2,H-1.4,1.15)),.04,0,.03)
    with made(ACCENT):f.box(0,1,H-1.5,H+.5,0,.3) if not west else f.box(0,1,H-2.1,H-.7,0,.12)
    if not west:
        n=round(L/6)
        for k in range(n):
            with made(PANE):f.box((k+.1)/n,(k+.9)/n,H-3.2,H-1.9,0,.1)
            with made(WHITE):[f.box((k+.1+.2*j)/n-.05/L,(k+.1+.2*j)/n+.05/L,H-3.2,H-1.9,.1,.16) for j in range(5)]
    else:   # погрузочные доки: ворота, навес, пандус
        for k in range(6):
            u=(9+k*7.2)/L;f.box(u,u+4.2/L,g-.2,g+4.4,0,.35)
            with made(GRAPHITE if k%3 else SILVER):f.box(u+.3/L,u+3.9/L,g+.1,g+4.,.35,.5);[f.box(u+.3/L,u+3.9/L,g+.8+j*.8,g+.86+j*.8,.5,.55) for j in range(4)]
        with made(METAL):f.box(6/L,54/L,g+5.2,g+5.45,0,4.2)
        with made(CONCRETE):f.box(6/L,54/L,LO,g-.2,0,1.6)
        with made(PANE):f.box(8/L,58/L,H-4.1,H-3.1,0,.1);[f.box(u/L,(u+3)/L,H-4.6,H-3.,0,.1) for u in(66,71,76,81)]
        with made(WHITE):[f.box((8+k*1.5-.04)/L,(8+k*1.5+.04)/L,H-4.1,H-3.1,.1,.16) for k in range(34)]
        f.box(58/L,64.5/L,LO,H+1.4,0,1.2)   # лестничный блок выше кровли
        with made(ACCENT):f.box(57.9/L,64.6/L,H-.6,H+.7,1.2,1.3)
        with made(PANE):f.box(60.4/L,62.2/L,g+4,H-2.4,1.2,1.27)
flat(p,H-.5);ext(p.difference(p.buffer(-.4,join_style=2)),H-.6,H+.5)
# ---- вход: слегка выгнутый витраж между двумя порталами
N1,N2=(18.,34.5),(62.,77.);bul=lambda u:.4+3.2*max(0,math.sin(np.pi*(u-N1[1]+3)/(N2[0]-N1[1]+6))) if N1[1]-3<u<N2[0]+3 else .4
us=np.linspace(0,W,43);pts=[P(u,bul(u)) for u in us];front=orient(Polygon(pts+[P(W,-1),P(0,-1)]))
flat(front,H-.5)
[ext(q,H-.6,H+.5) for q in pp(front.difference(front.buffer(-.35,join_style=2)))]   # парапет с изнанкой: виден с кровли
for (a,b),u in zip(zip(pts[:-1],pts[1:]),us[:-1]):
    f=Face(a,b,LO,H+.5);f.pane(m=AUTO)   # зелёный витраж между кремовыми полями, над ним бордовый пояс; баннеры — отдельной моделью ниже
    c=W/42;edge=min(u,W-u-c)<c*.9
    if not edge:
        with made(TEAL):f.box(0,1,g+3.4,H-2.7,0,.06)
        with made(METAL):[f.box(q-.012,q+.012,g+3.4,H-2.7,.06,.16) for q in(.02,.27,.52,.77)];f.rows(list(np.arange(g+4.4,H-2.8,1.05)),.06,.06,.13)
        with made(SHOP):f.box(0,1,g+.7,g+2.7,0,.06)
        with made(METAL):[f.box(q-.012,q+.012,g+.7,g+2.7,.06,.14) for q in(.02,.52)]
    with made(CONCRETE):f.box(0,1,LO,g+.5,0,.25)
    with made(ACCENT):f.box(0,1,H-2.6,H-1.45,0,.5)
    with made(GRAPHITE):
        if int(round(u/W*42))%2==0:q=f.at(.5,H+1.4,.3);r=f.at(.5,H+1.9,1.8);beam(q,r,.07);ext(rect(r[0],r[1],.5,.35,-6),r[2]-.15,r[2]+.15,True)   # прожекторы
def portal(u0,u1):
    """серый портал: толстая рама со скошенными внутрь откосами, баннер, двери, вывеска над крышей"""
    o,t,ZT=6.4,1.5,H+2.4
    for a0,a1,i0,i1 in((u0,u0+t,u0,u0+t+1.7),(u1-t,u1,u1-t-1.7,u1)):
        q=orient(Polygon([P(a0,o),P(a1,o),P(i1,2.4),P(i0,2.4)]))
        with made(PLASTER):ext(q,LO,ZT-t)
    for v0,v1 in((u0-.08,u0),(u1,u1+.08)):ext(B(v0,v1,-1.5,o),LO,ZT)   # наружные бока кремовые
    mat(PLASTER);ext(B(u0,u1,-1.5,o),ZT-t,ZT);q=lambda u,z,k:[*P(u,k),z];quad(q(u0+t,ZT-t,o),q(u0+t+1.7,ZT-t-1.4,2.4),q(u1-t-1.7,ZT-t-1.4,2.4),q(u1-t,ZT-t,o));ext(B(u0,u1,-1.5,2.4),H-.5,ZT-t)
    a,b=P(u0,2.4),P(u1,2.4);f=Face(a,b,LO,ZT);L=u1-u0;m=9
    with made(TEAL):f.box(.17,.83,g+4.2,ZT-t-1.6,0,.08)
    with made(SHOP):f.box(.17,.83,g,g+3.4,0,.08)
    with made(BLACK):f.box(.36,.64,g+5.2,ZT-t-2.2,.08,.3);f.box(.12,.88,g+3.4,g+4.2,0,1.)
    sign(on(a,b),'КІРУ   ВХОД',L/2,g+3.6,.42,'bold',SIGN_W,off=1.02,center=True)
    with made(GOLD):f.box(.42,.58,g+6.,g+7.6,.3,.34)
    mat(METAL)
    for k in range(m+1):s=.18+.64*k/m;f.box(s-.06/L,s+.06/L,g,g+5,0,.16)
    f.box(.18,.82,g+2.5,g+2.62,0,.16);glazing(B(u0+L/2-3,u0+L/2+3,2.4,4.6),g-.5,g+3,SHOP);ext(B(u0+L/2-3.2,u0+L/2+3.2,2.2,4.9),g+3,g+3.3,True)
    mat(ACCENT);a,b=P(u0,o),P(u1,o);F=Face(a,b,LO,ZT);F.box(0,.012,LO,ZT,0,.18);F.box(.988,1,LO,ZT,0,.18);F.box(0,1,ZT-.25,ZT,0,.18);F.box(t/L,1-t/L,ZT-t-.2,ZT-t,0,.18)
    w=letters('magnum',0,ZT+.9,3.2,.62);k=(L-w.bounds[2])/2;mat(METAL)
    with made(SIGN_R):pan(P(u0,o-1.6),P(u1,o-1.6),affinity.translate(w,k,0),0,.5)
    for s in np.linspace(k,L-k,7):beam([*P(u0+s,o-2),ZT-.1],[*P(u0+s,o-1.8),ZT+2.4],.12)
    beam([*P(u0+k,o-1.8),ZT+1.],[*P(u1-k,o-1.8),ZT+1.],.14)
    mat()
for a in(N1,N2):portal(*a)
mat(METAL)
for u0,u1 in((3,12),(82,W-1)):   # навесы тележек
    for u in(u0,u1):
        for o in(2,6):lathe(*P(u,o),[(.07,g-1),(.07,g+2.6)],6)
    a=[P(u0-.4,1.4),P(u1+.4,1.4),P(u1+.4,6.6),P(u0-.4,6.6)];A,B_=g+3,g+2.5;quad([*a[1],A],[*a[0],A],[*a[3],B_],[*a[2],B_]);quad([*a[0],A-.1],[*a[1],A-.1],[*a[2],B_-.1],[*a[3],B_-.1])
    for u in np.arange(u0+.7,u1,1.3):ext(B(u,u+.6,2.4,5.6),g+.3,g+1.,True)
mat()
# ---- пристройки
for i,h in(('w1539732192',5.2),('w1539732193',4.6),('w1569699746',5.),('w1539732191',5.4),('w1539680699',4.4)):
    q=fp(i).difference(Polygon(pts+[tuple(NW),tuple(SW)]).buffer(.2)).difference(B(N2[0]-1,N2[1]+.6,-2,12)).buffer(0)   # двери портала свободны
    for r in pp(q):
        if r.area<15 or i in('w1539732192','w1539732193'):continue
        r=orient(r);side(r,LO,h);roof(r,h-.4,.6,.3)
f0=P(8,.0);ext(rect(*(NW+(NE-NW)*.25+np.array([-.3,1.6])),12,2.6,math.degrees(math.atan2(*(NE-NW)[::-1]))),LO,2.6)
a=NE+(NW-NE)*.55;d=(NW-NE)/D;n=np.array([d[1],-d[0]])   # наружная лестница на кровлю
for k in range(26):q=a+d*(k*.42)+n*1.;ext(rect(*q,.42,1.2,math.degrees(math.atan2(d[1],d[0]))),g+.3+k*.42,g+.42+k*.42,True)
for s in(.4,1.6):beam([*(a+n*s),g+1.3],[*(a+d*10.9+n*s),g+12.2],.07)
mat(METAL)
# ---- кровля: крестовые коньки, дефлекторы, агрегаты, зенитные фонари
R=lambda u,v:tuple(SE+ex*u-nx*v)
def ridge(a,b,w=2.6,h=.45):   # коньки — цвета кровли
    mat()
    a,b=np.array(a),np.array(b);d=(b-a)/math.dist(a,b);m=np.array([d[1],-d[0]])*w;z=H-.48;quad([*(a+m),z],[*(b+m),z],[*b,z+h],[*a,z+h]);quad([*(b-m),z],[*(a-m),z],[*a,z+h],[*b,z+h])
ridge(R(W/2,1),R(W/2,D-1));ridge(R(1,D/2),R(W-1,D/2));mat(SILVER)
for u in(14,38,56,78):
    for v in(20,46,72):x,y=R(u,v);lathe(x,y,[(.55,H-.5),(.55,H+.5),(.95,H+.6),(.95,H+1.),(0,H+1.35)],10)
for u,v in((26,30),(26,62),(66,30),(66,62),(48,80)):hvac(*R(u,v),3,7,2.,6,H-.5)
for u in np.arange(8,W-6,9):q=[R(u,34),R(u+2,34),R(u+2,40),R(u,40)];ext(orient(Polygon(q)),H-.5,H+.05)
mat();done('w428025699','Гипермаркет Magnum',*C,also=['w1569699746','w1539732191','w1539680699'])
# ==================== баннеры над витражом: розовый посередине, розово-зелёные по краям (цвета дома w1539732192)
for u0,u1,t in((1.5,17.6,0),(35,61.6,1),(77.4,W-1.5,0)):
    m=max(1,round((u1-u0)/2.2));V=np.linspace(u0,u1,m+1)
    for k,(a0,a1) in enumerate(zip(V[:-1],V[1:])):
        with made(AUTO if t or int(k/m*3)%2==0 else ACCENT):f=Face(P(a0,bul(a0)),P(a1,bul(a1)),H-1.4,H+1.4);f.box(0,1,H-1.4,H+1.4,.06,.3)
        if t and k%3==1 and abs((a0+a1)/2-48.3)>7:
            with made(ACCENT):pan(P(a0,bul(a0)),P(a1,bul(a1)),Point(1.1,H-.2).buffer(.8,quad_segs=4),.3,.33)
    c=(u0+u1)/2;w=letters('magnum',0,H-.75,1.7 if t else 1.1,.34 if t else .22);k=c-w.bounds[2]/2
    with made(WHITE):pan(P(k,bul(c)+.34),P(k+20,bul(c)+.34),w,0,.06)
done('w1539732192','Magnum, баннеры',*C)
# ==================== стоянка: разметка мест. Ряды — stalls.json района, сами машины ставит слой «Машины» (life.py)
C=(500,540);zz=lambda x,y:gz(x,y)-gz(*C)
def stripe(p,q,w=.1):   # линия разметки: асфальт стоянки на .32 выше рельефа (groundwork.js)
    p,q=np.array(p),np.array(q);d=(q-p)/math.dist(p,q);v=np.array([-d[1],d[0]])*w/2;K=[p-v,q-v,q+v,p+v];quad(*[[*k,zz(*k)+.34] for k in K])
for a,b,n in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'stalls.json')))[0]['rows']:
    a,b=np.array(a),np.array(b);L=math.dist(a,b);d=(b-a)/L;v=np.array([-d[1],d[0]])
    with made(PLASTER):[stripe(a+d*L*i/n-v*2.4,a+d*L*i/n+v*2.4) for i in range(n+1)]
# ---- ряд киосков вдоль северной границы: размеры и кровли — снимок
with made(PLASTER):
    for x0,x1,m in((375.5,383,SILVER),(389,395,STONE),(396,403.5,TIMBER),(410,417,STONE),(417.6,424,SILVER),(425,431,GRAPHITE),(432,438.6,TERRACOTTA),(439.4,446,SILVER),(447.6,454,CONCRETE),(455,463,SILVER),(464,471,CONCRETE),(471.6,480,SILVER),(482,493,GRAPHITE)):
        x=(x0+x1)/2;y=595.+(x-374)*.093;z=zz(x,y);R_=rect(x,y,x1-x0,5.4,5.3);ext(R_,z-.6,z+3)
        with made(m):ext(rect(x,y-.4,x1-x0+.5,6.6,5.3),z+3,z+3.22,True)
        with made(SHOP):ext(rect(x+.25,y-2.75,(x1-x0)*.8,.1,5.3),z+.8,z+2.5,True)
# ---- будка охраны: внутри стоянки, за тротуаром, южнее въезда с Серкебаева (панорама 2024 года); по шлагбауму на въезд и выезд
G0=.4   # тротуар и земля у ограды выше рельефа (groundwork.js)
x,y=536.6,539.4;z=zz(x,y)+.3;R_=rect(x,y,2.4,2.4,-5)
with made(TRAVERTINE):ext(R_,z-.6,z+2.5)
with made(BLACK):side(rect(x,y,2.46,2.46,-5),z+1.1,z+2.1)
with made(GOLD):loft(ccw(rect(x,y,3.2,3.2,-5)),[(x,y)]*4,z+2.5,z+3.6);flat(rect(x,y,3.2,3.2,-5),z+2.5,False)
def barrier(a,b):
    with made(METAL):ext(rect(*a,.4,.4),zz(*a),zz(*a)+1.4)
    with made(WHITE):beam([*a,zz(*a)+1.25],[*b,zz(*a)+1.3],.1)
barrier((539.6,543),(539.1,551.2));barrier((537.8,561.8),(538.5,553.6));barrier((367.3,527.6),(370.2,518.8))
# ---- ограда по всему периметру: линия — снимок, вид — панорамы 2023–2024 годов; разрывы только на въездах
def fence(A,h,kind,st=2.5):
    """kind: 'bar' — светлая решётка на столбах, 'sheet' — профлист на бетонном цоколе"""
    bar=kind=='bar'
    for a,b in zip(A[:-1],A[1:]):
        a,b=np.array(a,float),np.array(b,float);L=math.dist(a,b);m=max(1,round(L/st));Q=[a+(b-a)*k/m for k in range(m+1)];Z=lambda p:zz(*p)+G0;an=math.degrees(math.atan2(*(b-a)[::-1]))
        with made(SILVER if bar else TRAVERTINE):
            for p in Q:ext(rect(*p,.1,.1,an),Z(p)-.6,Z(p)+h+.08)
        for p,q in zip(Q[:-1],Q[1:]):
            if bar:
                with made(SILVER):
                    for e in(.18,h-.32,h-.04):beam([*p,Z(p)+e],[*q,Z(q)+e],.05)
                    for t in np.arange(1,14)/14:c=p+(q-p)*t;z=Z(p)+(Z(q)-Z(p))*t;e=(b-a)/L*.02;l=[[*(c-e),z+.18],[*(c+e),z+.18],[*(c+e),z+h-.32],[*(c-e),z+h-.32]];quad(*l);quad(*l[::-1])
            else:
                with made(CONCRETE):v=(b-a)/L;n_=np.array([-v[1],v[0]])*.12;q4=[p-n_,q-n_,q+n_,p+n_];[quad([*u,Z(u)-.6],[*w,Z(w)-.6],[*w,Z(w)+.35],[*u,Z(u)+.35]) for u,w in zip(q4,q4[1:]+q4[:1])];quad(*[[*u,Z(u)+.35] for u in q4])
                K=12;R_=[p+(q-p)*k/K+n_*(.35 if k//2%2 else -.35) for k in range(K+1)]   # волна профлиста
                with made(METAL):
                    for u,w in zip(R_[:-1],R_[1:]):l=[[*u,Z(u)+.35],[*w,Z(w)+.35],[*w,Z(w)+h],[*u,Z(u)+h]];quad(*l);quad(*l[::-1])
EF=lambda y:548.6-.0905*(y-440)   # вдоль Серкебаева: параллельно тротуару и проезжей части
SOUTH=(EF(441.6),441.6)
fence([(EF(540.6),540.6),SOUTH],1.6,'bar')
fence([SOUTH,(500.4,434.7),(466,431.2)],1.6,'bar')
fence([(466,431.2),(386,423.6),(381.2,423.2),(376.9,472),(374.1,487),(371.4,515),(370.6,518.6)],2.3,'sheet')
fence([(367.2,528),(365.3,536.3),(363.8,554.6)],1.6,'bar')
fence([(363.4,560.6),(361.4,585),(360.5,597.2),(450,605.3),(494,609.4),(535.1,612.9),(535.4,607.6)],1.6,'bar')
fence([(535.9,600.4),(537.7,570),(538.2,563.4)],1.6,'bar')
# ---- мачты освещения: свет — в extra/magnum.js
with made(GRAPHITE):
    for x,y in((409,586.7),(474,592.7),(409,566.4),(474,573),(516,577.6),(519.8,540),(526.6,496),(530.4,464)):
        h=zz(x,y);lathe(x,y,[(.3,h-.3),(.3,h+.5),(.1,h+.6),(.07,h+9)],8)
        for e in(-1,1):beam([x,y,h+8.9],[x+1.1*e,y,h+9.15],.08);ext(rect(x+1.3*e,y,.7,.3),h+9.1,h+9.22,True)
done('w1539732193','Стоянка Magnum',*C)
