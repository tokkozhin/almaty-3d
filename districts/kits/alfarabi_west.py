"""Инструменты моделей зоны: осевые фасады, пояса, рельеф на стене, буквы."""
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
def letters(w,u,z,h,t=None):   # надпись прямыми штрихами: фигура (u,z) для pan
    t=t or h*.2;G=dict(M=[(0,0),(0,1),(.42,.35),(.84,1),(.84,0)],E=[(.6,0),(0,0),(0,1),(.6,1)],G=[(.7,.8),(.55,1),(.12,1),(0,.85),(0,.15),(.12,0),(.7,0),(.7,.48),(.4,.48)],A=[(0,0),(.36,1),(.72,0)],a=[(0,.7),(.55,.7),(.55,0),(0,0),(0,.4),(.55,.4)],g=[(.55,.7),(0,.7),(0,.05),(.55,.05),(.55,.7),(.55,-.3),(0,-.3)],n=[(0,0),(0,.7),(.55,.7),(.55,0)],u=[(0,.7),(0,0),(.55,0),(.55,.7)],m=[(0,0),(0,.7),(.8,.7),(.8,0)]);out=[]
    for c in w:
        p=G[c];L=[seg(*[(u+x*h,z+y*h) for x,y in p])]
        if c=='E':L.append(seg((u,z+h*.5),(u+h*.5,z+h*.5)))
        if c=='A':L.append(seg((u+h*.15,z+h*.33),(u+h*.57,z+h*.33)))
        if c=='m':L.append(seg((u+h*.4,z),(u+h*.4,z+h*.7)))
        out+=[l.buffer(t/2,cap_style=2,join_style=2) for l in L];u+=(max(x for x,_ in p)+.32)*h
    return U(out)
def star(u,z,r):   # вертушка MEGA: пять лепестков
    o=[]
    for k in range(5):e=np.pi/2+k*2*np.pi/5;P=lambda q,f:(u+r*q*math.cos(e+f),z+r*q*math.sin(e+f));o.append(Polygon([P(.12,0),P(.55,-.42),P(1,-.12),P(.72,.12)]))
    return U(o)
def bush(x,y,z,r,h):lathe(x,y,[(r*.75,z),(r,z+h*.3),(r*.7,z+h*.72),(0,z+h)],7)   # стриженый куст или туя
def glazed(p,z0,z1,step=2.,rows=1,w=.12,o=.2,m=GLASS):   # витраж по контуру: стекло m, стойки, ригели
    p=orient(p);glazing(p,z0,z1,m)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.4:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,w,0,o);f.rows([z0+(z1-z0)*k/rows-w/2 for k in range(1,rows)],w,0,o*.8)

def mat(m=AUTO):NOW[0]=m   # облицовка всего, что строится дальше, пока не названа другая; made() и стекло главнее
PETALS=(SIGN_R,SIGN_O,SIGN_O,None,SIGN_B)   # None — верхний лепесток: зелёный, если у дома есть второй цвет (ACCENT)
def logo(a,b,o0,o1,s=None,w=None,top=SIGN_B):   # знак MEGA: s=(u,z,r) — цветные лепестки вертушки, w=(u,z,h) — красная надпись
    if s:
        for g,m in zip(sorted(pp(star(*s)),key=lambda g:math.atan2(g.centroid.y-s[1],g.centroid.x-s[0])),PETALS):
            with made(m or top):pan(a,b,g,o0,o1)
    if w:
        with made(SIGN_R):pan(a,b,letters('MEGA',*w),o0,o1)
