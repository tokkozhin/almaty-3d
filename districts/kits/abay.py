"""Инструменты моделей зоны: осевые фасады, пояса, рельеф на стене, корпус жилого дома, местная система координат.
Осевые фасады и house взяты из districts/kits/alfarabi_west.py: наборы не зависят друг от друга, поэтому это копия."""
from zonekit import *
def bays(a,b,z0,z1,n,step,kinds,skip=0.):
    """стена с проёмами: ось за осью по списку kinds, симметрично от середины. Вид оси: (доля ширины, доля низа, доля верха, глубина) или None — глухая"""
    a,b=A2(a),A2(b);L=np.hypot(*(b-a));m=max(1,round(L/step));st=L/m;fl=(z1-z0)/n
    if L<skip:return wall(a,b,z0,z1)
    for k in range(m):
        p,q=a+(b-a)*k/m,a+(b-a)*(k+1)/m;t=kinds[int(abs(k-(m-1)/2))%len(kinds)]
        if t is None:wall(p,q,z0,z1);continue
        w,lo,hi,d=t;wall(p,q,z0,z1,[box(st*(1-w)/2,z0+(r+lo)*fl,st*(1+w)/2,z0+(r+hi)*fl) for r in range(n)],d)
def belt(p,z,h=.5,o=.35):   # карниз вокруг корпуса
    q=p.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(p.buffer(-.05));flat(r,z+h);flat(r,z,False)
def pan(a,b,g,o0,o1):   # плоская фигура (u,z) на стене a→b, выдавленная от o0 до o1 наружу
    a,d,n,L=frame3(a,b);m=lambda q,o:np.dstack([a[0]+d[0]*q[...,0]+n[0]*o,a[1]+d[1]*q[...,0]+n[1]*o,q[...,1]])
    for p in pp(g):
        T(m(cut(p),o1));p=orient(p)
        for r in[p.exterior,*p.interiors]:
            c=np.array(r.coords)[:,:2];P=lambda s,o:[a[0]+d[0]*s[0]+n[0]*o,a[1]+d[1]*s[0]+n[1]*o,s[1]]
            for s,t in zip(c[:-1],c[1:]):quad(P(s,o1),P(s,o0),P(t,o0),P(t,o1))
U=shapely.union_all;seg=lambda *c:LineString(c)
def bush(x,y,z,r,h):lathe(x,y,[(r*.75,z),(r,z+h*.3),(r*.7,z+h*.72),(0,z+h)],7)   # стриженый куст или туя
def glazed(p,z0,z1,step=2.,rows=1,w=.12,o=.2):   # витраж по контуру: стекло, стойки, ригели
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.4:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,w,0,o);f.rows([z0+(z1-z0)*k/rows-w/2 for k in range(1,rows)],w,0,o*.8)

W=(.5,.24,.84,.32);T_=(.56,.1,.9,.32);S_=(.34,.24,.84,.32);B_=(.8,.06,.92,.42)
def tower(p,G,D,roofz):   # выход на кровлю с шатром (башенки 4YOU)
    c=p.centroid;q=rect(c.x,c.y,*D);side(q,roofz,roofz+4.4);ext(q.buffer(.7,join_style=2),roofz+4.4,roofz+4.8,True);r=ccw(q.buffer(.5,join_style=2));loft(r,[tuple(np.array(v)*.25+np.array([c.x,c.y])*.75) for v in r],roofz+4.8,roofz+8.2);ext(rect(c.x,c.y,D[0]*.26,D[1]*.26),roofz+8.1,roofz+8.8)
def house(id,name,H,n,kinds,step=3.4,pil=None,belts=(),crown='par',bal=None,base=1,ribs_=None,slabs=None,rnd=0,bow=None,also=(),p=None,ch=2.2,tops=None,seed=0,deco=None,extra=None):
    """корпус: стена с окнами и пристроенные к ней ярусы.
    pil=(шаг в осях, ширина, вынос); belts — этажи поясов; bal=(каждая k-я ось, сдвиг, вынос) — балконы; base — этажей в стеклянном цоколе; deco(f,L,m,G,fl,nn,top) — своё на каждой стене; extra(p,G,верх) — венец и пристройки; slabs=(вынос, высота) — поэтажные пояса; bow=(шаг, радиус) — эркеры"""
    p=orient((p or fp(id)).simplify(.6));p=orient(p.buffer(-rnd).buffer(rnd,quad_segs=5)) if rnd else p
    c=p.centroid;C=(c.x,c.y);dz=[gz(*q[:2])-gz(*C) for q in p.exterior.coords];LO=min(dz)-1.5;G=min(max(dz),3)+.4+(3.9+3.5*(base-1) if base else .2);R=H-(ch if crown in('frame','slab','mans') else 1.1)
    n0=n-base;fl=(R-G)/n0;rng=np.random.default_rng(seed or int(''.join(k for k in id if k.isdigit())[-6:]));top=R-(2*fl if crown=='mans' else 0);nn=n0-(2 if crown=='mans' else 0)
    glazing(p.buffer(-.75,join_style=2),LO,top-.1 if crown=='mans' else R-.45);inside=p.buffer(-1.2)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,LO,R);m=max(1,round(L/step));u=lambda k:min(max(k/m,.0),1.)
        if L<2.2:wall(a,b,LO,top);continue
        k2=kinds if not callable(kinds) else kinds(rng,m);bays(a,b,G,top,nn,step,k2)
        if base:   # витрины первого этажа
            wall(a,b,LO,G,[box((k+.12)*L/m,G-3.9-3.5*j,(k+.88)*L/m,G-.7-3.5*j) for k in range(m) for j in range(base)] if L>4 else [],.45);f.box(0,1,G-.45,G+.05,0,.4)
        else:wall(a,b,LO,G)
        if pil:
            s,w,o=pil
            for k in range(0,m+1):
                if k%s==0 or k==m:v=min(max(k/m,w/2/L),1-w/2/L);f.box(v-w/2/L,v+w/2/L,LO,top+(.0 if crown=='mans' else .6),0,o)
        if ribs_:f.mull(ribs_[0],ribs_[1],0,ribs_[2],G)
        if bal and L>7:
            s,o0,out=bal
            for k in range(m):
                if k%s!=o0:continue
                for r in range(1,nn):
                    z=G+r*fl;v0,v1=(k+.08)/m,(k+.92)/m;f.box(v0,v1,z-.16,z+.02,0,out);f.box(v0,v1,z+.02,z+1.05,out-.07,out);f.box(v0,v0+.07/L,z+.02,z+1.05,0,out);f.box(v1-.07/L,v1,z+.02,z+1.05,0,out)
        if deco and L>5:deco(f,L,m,G,fl,nn,top)
        if bow and L>bow[0]*.9:
            q=max(1,int(L/bow[0]))
            for k in range(q):
                e=f.at((k+.5)/q,0);lathe(e[0],e[1],[(bow[1]*.3,G-1.2),(bow[1],G),(bow[1],R+.6),(bow[1]*.9,R+.6),(0,R+1.6)],10)
                for r in range(n0+1):z=G+r*fl;lathe(e[0],e[1],[(bow[1],z-.12),(bow[1]+.14,z-.12),(bow[1]+.14,z+.12),(bow[1],z+.12)],10,False)
                for t in range(7):g=math.atan2(f.n[1],f.n[0])+(t-3)*.5;x,y=e[0]+(bow[1]+.05)*math.cos(g),e[1]+(bow[1]+.05)*math.sin(g);ext(rect(x,y,.12,.12),G,R+.6)
    if slabs:
        for r in range(nn+1):belt(p,G+r*fl-slabs[1]/2,slabs[1],slabs[0])
    for k in belts:belt(p,G+(k-base)*fl-.3,.6,.42)
    if crown=='mans':   # карниз и скошенная мансарда со слуховыми окнами
        belt(p,top-.35,.5,.9);q=p.buffer(-2.1,join_style=2);q=q if q.geom_type=='Polygon' else max(pp(q),key=lambda g:g.area);q=orient(q);flat(p.buffer(.3,join_style=2),top)
        for a,b in edges(p):
            d=np.array(b)-a;L=math.hypot(*d);d/=L;nr=np.array([d[1],-d[0]]);i0,i1=[tuple(np.array(min(q.exterior.coords,key=lambda v:math.dist(v[:2],e))[:2])) for e in(a,b)]
            quad([*a,top],[*b,top],[*i1,R],[*i0,R])
            for s in np.arange(2.6,L-2,3.6):
                m0=np.array(a)+d*s;g=orient(Polygon([m0-d*.85-nr*.1,m0+d*.85-nr*.1,m0+d*.85-nr*2,m0-d*.85-nr*2]));ext(g,top,top+2.5);ext(g.buffer(.18,join_style=2),top+2.5,top+2.75)
        roof(q,R-.1,.7,.35)
    elif crown=='slab':flat(p,R);glazing(p.buffer(-1.6,join_style=2),R,H-.5);ext(p.buffer(1.7,join_style=2),H-.5,H,True);[ext(rect(x,y,.35,.35),R,H-.5) for x,y in[p.buffer(-.4,join_style=2).exterior.interpolate(s).coords[0][:2] for s in np.arange(0,p.length,6)]]
    elif crown=='frame':   # открытая рама над кровлей: стойки и верхний пояс
        roof(p,R-.3,1.1,.35);i=p.buffer(-.25,join_style=2);o=i.difference(i.buffer(-.7,join_style=2));ext(o,H-.65,H,True)
        for s in np.arange(0,i.exterior.length,step):x,y=i.exterior.interpolate(s).coords[0][:2];ext(rect(x,y,.42,.42),R-.3,H-.6)
    else:roof(p,R-.1,1.2,.4)
    tz=R-.1 if crown!='slab' else H
    if tops=='dome':tower(p,G,(9,9),tz)
    elif crown!='mans' or p.area>300:
        b=p.minimum_rotated_rectangle.exterior.coords;ang=math.degrees(math.atan2(b[1][1]-b[0][1],b[1][0]-b[0][0]));q=p.buffer(-3.4)
        if not q.is_empty:
            q=max(pp(q),key=lambda g:g.area);N=max(1,min(5,round(p.area/480)));P=q.minimum_rotated_rectangle.exterior.coords;ax=max(((P[0],P[1]),(P[1],P[2])),key=lambda e:math.dist(*e));d=np.array(ax[1][:2])-np.array(ax[0][:2]);cc=np.array(q.minimum_rotated_rectangle.centroid.coords[0])
            for k in range(N):
                e=cc+d*((k+.5)/N-.5)
                if q.contains(Point(*e)):
                    ext(rect(*e,4.6,3.4,ang),tz,tz+2.7);ext(rect(*e,5.,3.8,ang),tz+2.7,tz+2.9);v=e+d/np.hypot(*d)*5
                    if q.contains(Point(*v)):hvac(*v,1.8,3.2,1.4,ang,tz)
                    if tops=='boxes':
                        for g in(-1,1):v=e+np.array([-d[1],d[0]])/np.hypot(*d)*g*6;q.contains(Point(*v)) and ext(rect(*v,2.4,2.4,ang),tz,tz+1.7)
    if extra:extra(p,G,R)
    done(id,name,*C,also=list(also))
# ---- приёмы для отдельных фасадов
def baskets(every=1,off=0,w=.42,out=.5):   # корзины кондиционеров под окнами
    def go(f,L,m,G,fl,nn,top):
        for k in range(m):
            if (k+off)%every:continue
            for q in range(nn):z=G+q*fl-.32;c=(k+.5)/m;f.box(c-w/m/2,c+w/m/2,z,z+.8,0,out)
    return go
def shafts(n,w,out,rib=1.2):   # остеклённые вертикальные эркеры на всю высоту
    def go(f,L,m,G,fl,nn,top):
        if L<9:return
        for k in range(n):
            c=(k+.5)/n;h=w/2/L;f.box(c-h,c+h,G,top,0,out);f.box(c-h-.12/L,c+h+.12/L,top,top+.35,0,out+.15)
            for q in range(nn+1):z=min(G+q*fl,top-.2);f.box(c-h-.05/L,c+h+.05/L,z-.12,z+.12,out,out+.12)
            for t in range(int(w/rib)+1):x=c-h+2*h*t/int(w/rib);f.box(x-.05/L,x+.05/L,G,top,out,out+.1)
    return go
def frames(seed):   # выступающие рамы на 2–3 этажа вокруг пар окон
    g=np.random.default_rng(seed)
    def go(f,L,m,G,fl,nn,top):
        a,b=f.a,f.b;st=L/m
        for k in range(0,m-1,2):
            q=int(g.integers(0,2))
            while q<nn:
                h=min(int(g.integers(2,4)),nn-q);u0,u1,z0,z1=k*st+.1,(k+2)*st-.1,G+q*fl+.05,G+(q+h)*fl-.05
                holes=U([box((k+i+.5)*st-st*.25,G+(q+j+.24)*fl,(k+i+.5)*st+st*.25,G+(q+j+.84)*fl) for i in range(2) for j in range(h)])
                pan(a,b,box(u0,z0,u1,z1).difference(holes),0,.9);q+=h+int(g.integers(0,2))
    return go

class At:   # местные координаты: середина и угол поворота; A(u,v) — точка на карте
    def __init__(s,x,y,a):s.o=np.array([x,y],float);t=math.radians(a);s.e=np.array([math.cos(t),math.sin(t)]);s.f=np.array([-s.e[1],s.e[0]]);s.a=a
    def __call__(s,u,v):p=s.o+s.e*u+s.f*v;return float(p[0]),float(p[1])
    def box(s,u0,v0,u1,v1):return orient(Polygon([s(u0,v0),s(u1,v0),s(u1,v1),s(u0,v1)]))
    def poly(s,*c):return orient(Polygon([s(*q) for q in c]))
def disc(x,y,r,n=48):return Polygon([(x+r*math.cos(2*math.pi*k/n),y+r*math.sin(2*math.pi*k/n)) for k in range(n)])
def finish(id,name,c,also=()):done(id,name,round(c[0],1),round(c[1],1),also=list(also))
def rise(c,p):return min(gz(*q[:2]) for q in p.exterior.coords)-gz(*c)-1.5   # низ стен: ниже земли у самого низкого угла
def low(c,p,h,step=4.5,n=1,kinds=None,z0=0.,par=.7):   # простой низкий корпус с окнами
    p=orient(p);side(p,rise(c,p),z0);g=p.buffer(-.5,join_style=2);side(g,z0,h)
    for a,b in edges(p):bays(a,b,z0,h,n,step,kinds or [(.62,.25,.82,.3)],2.2)
    roof(p,h,par,.35)
