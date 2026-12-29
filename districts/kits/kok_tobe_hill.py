"""Инструменты моделей зоны «Кок-Тобе»: местные оси, своды, плиты, надписи, накладные фигуры на стене."""
from zonekit import *
U=shapely.union_all
class Ax:
    """местные оси: начало c, ось u повёрнута на deg градусов от востока, v — влево от неё"""
    def __init__(s,cx,cy,deg):s.c=(cx,cy);s.deg=deg;t=math.radians(deg);s.u=np.array([math.cos(t),math.sin(t)]);s.v=np.array([-s.u[1],s.u[0]])
    def __call__(s,u,v,*z):p=np.array(s.c)+s.u*u+s.v*v;return(p[0],p[1],*z)
    def g(s,geom):return U([orient(shapely.transform(p,lambda q:np.array([s(*e) for e in q]))) for p in pp(geom)])
    def r(s,u0,v0,u1,v1):return s.g(box(min(u0,u1),min(v0,v1),max(u0,u1),max(v0,v1)))
    def rot(s,u,v,w,l,a=0):return rect(*s(u,v),w,l,s.deg+a)
def pan(a,b,g,o0,o1):   # плоская фигура (u,z) на стене a→b, выдавленная от o0 до o1 наружу
    a,d,n,L=frame3(a,b);m=lambda q,o:np.dstack([a[0]+d[0]*q[...,0]+n[0]*o,a[1]+d[1]*q[...,0]+n[1]*o,q[...,1]])
    for p in pp(g):
        T(m(cut(p),o1));p=orient(p)
        for r in[p.exterior,*p.interiors]:
            c=np.array(r.coords)[:,:2];P=lambda s,o:[a[0]+d[0]*s[0]+n[0]*o,a[1]+d[1]*s[0]+n[1]*o,s[1]]
            for s,t in zip(c[:-1],c[1:]):quad(P(s,o1),P(s,o0),P(t,o0),P(t,o1))
def belt(p,z,h=.5,o=.35):   # карниз вокруг корпуса
    q=p.buffer(o,join_style=2);side(q,z,z+h);r=q.difference(p.buffer(-.05));flat(r,z+h);flat(r,z,False)
def plate(P,t):   # плита по четырём точкам верха (против часовой сверху), толщина t вниз
    P=[np.array(p,float) for p in P];B=[p-[0,0,t] for p in P];quad(*P);quad(*B[::-1])
    for i in range(len(P)):j=(i+1)%len(P);quad(B[i],B[j],P[j],P[i])
def vault(X,u0,u1,v0,v1,z,rise,t=.25,n=14):   # цилиндрический свод вдоль u: пяты на высоте z
    c=(v0+v1)/2;h=(v1-v0)/2;R=(h*h+rise*rise)/2/rise;m=math.asin(min(1,h/R)) if rise<=h else math.pi-math.asin(h/R);A=np.linspace(-m,m,n+1);Q=[(c+R*math.sin(a),z+rise-R+R*math.cos(a)) for a in A]
    for (a,za),(b,zb) in zip(Q[:-1],Q[1:]):plate([X(u0,a,za),X(u1,a,za),X(u1,b,zb),X(u0,b,zb)],t)
    return Q
def rings(cx,cy,z,r,w,h,n=48):ext(Point(cx,cy).buffer(r+w,n//4).difference(Point(cx,cy).buffer(r,n//4)),z,z+h,True)
def path3(P,w):
    for a,b in zip(P[:-1],P[1:]):beam(a,b,w)
FONT=dict(K=[[(0,0),(0,1)],[(.6,1),(0,.45)],[(.18,.6),(.62,0)]],O=[[(.15,0),(0,.2),(0,.8),(.15,1),(.5,1),(.65,.8),(.65,.2),(.5,0),(.15,0)]],T=[[(0,1),(.7,1)],[(.35,1),(.35,0)]],B=[[(0,0),(0,1),(.45,1),(.55,.88),(.55,.62),(.45,.52),(0,.52)],[(.45,.52),(.62,.4),(.62,.12),(.48,0),(0,0)]],E=[[(.6,0),(0,0),(0,1),(.6,1)],[(0,.5),(.5,.5)]],H=[[(0,0),(0,1)],[(.62,0),(.62,1)],[(0,.5),(.62,.5)]],A=[[(0,0),(.36,1),(.72,0)],[(.14,.34),(.58,.34)]],L=[[(0,1),(0,0),(.55,0)]],M=[[(0,0),(0,1),(.42,.35),(.84,1),(.84,0)]],Y=[[(0,1),(.36,.5),(.72,1)],[(.36,.5),(.36,0)]],I=[[(0,0),(0,1)]])
def text(w,u,z,h,t=None):   # надпись штрихами: фигура (u,z) и её конец
    t=t or h*.18;o=[]
    for c in w:
        if c==' ':u+=h*.45;continue
        if c=='♥':o.append(Polygon([(u+h*(.5+.5*math.sin(k)**3),z+h*(.5+.031*(13*math.cos(k)-5*math.cos(2*k)-2*math.cos(3*k)-math.cos(4*k)))) for k in np.linspace(0,2*np.pi,25)[:-1]]));u+=h*1.3;continue
        o+=[LineString([(u+x*h,z+y*h) for x,y in p]).buffer(t/2,cap_style=2,join_style=2) for p in FONT[c]];u+=(max(x for p in FONT[c] for x,_ in p)+.3)*h
    return U(o),u
def glazed(p,z0,z1,step=2.,rows=1,w=.12,o=.2):   # витраж по контуру: стекло, стойки, ригели
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.4:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,w,0,o);f.rows([z0+(z1-z0)*k/rows-w/2 for k in range(1,rows)],w,0,o*.8)
def man(x,y,z,s=1.,sit=False,a=0.):   # бронзовая фигура в полный рост или сидя лицом по углу a
    d=np.array([math.cos(a),math.sin(a)]);n=np.array([-d[1],d[0]]);P=lambda f,l,h:[x+(d[0]*f+n[0]*l)*s,y+(d[1]*f+n[1]*l)*s,z+h*s];b=.48 if sit else .88
    for k in(-1,1):
        if sit:beam(P(0,k*.12,b),P(.48,k*.14,b),.17*s);beam(P(.48,k*.14,b),P(.5,k*.14,0),.15*s)
        else:beam(P(0,k*.11,b),P(0,k*.13,0),.17*s)
        beam(P(0,k*.22,b+.55),P(.1,k*.3,b+.25),.12*s);beam(P(.1,k*.3,b+.25),P(.3,k*.1,b+.15),.1*s)
    lathe(x,y,[(.17*s,z+(b-.08)*s),(.18*s,z+(b+.2)*s),(.24*s,z+(b+.5)*s),(.09*s,z+(b+.64)*s),(.08*s,z+(b+.7)*s),(.13*s,z+(b+.8)*s),(.12*s,z+(b+.92)*s),(0,z+(b+1.)*s)],10)
