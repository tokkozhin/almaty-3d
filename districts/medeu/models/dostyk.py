"""Проспект Достык у Абая: гостиница «Казахстан», Дворец Республики, памятник Абаю, станция канатки, «Арман», Novotel.
Контуры — OSM, раскладка кровель — снимок Esri; фасады и материалы — панорамы Яндекса 2023–2024 (dostyk.sources.json)."""
import zonekit;zonekit.footprints('republic')
from districts.kits.republic import *
from zone_signs import sign,on
def frame(p):   # четыре угла здания, начиная с юго-запада, против часовой
    q=ccw(p.minimum_rotated_rectangle);k=min(range(4),key=lambda i:q[i][0]+q[i][1]);return q[k:]+q[:k]
def quadin(q,d):return ccw(orient(Polygon(q)).buffer(-d,join_style=2))
def same(q,r):return[min(r,key=lambda v:math.dist(v,a)) for a in q]   # углы r в порядке q
def at(f):return lambda u,z,o:f.at(u/f.L,z,o)   # грань → координаты вывески в метрах
def sheet(f,u0,u1,z0,z1,o,m):   # гладкая плоскость на грани
    with made(m):quad(f.at(u0,z0,o),f.at(u1,z0,o),f.at(u1,z1,o),f.at(u0,z1,o))
# ==================== гостиница «Казахстан»: линза, на длинных сторонах соты треугольных лоджий, на торцах глухие пилоны, сверху складчатая корона
core=fp('r19439823');C=mid(core);S=U([core,fp('p292'),fp('p293')]).buffer(.35,join_style=2).buffer(-.35,join_style=2);S=solid(max(pp(S),key=lambda q:q.area));H=86.;n=25;fl=(H-10)/n;X,Y=C
with made(GRAPHITE):side(S.buffer(-1.3),9,H)
E=list(edges(S));tooth=lambda a,b:4793<(a[1]+b[1])/2<4829 and 1.8<math.dist(a,b)<3.8 and abs(a[0]-X)>8.6 and abs(b[0]-X)>8.6
for a,b in E:
    L=math.dist(a,b);f=Face(a,b,9,H);y=(a[1]+b[1])/2
    if tooth(a,b):
        if f.n[1]<0 or y<4796:   # к солнцу — остеклённая дверь лоджии, с обратной стороны — глухая щека
            f.pane();f.mull(L/2,.1,0,.08)
            for r in range(n):f.box(0,1,10+r*fl-.15,10+r*fl+.5,0,.1)
        else:f.pane(m=AUTO)
    elif 5<L<8 and abs(f.n[0])>.8:   # торцевые пилоны: по два маленьких окна на этаж
        wall(a,b,9,H,[box(L*u-.62,10+(r+.36)*fl,L*u+.62,10+(r+.8)*fl) for r in range(3,n) for u in(.36,.7)],.35)
        for r in range(n):
            for u in(.36,.7):sheet(f,u-.62/L,u+.62/L,10+(r+.36)*fl,10+(r+.8)*fl,-.33,PANE)
    else:f.pane(m=AUTO)
tips=[p for k,(a,b) in enumerate(E) for p in[b] if tooth(a,b) or tooth(*E[(k+1)%len(E)])]
for s in(-1,1):   # перекрытия лоджий: закрывают вырез между зубцами, край идёт по вершинам
    q=sorted([p for p in tips if (p[0]-X)*s>0],key=lambda p:p[1]);h=Polygon([*q,(X,q[-1][1]),(X,q[0][1])]).convex_hull;g=[orient(k) for k in pp(h.difference(S.buffer(.02))) if k.area>.35 and abs(k.centroid.x-X)>8]
    for k in g:
        c=max(edges(k),key=lambda e:math.dist(*e));d=Face(*c,0,1)
        if d.n[0]*s<0:c=c[::-1]
        for r in range(n):
            z=10+r*fl;ext(k,z-.13,z+.13,True)
            f=Face(*c,z,z+1);f.box(0,1,z-.16,z+.22,-.12,.05)
            with made(METAL):f.box(0,1,z+.95,z+1.02,-.08,0)
for k,(a,b) in enumerate(E):   # рёбра по вершинам зубцов во всю высоту
    if tooth(a,b) and tooth(*E[(k+1)%len(E)]) and (b[0]-X)*(b[0]-a[0])>0:ext(rect(*b,.34,.34,0),10,H)
for x,y0,y1 in((5333.2,4787.4,4793),(5329.6,4829,4834.2)):   # средний пилон торца и щели с окнами по бокам
    ext(orient(box(x-.95,y0,x+.95,y1)),9,H+1.5)
    for r in range(n):
        for k in(-1,1):
            with made(GOLD):ext(orient(box(x+k*1.35-.4,y0+1.2,x+k*1.35+.4,y1-1.2)),10+r*fl,10+r*fl+1.1)
low3=S.convex_hull   # балконы трёх нижних этажей обходят торцы дугой
for k in range(3):
    z=10.4+k*fl
    for w in(box(X-14,4780,X+14,4797),box(X-14,4826.5,X+14,4840)):
        g=orient(max(pp(low3.buffer(1.5).intersection(w)),key=lambda q:q.area));ext(g,z-.2,z+.15,True);ext(orient(g.difference(g.buffer(-.18))),z,z+1.1,True)
hull=orient(S.convex_hull);flat(S,H);R0=orient(hull.buffer(-.6))   # верхний этаж в тени, над ним складчатый венец
with made(GLASS):side(R0,H,H+2.6)
with made(GRAPHITE):ext(orient(hull.buffer(.2)),H+2.2,H+2.75,True)
with made(LIGHT):   # линии света по карнизу под венцом: ночью два белых пояса (съёмка с дрона, ролик 4K, 2:31)
    for z,o in((H-.55,.12),(H+2.3,.28)):r_=orient(hull.buffer(o));side(r_,z,z+.32)
O=orient(core.buffer(3.3).simplify(.05));m=30;ring_=[O.exterior.interpolate(k/(2*m),normalized=True) for k in range(2*m)]
def out(p,s,z):return[X+(p.x-X)*s,Y+(p.y-Y)*s,z]
for k in range(m):   # складка: ребро наружу, впадины внутрь; над ребром шатровый зубец со шпилем
    a,c,b=ring_[2*k],ring_[2*k+1],ring_[(2*k+2)%(2*m)];z0,z1,z2,z3=H+2.6,H+5.7,H+7.6,H+11.6
    A0,B0,M0=out(a,.97,z0+.5),out(b,.97,z0+.5),out(c,1.03,z0);A1,B1,M1=out(a,1.03,z1),out(b,1.03,z1),out(c,1.15,z1-.3);A2_,B2_,M2=out(a,1.0,z1+.5),out(b,1.0,z1+.5),out(c,1.09,z2);D0,D1=out(c,1.05,z3-1.9),out(c,1.02,z3)
    Q=[(A0,M0,M1,A1),(M0,B0,B1,M1)]
    for q in Q:quad(*q);quad(*q[::-1])
    with made(GOLD):
        for t in((A1,M1,M2),(M1,B1,M2),(A1,M2,A2_),(B1,B2_,M2)):T([t]);T([t[::-1]])
        l,r=[(np.array(M2)+(np.array(v)-np.array(M2))*.62).tolist() for v in(A1,B1)]   # вогнутый шатёр
        for t in((l,M2,D0),(M2,r,D0),(r,l,D0)):T([t]);T([t[::-1]])
        beam(D0,D1,.16);lathe(D1[0],D1[1],[(0,z3-.1),(.2,z3+.1),(0,z3+.35)],8)
glazing(orient(core.buffer(-.4)),H+2.7,H+6.4);roof(orient(core.buffer(.2)),H+6.4,.5,.4);flat(orient(core.buffer(3)),H+2.76);hvac(X,Y-6,4,6,1.8,0,H+6.4);ext(rect(X,Y+5,6,8,0),H+6.4,H+9)
# стилобат: стекло в глубине, терраса с бетонным ограждением, по верху широкий золотой пояс
st=solid(fp('p303'));lo=low(C,st);W_in=st.buffer(-3.,join_style=2);glazing(W_in,lo,8)
for a,b in edges(orient(W_in.simplify(.4))):Face(a,b,lo,8).mull(2.4,.16,0,.2)
deck=orient(st.buffer(-.7,join_style=2).simplify(.2))
with made(CONCRETE):
    ext(deck,3.6,4.2,True);ext(orient(deck.difference(deck.buffer(-.35,join_style=2))),4.1,5.2,True)
    for a,b in edges(orient(st.buffer(-1.6,join_style=2).simplify(.6))):
        L=math.dist(a,b);k=max(1,round(L/7.2))
        for i in range(k):x,y=A2(a)+(A2(b)-A2(a))*(i+.5)/k;ext(rect(x,y,.8,.8,-5),lo,7.8)
with made(GOLD):
    ext(st,7.6,10.3,True)
    for a,b in edges(st.simplify(.35)):
        L=math.dist(a,b)
        if L<1:continue
        f=Face(a,b,7.6,10.3)
        for z in(7.75,8.6,9.45):f.box(0,1,z,z+.42,0,.16)
        for k in range(1,round(L/1.5)):u=k/round(L/1.5);f.box(u-.12/L,u+.12/L,7.65,10.25,0,.26)
flat(orient(st.buffer(-.5,join_style=2)),10.36)
for i in['p%d'%k for k in(294,295,296,297,299,300,301)]:   # фонари нижних залов — золотые барабаны
    x,y=mid(fp(i))
    with made(GOLD):ring(x,y,2.35,2.75,10,12.2,18);[ring(x,y,2.7,2.86,z,z+.3,18) for z in(10.6,11.3,11.95)]
    with made(GLASS):lathe(x,y,[(2.4,11.4),(1.5,11.9),(0,12.2)],14,False)
x,y=mid(fp('p298'));ring(x,y,7.6,8.1,10,11.2,28)
with made(GLASS):lathe(x,y,[(7.7,11.1),(5,12.5),(0,13.6)],28,False)
for k in range(12):g=2*math.pi*k/12;beam([x+7.8*math.cos(g),y+7.8*math.sin(g),11.2],[x,y,13.7],.32)
p=fp('p302');side(p,lo,12);flat(p,12)
g0_=4.4   # пристройки: чёрный Elegant Hall вдоль Зенкова, терраса с шатром у Достыка
hall=solid(U([fp('p304'),fp('p308').intersection(box(5360,4762,5390,4790)),fp('p311')]).buffer(.3,join_style=2).buffer(-.3,join_style=2));hall=orient(hall if hall.geom_type=='Polygon' else max(pp(hall),key=lambda q:q.area));annex=[orient(fp(i)) for i in('p309','p310')]
with made(GRAPHITE):
    side(hall,lo,8.6);roof(hall,8.6,.8,.35)
    for q in annex:ext(q,3.4,3.7,True);[ext(rect(*v,.25,.25,-5),lo,3.4) for v in ccw(q)]
for q in annex:glazing(orient(q.buffer(-.3,join_style=2)),lo,3.4,SHOP)
for a,b in edges(hall):
    f=Face(a,b,lo,8.6);L=f.L
    if L>12 and f.n[0]>.8:
        sheet(f,.02,.98,4.6,7.2,.03,CLEAR);sheet(f,.02,.98,.3,3.2,.03,SHOP)
        with made(GRAPHITE):[f.box(u-.06/L,u+.06/L,lo,7.3,0,.16) for u in np.linspace(.02,.98,round(L/1.7))];f.box(0,1,3.3,3.55,0,1.6)
        if L>30:sign(at(f),'ELEGANT HALL',L*.3,7.45,.95,'sans',GOLD)
r=orient(fp('p307'))
with made(CONCRETE):side(r,lo,g0_);ext(orient(r.difference(r.buffer(-.3,join_style=2))),g0_-.1,g0_+1.1,True)
flat(r,g0_)
for a,b in edges(r):
    f=Face(a,b,lo,g0_)
    if f.L>30 and f.n[0]<-.8:sheet(f,.05,.72,.3,3.,.04,SHOP);f.mull(3,.18,0,.12);sign(at(f),'NOODLES',f.L*.6,3.2,.75,'serif',SIGN_W)
q=orient(fp('p306'))
with made(CONCRETE):side(q,lo,3.6);roof(q,3.6,.6,.25)
A=At(5300.6,4735.5,-84.2)   # белый шатёр на террасе
for k in range(8):
    t0,t1=math.pi*k/8,math.pi*(k+1)/8;P=lambda t,u:[*A(u,-3.7*math.cos(t)),g0_+2.3+1.5*math.sin(t)]
    with made(WHITE):quad(P(t0,-8),P(t1,-8),P(t1,8),P(t0,8));quad(P(t0,8),P(t1,8),P(t1,-8),P(t0,-8))
for u in np.linspace(-8,8,5):
    for v in(-3.6,3.6):ext(rect(*A(u,v),.14,.14,-84),g0_,g0_+2.4)
a_=At(5296.6,4768,-84.2)   # лестница с проспекта на террасу
with made(CONCRETE):
    for k in range(14):ext(a_.box(k*.75,-4.4,k*.75+.8,-1.6),lo,g0_-.3*k,True)
with made(BLACK):ext(rect(5276,4782,.9,1.4,5),lo,2.5);ext(rect(5276,4782,.9,1.7,5),10,13)   # стела у въезда
with made(GOLD):[ext(rect(5276,4782+k,.4,.25,5),lo,12.6) for k in(-.75,.75)]
done('r19439823','Гостиница «Казахстан»',*C,also=['p%d'%k for k in range(292,305)]+['p306','p307','p308','p309','p310','p311'])
# ==================== Дворец Республики: белые парные пилоны по углам, стена стекла к площади, рифлёный свес с золотыми кессонами
R=fp('w53280121');C=mid(R);q=frame(R);lo=low(C,R);roofp=orient(Polygon(q));Z0,Z2=14.4,20.4;fr=lambda i,j:Face(q[i],q[j],0,1)
D=[11.5 if fr(i,(i+1)%4).n[0]<-.9 else 7. for i in range(4)]   # вынос кровли: к площади больше
def cut_in(D):   # четырёхугольник, у которого каждая сторона отодвинута на своё расстояние
    G=[(A2(q[i])-fr(i,(i+1)%4).n*D[i],fr(i,(i+1)%4).d) for i in range(4)];o=[]
    for i in range(4):
        (p0,d0),(p1,d1)=G[i-1],G[i];t=np.linalg.solve(np.array([d0,-d1]).T,p1-p0)[0];o.append(tuple(p0+d0*t))
    return o
w=cut_in(D);prof=[(1.,Z0),(.74,Z0+.75),(.3,Z0+1.9),(.08,Z0+3.),(0,Z2)];rings=[cut_in([d*s+.001 for d in D]) for s,_ in prof]   # профиль свеса: полого, у края загиб вверх
for i in range(4):
    j=(i+1)%4;L=math.dist(q[i],q[j]);front=D[i]>8;Pt=lambda k,u:np.array([*(A2(rings[k][i])*(1-u)+A2(rings[k][j])*u),prof[k][1]])
    for k in range(4):quad(Pt(k,0),Pt(k,1),Pt(k+1,1),Pt(k+1,0))
    with made(SILVER):
        if front:   # рейки вдоль края; золотые кессоны занимают среднюю полосу
            for k,m in((0,7),(2,6)):
                for t in(np.arange(m)+.5)/m:a,b=Pt(k,0)*(1-t)+Pt(k+1,0)*t,Pt(k,1)*(1-t)+Pt(k+1,1)*t;beam(a-[0,0,.06],b-[0,0,.06],.16,.2)
        else:
            m=round(L/1.25)
            for v in range(1,m):
                for k in(0,1,2):beam(Pt(k,v/m)-[0,0,.06],Pt(k+1,v/m)-[0,0,.06],.18,.2)
        m=round(L/1.25)
        for v in range(1,m):beam(Pt(3,v/m),Pt(4,v/m),.16,.22)
    if front:
        m=round(L/2.1);n_=5
        for v in range(m):
            for t in range(n_):
                e=[Pt(1,(v+a)/m)*(1-(t+b)/n_)+Pt(2,(v+a)/m)*((t+b)/n_) for a,b in((.09,.1),(.66,.1),(.66,.92),(.09,.92))];d=[p-[0,0,.42] for p in e]
                with made(GOLD):quad(*d);[quad(e[x],e[(x+1)%4],d[(x+1)%4],d[x]) for x in range(4)]
belt(roofp,Z2-.35,.45,.2);flat(roofp,Z2);ext(roofp.difference(roofp.buffer(-.7,join_style=2)),Z2-.1,Z2+.55)
FL=1.6   # пол фойе: на него ведёт лестница
def pylon(f,u,z0,wd=3.1):   # белый пилон с раструбом-капителью, облицовка рядами
    L=f.L;h=wd/2/L
    with made(WHITE):
        f.box(u-h,u+h,z0,Z0-2.2,-.6,2.3)
        for z in np.arange(z0+1.2,Z0-2.4,1.2):f.box(u-h-.02/L,u+h+.02/L,z,z+.05,2.2,2.34)
        a,b=[[f.at(u-h-e/L,z,-.4),f.at(u-h-e/L,z,2.3+e),f.at(u+h+e/L,z,2.3+e),f.at(u+h+e/L,z,-.4)] for e,z in((0,Z0-2.2),(1.1,Z0-.55))]
        for k in range(3):quad(a[k],a[k+1],b[k+1],b[k]);quad(a[k+1],a[k],b[k],b[k+1])
        f.box(u-h-1.1/L,u+h+1.1/L,Z0-.55,Z0+.1,-.4,3.4)
for i in range(4):
    a,b=w[i],w[(i+1)%4];f=Face(a,b,lo,Z0+.3);L=f.L
    if f.n[0]<-.9:   # к площади: 22 оси стекла, снизу стеклянный вестибюль с дверями
        f.pane(m=GLASS);u0,u1=.5-24.5/L,.5+24.5/L
        with made(BLACK):
            for u in np.linspace(u0,u1,23):f.box(u-.05/L,u+.05/L,FL,Z0,0,.14)
            for z in(FL+3.3,FL+4.,FL+7.6,FL+8.4):f.box(u0,u1,z-.05,z+.06,0,.14)
            for s in(0,1):
                for u in np.linspace(.005,(u0*L-9.2)/L,4):u=1-u if s else u;f.box(u-.05/L,u+.05/L,lo,Z0,0,.14)
            for z in(4.6,9.):f.box(0,1,z,z+.16,0,.1)
        with made(GRAPHITE):f.box(u0,u1,FL+3.05,FL+3.4,0,.55)
        for k in range(6):   # двери
            u=u0+(u1-u0)*(k+.5)/6
            with made(METAL):f.box(u-1.5/L,u+1.5/L,FL+2.35,FL+2.5,0,.25);[f.box(u+e/L-.06/L,u+e/L+.06/L,FL,FL+2.4,0,.25) for e in(-1.5,0,1.5)]
        for s in(0,1):
            for e in(2.1,6.7):u=u0-e/L;pylon(f,1-u if s else u,lo)
    elif f.n[0]>.9:   # к Кармысова: стекло между пилонами
        f.pane(m=GLASS)
        with made(BLACK):f.mull(2.2,.1,0,.14);f.rows([3.4,6.8,10.4],.12,0,.14)
        for u in(2.4,7.2,L-7.2,L-2.4):pylon(f,u/L,lo)
        for u in np.linspace(17,L-17,5):pylon(f,u/L,lo,2.2)
    else:   # бока: белая облицовка, верхняя широкая лента, под ней узкая
        with made(WHITE):f.pane(m=WHITE);[f.box(0,1,z,z+.04,0,.05) for z in np.arange(-1,Z0,1.2)]
        for z0,z1 in((9.3,13.4),(5.3,7.7)):
            sheet(f,.12,.88,z0,z1,.12,GLASS)
            with made(BLACK):[f.box(u-.05/L,u+.05/L,z0,z1,.1,.26) for u in np.linspace(.12,.88,round(L*.76/2.1))];f.box(.12,.88,z0-.1,z0,.05,.3);f.box(.12,.88,z1,z1+.1,.05,.3)
        for u in(2.2,7.,L-7.,L-2.2):pylon(f,u/L,lo)
        for u in np.linspace(.2,.8,4):sheet(f,u-1.4/L,u+1.4/L,-1.6,1.4,.06,GRAPHITE)
i=next(i for i in range(4) if D[i]>8);f=Face(q[i],q[(i+1)%4],0,1);L=f.L   # лестница во весь фасад под свесом
zs=min(gz(*f.at(u,0,5.)[:2]) for u in(.1,.5,.9))-gz(*C);N=15;inn=D[i]-.2
with made(CONCRETE):
    f.box(.03,.97,lo,FL,-inn-.3,-4.6)
    for k in range(N):f.box(.075,.925,lo,FL-(FL-zs)*(k+1)/(N+1),-4.7+k*.64,-4.7+(k+1)*.64)
with made(STONE):   # гранитные скамьи-уступы по краям лестницы
    for s in(0,1):
        for k,(u,o) in enumerate(((.05,-4.4),(.062,-2.5),(.05,-.6),(.062,1.3),(.05,3.2))):u=1-u if s else u;f.box(u-2.6/L,u+2.6/L,lo,FL-(FL-zs)*(k*3+1)/(N+1)+.45,o,o+1.2)
A=At(*C,math.degrees(math.atan2(q[1][1]-q[0][1],q[1][0]-q[0][0])));s=A.box(-10.5,-32,50,31);side(s,Z2,Z2+2.6);roof(s,Z2+2.6,.5,.5)   # надстройка сцены и зала — по снимку
for u,v in((-6,-10),(-6,10),(35,-12),(35,8)):hvac(*A(u,v),4.,7.,1.8,A.a,Z2+2.6)
ribs(ccw(s),Z2,Z2+2.6,3.,.25,.3)
done('w53280121','Дворец Республики',*C)
# ==================== памятник Абаю: пьедестал из рваного красного гранита, бронзовая фигура в чапане
P=fp('w1263428387');C=X,Y=mid(P);a=5.;rnd=np.random.default_rng(5)
for w_,z0,z1 in((13,-1.5,.3),(10.4,.3,.6),(8.2,.6,.95)):ext(rect(X,Y,w_,w_,a),z0,z1,True)
for k in range(9):   # ряды камня, каждый чуть смещён; пьедестал сужается кверху
    t=k/8;w_=6.2-2.*t;z=.95+k*.74;ext(rect(X,Y,w_-.12,w_-.12,a),z,z+.74,True)
    for f in[Face(p,r,z,z+.74) for p,r in edges(orient(rect(X,Y,w_-.12,w_-.12,a)))]:
        c=0.
        while c<.98:d=min(.98-c+.02,rnd.uniform(.2,.38));o=rnd.uniform(.05,.24);f.box(c+.01,min(1,c+d)-.01,z+.03,z+.71,0,o);c+=d
f=[Face(s,t,2,6) for s,t in edges(orient(rect(X,Y,4.9,4.9,a))) if Face(s,t,0,1).n[0]<-.9][0]
with made(GOLD):f.box(.36,.64,4.4,5.6,.2,.42)
z=.95+9*.74
with made(GRAPHITE):
    ext(rect(X,Y,2.7,2.5,a),z,z+.25,True);z+=.2
    lathe(X,Y,[(1.18,z),(1.12,z+1.6),(.98,z+3.2),(1.2,z+4.9),(1.12,z+5.4),(.42,z+5.75),(.32,z+5.95),(.47,z+6.3),(.5,z+6.6),(.36,z+6.95),(0,z+7.1)],18)
    for v in(-1,1):beam([X,Y+v*1.12,z+5.2],[X-.15,Y+v*1.35,z+3.2],.52);beam([X-.9,Y+v*.45,z+.2],[X-.8,Y+v*.5,z+4.6],.3)
    beam([X-.15,Y-1.3,z+3.3],[X-.95,Y-.5,z+4.1],.42);beam([X-1.05,Y-.75,z+3.9],[X-1.1,Y-.15,z+4.5],.5,.16)   # книга у груди
done('w1263428387','Памятник Абаю',*C)
# ==================== нижняя станция канатной дороги: тёмное стекло наклонными гранями, на кровле «Көк Төбе»
p=fp('w51155893');C=c=mid(p);lo=low(C,p);v=ccw(p.simplify(.5));t=[(c[0]+(x-c[0])*1.12,c[1]+(y-c[1])*1.12) for x,y in v];b=[(c[0]+(x-c[0])*.94,c[1]+(y-c[1])*.94) for x,y in v];H=12.
for i in range(len(v)):
    j=(i+1)%len(v);f=Face(b[i],b[j],lo,H-.5,None,t[i],t[j]);f.pane(m=TEAL)
    with made(BLACK):f.mull(1.6,.09,0,.12);f.rows([1,3.4,3.9,6.2,8.6,9.1],.1,0,.12)
    if f.n[1]>.5 or f.n[0]<-.7:
        with made(GRAPHITE):f.box(0,1,3.3,3.6,0,2.2)
tp=orient(Polygon(t))
with made(SILVER):belt(tp,H-.5,.6,.12)
roof(tp,H,.5,.35);mx=At(5430,4532,-33);ext(mx.box(-4.5,-4,4.5,4),H,H+3.2);roof(orient(mx.box(-4.5,-4,4.5,4)),H+3.2,.3,.2);hvac(*mx(9,2),3,5,1.6,-33,H)
f=max((Face(t[i],t[(i+1)%len(t)],H,H+1) for i in range(len(t))),key=lambda f:f.n@np.array([-.83,.56]));L=f.L
sign(at(f),'Көк Төбе',2.2,H+1.3,2.3,'times',ACCENT,.2,-.6)
with made(METAL):[beam(f.at(u,H,-.8),f.at(u,H+2.6,-.8),.12) for u in np.linspace(.1,.8,7)];f.box(.08,.82,H+1.,H+1.12,-.85,-.7)
with made(ACCENT):f.box(.84,.92,H+1.4,H+2.6,-.7,-.2)
a_,b_=A2((5445.1,4530.2)),A2((6774.04,3636.16));d=(b_-a_)/np.hypot(*(b_-a_));n_=np.array([-d[1],d[0]]);Z=-73.2-gz(*C)   # въезд кабин на верхний этаж: ось и высота каната — ropeways в district.json
W=next(w for w in np.arange(6,30,.1) if not Polygon(t).buffer(.35).contains(Point(*(a_+d*w))));o=a_+d*W
Q=lambda v,z,k=0.:[*(o+n_*v+d*k),z]
DP=4.2   # портал выступает из стены: пол, потолок, щёки, рельсы, свет и стеклянные ворота в глубине; внутренний вид — оценка
def pl(p,back=False):quad(*p);quad(*p[::-1])
with made(SILVER):
    pl([Q(-5,Z+.9),Q(5,Z+.9),Q(5,Z+.9,DP),Q(-5,Z+.9,DP)])
    for v in(-5,5):pl([Q(v,Z-5.1),Q(v,Z-5.1,DP),Q(v,Z+.9,DP),Q(v,Z+.9)])
with made(CONCRETE):pl([Q(-5,Z-5.1),Q(5,Z-5.1),Q(5,Z-5.1,DP),Q(-5,Z-5.1,DP)])
with made(SHOP):pl([Q(-5,Z-5.1,.05),Q(5,Z-5.1,.05),Q(5,Z+.9,.05),Q(-5,Z+.9,.05)])
with made(GRAPHITE):
    for v in np.linspace(-5,5,9):beam(Q(v,Z-5.1,.15),Q(v,Z+.9,.15),.12)
    for z in(-3.9,-2.7,-.2):beam(Q(-5,Z+z,.15),Q(5,Z+z,.15),.12)
    for k in(.9,2.,3.1):beam(Q(-5,Z+.78,k),Q(5,Z+.78,k),.16,.22)
with made(GOLD):
    for v in(-1.6,1.6):beam(Q(v,Z-5.06,.3),Q(v,Z-5.06,DP-.3),.14,.05)
with made(BLACK):
    for v in(-2.8,2.8):
        for k in np.arange(.5,DP,.62):beam(Q(v-.09,Z+.42,k),Q(v+.09,Z+.42,k),.42,.42)
with made(LIGHT):
    for v in(-4.2,0,4.2):beam(Q(v,Z+.82,.5),Q(v,Z+.82,DP-.5),.16,.08)
with made(SILVER):
    beam(Q(-5.2,Z+1.05,DP),Q(5.2,Z+1.05,DP),.5,.4);ext(orient(Polygon([Q(-5.2,0)[:2],Q(5.2,0)[:2],Q(5.2,0,DP+.2)[:2],Q(-5.2,0,DP+.2)[:2]])),Z+1.,Z+1.25,True);beam(Q(-5.2,Z-5.25,DP/2),Q(5.2,Z-5.25,DP/2),DP+.6,.3)
    for v in(-5.2,5.2):beam(Q(v,Z-5.3,DP),Q(v,Z+1.2,DP),.4,.4)
with made(METAL):
    for v in(-2.8,2.8):beam(Q(v+(.45 if v>0 else -.45),Z+.35,-1),Q(v+(.45 if v>0 else -.45),Z+.35,DP+1.2),.16,.3)
done('w51155893','Станция канатной дороги «Кок-Тобе»',*C)
# ==================== кинотеатр «Арман»: белый глухой верх, посередине складки, синий рваный край, синий низ в глубине
p=solid(fp('p774'));C=mid(p);lo=low(C,p);g=orient(p.buffer(-2.6,join_style=2));side(g,lo,4.4);ext(p,4.2,12,True)
for a,b in edges(g):
    f=Face(a,b,lo,4.4);L=f.L;sheet(f,.02,.98,lo,4.1,.05,ACCENT);sheet(f,.36,.64,0,3.4,.12,SHOP)
    with made(BLACK):[f.box(u-.06/L,u+.06/L,0,3.4,.1,.25) for u in np.linspace(.36,.64,8)];f.box(.36,.64,3.4,3.55,.05,.35)
for a,b in edges(p):
    f=Face(a,b,4.2,12);L=f.L;north=f.n[1]>.8;c0,c1=(.34,.66)
    k=9;st_=(c1-c0)/k
    for i in range(k):   # складки: треугольные рёбра
        u=c0+i*st_;P0,P1,P2=[lambda z,e=e,o=o:f.at(u+e*st_,z,o) for e,o in((0,0),(.5,.75),(1,0))]
        quad(P0(4.4),P1(4.4),P1(11.7),P0(11.7));quad(P1(4.4),P2(4.4),P2(11.7),P1(11.7));T([[P0(11.7),P1(11.7),P2(11.7)],[P0(4.4),P2(4.4),P1(4.4)]])
        with made(ACCENT):T([[P0(11.7),P1(11.7),P1(12.1)],[P1(11.7),P2(11.7),P1(12.1)]])
    with made(ACCENT):
        for u0,u1 in((0,c0),(c1,1)):f.box(u0,u1,11.7,12.1,0,.2)
        for u0,u1 in((.02,.22),(.68,.98)):f.box(u0,u1,5.6,6.4,0,.05)
    with made(CONCRETE):
        for u in[*np.arange(.03,c0,.055),*np.arange(c1+.03,1,.055)]:
            for z in(7.6,9.8):f.box(u-.12/L,u+.12/L,z,z+.24,0,.12)
    if north:
        sign(at(f),'КИНОТЕАТР АРМАН',L*.7,5.72,.55,'bold',WHITE,.06,.06);sign(at(f),'ARMAN KINOCENTER',L*.5,5.1,.66,'bold',SIGN_B,.15,1.0,center=True)
        M=[(.4,6.4),(.44,7.4),(.47,7.),(.51,9.),(.54,7.7),(.57,8.2),(.61,6.4)]
        with made(METAL):pan(a,b,Polygon([(u*L,z) for u,z in M]),.8,.95)
        with made(CONCRETE):f.box(.12,.27,8.2,11.2,0,.3);pan(a,b,Point(L*.205,9.7).buffer(1.05),.3,.55);pan(a,b,Point(L*.145,9.6).buffer(.5),.3,.5)   # рельеф: лицо и солнце
    with made(METAL):   # каркас бывшей неоновой вывески по краю кровли
        for z in(12.9,13.7):f.box(0,1,z,z+.08,-.5,-.4)
        [beam(f.at(u,12,-.45),f.at(u,13.8,-.45),.08) for u in np.linspace(.02,.98,round(L/3))]
flat(p,12);k=fp('w51155743');q=ccw(k);side(k,12,12.8);x,y=mid(k)
for i in range(4):
    a,b=q[i],q[(i+1)%4]
    with made(GLASS):T([[[*a,12.8],[*b,12.8],[x,y,17.6]]])
    beam([*a,12.8],[x,y,17.7],.25);[beam([a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,12.8],[x+(a[0]+(b[0]-a[0])*u-x)*.04,y+(a[1]+(b[1]-a[1])*u-y)*.04,17.45],.1) for u in(.25,.5,.75)]
for i,h in(('p775',3.8),('p776',3.8),('p778',3.8)):
    r=fp(i);glazed(r.buffer(-.4,join_style=2),lo,h-.5,2.4,1,.16,.2)
    with made(CONCRETE):ext(r,h-.5,h+.3,True);belt(r,h-.15,.45,.2)
with made(METAL):lathe(5338,4522,[(0,12.6),(1.1,13.2),(1.5,14.4),(1.1,15.4),(0,15.7)],16)
for u,v,s in((5317,4482,1),(5333,4488,1),(5331,4474,1)):hvac(u,v,2.6,4.6,1.5,-5,12)
done('p774','Кинотеатр «Арман»',*C,also=['w51155743','p775','p776','p778'])
# ==================== Novotel: белая рама со скруглённым углом вокруг синих лент стекла, внизу такая же рама лобби
p=fp('w428922432').simplify(.3);C=mid(p);lo=low(C,p);H=31.;n=8;G=7.2;fl=(H-1.4-G)/n;glazing(orient(p.buffer(-.5,join_style=2)),lo,G)
def bands(f,u0,u1):   # этаж: синее стекло и три тонкие полки
    L=f.L;sheet(f,u0,u1,G,H-1,0,GLASS)
    for r in range(n):
        z=G+r*fl
        with made(SILVER):
            for e in(0,.3,.6):f.box(u0,u1,z+e,z+e+.13,0,.3)
        with made(BLACK):[f.box(u-.04/L,u+.04/L,z+.7,z+fl,0,.09) for u in np.linspace(u0,u1,max(2,round(L*(u1-u0)/1.25)))]
for a,b in edges(p):
    f=Face(a,b,lo,H);L=f.L
    if L<1:f.pane(m=AUTO);continue
    side_w=f.n[0]<-.8
    if side_w:   # к «Арману»: белая глухая плоскость с вертикальной вывеской, дальше редкие окна
        k=1-12.5/L if A2(b)[1]>A2(a)[1] else 12.5/L;u0,u1=(k,1) if k>.5 else(0,k)
        with made(WHITE):f.box(u0,u1,lo,H+.6,0,.6)
        v0,v1=(0,k) if k>.5 else(k,1);m=max(1,round(L*(v1-v0)/3.3))
        wall(f.at(v0,0)[:2],f.at(v1,0)[:2],lo,H,[box((i+.25)*3.3,G+(r+.25)*fl,(i+.72)*3.3,G+(r+.8)*fl) for i in range(m) if (i+.75)*3.3<L*(v1-v0) for r in range(n)],.35)
        um=(u0+u1)/2*L;sign(lambda u,z,o:f.at((um-(z-20))/L,20+u,o),'NOVOTEL',0,19.,2.1,'futura',METAL,.25,.62,center=True)
    elif L>15:
        bands(f,.02,.98)
        with made(WHITE):f.box(0,1,H-1.1,H+.6,0,.75);f.box(0,.7/L,lo,H,0,.75);f.box(1-.7/L,1,lo,H,0,.75);f.box(0,1,G-.5,G,0,.6)
        if f.n[1]>.8:
            for e in range(6):   # скругление верхнего угла рамы
                t0,t1=e/6*math.pi/2,(e+1)/6*math.pi/2;R_=3.;K=lambda t:(L-R_+R_*math.sin(t),H-1.-R_+R_*math.cos(t))
                with made(WHITE):pan(a,b,Polygon([K(t0),K(t1),(L,H-1.)]),.02,.75)
            sign(at(f),'NOVOTEL',L*.62,H+1.2,2.1,'futura',METAL,.3,-.3)
    else:bands(f,0,1)
roof(p,H,.6,.4);k=orient(p.buffer(-4.5,join_style=2));q=max(pp(k),key=lambda s:s.area);side(q,H,H+2.2);flat(q,H+2.2)
for u,v in((5372,4484),(5374,4494),(5395,4513)):hvac(u,v,3,6,1.7,7,H if v<4490 else H+2.2)
r=orient(fp('p779').simplify(.3));TT=7.9;glazing(orient(r.buffer(-1.6,join_style=2)),lo,TT-.6);flat(r,TT)
for a,b in edges(r):
    f=Face(a,b,lo,TT);L=f.L
    if f.n[1]<-.8:continue
    if L>20:
        i_=Face(f.at(0,0,-1.6)[:2],f.at(1,0,-1.6)[:2],lo,TT-.6)
        with made(BLACK):i_.mull(2.3,.12,0,.18);i_.rows([2.9,5.4],.12,0,.18)
        o_=shapely.box(0,-1.,L,TT).buffer(-2.4).buffer(2.4);h_=shapely.box(1.1,.7,L-1.1,TT-1.1).buffer(-1.7).buffer(1.7)
        with made(WHITE):pan(a,b,o_.difference(h_),-1.5,.35)
        sign(at(f),'NOVOTEL',L*.1,TT-2.6,1.,'futura',SIGN_B,.15,.1)
    else:
        with made(WHITE):f.pane(m=WHITE)
done('w428922432','Отель Novotel',*C,also=['p779'])
