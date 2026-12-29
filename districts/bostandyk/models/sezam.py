"""ЖК «Сезам», Навои, 210: три корпуса по 13 этажей на общем одноэтажном цоколе. Вид — панорамы Яндекса 2023–2024 с Навои и Торайгырова.
Контуры OSM сдвинуты относительно снимка Esri 2025-10-23 на 6,5 м к востоку и 3,6 м к югу (сверено по основаниям стен и по соседнему «Шахристану»); 210/2 в OSM — только часть цоколя, его план снят со снимка."""
import zonekit;zonekit.footprints((-560,250,-380,380))
from districts.kits.alfarabi_west import *
P2=lambda a:np.array(a[:2],float);FL=3.12;RND=np.random.default_rng(210);C=[0,0];Z=lambda x,y:gz(x,y)-gz(*C)
def face(f,u0,u1,z0,z1,o):quad(f.at(u0,z0,o),f.at(u1,z0,o),f.at(u1,z1,o),f.at(u0,z1,o))
def strip(a,b,z0,z1,o):f=Face(a,b,z0,z1);face(f,0,1,z0,z1,o);quad(f.at(0,z1,o),f.at(1,z1,o),f.at(1,z1,0),f.at(0,z1,0));quad(f.at(0,z0,0),f.at(1,z0,0),f.at(1,z0,o),f.at(0,z0,o))
def cornice(a,b,z,m=PLASTER):
    with made(m):strip(a,b,z-.55,z,.22);strip(a,b,z,z+.32,.5)
def cell(a,b,G,LO,k):
    """ось: w — окно, W — широкое окно, g — витраж лоджии, s — коричневая вертикаль, B — лента балконов. G — пол второго этажа, ниже витрины; 2–3 этажи каменные, выше ещё десять"""
    L=math.dist(a,b);G3=G+2*FL;T=G3+10*FL;f=Face(a,b,G,T);g=max(Z(*a),Z(*b));c=L/2
    with made(STONE):wall(a,b,LO,G,[box(.25,g+.3,L-.25,G-.8)] if L>2 else [],.35)
    if k=='s':
        with made(STONE):face(f,0,1,G,G3,.08)
        with made(ACCENT):face(f,0,1,G3,T,-.12)
        return
    wd=min(L-.7,2.6 if k=='W' else 1.75)
    with made(STONE):   # каменный низ: у выгнутых частей и балконов сплошное тёмное остекление
        if k in 'gB' or k=='v':
            wall(a,b,G,G3,[box(.12,G+.35+FL*r,L-.12,G+FL*(r+1)-.25) for r in(0,1)],.15)
        else:wall(a,b,G,G3,[box(c-wd/2,G+FL*r+.85,c+wd/2,G+FL*r+2.5) for r in(0,1)],.3)
    if k=='g':
        with made(PANE):face(f,0,1,G3,T,-.1)
        with made(WHITE):
            for r in range(11):face(f,0,1,G3+r*FL-.09,G3+r*FL+.09,-.02)
            for r in range(10):face(f,0,1,G3+r*FL+.95,G3+r*FL+1.03,-.04)
            for q in range(4):u=min(max(q/3,.04/L),1-.04/L);face(f,u-.04/L,u+.04/L,G3,T,-.03)
        for r in(1,2,8):face(f,0,1,G3+r*FL-.7,G3+r*FL+.2,.05)
    elif k=='B':
        with made(PANE):face(f,0,1,G3,T,-.1)
        for r in range(10):
            z=G3+r*FL;f.box(0,1,z-.1,z+1.15,-.1,.12);face(f,0,1,z+2.75,z+FL-.1,0)
            with made(WHITE):
                for q in range(5):u=min(max(q/4,.05/L),1-.05/L);face(f,u-.05/L,u+.05/L,z+1.15,z+2.75,-.04)
    else:
        z=[G3+FL*r for r in range(10)];wall(a,b,G3,T,[box(c-wd/2,q+.9,c+wd/2,q+2.5) for q in z],.28)
        with made(WHITE):
            for q in z:[face(f,(u-.04)/L,(u+.04)/L,q+.9,q+2.5,-.2) for u in([c] if wd<2 else [c-wd/6,c+wd/6])]
        with made(SILVER):
            for q in z:
                if RND.random()<.18:f.box(.78,min(.97,.78+.8/L),q+.1,q+.65,0,.38)
SIDE='w W | v w g s g w v | w B B w | v w g s g w v | W w'   # длинная сторона; между чертами — плоские части и выгнутые
def facade(a,b,plan):
    """стена по частям: {'flat'|'bow'|'out': (длина, оси)}; выгнутая часть — дуга, out — балконы вперёд на 0,9 м"""
    a,b=P2(a),P2(b);L=np.hypot(*(b-a));d=(b-a)/L;nr=np.array([d[1],-d[0]]);S=sum(q[1] for q in plan);s=0;R=[]
    for kind,l,ks in plan:
        l*=L/S;w=np.array([dict(s=1.3,g=2.5,w=2.7,W=4.,B=4.).get(k,2.5) for k in ks]);w=np.cumsum(np.r_[0,w])/w.sum()
        h=1.7 if kind=='bow' else .9 if kind=='out' else -.0;o=(lambda t:.35+h*(1-(2*t-1)**2)) if kind=='bow' else (lambda t:h)
        p=[tuple(a+d*(s+t*l)+nr*o(t)) for t in w]
        if kind!='flat':R.append((tuple(a+d*s),p[0],None))
        R+=[(u,v,k) for u,v,k in zip(p[:-1],p[1:],ks)]
        if kind!='flat':R.append((p[-1],tuple(a+d*(s+l)),None))
        s+=l
    return R
LONG=[('flat',8.,'wW'),('bow',14.,'wgsgw'),('flat',2.8,'w'),('out',8.6,'BB'),('flat',2.8,'w'),('bow',14.,'wgsgw'),('flat',5.,'W')]
END=[('flat',3.2,'w'),('bow',10.,'wgsgw'),('flat',3.2,'w')];SQ=[('flat',4.6,'w'),('bow',12.,'swgsgws'),('flat',4.6,'w')]
def tower(id,name,p,plans,also=()):
    p=ccw(p);c=Polygon(p).centroid;C[:]=[round(c.x,1),round(c.y,1)];E=loop(p);z=[Z(*q) for q in p];LO=min(z)-1.5;G=max(z)+4.3;T=G+12*FL;ring=[]
    for (a,b),pl in zip(E,plans):
        for u,v,k in facade(a,b,pl):
            ring.append(u)
            if math.dist(u,v)<.06:continue
            if k:cell(u,v,G,LO,k)
            else:
                with made(STONE):wall(u,v,LO,G+2*FL)
                wall(u,v,G+2*FL,T)
            with made(STONE):strip(u,v,G-.5,G+.1,.7)
            cornice(u,v,G+2*FL,STONE)
            for r in(3,4,10,12):cornice(u,v,G+r*FL)
            strip(u,v,T+.3,T+1.2,.1)
    q=orient(Polygon(ring).buffer(0));q=q if q.geom_type=='Polygon' else max(pp(q),key=lambda g:g.area);roof(q,T+.1,1.1,.4)
    a,b=max(E,key=lambda e:math.dist(*e));d=(P2(b)-a)/math.dist(a,b);an=math.degrees(math.atan2(d[1],d[0]));L=math.dist(a,b);o=P2((c.x,c.y));n=np.array([-d[1],d[0]])
    for s in((-.28,.28) if L>40 else (0,)):   # лестничные выходы и вентиляционные шахты
        x=o+d*s*L;ext(rect(*x,5.4,4.2,an),T+.1,T+2.9);ext(rect(*x,5.9,4.7,an),T+2.9,T+3.1)
        for q in(-5.2,5.2):y=x+d*q+n*2.2;ext(rect(*y,2.4,.9,an),T+.1,T+1.6)
        hvac(*(x+d*4.8-n*3),1.6,2.8,1.3,an,T+.1)
    done(id,name,*C,also=list(also));return T
S=(-6.5,3.6);mv=lambda i:[(x+S[0],y+S[1]) for x,y in list(fp(i).exterior.coords)[:-1]]
for i,n in(('w437276329','ЖК «Сезам», Навои, 210/3'),('w437276345','ЖК «Сезам», Навои, 210/1')):
    p=ccw(mv(i));tower(i,n,p,[LONG if math.dist(a,b)>30 else END for a,b in loop(p)])
tower('w1165341488','ЖК «Сезам», Навои, 210/2',[(-482.3,303.8),(-462.1,309.8),(-457.1,289.6),(-476.5,284.6)],[SQ]*4)
# цоколь между корпусами: витрины за тёмным стеклом, вывеска стоматологии
from zone_signs import sign
C[:]=[-468,298];front=[]
for q in([(-500.5,300),(-481.5,304.6),(-476.4,284.8),(-494.4,280.2)],[(-461.6,310.3),(-447.4,314.6),(-438.2,294.6),(-457,289.4)]):
    q=orient(Polygon(ccw(q)));z=[Z(*v[:2]) for v in q.exterior.coords];T_=max(z)+4.9
    with made(STONE):
        for a,b in edges(q):
            L=math.dist(a,b);m=max(1,round(L/3.4));g=max(Z(*a),Z(*b));wall(a,b,min(z)-1.5,T_,[box((k+.07)*L/m,g+.5,(k+.93)*L/m,g+3.7) for k in range(m)],.35);strip(a,b,T_-.9,T_-.2,.8)
            if b[1]<300 and a[1]<300:front.append((a,b,T_))
    roof(q,T_,.7,.35)
for a,b,z in front:   # вывеска над витринами западной части, панорама 2024 года
    L=math.dist(a,b)
    if a[0]<-470 and L>14:f=Face(a,b,z-1,z);sign(lambda u,h,o:f.at(u/L,h,o),'STOMATOLOGIA KLINIKASY',L/2,z-.82,.55,'bold',off=.82,center=True)
done('sezam-podium','ЖК «Сезам», цоколь',*C,also=['p140','p141'])
