"""Собор Рождества Христова (храм Христа Спасителя): белый куб с ярусами закомар, высокий барабан, апсида. По фотографиям."""
import zonekit;zonekit.footprints('alatau-17')
from zonetools import *
p0=fp('w231104375');C=mid(p0);b=low(C,p0);F=Fr(C,-2.7);side(p0,b,7.2);roof(p0,7.2,.5,.4);belt(p0,6.6,.4,.3);belt(p0,.4,.3,.25)
for s,t in edges(orient(p0)):
    L=math.dist(s,t);m=int(L/4)
    if L>5:f=Face(s,t,0,7);[f.box((k+.5)/m-.55/L,(k+.5)/m+.55/L,2.2,5.2,-.02,.14) for k in range(m)]
c=(3.,0.)
def tier(w,z0,z1,n,o=0.):      # куб с рядом полукруглых закомар
    q=orient(F.box(c[0]-w,c[0]+w,c[1]-w,c[1]+w));side(q,z0,z1);st=2*w/n;r=st/2
    for v0,ax in((-w,0),(w,0),(-w,1),(w,1)):
        for k in range(n):
            u=-w+(k+.5)*st;A=[(u+r*math.cos(t),z1+r*math.sin(t)) for t in np.linspace(0,np.pi,13)];s=1 if v0>0 else -1
            P=lambda x,z,d:F(c[0]+x,c[1]+v0-s*d,z) if ax==0 else F(c[0]+v0-s*d,c[1]+x,z)
            for a,e in zip(A[:-1],A[1:]):
                g=[P(a[0],a[1],0),P(e[0],e[1],0),P(e[0],e[1],w*.6),P(a[0],a[1],w*.6)];quad(*g);quad(*g[::-1])
                for d in(0,):t3=[P(u,z1,d),P(a[0],a[1],d),P(e[0],e[1],d)];T([t3]);T([t3[::-1]])
    flat(q,z1)
    for s,t in edges(q):
        f=Face(s,t,z0,z1);[f.box(k/n-.35/f.L,k/n+.35/f.L,z0,z1,0,.3) if 0<k<n else 0 for k in range(n+1)];[f.box((k+.5)/n-.5/f.L,(k+.5)/n+.5/f.L,z0+(z1-z0)*.3,z0+(z1-z0)*.8,-.02,.12) for k in range(n)]
tier(9.4,7.2,14.5,3);tier(6.9,14.5,18.6,2);tier(5.,18.6,21.2,1);x,y=F(*c);cupola(x,y,22.,3.7,6.4,6.6,24,2.6)
for u,v,r in((-14.5,6.,2.4),(-14.5,-5.,2.4)):x,y=F(u,v);ext(Point(x,y).buffer(r,quad_segs=5),7.2,11.5);cupola(x,y,11.5,r*.62,2.8,2.6,12,1.4)
done('w231104375','Собор Рождества Христова',*C)
