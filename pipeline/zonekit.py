"""Инструменты моделей районов поверх meshkit.py: плоскости стен, ленточные окна, ламели, ограждения, кровельные агрегаты, контуры из OSM.
Высоты отсчитываются от земли у середины здания; g0() переводит в них высоту от земли у фасада."""
import boot
from meshkit import *
from terrain import Land
LD=Land();gz=lambda x,y:float(LD.H(np.array([float(x)]),np.array([float(y)]))[0])
A2=lambda p:np.array(p[:2],float)
g0=lambda c,front:gz(*front)-gz(*c)
class Face:
    """плоскость стены a→b (наружу — справа); верх может быть сдвинут (a1,b1) и скошен (za,zb): так строятся наклонные грани"""
    def __init__(s,a,b,z0,za,zb=None,a1=None,b1=None):
        s.a,s.b,s.z0,s.za,s.zb=A2(a),A2(b),z0,za,za if zb is None else zb;s.a1=s.a if a1 is None else A2(a1);s.b1=s.b if b1 is None else A2(b1);d=s.b-s.a;s.L=np.hypot(*d);d/=s.L;s.n=np.array([d[1],-d[0]]);s.d=d
    def edge(s,k,z):a,b,t=(s.a,s.a1,s.za) if k==0 else(s.b,s.b1,s.zb);return a+(b-a)*(z-s.z0)/(t-s.z0)
    def at(s,u,z,o=0.):   # u — доля ширины, z — высота
        p=s.edge(0,z)*(1-u)+s.edge(1,z)*u+s.n*o;return[p[0],p[1],z]
    def top(s,u):return s.za+(s.zb-s.za)*u
    def pane(s,o=0.,n=1,m=GLASS):   # гладкая грань: витраж, m=AUTO — глухая стена
        for k in range(n):
            u,v=k/n,(k+1)/n
            with made(m):quad(s.at(u,s.z0,o),s.at(v,s.z0,o),s.at(v,s.top(v),o),s.at(u,s.top(u),o))
    def box(s,u0,u1,z0,z1,o0,o1,z1b=None):   # призма на стене; z1b — высота правого края
        z1b=z1 if z1b is None else z1b;P=lambda u,z,o:s.at(u,z,o);a,b,c,d=P(u0,z0,o1),P(u1,z0,o1),P(u1,z1b,o1),P(u0,z1,o1);A,B,C,D=P(u0,z0,o0),P(u1,z0,o0),P(u1,z1b,o0),P(u0,z1,o0)
        quad(a,b,c,d);quad(d,c,C,D);quad(A,B,b,a);quad(A,a,d,D);quad(b,B,C,c)
    def mull(s,step,w=.12,o0=0.,o1=.25,z0=None,big=0):
        m=max(1,int(round(s.L/step)))
        for k in range(m+1):
            u=min(max(k/m,w/2/s.L),1-w/2/s.L);q=1.8 if big and k%big==0 else 1;h=w*q/2/s.L
            with made(METAL if w<.3 else NOW[-1]):s.box(u-h,u+h,s.z0 if z0 is None else z0,s.top(u),o0,o1*q)
    def rows(s,Z,h,o0=0.,o1=.18):
        for z in Z:
            if z+h<=min(s.za,s.zb):s.box(0,1,z,z+h,o0,o1)
def quads(*q):
    for a in q:quad(*a)
def loop(c):return list(zip(c,c[1:]+c[:1]))
def ccw(p):return[tuple(q) for q in np.array(orient(Polygon(p)).exterior.coords)[:-1,:2]]
def cap(P,Z,up=True):   # многоугольная крыша с высотой в каждой вершине
    v=np.array(P,float);i=ec.triangulate_float64(v,np.array([len(v)],np.uint32)).reshape(-1,3);t=np.array([[*v[a],Z[a]] for a in i.ravel()]).reshape(-1,3,3);s=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2];f=(s<0)==up;t[f]=t[f][:,::-1];T(t)
def slats(P,z0,z1,step,h,o):   # горизонтальные ламели вокруг контура
    r=Polygon(P).buffer(o,join_style=2);q=r.difference(Polygon(P).buffer(-.05))
    for z in np.arange(z0,z1-h,step):side(r,z,z+h);flat(q,z+h);flat(q,z,False)
def ribs(P,z0,z1,step,o=.09,w=.1):
    for a,b in loop(ccw(P)):
        if np.hypot(*(A2(b)-A2(a)))>step:Face(a,b,z0,z1).mull(step,w,0,o)
def rail(*a,**k):   # ограждение: стойки и поручень
    with made(METAL):_rail(*a,**k)
def _rail(P,z,h=1.1,step=1.8,closed=False):
    L=LineString(P+[P[0]] if closed else P)
    for s in np.arange(0,L.length,step):q=L.interpolate(s);beam([q.x,q.y,z],[q.x,q.y,z+h],.06)
    c=list(L.coords)
    for a,b in zip(c[:-1],c[1:]):beam([*a,z+h],[*b,z+h],.08);beam([*a,z+h*.5],[*b,z+h*.5],.04)
def hvac(*a):   # кровельный агрегат: корпус на раме и вентиляторы
    with made(METAL):_hvac(*a)
def _hvac(cx,cy,w,l,h,a,z):
    p=rect(cx,cy,w,l,a);ext(p,z+.35,z+h,True);ext(p.buffer(.08,join_style=2),z+h-.18,z+h);d=np.array([-np.sin(np.radians(a)),np.cos(np.radians(a))]);n=max(1,int(l/1.7))
    for k in range(n):q=np.array([cx,cy])+d*((k+.5)/n-.5)*l;r=min(w,l/n)*.36;lathe(*q,[(r,z+h),(r,z+h+.3),(r*.8,z+h+.3),(r*.8,z+h+.06),(0,z+h+.06)],12)
    for s in(-1,1):q=np.array([cx,cy])+d*s*l*.38;ext(rect(*q,w*.9,.2,a),z,z+.36)
FP={}
def footprints(at):   # контуры домов листа (или рамки x0,y0,x1,y1); fp(id) — многоугольник, FP[id] — кольца
    from zoneinfo import Zone,buildings
    FP.clear();FP.update((i,c) for i,c,_ in buildings(Zone(at).box if isinstance(at,str) else at,60))
fp=lambda i:orient(Polygon(FP[i][0],FP[i][1:]).buffer(0))
def edges(p):
    for r in[p.exterior,*p.interiors]:
        c=[q[:2] for q in r.coords]
        yield from((a,b) for a,b in zip(c[:-1],c[1:]) if math.dist(a,b)>.05)
def roof(p,z,h=.9,w=.4):flat(p,z);ext(p.difference(p.buffer(-w,join_style=2)),z-.05,z+h)
def ribbon(p,z1,n,bay=3.,blank=0,base=.9,win=.52,depth=.4,rib=.16,z0=0.,low=-2.5,ground=None):
    """корпус с ленточными окнами: стекло утоплено, между этажами пояса, по шагу рёбра; грани короче blank глухие"""
    p=orient(p);glazing(p.buffer(-depth,join_style=2),z0,z1);side(p,low,z0+base);st=(z1-z0-base)/n
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,z0,z1)
        if L<max(blank,1.6):f.pane(m=AUTO);continue
        for k in range(n):z=z0+base+k*st+st*win;f.box(0,1,z,z0+base+(k+1)*st,-depth,0)
        m=max(1,round(L/bay))
        for k in range(m+1):u=min(max(k/m,.25/L),1-.25/L);f.box(u-.22/L,u+.22/L,z0+base,z1,-depth,rib)
    roof(p,z1)
def boxes(p,z,seed,n):   # вентиляционные будки и выходы на кровлю
    r=np.random.default_rng(seed);b=p.bounds;q=p.buffer(-3);k=0
    for _ in range(200):
        c=Point(r.uniform(b[0],b[2]),r.uniform(b[1],b[3]))
        if q.contains(c):ext(box(c.x-1.6,c.y-1.1,c.x+1.6,c.y+1.1),z,z+r.uniform(1.4,2.6));k+=1
        if k>=n:break
