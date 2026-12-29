"""«Халык Арена»: два белых купола, большой и малый, и седловидная перемычка между ними; понизу стекло, на крышах продолговатые фонари и надпись.
Контуры — OSM, раскладка кровли — снимок Esri, вид — съёмка с дрона (ролик 4K, 0:06, 1:21 и 1:36)."""
import zonekit;zonekit.footprints('medeu-r-7')
from zonetools import *
from zone_signs import sign
P=fp('w1148834056');Q=fp('p88');N=fp('p89');C=mid(P);A0=np.array(mid(P));B0=np.array(mid(Q));ax=(B0-A0)/np.hypot(*(B0-A0));ay=np.array([-ax[1],ax[0]])
def dome_(p,H,seed):
    b=low(C,p);glass(orient(p.buffer(-5).simplify(.8)),b,6.5,2.4,3.2,.2);k=H/24.;f=lambda t:1.8*k*math.sin(2*t+.8)
    prof=[(.86,5.4),(.95,5.),(1.,7.4),(1.012,10.4),(.985,13.6*k),(.92,16.6*k),(.8,19.4*k),(.62,21.6*k),(.4,23.*k),(.2,23.7*k),(0,24.*k)]
    with made(WHITE):c,R,A,S=shell(p,prof,96,f)
    with made(BLACK):   # тёмный шов по краю кровли
        z=lambda t:16.6*k+f(t)*16.6/24.;r=lambda t:np.interp(t%(2*np.pi),np.r_[A,2*np.pi],np.r_[R,R[0]])*.92;T_=np.linspace(0,2*np.pi,97);[beam([c[0]+r(s)*np.cos(s),c[1]+r(s)*np.sin(s),z(s)+.03],[c[0]+r(t)*np.cos(t),c[1]+r(t)*np.sin(t),z(t)+.03],.22) for s,t in zip(T_[:-1],T_[1:])]
    with made(SILVER):   # тонкие швы панелей
        for q in range(0,96,4):
            for a,b_ in zip(S[4:-2],S[5:-1]):beam(a[q],b_[q],.07)
    return c,R,A,S
def lens(c,u,l,w,z,dz):   # продолговатый фонарь на макушке: приподнятая линза с тёмной щелью по краю
    t=np.linspace(0,2*np.pi,41)[:-1];v=np.array([-u[1],u[0]]);pt=lambda k,q,h:[*(c+u*l*np.cos(k)*q+v*w*np.sin(k)*abs(np.sin(k))**.35*q),h]
    for m,q0,q1,h0,h1 in((BLACK,1.,1.,z-1.6,z+.35),(WHITE,1.,.7,z+.35,z+dz*.8),(WHITE,.7,.0,z+dz*.8,z+dz)):
        with made(m):[quad(pt(a,q0,h0),pt(b,q0,h0),pt(b,q1,h1),pt(a,q1,h1)) for a,b in zip(t,np.roll(t,-1))]
c,R,A,S=dome_(P,24.,1);lens(c,ax,21.,8.5,23.4,1.3)
c2,R2,A2_,S2=dome_(Q,20.5,2);lens(c2,ax,14.,5.,20.,1.1)
at=lambda u,z,o:[*(c-ay*1.*(z)+ax*u),24.62+o]   # надпись лежит на фонаре большого купола
sign(at,'HALYK',0,.35,3.1,'bold',ACCENT,.12,.12,center=True);sign(at,'ARENA',0,-3.6,3.1,'bold',ACCENT,.12,.12,center=True)
# перемычка: седло между куполами
n=20;m=14;D=np.hypot(*(B0-A0));sec=[]
for i in range(n+1):
    q=A0+ax*(D*(.30+.46*i/n));l=shapely.union_all([P,Q,N]).buffer(.3).intersection(LineString([q-ay*70,q+ay*70]));l=max(getattr(l,'geoms',[l]),key=lambda g:g.length);v=sorted((np.array(e)-q)@ay for e in(l.coords[0],l.coords[-1]));sec.append((q,v[0]+.5,v[1]-.5))
def X(i,j):
    q,v0,v1=sec[i];t=j/m;s=2*t-1;return[*(q+ay*(v0+(v1-v0)*t)),6.4+6.6*(1-abs(s)**2.6)-1.4*math.sin(math.pi*i/n)*(1-s*s)]
with made(WHITE):
    for i in range(n):
        for j in range(m):quad(X(i,j),X(i+1,j),X(i+1,j+1),X(i,j+1)) if np.cross(np.subtract(X(i+1,j),X(i,j)),np.subtract(X(i,j+1),X(i,j)))[2]>0 else quad(X(i,j),X(i,j+1),X(i+1,j+1),X(i+1,j))
g=orient(max(pp(N.buffer(-3.)),key=lambda q:q.area).simplify(.6));glass(g,low(C,N),7.4,2.4,3.2,.2)
for t in(-1.2,2.2):   # козырьки входов
    r=np.interp(t%(2*np.pi),A,R);F=Fr((C[0]+r*np.cos(t),C[1]+r*np.sin(t)),math.degrees(t)-90);ext(F.box(-12,12,-8,6),6.2,7.2,True);[ext(Point(*F(u,4.6)).buffer(.4,quad_segs=3),low(C,P),6.2) for u in(-10,-3,3,10)]
done('w1148834056','Халык Арена',*C,also=['p88','p89'])
