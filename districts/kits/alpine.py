"""Приёмы горных построек Шымбулака: местные оси, двускатные крыши со свесами, стены с окнами, кожухи станций, шале, станции подъёмников.
Первым понадобился shymbulak_base.py, потом shymbulak_top.py. fp() берёт контуры, загруженные вызвавшим файлом."""
from zonekit import *
mid=lambda a,b:tuple((A2(a)+A2(b))/2)
class Ax:   # местные оси: u вдоль a→b, v вправо от него, z вверх
    def __init__(s,a,b):s.o=A2(a);s.L=math.dist(a,b);s.d=(A2(b)-s.o)/s.L;s.r=np.array([s.d[1],-s.d[0]])
    def __call__(s,u,v,z):return[*(s.o+s.d*u+s.r*v),z]
    def face(s,pts,o):   # выпуклая грань лицом в сторону o=(u,v,z)
        q=np.array([s(*p) for p in pts]);w=np.array([*(s.d*o[0]+s.r*o[1]),o[2]])
        if np.cross(q[1]-q[0],q[2]-q[0])@w<0:q=q[::-1]
        for k in range(1,len(q)-1):T([q[0],q[k],q[k+1]])
    def rect(s,u0,u1,v0,v1):return Polygon([s(u,v,0)[:2] for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))])
def gable(a,b,w,ze,rise,over=.9,t=.35,skin=GRAPHITE):
    """двускатная крыша: a→b — середина торцов (линия конька), w — ширина; свесы толщиной t, фронтоны до стен. skin — материал кровли"""
    x=Ax(a,b);h=w/2;L=x.L;k=rise/h;o=over;e=ze-k*o;z=ze+rise
    NOW.append(skin)
    for s in(-1,1):
        x.face([(-o,0,z),(L+o,0,z),(L+o,s*(h+o),e),(-o,s*(h+o),e)],(0,s*.3,1));x.face([(-o,0,z-t),(L+o,0,z-t),(L+o,s*(h+o),e-t),(-o,s*(h+o),e-t)],(0,-s*.3,-1));x.face([(-o,s*(h+o),e-t),(L+o,s*(h+o),e-t),(L+o,s*(h+o),e),(-o,s*(h+o),e)],(0,s,0))
        for u,n in((-o,-1),(L+o,1)):x.face([(u,0,z),(u,s*(h+o),e),(u,s*(h+o),e-t),(u,0,z-t)],(n,0,0))
    NOW.pop()
    for u,n in((0,-1),(L,1)):x.face([(u,-h,ze-.05),(u,h,ze-.05),(u,0,z-.1)],(n,0,0))
    return x
def body(p,c,ze,st=3.,bay=3.,win=(1.3,1.5),low=5):
    """стены с окнами; нижний этаж начинается от земли у каждой стены"""
    p=orient(p);z=gz(*c)
    for a,b in edges(p):
        L=math.dist(a,b);g=max(gz(*a),gz(*b))-z;H=[];n=int((L-1)/bay)
        if n and L>3:
            for r in range(int(max(0,ze-g-.3)//st)):
                zb=ze-(r+1)*st+.95
                for k in range(n):u=(k+.5)*L/n;H.append(box(u-win[0]/2,zb,u+win[0]/2,zb+win[1]))
        wall(a,b,min(gz(*a),gz(*b))-z-low,ze,H,.3)
def inside(x,u0,u1,S,z,rope,g=1.45,wheel=None,floor=True,deck=None,step=1.6):
    """нутро станции за въездом: светлая обшивка с гнутыми рёбрами, рельсы и ряды шин, которые ведут кабину, подвесы, свет, шкив, привод.
    S — сечение [(v, высота над z)] от правого края к левому, rope — высота каната, g — полширина колеи, wheel — место шкива, floor — днище кожуха, deck — уровень посадочной платформы"""
    n=len(S);top=max(w for _,w in S);half=max(v for v,_ in S);roof=lambda v:z+float(np.interp(v,[q[0] for q in sorted(S)],[q[1] for q in sorted(S)]))
    N=max(1,round((u1-u0)/4))
    with made(SILVER):
        for m in range(N):
            a,b=u0+(u1-u0)*m/N,u0+(u1-u0)*(m+1)/N
            for k in range(n-1):x.face([(a,S[k][0],z+S[k][1]),(a,S[k+1][0],z+S[k+1][1]),(b,S[k+1][0],z+S[k+1][1]),(b,S[k][0],z+S[k][1])],(0,-(S[k][0]+S[k+1][0]),-1.2 if S[k][1]+S[k+1][1]>top else -.1))
        if floor:x.face([(u0,-half,z),(u1,-half,z),(u1,half,z),(u0,half,z)],(0,0,1));x.face([(u0,-half,z-.14),(u1,-half,z-.14),(u1,half,z-.14),(u0,half,z-.14)],(0,0,-1))
    zr=max(rope,z+.45) if floor else rope;P=lambda u,v,h:x(u,v,h)
    with made(GRAPHITE):
        for u in np.linspace(u0+.35,u1-.35,max(2,round((u1-u0)/step)+1)):
            for k in range(n-1):beam(P(u,S[k][0]*.97,z+S[k][1]*.97),P(u,S[k+1][0]*.97,z+S[k+1][1]*.97),.13,.2)
        for v in(-g,g):
            beam(P(u0-.6,v,zr+.42),P(u1+.6 if wheel is None else wheel,v,zr+.42),.16,.26);beam(P(u0,v*.55,zr+.62),P(u1,v*.55,zr+.62),.1,.14)
            for u in np.arange(u0+.8,u1-.4,2.4):
                beam(P(u,v,zr+.5),P(u,v,roof(v)-.05),.1);beam(P(u,v,zr+.62),P(u,v*.55,zr+.62),.08)
        if floor:
            for v in(-half*.86,half*.86):beam(P(u0+.2,v,z+.95),P(u1-.2,v,z+.95),.06)
    with made(BLACK):   # шины разгона и торможения
        for v in(-g,g):
            for u in np.arange(u0+.4,u1-.2,.62):beam(P(u,v-.09,zr+.72),P(u,v+.09,zr+.72),.42,.42)
    if wheel is not None:
        q=P(wheel,0,0)
        with made(GOLD):lathe(q[0],q[1],[(g-.28,zr-.1),(g,zr-.14),(g,zr+.14),(g-.28,zr+.1)],28)
        with made(METAL):
            lathe(q[0],q[1],[(.34,zr-.3),(.34,zr+.34),(0,zr+.34)],14)
            for k in range(6):t=k*math.pi/3;beam([q[0],q[1],zr],[q[0]+math.cos(t)*(g-.2),q[1]+math.sin(t)*(g-.2),zr],.12)
        with made(GOLD):ext(orient(x.rect(wheel-.55,wheel+.55,-.45,.45)),zr+.4,zr+1.15,True)   # привод над шкивом
    with made(LIGHT):
        for v in(-half*.42,half*.42):
            for u in np.arange(u0+.9,u1-1.2,2.6):beam(P(u,v,roof(v)-.16),P(u+1.5,v,roof(v)-.16),.14,.08)
    if deck is not None:   # платформа посадки: плита, жёлтые кромки у пути, стойки турникетов
        with made(CONCRETE):ext(orient(x.rect(u0+.4,u1-.2,-half*.93,half*.93)),z,deck)
        with made(GOLD):
            for v in(-g-1.15,-g+1.15,g-1.15,g+1.15):
                if abs(v)<half*.9:ext(orient(x.rect(u0+.8,u1-.6,v-.07,v+.07)),deck,deck+.025)
        with made(METAL):
            for v in np.linspace(-half*.78,half*.78,5):ext(orient(x.rect(u1-1.5,u1-.9,v-.09,v+.09)),deck,deck+1.05);beam(P(u1-1.2,v,deck+.85),P(u1-1.2,v+.45,deck+.85),.05)
        for v in(-half*.93,half*.93):rail([tuple(P(u,v,0)[:2]) for u in(u0+.6,u1-.4)],deck,1.05,1.6)
def hood(x,u0,u1,h,z,H,n=9,lean=2.2,ribs=1.6,rope=None,g=1.45,wheel=None,floor=True,deck=None):
    """кожух станции: скруглённое сечение шириной 2h и высотой H, козырёк нависает над въездами на lean. Обшивка серебристая, внутри сквозной тоннель с механикой (inside)"""
    NOW.append(SILVER);zr=z-.3 if rope is None else rope
    S=[(h*np.sign(math.cos(t))*abs(math.cos(t))**.55,H*abs(math.sin(t))**.6) for t in np.linspace(0,np.pi,n*2+1)]
    e=lambda s,f=1.:[(u1+lean*(w/H)*f if s>0 else u0-lean*(w/H)*f,v,z+w) for v,w in S];A,B=e(-1),e(1)
    for k in range(len(S)-1):x.face([A[k],A[k+1],B[k+1],B[k]],(0,(S[k][0]+S[k+1][0])/h,1.2 if S[k][1]+S[k+1][1]>H else .15))
    I=[(v*.9,w*.93) for v,w in S]
    for s,E in((-1,A),(1,B)):   # край кожуха: толщина обшивки, тёмный уплотнитель и свет по кромке; козырёк снизу
        q=[(u-s*.35,v*.95,z+(w-z)*.965) for u,v,w in E];r=[(u1-.02 if s>0 else u0+.02,v*.9,z+(w-z)*.93) for u,v,w in E]
        for k in range(len(S)-1):
            x.face([E[k],E[k+1],q[k+1],q[k]],(s,0,0));o=(s*.2,-(S[k][0]+S[k+1][0])/h,-1.2 if S[k][1]+S[k+1][1]>H else -.1);x.face([q[k],q[k+1],r[k+1],r[k]],o)
            with made(GRAPHITE):beam(x(E[k][0]+s*.02,E[k][1],E[k][2]),x(E[k+1][0]+s*.02,E[k+1][1],E[k+1][2]),.16)
    for u in np.arange(u0+ribs,u1,ribs):
        for k in range(len(S)-1):beam(x(u,S[k][0]*1.005,z+S[k][1]*1.005),x(u,S[k+1][0]*1.005,z+S[k+1][1]*1.005),.09)
    NOW.pop()
    inside(x,u0,u1,I,z,zr,g,wheel,floor,deck)
def balcony(x,w,h,C):
    """деревянный балкон под фронтоном с двух торцов"""
    z=gz(*C)
    for u,n in((0,-1),(x.L,1)):
        g=gz(*x(u+n,0,0)[:2])-z;y=h-1.9
        if y-g<2.2:continue
        with made(TIMBER):
            e=w*.36;ext(orient(x.rect(*sorted((u,u+n*1.3)),-e,e)),y-.18,y,True)
            beam(x(u+n*1.25,-e,y+1),x(u+n*1.25,e,y+1),.12)
            for v in np.linspace(-e,e,max(4,int(w/1.1))):beam(x(u+n*1.25,v,y),x(u+n*1.25,v,y+1),.08)
            for v in(-e+.1,e-.1):beam(x(u+n*1.2,v,y),x(u+n*1.2,v,h+.3),.16)
def chalet(i,name,h,along,cross=None,st=3.):
    """along: конёк вдоль длинной ('l') или короткой ('s') стороны; cross — доля длины, где стоит поперечный щипец"""
    p=fp(i);C=p.centroid.coords[0];c=[q[:2] for q in p.minimum_rotated_rectangle.exterior.coords]
    if (math.dist(c[0],c[1])<math.dist(c[1],c[2]))==(along=='l'):c=c[1:]+[c[1]]
    a,b=mid(c[0],c[3]),mid(c[1],c[2]);w=math.dist(c[1],c[2]);k=w/2*.55;body(p,C,h,st);x=gable(a,b,w,h,k,.8,.35,ACCENT)
    if cross is not None:
        u=x.L*cross;q=min(w*.6,x.L*.45);y=gable(x(u,-w/2-.4,0)[:2],x(u,w/2+.4,0)[:2],q,h+.2,q/2*.62,.8,.35,ACCENT)
    balcony(x,w,h,C)
    q=x(x.L*.3,w*.18,0)
    with made(STONE):lathe(q[0],q[1],[(.45,h),(.45,h+k+1.1),(.6,h+k+1.1),(.6,h+k+1.4),(0,h+k+1.6)],8)
    done(i,name,*C)
def station(i,name,a,b,half=2.6,back=5.,front=7.,z=3.7,H=2.6,hut=1,also=[],done=done,rope=None,gauge=1.45):
    """станция подъёмника: площадка, две опоры, кожух вдоль каната, приводное колесо под ним, будка оператора. a — ось шкива, b — куда уходит канат, rope — высота каната от нуля карты (тогда z считается сам)"""
    C=tuple(a);Z=gz(*C);x=Ax(a,b);g=max(gz(*x(u,0,0)[:2]) for u in(-back,0,front))-Z;lo=min(gz(*x(u,v,0)[:2]) for u in(-back-2,front+1) for v in(-half-2,half+2))-Z-1.5
    if rope is not None:z=max(2.8,rope-Z-g+.3)
    with made(CONCRETE):ext(orient(x.rect(-back-2,front+1,-half-1.6,half+1.6)),lo,g+.12)
    with made(SILVER):
        for u in(-back*.55,front*.55):ext(orient(x.rect(u-.45,u+.45,-.4,.4)),g,g+z+.3)
    hood(x,-back,front,half,g+z,H,8,1.1,1.7,rope=None if rope is None else rope-Z,g=gauge,wheel=0)
    if hut:
        r=orient(x.rect(-back-.5,-back+2.6,half+.6,half+3.4))
        with made(TIMBER):ext(r,lo,g+1.1);ext(r.buffer(.3,join_style=2),g+2.7,g+2.95,True)
        with made(SHOP):side(r.buffer(-.08,join_style=2),g+1.1,g+2.7)
        with made(TIMBER):
            for p,_ in edges(r):beam([*p[:2],g+1],[*p[:2],g+2.8],.16)
    for v in(-half-1.45,half+1.45):rail([tuple(x(u,v,0)[:2]) for u in(1,front+.8)],g+.12)
    done(i,name,*C,also=also);return g
