"""Инструменты моделей зоны «Площадь Республики и Достык»: осевые фасады, пояса, рельеф на стене, скатные крыши, купола, фигуры памятников.
bays, belt и pan взяты из districts/kits/alfarabi_west.py: наборы не зависят друг от друга, поэтому это копия."""
from zonekit import *
U=shapely.union_all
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
def solid(p):   # контур без внутренних дворов
    return orient(Polygon(p.exterior))
def merge(*ids,gap=.3):   # дом вместе с наложенными на него полосами фасада
    g=U([fp(i) for i in ids]).buffer(gap,join_style=2).buffer(-gap,join_style=2);g=max(pp(g),key=lambda q:q.area);return orient(g.simplify(.25))
def mid(p):c=p.centroid;return round(c.x,1),round(c.y,1)
def low(c,p):return min(gz(*q[:2]) for q in p.exterior.coords)-gz(*c)-1.5   # низ стен: ниже земли у самого низкого угла
def glazed(p,z0,z1,step=2.,rows=1,w=.12,o=.2):   # витраж по контуру: стекло, стойки, ригели
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.6:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,w,0,o);f.rows([z0+(z1-z0)*k/rows-w/2 for k in range(1,rows)],w,0,o*.8)
def hip(q,z,h,o=.6,gable=False):   # вальмовая крыша на четырёхугольнике; конёк вдоль длинной стороны
    q=ccw(orient(Polygon(q)).buffer(o,join_style=2).exterior.coords[:-1]);q=[A2(v) for v in q]
    if math.dist(q[0],q[1])<math.dist(q[1],q[2]):q=q[1:]+q[:1]
    a,b,c,d=q;W=math.dist(b,c);t=(b-a)/math.dist(a,b)*(0 if gable else min(W*.5,math.dist(a,b)*.49));m,n=(a+d)/2+t,(b+c)/2-t;P=lambda v,e:[v[0],v[1],e]
    quad(P(a,z),P(b,z),P(n,z+h),P(m,z+h));quad(P(c,z),P(d,z),P(m,z+h),P(n,z+h));T([[P(b,z),P(c,z),P(n,z+h)],[P(d,z),P(a,z),P(m,z+h)]]);flat(Polygon(q),z,False)
def ball(x,y,z,r,h,n=28,rib=0,rings=0,m=9,w=.14):   # купол: доля сферы высотой h на круге r, рёбра и кольца
    pr=[(r*math.cos(t),z+h*math.sin(t)) for t in np.linspace(0,math.pi/2,m+1)];lathe(x,y,pr,n)
    for k in range(rib):
        g=2*math.pi*k/rib;q=[[x+(a+.04)*math.cos(g),y+(a+.04)*math.sin(g),e+.04] for a,e in pr[:-1]]
        for a,b in zip(q[:-1],q[1:]):beam(a,b,w)
    for k in range(1,rings+1):
        a,e=pr[min(m-1,round(k*m/(rings+1)))];lathe(x,y,[(a+.02,e-w/2),(a+w,e),(a+.02,e+w/2)],n,False)
def ring(x,y,r0,r1,z0,z1,n=40,a0=0.,a1=360.):   # кольцо или дуга стены
    t=np.radians(np.linspace(a0,a1,n+1));P=lambda r:[(x+r*math.cos(g),y+r*math.sin(g)) for g in t];ext(orient(Polygon(P(r1)+P(r0)[::-1])).buffer(0) if abs(a1-a0)<359 else Polygon(P(r1)[:-1],[P(r0)[:-1]]),z0,z1,True)
def person(x,y,z,h,s=1.):   # стоящая фигура: плащ, плечи, голова, руки
    k=h/7.;lathe(x,y,[(1.0*k*s,z),(.95*k*s,z+1.5*k),(.78*k*s,z+3.4*k),(1.02*k*s,z+5.1*k),(.9*k*s,z+5.6*k),(.3*k,z+5.95*k),(.3*k,z+6.1*k),(.45*k,z+6.45*k),(.4*k,z+6.85*k),(0,z+7*k)],14)
    for t in(-1,1):beam([x+t*k*s,y,z+5.3*k],[x+t*1.1*k*s,y+.3*k,z+3.3*k],.42*k);beam([x+t*1.1*k*s,y+.3*k,z+3.3*k],[x+t*.3*k,y+.9*k,z+3.8*k],.36*k)
class At:   # местные координаты: середина и угол поворота; A(u,v) — точка на карте
    def __init__(s,x,y,a):s.o=np.array([x,y],float);t=math.radians(a);s.e=np.array([math.cos(t),math.sin(t)]);s.f=np.array([-s.e[1],s.e[0]]);s.a=a
    def __call__(s,u,v):p=s.o+s.e*u+s.f*v;return float(p[0]),float(p[1])
    def box(s,u0,v0,u1,v1):return orient(Polygon([s(u0,v0),s(u1,v0),s(u1,v1),s(u0,v1)]))
W_=(.6,.2,.84,.4);T_=(.62,.12,.9,.45)
