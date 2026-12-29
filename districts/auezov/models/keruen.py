"""ТЦ «Керуен»: двухэтажный корпус с восточным орнаментом, решётчатый портал, бирюзовые колонны у входа, синий фонарь на кровле. OSM, снимок Esri 2025-10-23, фотографии; высота оценочная."""
import zonekit;zonekit.footprints('auezov-1')
from zonetools import *
p=orient(fp('w489628019').simplify(.4));C=mid(p);b=low(C,p);H=11.4
S,N=np.array([-4553.4,2453.6]),np.array([-4574.2,2521.9])     # фасад на улицу Момышулы, с юга на север
side(p,b,H);roof(p,H,.9,.45)
def star(f,L,u,z,r,o=.14,w=.16):   # восьмиконечная звезда в квадратной раме и лучи к углам
    P=lambda x,y:f.at((u+x)/L,z+y,o)
    for t in(0,math.pi/4):
        q=[(r*.62*math.cos(t+k*math.pi/2+math.pi/4),r*.62*math.sin(t+k*math.pi/2+math.pi/4)) for k in range(4)]
        for a,c in loop(q):beam(P(*a),P(*c),w)
    for a,c in loop([(-r,-r),(r,-r),(r,r),(-r,r)]):beam(P(*a),P(*c),w*1.3)
    for k in range(8):t=k*math.pi/4;R=r*(1.35 if k%2 else 1.);beam(P(r*.62*math.cos(t),r*.62*math.sin(t)),P(R*math.cos(t),R*math.sin(t)),w)
def lattice(P,W,z0,z1,s,w=.1):   # ажурная решётка: ромбы и прямая сетка
    m,n=max(1,round(W/s)),max(1,round((z1-z0)/s));u,v=W/m,(z1-z0)/n
    for i in range(m):
        for j in range(n):
            a,c,d,e=(i*u,z0+j*v),((i+1)*u,z0+j*v),((i+1)*u,z0+(j+1)*v),(i*u,z0+(j+1)*v);mm=((i+.5)*u,z0+j*v),((i+1)*u,z0+(j+.5)*v),((i+.5)*u,z0+(j+1)*v),(i*u,z0+(j+.5)*v)
            for g,h in loop(list(mm)):beam(P(*g),P(*h),w)
    for i in range(m+1):beam(P(i*u,z0),P(i*u,z1),w*(2.4 if i in(0,m) else 1))
    for j in range(n+1):beam(P(0,z0+j*v),P(W,z0+j*v),w*(2.4 if j in(0,n) else 1))
L=math.dist(S,N);f=Face(S,N,b,H);g0_=max(gz(*S),gz(*N))-gz(*C);z=g0_
f.box(0,1,z+4.3,z+4.7,0,.5);f.box(0,1,H-.35,H+.1,0,.35)
for u in np.arange(4.4,L-3,6.4):
    if 24<u<34 or 47<u<61:continue
    a,c=(u-2.8)/L,(u+2.8)/L;f.box(a,c,z+.15,z+4.1,.0,.08);[f.box((u+x-.06)/L,(u+x+.06)/L,z+.15,z+4.1,.08,.2) for x in(-2.7,-.9,.9,2.7)];f.box(a,c,z+3.1,z+3.2,.08,.2);f.box(a,c,z+3.3,z+4.25,.08,.45)
    k=int(u/6.4)
    if k%2:star(f,L,u,z+7.6,2.3)
    else:
        for x in(-1.7,1.7):
            f.box((u+x-.8)/L,(u+x+.8)/L,H-2.9,H-1.3,0,.08);lattice(lambda x_,z_,x=x:f.at((u+x-.75+x_)/L,z_,.16),1.5,H-2.85,H-1.35,.5,.06)
        f.box((u-2.4)/L,(u+2.4)/L,z+5.2,z+6.8,0,.3)
# портал: ажурный куб со скошенным верхом
c0,W=24.6,8.6;D=f.d;n=f.n;Q=lambda u,o:S+D*u+n*o
for u,o,d,e,w in((c0,3.6,D,None,W),(c0,0,n,None,3.6),(c0+W,0,n,None,3.6)):
    o0=Q(u,o);P=lambda x,z_,o0=o0,d=d:[*(o0+d*x),z_];lattice(P,w,z+4.6 if w==W else z+.1,14.6,1.2,.11)
for u in(c0,c0+1.9,c0+W-1.9):[lattice(lambda x,z_,u=u:[*(Q(u,3.6)+D*x),z_],1.9,z+.1,z+4.6,.95,.1) if u!=c0+1.9 else None]
for a,c in((0,W/2),(W/2,W)):
    ha,hc=(0,2.2) if a==0 else(2.2,0);beam([*Q(c0+a,3.6),14.6+ha],[*Q(c0+c,3.6),14.6+hc],.3);beam([*Q(c0+a,0),14.6+ha],[*Q(c0+c,0),14.6+hc],.3)
    for x in np.linspace(0,1,5)[1:-1]:beam([*Q(c0+a+(c-a)*x,3.6),14.6],[*Q(c0+a+(c-a)*x,3.6),14.6+ha+(hc-ha)*x],.11)
beam([*Q(c0+W/2,0),16.8],[*Q(c0+W/2,3.6),16.8],.25);f.box((c0+.3)/L,(c0+W-.3)/L,z+4.7,z+5,0,3.5);f.box((c0+2)/L,(c0+W-2)/L,z+.1,z+4.2,0,.15);[f.box((c0+x-.06)/L,(c0+x+.06)/L,z+.1,z+4.2,.15,.3) for x in np.linspace(2,W-2,5)]
# вход развлекательного центра: арка между колоннами
u0,u1=48.6,59.4
for u in(u0,(u0+u1)/2,u1):
    x,y=Q(u,.75);lathe(x,y,[(.95,b),(.95,z+.5),(.72,z+.7),(.72,z+5.4),(.92,z+5.6),(.92,z+6),(.72,z+6.2),(.72,H-.9),(.95,H-.6),(.95,H+.2),(.6,H+.5),(0,H+.6)],16,False)
f.box((u0+.8)/L,(u1-.8)/L,z+.15,z+4.6,0,.1);[f.box((x-.07)/L,(x+.07)/L,z+.15,z+4.6,.1,.25) for x in np.linspace(u0+1,u1-1,8)]
A=[((u0+u1)/2+3.4*math.cos(t),z+6.+3.8*math.sin(t)) for t in np.linspace(0,math.pi,15)];[beam(f.at(a[0]/L,a[1],.3),f.at(c[0]/L,c[1],.3),.55) for a,c in zip(A[:-1],A[1:])];f.box((u0+u1)/2/L-3.7/L,(u0+u1)/2/L+3.7/L,z+5.5,z+6.,0,.6)
for k in range(5):f.box((u0-1)/L,(u1+1)/L,b,z+.15-.15*k,2.+.35*k,2.35+.35*k) if z+.15-.15*k>b else None
# остальные грани: швы, редкие окна, задние ворота
for s,t in edges(p):
    if math.dist(s,S)<1 and math.dist(t,N)<1:continue
    G=Face(s,t,b,H);l=G.L;m=max(1,round(l/6));[G.box(k/m-.07/l,k/m+.07/l,b,H,0,.12) for k in range(1,m)];G.box(0,1,z+4.4,z+4.6,0,.15);G.box(0,1,H-.3,H+.1,0,.25)
    for k in range(m):
        if k%3==1:G.box((k+.2)/m,(k+.8)/m,z+.1,z+3.4,0,.12)
        elif k%3==2:G.box((k+.25)/m,(k+.75)/m,H-3.2,H-1.8,0,.1)
# кровля: синий двускатный фонарь и низкий пристроенный скат на западной стороне
def ridge(P4,z0,z1,z2):   # P4: торец A (2 точки), торец B (2 точки)
    a,c,d,e=[np.array(q) for q in P4];q=orient(Polygon(P4));side(q,z0,z1);m,n_=(a+c)/2,(d+e)/2
    for s,t in loop(ccw(q)):
        k=[m if min(math.dist(v,a),math.dist(v,c))<.01 else n_ for v in(s,t)]
        if np.allclose(k[0],k[1]):T([[(*s,z1),(*t,z1),(*k[0],z2)]])
        else:
            quad((*s,z1),(*t,z1),(*k[1],z2),(*k[0],z2));l=math.dist(s,t)
            for x in np.linspace(0,1,round(l/2.2)+1):beam([*(A2(s)*(1-x)+A2(t)*x),z1+.03],[*(k[0]*(1-x)+k[1]*x),z2+.03],.1)
    beam([*m,z2+.05],[*n_,z2+.05],.22)
ridge([(-4593.,2500.4),(-4585.4,2502.4),(-4574.2,2466.4),(-4581.8,2464.2)],H,H+1.1,H+2.6)
q=orient(Polygon([(-4602.4,2474.5),(-4592.6,2477.4),(-4584.2,2449.8),(-4590.6,2447.8)]).intersection(p.buffer(-.6)));c=ccw(q);e=[H+.3+1.7*(1 if (np.array(a)-c0_)@np.array([.96,.29])>0 else 0) for c0_ in[np.array(q.centroid.coords[0])] for a in c]
cap(c,e)
for i in range(len(c)):j=(i+1)%len(c);quad([*c[i],H],[*c[j],H],[*c[j],e[j]],[*c[i],e[i]])
for x,y in((-4600,2508),(-4581,2511),(-4570,2502),(-4603,2495),(-4570,2475),(-4567,2466)):hvac(x,y,2.4,4.6,2.,17,H)
done('w489628019','ТЦ «Керуен»',*C)
