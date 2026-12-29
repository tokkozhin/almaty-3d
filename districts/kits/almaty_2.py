"""Приёмы зоны «Алматы-2» поверх zonekit: местная система координат здания, экономная сетка окон, пояса, стекло."""
from zonekit import *
low=lambda C,p:min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)-1.5
mid=lambda p:tuple(round(v,1) for v in p.centroid.coords[0])
class Fr:   # местные оси: u вдоль фасада, v вглубь; a — поворот в градусах
    def __init__(s,C,a):t=math.radians(a);s.C=np.array(C,float);s.a=a;s.d=np.array([math.cos(t),math.sin(t)]);s.n=np.array([-s.d[1],s.d[0]])
    def __call__(s,u,v,*z):return(*(s.C+s.d*u+s.n*v),*z)
    def box(s,u0,u1,v0,v1):return Polygon([s(u0,v0),s(u1,v0),s(u1,v1),s(u0,v1)])
def belt(p,z,h=.5,o=.35):q=p.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(p.buffer(-.05));flat(r,z+h);flat(r,z,False)
def windows(p,z0,z1,n,step=3.3,w=.5,lo=.26,hi=.84,d=.35,skip=2.):
    p=orient(p);glazing(p.buffer(-.9,join_style=2),z0,z1-.1);fl=(z1-z0)/n
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<skip:wall(a,b,z0,z1);continue
        m=max(1,round(L/step));st=L/m;wall(a,b,z0,z1,[box((k+.5-w/2)*st,z0+(r+lo)*fl,(k+.5+w/2)*st,z0+(r+hi)*fl) for k in range(m) for r in range(n)],d)
def glass(p,z0,z1,step=2.,fl=3.5,o=.2):
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.4:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,.13,0,o);f.rows(np.arange(z0+fl,z1-.4,fl),.3,0,o)
def grid(p,z0,z1,n,bay=3.3,pier=.9,sill=.45,d=.4,blank=0,loggia=0,fill=0.,seed=1):
    """стена-сетка: стекло утоплено, пояса по этажам, простенки во всю высоту; loggia — каждая k-я ось с балконами, fill — доля глухих панелей"""
    p=orient(p);glazing(p.buffer(-d,join_style=2),z0,z1);fl=(z1-z0)/n;r=np.random.default_rng(seed)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,z0,z1)
        if L<max(blank,2.2):f.pane(m=AUTO);continue
        m=max(1,round(L/bay))
        for k in range(n):f.box(0,1,z0+k*fl,z0+(k+sill)*fl,-d,0)
        f.box(0,1,z1-.35,z1,-d,0)
        for k in range(m+1):u=min(max(k/m,pier/2/L),1-pier/2/L);f.box(u-pier/2/L,u+pier/2/L,z0,z1,-d,.06)
        for k in range(m):
            if loggia and k%loggia==loggia//2 and L>9:
                for q in range(1,n):f.box((k+.12)/m,(k+.88)/m,z0+q*fl-.12,z0+q*fl+1.05,0,1.1)
            elif fill:
                for q in range(n):
                    if r.random()<fill:s=r.random()*.35;f.box((k+.1+s)/m,(k+.55+s)/m,z0+(q+sill)*fl,z0+(q+1)*fl,-d,.03)
def lifts(parts,z,h=3.):   # выходы на кровлю по секциям
    for q in parts:c=q.representative_point();ext(rect(c.x,c.y,5,4,5),z,z+h);belt(rect(c.x,c.y,5,4,5),z+h-.25,.25,.3)
def estate(id,name,ids,H,n,base=4.2,also=(),foot=0,**kw):
    """жилой комплекс из секций одной высоты: общие стены убраны; foot — сколько нижних этажей второго цвета (ACCENT)"""
    P=[fp(i) for i in ids];U=shapely.union_all([q.buffer(1.3,join_style=2) for q in P]).buffer(-1.3,join_style=2);C=mid(U);t=H-1.2
    for g in pp(U):
        g=orient(g.simplify(.6));b=low(C,g);zs=base+(t-base)/(n-1)*max(foot-1,0)
        with made(ACCENT if foot else AUTO):
            side(g,b,.6);grid(g,.6,base,1,4.4,.8,.12,.4)
            if foot>1:grid(g,base,zs,foot-1,**kw)
        grid(g,zs,t,n-max(foot,1),**kw);belt(g,base-.25,.45,.4);belt(g,t-.3,.5,.45);roof(g,t,1.1,.35)
    lifts(P,t);done(id,name,*C,also=[i for i in ids if i!=id]+list(also))
