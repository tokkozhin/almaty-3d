"""Инструменты моделей зоны «Старый центр»: местные координаты, ритм окон, колонны, фронтоны, скатные крыши, купола.
u — вдоль улиц на восток, v — на север; сетка кварталов повёрнута примерно на 5° против часовой стрелки."""
from zonekit import *
TAU=2*math.pi;U=shapely.union_all
class At:   # местные координаты: начало и поворот в градусах
    def __init__(s,x,y,a):s.o=np.array([x,y],float);t=math.radians(a);s.e=np.array([math.cos(t),math.sin(t)]);s.f=np.array([-s.e[1],s.e[0]]);s.a=a
    def __call__(s,u,v,z=None):p=s.o+s.e*u+s.f*v;q=(float(p[0]),float(p[1]));return q if z is None else[*q,z]
    def inv(s,p):d=np.array(p[:2],float)-s.o;return float(d@s.e),float(d@s.f)
    def box(s,u0,v0,u1,v1):return orient(Polygon([s(u0,v0),s(u1,v0),s(u1,v1),s(u0,v1)]))
    def poly(s,*c):return orient(Polygon([s(*q) for q in c]))
    def bounds(s,p):q=[s.inv(c) for c in p.exterior.coords];u,v=zip(*q);return min(u),min(v),max(u),max(v)
    def side(s,k,u0,v0,u1,v1):   # сторона прямоугольника: s, e, n, w — концы отрезка, наружу справа
        return {'s':(s(u0,v0),s(u1,v0)),'e':(s(u1,v0),s(u1,v1)),'n':(s(u1,v1),s(u0,v1)),'w':(s(u0,v1),s(u0,v0))}[k]
def disc(c,r,n=40):return Polygon([(c[0]+r*math.cos(TAU*k/n),c[1]+r*math.sin(TAU*k/n)) for k in range(n)])
def pol(c,r,t):return c[0]+r*math.cos(t),c[1]+r*math.sin(t)
def mid(p):return p.centroid.x,p.centroid.y
def rise(c,p):return min(gz(*q[:2]) for q in p.exterior.coords)-gz(*c)-1.2   # низ стен ниже земли у самого низкого угла
def finish(id,name,c,also=()):done(id,name,round(c[0],1),round(c[1],1),also=list(also))
def pan(a,b,g,o0,o1):   # плоская фигура (u,z) на стене a→b, выдавленная от o0 до o1 наружу
    a,d,n,L=frame3(a,b);m=lambda q,o:np.dstack([a[0]+d[0]*q[...,0]+n[0]*o,a[1]+d[1]*q[...,0]+n[1]*o,q[...,1]])
    for p in pp(g):
        p=orient(p);T(m(cut(p),o1))
        for r in[p.exterior,*p.interiors]:
            c=np.array(r.coords)[:,:2];P=lambda s,o:[a[0]+d[0]*s[0]+n[0]*o,a[1]+d[1]*s[0]+n[1]*o,s[1]]
            for s,t in zip(c[:-1],c[1:]):quad(P(s,o1),P(s,o0),P(t,o0),P(t,o1))
def band(p,z0,z1,o=.35,i=.05):   # карниз или пояс вокруг контура
    q=p.buffer(o,join_style=2);side(q,z0,z1);r=q.difference(p.buffer(-i,join_style=2));flat(r,z1);flat(r,z0,False)
def win(a,b,z0,z1,n,step,w=.45,lo=.24,hi=.8,d=.3,top=None,skip=2.2,trim=0):
    """стена с n рядами окон; top='arch' — верхний ряд полукруглый, 'all' — все; trim — вынос наличника"""
    L=math.dist(a,b)
    if L<skip:return wall(a,b,z0,z1)
    m=max(1,round(L/step));s=L/m;f=(z1-z0)/n;H=[]
    for k in range(m):
        for r in range(n):
            c=(k+.5)*s;q=s*w;z=z0+(r+lo)*f;h=(hi-lo)*f
            H.append(arch(c,z,q,max(h,q*.6),0,5) if top=='all' or(top=='arch' and r==n-1) else box(c-q/2,z,c+q/2,z+h))
    wall(a,b,z0,z1,H,d)
    if trim:
        for h in H:x0,y0,x1,y1=h.bounds;pan(a,b,box(x0-.18,y1,x1+.18,y1+.22),0,trim);pan(a,b,box(x0-.15,y0-.18,x1+.15,y0),0,trim)
def block(p,bt,z0,z1,n,step,par=.7,base=True,**k):   # корпус по контуру: цоколь, окна, парапет
    p=orient(p)
    if base:side(p,bt,z0)
    for a,b in edges(p):win(a,b,z0,z1,n,step,**k)
    if par is not None:roof(p,z1,par,.35)
def pil(a,b,z0,z1,step,w=.6,o=.3,ends=True):   # пилястры
    L=math.dist(a,b);m=max(1,round(L/step));f=Face(a,b,z0,z1)
    for k in range(m+1):
        if not ends and k in(0,m):continue
        u=min(max(k/m,w/2/L),1-w/2/L);f.box(u-w/2/L,u+w/2/L,z0,z1,0,o)
def sq(x,y,z0,z1,w,a=0,cap_=.35):   # квадратная колонна с базой и капителью
    ext(rect(x,y,w,w,a),z0,z1);
    for za,zb in((z0,z0+cap_*1.4),(z1-cap_*1.6,z1)):q=rect(x,y,w+cap_,w+cap_,a);ext(q,za,zb,True)
def rd(x,y,z0,z1,r,n=14):   # круглая колонна с утонением
    h=z1-z0;lathe(x,y,[(r*1.35,z0),(r*1.35,z0+h*.03),(r*1.05,z0+h*.04),(r,z0+h*.3),(r*.86,z1-h*.07),(r*1.25,z1-h*.02),(r*1.25,z1)],n)
def hip(A,u0,v0,u1,v1,z,h,over=.5,ends=(1,1)):
    """вальмовая крыша над прямоугольником, конёк вдоль длинной стороны; ends=(0,1) — вместо вальмы фронтон"""
    u0-=over;v0-=over;u1+=over;v1+=over;ln=u1-u0>=v1-v0;P=(lambda s,t,q:A(s,t,q)) if ln else(lambda s,t,q:A(t,s,q));a0,a1,b0,b1=(u0,u1,v0,v1) if ln else(v0,v1,u0,u1)
    m=(b0+b1)/2;w=(b1-b0)/2;k0,k1=a0+w*ends[0],a1-w*ends[1]
    if k0>k1:k0=k1=(k0+k1)/2
    def f(*q):
        q=[np.array(x) for x in q];n=np.cross(q[1]-q[0],q[2]-q[0]);q=q if n[2]>=0 else q[::-1]
        for i in range(1,len(q)-1):T([[q[0],q[i],q[i+1]]])
    K0,K1=P(k0,m,z+h),P(k1,m,z+h);f(P(a0,b0,z),P(a1,b0,z),K1,K0);f(P(a1,b1,z),P(a0,b1,z),K0,K1)
    for a,k,K,s in((a0,k0,K0,-1),(a1,k1,K1,1)):
        if ends[0 if s<0 else 1]:f(P(a,b0,z),P(a,b1,z),K)
        else:
            q=[P(a,b0,z),P(a,b1,z),K];n=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);o=np.array([*(A.e if ln else A.f),0])*s;T([q if n@o>0 else q[::-1]])
    flat(A.box(u0,v0,u1,v1),z,False);side(A.box(u0,v0,u1,v1),z-.12,z)
def cupola(c,r,z,h=None,ribs_=0,n=36,horn=1.,drum=0,fin=True):   # купол на барабане с рёбрами
    h=h or r
    if drum:lathe(*c,[(r*.97,z),(r*.97,z+drum)],n,False);lathe(*c,[(r*.97,z+drum-.25),(r*1.05,z+drum-.2),(r*1.05,z+drum),(r,z+drum)],n,False);z+=drum
    P=[(r*math.cos(t),z+h*math.sin(t)) for t in np.linspace(0,math.pi/2*.999,10)];lathe(*c,P,n)
    for k in range(ribs_):
        t=k*TAU/ribs_;q=[[*pol(c,a+.04,t),b] for a,b in P[:-1:2]]
        for a,b in zip(q[:-1],q[1:]):beam(a,b,.16)
    if fin:finial(*c,z+h-.15,horn)
def onion(c,r,z,h,n=24,horn=.8):   # восточный купол с перехватом
    P=[(r*.92,0),(r*1.02,.12),(r*1.06,.26),(r*.98,.42),(r*.78,.6),(r*.5,.76),(r*.22,.89),(r*.06,1)];lathe(*c,[(a,z+b*h) for a,b in P],n);finial(*c,z+h-.1,horn)
def glass(p,z0,z1,step=1.6,rows=(),w=.1,o=.14,top=True):   # витраж по контуру
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        if math.dist(a,b)>.7:f=Face(a,b,z0,z1);f.mull(min(step,f.L),w,0,o);f.rows(rows,w,0,o)
    if top:flat(p,z1)
def steps(A,k,u0,v0,u1,v1,z,n,run=.4,h=.16):   # лестница: ступени расходятся от прямоугольника на сторону k
    for i in range(n):
        d=run*(i+1);e={'s':(u0-d,v0-d,u1+d,v1),'n':(u0-d,v0,u1+d,v1+d),'e':(u0,v0-d,u1+d,v1+d),'w':(u0-d,v0-d,u1,v1+d)}[k];ext(A.box(*e),z-h*(i+2)-1.4,z-h*(i+1))
    ext(A.box(u0,v0,u1,v1),z-h-1.6,z)
