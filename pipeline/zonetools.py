"""Приёмы моделей зданий поверх zonekit: местные оси, сетка окон, пояса, стекло, оболочки арен. У первых мест своя копия — districts/kits/<место>.py."""
import boot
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
def estate(id,name,ids,H,n,base=4.2,also=(),**kw):
    """жилой комплекс из секций одной высоты: общие стены убраны"""
    P=[fp(i) for i in ids];U=shapely.union_all([q.buffer(1.3,join_style=2) for q in P]).buffer(-1.3,join_style=2);C=mid(U);t=H-1.2
    for g in pp(U):
        g=orient(g.simplify(.6));b=low(C,g);side(g,b,.6);grid(g,.6,base,1,4.4,.8,.12,.4);grid(g,base,t,n-1,**kw);belt(g,base-.25,.45,.4);belt(g,t-.3,.5,.45);roof(g,t,1.1,.35)
    lifts(P,t);done(id,name,*C,also=[i for i in ids if i!=id]+list(also))
def limb(p,q,r0,r1,m=8):   # сужающаяся труба от p к q
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);s=np.cross(d,[0,1.,0] if abs(d[1])<.9 else[1.,0,0]);s/=np.linalg.norm(s);t=np.cross(d,s);a=np.linspace(0,2*np.pi,m+1);X=[s*np.cos(k)+t*np.sin(k) for k in a]
    for i in range(m):quad(p+X[i]*r0,p+X[i+1]*r0,q+X[i+1]*r1,q+X[i]*r1)
def arc3(A,M,B,n=18):   # точки дуги через три точки
    a,m,q=map(np.array,(A,M,B));D=2*np.linalg.det(np.c_[np.array([a,m,q]),np.ones(3)]);k=[v@v for v in(a,m,q)];o=np.array([k[0]*(m[1]-q[1])+k[1]*(q[1]-a[1])+k[2]*(a[1]-m[1]),k[0]*(q[0]-m[0])+k[1]*(a[0]-q[0])+k[2]*(m[0]-a[0])])/D;g=np.unwrap([math.atan2(*(v-o)[::-1]) for v in(a,m,q)]);R=np.hypot(*(a-o));return[tuple(o+R*np.array([math.cos(t),math.sin(t)])) for t in np.linspace(g[0],g[2],n)]
def slabz(g,F,v0,v1):   # плоская фигура (u,z), вытянутая вглубь от v0 до v1
    for p in pp(g):
        p=orient(p);m=lambda q,v:np.array([[F(x,v,z) for x,z in t] for t in q]);t=cut(p);T(m(t,v0));T(m(t,v1)[:,::-1])
        for r in[p.exterior,*p.interiors]:
            c=list(r.coords)
            for a,b in zip(c[:-1],c[1:]):quad(F(a[0],v0,a[1]),F(a[0],v1,a[1]),F(b[0],v1,b[1]),F(b[0],v0,b[1]))
HT={}
def heights(at):   # высоты домов листа или рамки
    from zoneinfo import Zone,buildings
    HT.update((i,(p.get('height') or 9.,p.get('levels'))) for i,_,p in buildings(Zone(at).box if isinstance(at,str) else at,60))
def towers(id,name,ids,rnd=False,top=None,H=None,tol=.6,also=(),**kw):
    """несколько башен одной моделью, у каждой своя высота из данных; rnd — ступенчатый круглый план сглажен, top — 'ring' или 'pyr'"""
    kw={'bay':3.4,'pier':1.,**kw};Q=[orient(fp(i).convex_hull.simplify(1.1) if rnd else fp(i).simplify(tol)) for i in ids];C=mid(shapely.union_all(Q));zc=gz(*C)
    for i,g in zip(ids,Q):
        h,n=HT[i];n=int(n or round((h-4.4)/3.05)+1);h=H or(min(h,n*3.35+2) if HT[i][1] else h);c=g.representative_point();z=gz(c.x,c.y)-zc;t=z+h-1.2;side(g,low(C,g),z+.6);grid(g,z+.6,z+4.4,1,4.4,.8,.12,.4);grid(g,z+4.4,t,n-1,**kw);belt(g,z+4.1,.45,.4);belt(g,t-.3,.5,.45);roof(g,t,1.1,.35);r=math.sqrt(g.area/math.pi)
        if top=='ring':lathe(c.x,c.y,[(r*.5,t),(r*.5,t+4.6),(r*.62,t+4.6),(r*.62,t+5.3),(r*.4,t+5.3),(r*.4,t+.6),(0,t+.6)],22,False)
        elif top=='pyr':
            q=rect(c.x,c.y,r*1.05,r*1.05,5);ext(q,t,t+2.6);w=q.buffer(.7,join_style=2);flat(w,t+2.6,False);e=ccw(w.exterior.coords[:-1]);T([[(*a,t+2.6),(*b,t+2.6),(c.x,c.y,t+7.)] for a,b in loop(e)])
        else:lifts([g],t)
    done(id,name,*C,also=[i for i in ids if i!=id]+list(also))
def panels(p,C,H,step=6.,seams=3.,base=4.2,win=.35,seed=1,o=.18):
    """торговый корпус: глухие панели со швами, витрины и входы понизу"""
    p=orient(p);b=low(C,p);r=np.random.default_rng(seed);side(p,b,H);roof(p,H,1.,.5)
    for a,q in edges(p):
        L=math.dist(a,q)
        if L<6:continue
        f=Face(a,q,b,H);m=max(1,round(L/step));[f.box(k/m-.06/L,k/m+.06/L,b,H,0,.1) for k in range(1,m)];f.rows(np.arange(base+seams,H-.8,seams),.12,0,.1);f.box(0,1,base-.35,base+.1,0,.6)
        for k in range(m):
            if r.random()<win:
                with made(PANE):f.box((k+.08)/m,(k+.92)/m,.3,base-.6,0,.12)
                [f.box((k+j)/m-.05/L,(k+j)/m+.05/L,.3,base-.6,.12,.25) for j in(.36,.64)]
            elif r.random()<.35:f.box((k+.1)/m,(k+.9)/m,base+1.,min(H-1.2,base+1+seams*1.6),0,o)
    return b
def vents(p,H,n,seed=2,a=5):
    r=np.random.default_rng(seed);q=p.buffer(-6);x0,y0,x1,y1=p.bounds;k=0
    for _ in range(300):
        c=Point(r.uniform(x0,x1),r.uniform(y0,y1))
        if q.contains(c):hvac(c.x,c.y,2.6,6,2.1,a,H);k+=1
        if k>=n:break
def polar(p,n=72):   # звёздный контур → n радиусов от центра по равным углам
    C=np.array(p.centroid.coords[0]);R=[]
    for t in np.linspace(0,2*np.pi,n,endpoint=False):
        q=p.exterior.intersection(LineString([C,C+400*np.array([np.cos(t),np.sin(t)])]));q=[g for g in getattr(q,'geoms',[q])];R.append(max(np.hypot(*(np.array(g.coords[0])-C)) for g in q))
    return C,np.array(R)
def shell(p,prof,n=72,lift=None):
    """оболочка арены: prof — [(доля радиуса, высота)] снизу вверх; lift(угол) добавляет волну к высоте"""
    C,R=polar(p,n);A=np.linspace(0,2*np.pi,n,endpoint=False);w=np.array([lift(t) if lift else 0. for t in A]);top=max(z for _,z in prof)
    Q=[[(C[0]+R[k]*r*np.cos(A[k]),C[1]+R[k]*r*np.sin(A[k]),z+w[k]*max(0,z)/top) for k in range(n)] for r,z in prof]
    for a,b in zip(Q[:-1],Q[1:]):
        for k in range(n):
            j=(k+1)%n;quad(a[k],a[j],b[j],b[k])
    return C,R,A,Q
def swoosh(p,z,amp,ph,h=1.1,o=1.0,r=1.02,n=96,k=2,a0=0,a1=2*np.pi):   # лента, волной обегающая фасад
    C,R=polar(p,n);A=np.linspace(0,2*np.pi,n,endpoint=False);P=lambda t,d,dz:(lambda q:(C[0]+q*np.cos(t),C[1]+q*np.sin(t),z+amp*np.sin(k*t+ph)+dz))(np.interp(t%(2*np.pi),np.r_[A,2*np.pi],np.r_[R,R[0]])*r+d)
    U=np.linspace(a0,a1,n+1)
    for s,t in zip(U[:-1],U[1:]):quad(P(s,o,0),P(t,o,0),P(t,o,h),P(s,o,h));quad(P(s,0,h),P(s,o,h),P(t,o,h),P(t,0,h));quad(P(s,o,0),P(s,0,0),P(t,0,0),P(t,o,0))
def cupola(x,y,z,r,h,drum,n=16,cross=2.2):   # барабан с узкими окнами, луковичная глава, крест
    for k in range(n//2):
        a0,a1=[2*np.pi*(k+q)/(n//2) for q in(0,1)];a,b=[(x+r*np.cos(t),y+r*np.sin(t)) for t in(a0,a1)];L=math.dist(a,b);wall(a,b,z,z+drum,[arch(L/2,z+drum*.2,L*.36,drum*.6,.15)] if L>.9 else [],.2)
    lathe(x,y,[(r*1.02,z+drum-.2),(r*1.14,z+drum),(r*1.14,z+drum+.25),(r*1.02,z+drum+.3),(r*1.12,z+drum+h*.22),(r*1.0,z+drum+h*.42),(r*.6,z+drum+h*.66),(r*.2,z+drum+h*.84),(.1,z+drum+h)],20)
    t=z+drum+h;beam([x,y,t-.2],[x,y,t+cross],.12);beam([x,y-cross*.26,t+cross*.62],[x,y+cross*.26,t+cross*.62],.12)
