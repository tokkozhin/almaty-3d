"""Самал-2: квартал девятиэтажек вдоль Аль-Фараби. Контуры — OSM, фасады — панорамы Яндекса 2024 (samal_2.sources.json).
Фасад описан строкой, дом — строкой таблицы. Знаки (число — ширина в метрах, без числа делят остаток поровну):
w окно · B гранёный балкон · D сдвоенный гранёный балкон · L прямая лоджия · s лестница и подъезд · c рыжая полоса с корзинами кондиционеров · k корзины."""
import zonekit;zonekit.footprints((4780,2960,5400,3130))
from zonetools import *
N,FL,PAR=9,2.8,1.1   # на панорамах девять этажей, в базе десять
FACE={   # стены слева направо, если смотреть снаружи; прямой корпус — 3 стены, угловой — 4
 'улица':['w w','k.5 w D11.4 w','w w'],
 'двор':['w w','c.9 B4.2 w2 s2.8 L4.4 w','w w'],
 'угол Л':['w1.8 B3.9','L5 k.5 w','B4','w w'],          # пристроен слева
 'угол П':['w w','B3 w2.2 k.5 L4.4','B4','w'],          # пристроен справа
 'угол Л двор':['w w','L4.6 s2.8 w','B4','w w'],
 'угол П двор':['w w','w s2.8 L4.6','B4','w w']}
def cells(s,L):
    q=[(t[0],float(t[1:] or 0)) for t in s.split()];r=(L-sum(w for _,w in q))/max(1,sum(not w for _,w in q));u=0
    for t,w in q:w=w or r;yield t,u+w/2,w;u+=w
def mirror(F):return [' '.join(s.split()[::-1]) for s in F[::-1]]
def strips(f,q,o):   # белые переплёты: только лицевые полоски (u0,u1,z0,z1)
    with made(PLASTER):
        for a,b,c,d in q:quad(f.at(a/f.L,c,o),f.at(b/f.L,c,o),f.at(b/f.L,d,o),f.at(a/f.L,d,o))
def balcony(f,u,w,z,deep,cut_,split=False):
    """этаж балкона: экран, остекление с переплётами, перемычка"""
    e=[(u-w/2,0),(u-w/2+cut_,deep),(u+w/2-cut_,deep),(u+w/2,0)];pt=lambda q,o=0:f.at(q[0]/f.L,0,q[1]+o)[:2];p=orient(Polygon([pt(q) for q in e]))
    with made(ACCENT):ext(p,z-.32,z+.98,True)   # цвет экранов — accent в walls.json
    g=orient(Polygon([pt(q,-.06 if q[1] else 0) for q in e]))
    with made(PANE):side(g,z+.98,z+FL-.32)
    for a,b in edges(g):
        h=Face(a,b,z,z+FL)
        if h.L>w-.2 and h.L>2*deep and abs(np.dot(h.n,f.n)+1)<.1:continue   # сторона у стены
        m=max(1,round(h.L/.85));S=[(max(0,k*h.L/m-.04),min(h.L,k*h.L/m+.04),z+.98,z+FL-.32) for k in range(m+1)]+[(0,h.L,z+.98,z+1.05),(0,h.L,z+1.95,z+2.01)]
        if split and h.L>5:S.append((h.L/2-.14,h.L/2+.14,z+.98,z+FL-.32))
        strips(h,S,.03)
def basket(f,u,z):
    with made(PLASTER):f.box((u-.3)/f.L,(u+.3)/f.L,z+.25,z+.75,0,.42)
def facade(a,b,s,LO,G,mat,shop):
    f=Face(a,b,LO,G+N*FL+PAR);L=f.L;H=[];top=G+N*FL
    for t,u,w in cells(s,L):
        for r in range(N):
            z=G+r*FL
            if r==0 and shop:continue
            if t=='w':H.append(box(u-.68,z+.85,u+.68,z+2.3));strips(f,[(u-.68,u-.61,z+.85,z+2.3),(u+.61,u+.68,z+.85,z+2.3),(u-.03,u+.03,z+.85,z+2.3),(u-.61,u+.61,z+.85,z+.92),(u-.61,u+.61,z+2.23,z+2.3)],-.1)
            elif t=='B':balcony(f,u,min(w,4.2),z,1.15,.95)
            elif t=='D':balcony(f,u,w,z,1.3,1.1,True)
            elif t=='L':balcony(f,u,w,z,.95,.02)
            elif t in'ck':basket(f,u,z)
            elif t=='s' and r:H.append(box(u-.55,z-.75,u+.55,z+.15))
        if t=='c':
            with made(TERRACOTTA):f.box((u-w/2)/L,(u+w/2)/L,G,top,0,.04)
        if t in'BDL':   # крышка верхнего балкона и щёки над парапетом
            with made(ACCENT):
                f.box((u-w/2+.3)/L,(u+w/2-.3)/L,top-.32,top-.1,0,.95)
                if t=='L':[f.box((v-.12)/L,(v+.12)/L,top-.1,top+PAR+.7,-.5,.5) for v in(u-w/2+.12,u+w/2-.12)]
        if t=='s':
            with made(PLASTER):[f.box((v-.1)/L,(v+.1)/L,G+2.6,top+.4,0,.16) for v in(u-w/2+.15,u+w/2-.15)]
            with made(METAL):f.box((u-.75)/L,(u+.75)/L,LO+.3,G+1.6,0,.06)
            with made(CONCRETE):f.box((u-1.4)/L,(u+1.4)/L,G+1.9,G+2.1,0,1.6)
    with made(mat):wall(a,b,G,f.za-PAR,H,.18)
    wall(a,b,f.za-PAR,f.za)                                   # парапет покрашен в цвет торца и со двора
    if shop:   # магазины первого этажа: витрины, простенки, козырёк с вывеской
        with made(SHOP):f.box(0,1,LO,G+2.35,0,1.2)
        with made(STONE):f.box(0,1,LO,G-.25,1.2,1.3)
        with made(TRAVERTINE):
            m=max(2,round(L/3.2));[f.box(max(0,k/m-.22/L),min(1,k/m+.22/L),LO,G+2.35,1.2,1.38) for k in range(m+1)];f.box(-.01,1.01,G+2.35,G+2.95,0,1.5)
    else:
        with made(STONE):wall(a,b,LO,G)
def house(i,no,kind,yard,flip=False,shop='',paint=False):
    """yard — куда смотрит двор: n или w; shop — на какой стороне магазины; paint — дворовый фасад выходит на бульвар и покрашен"""
    p=orient(fp(i).simplify(.05));c=p.centroid;C=(c.x,c.y);dz=[gz(*q[:2])-gz(*C) for q in p.exterior.coords];LO=min(dz)-1.2;G=min(max(dz),1.2)+.7;top=G+N*FL
    D={'n':(0,1),'w':(-1,0),'s':(0,-1),'e':(1,0)};back={'n':'s','w':'e'}[yard];E=list(edges(p));S={yard:[],back:[]}
    for k,(a,b) in enumerate(E):
        d=np.subtract(b,a);L=math.hypot(*d);n=(d[1]/L,-d[0]/L)
        for q in S:
            if L>4 and np.dot(n,D[q])>.9:S[q].append((float(np.dot(a,(-D[q][1],D[q][0]))),k))
    done_=set()
    for q in S:
        F=FACE[('улица' if q==back else 'двор') if kind=='S' else kind+(' двор' if q==yard else '')];F=mirror(F) if flip and q==yard else F;F=F if no in RED else [t.replace('c.9','k.9') for t in F]
        K=[k for _,k in sorted(S[q])];assert len(K)==len(F),(no,q,len(K))
        # у угловых домов гранёный балкон внутреннего угла стоит там, где в контуре отступ
        for k,s in zip(K,F):facade(*E[k],s,LO,G,TRAVERTINE if q==yard and not paint else AUTO,q in shop);done_.add(k)
    for k,(a,b) in enumerate(E):
        if k not in done_:
            wall(a,b,G,top+PAR)
            with made(STONE):wall(a,b,LO,G)
    roof(p,top,PAR,.3);r=np.array(p.minimum_rotated_rectangle.exterior.coords);k=int(np.argmax(np.hypot(*(r[1:]-r[:-1]).T)));e=r[k+1]-r[k];ang=math.degrees(math.atan2(e[1],e[0]));m=p.representative_point()
    with made(CONCRETE):ext(rect(m.x,m.y,4.6,3.,ang),top,top+2.3);ext(rect(m.x,m.y,5.,3.4,ang),top+2.3,top+2.5);v=np.array([m.x,m.y])+e/np.hypot(*e)*6;p.buffer(-1).contains(Point(*v)) and ext(rect(*v,1.2,.9,ang),top,top+1.5)
    done(i,f'Самал-2, дом {no}',*C)
RED=(49,50,53,56)   # корпуса с рыжей полосой во дворе
A='w13681545'
for i,no,kind,yard,*o in [
 ('w240947859',55,'угол П','n'),('w240947860',56,'S','w'),
 (A+'00',52,'угол П','n'),(A+'01',51,'угол Л','n'),(A+'02',50,'S','w'),(A+'03',49,'S','w',False,'e'),('w1368154499',53,'S','n',True),
 (A+'06',30,'угол П','n',False,'s'),(A+'07',29,'угол Л','n'),(A+'05',31,'S','w',False,'w',True),(A+'04',32,'S','w',True,'',True),(A+'08',28,'S','w',False,'e'),(A+'09',27,'S','n',True),
 (A+'10',26,'угол П','n',False,'s'),(A+'11',25,'угол Л','n'),(A+'12',24,'S','w'),(A+'13',23,'S','n',True,'n'),
 (A+'14',21,'угол П','n',False,'s'),(A+'15',20,'угол Л','n'),(A+'16',19,'S','w'),(A+'17',18,'S','n',True),(A+'18',17,'угол П','n')]:house(i,no,kind,yard,*o)
