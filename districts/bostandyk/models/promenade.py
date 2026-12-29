"""Promenade: пять волнистых кровель уступами, стеклянные стены, выпуклый наклонный витраж у входа, терраса с изогнутым краем с юга.
OSM, снимок Esri 2025-10-23 (терраса на нём ещё строится), фотографии; высоты оценочные."""
import zonekit;zonekit.footprints('abay')
from zonetools import *
p=orient(fp('w1458064098').simplify(.4));C=mid(p);b=low(C,p);F=Fr((2654.4,4258.6),6.53)      # u на восток, v на север
c=np.array(ccw(p))-F.C;R=np.c_[c@F.d,c@F.n];U1=R[:,0].max()+1.;zg=max(gz(*q) for q in ccw(p))-gz(*C)
S=sorted({round(float(v),1) for v in R[:,1]});V=[S[0]]
for v in S[1:]:
    if v-V[-1]>4:V.append(v)
    else:V[-1]=max(V[-1],v) if V[-1]>S[0]+4 else V[-1]
V=[-1.2]+V[1:-1]+[V[-1]+1.6];N=len(V)-1
def left(v):   # западный край полосы
    g=LineString([F(-5,v),F(95,v)]).intersection(p);return min((np.array(q)-F.C)@F.d for h in getattr(g,'geoms',[g]) for q in h.coords)
UL=[left((V[k]+V[k+1])/2)-1.5 for k in range(N)]
def top(k,u,v):   # общая дуга + зуб: северный край полосы выше, к востоку зуб сходит на нет
    t=(v-V[k])/(V[k+1]-V[k]);q=max(0,1-(u-UL[k])/36)**1.3;e=u/U1;return zg+7.4+2.1*math.sin(math.pi*min(1,.12+e*.86))+2.3*q*(t**1.4)-.4*q+(v/V[-1])**2*1.5
Z=.45
for k in range(N):
    us=np.linspace(UL[k],U1,34);vs=np.linspace(V[k],V[k+1],8);G=lambda i,j,d=0,us=us,vs=vs,k=k:F(us[i],vs[j],top(k,us[i],vs[j])-d)
    for i in range(33):
        for j in range(7):quad(G(i,j),G(i+1,j),G(i+1,j+1),G(i,j+1));quad(G(i,j,Z),G(i,j+1,Z),G(i+1,j+1,Z),G(i+1,j,Z))
        quad(G(i,0,Z),G(i+1,0,Z),G(i+1,0),G(i,0));quad(G(i+1,7,Z),G(i,7,Z),G(i,7),G(i+1,7))
        if k<N-1:      # остекление под зубом
            a,d=us[i],us[i+1]
            if a>=UL[k+1]:
                ha,hd=top(k+1,a,V[k+1])-Z,top(k+1,d,V[k+1])-Z;ga,gd=top(k,a,V[k+1])-Z,top(k,d,V[k+1])-Z
                if ga-ha>.05:quad(F(d,V[k+1]-.3,hd),F(a,V[k+1]-.3,ha),F(a,V[k+1]-.3,ga),F(d,V[k+1]-.3,gd))
    for j in range(7):quad(G(0,j+1,Z),G(0,j,Z),G(0,j),G(0,j+1));quad(G(33,j,Z),G(33,j+1,Z),G(33,j+1),G(33,j))
    [beam(G(i,j-1),G(i,j),.12) for i in range(3,33,5) for j in range(1,8)]
def ht(x,y):
    u,v=(np.array((x,y))-F.C)@F.d,(np.array((x,y))-F.C)@F.n;k=min(range(N),key=lambda i:0 if V[i]-.01<=v<=V[i+1]+.01 else min(abs(v-V[i]),abs(v-V[i+1])));return top(k,max(u,UL[k]),min(max(v,V[k]),V[k+1]))-Z
for s,t in edges(p):   # стеклянные стены до кровли
    L=math.dist(s,t);m=max(1,round(L/2.6));s,t=A2(s),A2(t);d=(t-s)/L;n=np.array([d[1],-d[0]]);P=[s+d*L*i/m-n*.12 for i in range(m+1)]
    for a,q in zip(P[:-1],P[1:]):quad([*a,b],[*q,b],[*q,ht(*q)+.05],[*a,ht(*a)+.05])
    for i,a in enumerate(P):beam([*(a+n*.1),b],[*(a+n*.1),ht(*a)],.3 if i%3==0 else .14)
    for z in(zg+.2,zg+3.6,zg+5.2,zg+6.8):beam([*(s+n*.02),z],[*(t+n*.02),z],.32 if z==zg+3.6 else .12)
def bulge(a,q,o0,o1,z0,n=16):   # витраж, выпуклый в плане и наклонённый наружу
    a,q=A2(a),A2(q);L=math.dist(a,q);d=(q-a)/L;m=np.array([d[1],-d[0]]);w=lambda i:math.sin(math.pi*i/n);P=lambda i,h:[*(a+d*L*i/n+m*w(i)*(o0+(o1-o0)*h)),0];zt=[ht(*(a+d*L*i/n-m*.5)) for i in range(n+1)]
    X=lambda i,h:(lambda r:[r[0],r[1],z0+(zt[i]-z0)*h])(P(i,h))
    for i in range(n):
        quad(X(i,0),X(i+1,0),X(i+1,1),X(i,1));quad([*(a+d*L*i/n),z0],[*(a+d*L*(i+1)/n),z0],X(i+1,0),X(i,0)) if 0 else quad(X(i,0),[*(a+d*L*i/n-m*.1),z0],[*(a+d*L*(i+1)/n-m*.1),z0],X(i+1,0));quad(X(i,1),X(i+1,1),[*(a+d*L*(i+1)/n-m*.1),zt[i+1]],[*(a+d*L*i/n-m*.1),zt[i]])
        for h in(0,.25,.5,.75,1):beam(X(i,h),X(i+1,h),.36 if h in(0,1) else .12)
    for i in range(0,n+1):beam(X(i,0),X(i,1),.13)
    for i in range(2,n-1,3):x=P(i,0);beam([x[0],x[1],b],[x[0],x[1],z0],.35)
e=[(s,t) for s,t in edges(p)];nr=max((x for x in e if x[1][0]<x[0][0] and math.dist(*x)>30),key=lambda x:x[0][1]);s,t=A2(nr[0]),A2(nr[1]);d=(t-s)/math.dist(s,t);bulge(s+d*3,s+d*27,1.,2.6,zg+3.6)
ea=max(e,key=lambda x:(x[0][0]+x[1][0])/2);s,t=A2(ea[0]),A2(ea[1]);d=(t-s)/math.dist(s,t);L=math.dist(s,t);bulge(s+d*(L-22),s+d*(L-3),.8,2.2,zg+3.6)
# южная терраса
M=lambda x,y:(2640+x*.12,4345-y*.12)
q=orient(Polygon([M(*a) for a in[(125,715),(145,800),(214,802),(217,772),(236,746),(266,733),(296,737),(325,758),(350,788),(390,800),(430,784),(462,766),(600,766),(660,750),(742,662),(742,650)]]).buffer(.01).difference(p.buffer(.05)));q=max(pp(q),key=lambda g:g.area)
zt=zg+4.3;i=orient(q.buffer(-1.4));glass(i,b,zt-.45,2.2,3.,.15);ext(q,zt-.45,zt,True);O=q.exterior
free=[O.interpolate(x) for x in np.arange(0,O.length,1.1)];run=[]
for a in free+free[:1]:
    if p.distance(a)>1.2:run.append((a.x,a.y))
    else:
        if len(run)>2:rail(run,zt,1.1,1.5)
        run=[]
if len(run)>2:rail(run,zt,1.1,1.5)
for x in np.arange(0,O.length,5.):
    a=O.interpolate(x)
    if p.distance(a)>1.5:w=q.buffer(-.6).exterior;a=w.interpolate(w.project(a));lathe(a.x,a.y,[(.3,b),(.3,zt-.45)],10,False)
done('w1458064098','Promenade',*C)
