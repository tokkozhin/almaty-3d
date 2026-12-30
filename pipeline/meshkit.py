"""Инструменты для детальных моделей: стены с проёмами, рёбра, балки, тела вращения, запись в web/public/detail.
Координаты: метры от центра карты, z — от уровня земли у середины здания."""
import boot
from common import *;import mapbox_earcut as ec,shapely,gzip,struct;from shapely import affinity;from shapely.geometry.polygon import orient
F=json.load(open('data/big/lmfoot.json'));OUT=[]   # OUT меняется на месте: на него ссылаются все модули
# из чего сделана деталь: модель задаёт материал, цвет ему даёт режим карты (web/src/looks.js, facade.js). 0 — сам: вверх смотрит крыша, остальное стена
AUTO,GLASS,PANE,METAL,STONE,ACCENT=range(6)   # витраж; окно в стене; рамы, стойки, агрегаты; камень и тёмный цоколь; второй цвет фасада
# облицовка со своим цветом (web/src/looks.js: SKIN): белые панели, светлый металл, золотая сетка, дерево, чёрный, травертин, бетон, графит
WHITE,SILVER,GOLD,TIMBER,BLACK,TRAVERTINE=range(6,12);CLEAR,TEAL,SHOP=12,13,14   # стекло: светлое зеркальное, тёмно-бирюзовое, витрина с вечерним светом
CONCRETE,GRAPHITE=15,16;SIGN_W,SIGN_O,SIGN_B,SIGN_R,LIGHT=range(17,22)   # вывески и световые линии: вечером светятся
TERRACOTTA,PLASTER=22,23   # рыжая керамика и небелая штукатурка панельных домов. Номер 23 последний: больше не помещается в запись (looks.js: fract(fid))
KIND=[];NOW=[AUTO]   # материал каждого куска OUT и действующий сейчас
class made:
    """with made(GLASS): … — всё, что построено внутри, из этого материала"""
    def __init__(s,m):s.m=m
    def __enter__(s):NOW.append(s.m)
    def __exit__(s,*_):NOW.pop()
def T(P,N=None):
    P=np.asarray(P,float).reshape(-1,3,3)
    if len(P)==0:return
    if N is None:
        n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);k=l>1e-8;P=P[k];N=np.repeat((n[k]/l[k,None])[:,None],3,1)
    OUT.append(np.concatenate([P,np.asarray(N).reshape(-1,3,3)],2));KIND.append(np.full(len(P),NOW[-1],'u1'))
def pp(g):return [p for p in(g.geoms if hasattr(g,'geoms') else[g]) if p.geom_type=='Polygon' and p.area>1e-4]
def cut(p):
    p=orient(p);r=[np.array(q.coords)[:-1,:2] for q in[p.exterior,*p.interiors]];v=np.vstack(r);i=ec.triangulate_float64(v,np.cumsum([len(q) for q in r]).astype(np.uint32)).reshape(-1,3);a=v[i];s=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]) if 0 else (a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0]);a[s<0]=a[s<0][:,::-1];return a
def flat(g,z,up=True):
    for p in pp(g):a=cut(p);T(np.dstack([a if up else a[:,::-1],np.full(a.shape[:2],float(z))]))
def quad(a,b,c,d):T([[a,b,c],[a,c,d]])
def side(g,z0,z1):
    for p in pp(g):
        p=orient(p)
        for r in[p.exterior,*p.interiors]:
            c=np.array(r.coords)[:,:2]
            for a,b in zip(c[:-1],c[1:]):quad([*a,z0],[*b,z0],[*b,z1],[*a,z1])
def glazing(g,z0,z1,m=PANE):   # стекло: стенка за проёмами или сплошной витраж
    with made(m):side(g,z0,z1)
def ext(g,z0,z1,bottom=False):
    side(g,z0,z1);flat(g,z1)
    if bottom:flat(g,z0,False)
def poly(*c):return Polygon(c)
def rect(cx,cy,w,l,a=0):return affinity.rotate(box(cx-w/2,cy-l/2,cx+w/2,cy+l/2),a,origin=(cx,cy))
def frame3(a,b):a,b=np.array(a[:2],float),np.array(b[:2],float);L=np.hypot(*(b-a));d=(b-a)/L;return a,d,np.array([d[1],-d[0]]),L
def wall(a,b,z0,z1,holes=(),depth=.5,back=True):
    """стена от a к b (наружу — справа от направления), проёмы — многоугольники в (u,z), настоящие откосы"""
    a,d,n,L=frame3(a,b);W=box(0,z0,L,z1);Hs=[h.intersection(W) for h in holes];Hs=[h for h in Hs if not h.is_empty];g=W.difference(shapely.union_all(Hs)) if Hs else W
    m=lambda q,o=0.:np.dstack([a[0]+d[0]*q[...,0]-n[0]*o,a[1]+d[1]*q[...,0]-n[1]*o,q[...,1]])
    for p in pp(g):T(m(cut(p)))
    for h in(pp(shapely.union_all(Hs)) if Hs else []):
        if back:
            with made(PANE):T(m(cut(h),depth))
        c=np.array(orient(h).exterior.coords)   # против часовой в (u,z): откосы смотрят в проём, подоконник вверх
        for p,q in zip(c[:-1],c[1:]):P=lambda s,o:[a[0]+d[0]*s[0]-n[0]*o,a[1]+d[1]*s[0]-n[1]*o,s[1]];quad(P(p,0),P(q,0),P(q,depth),P(p,depth))
def bar(a,b,u,z0,z1,w=.2,o=.3,u1=None):
    """вертикальное или горизонтальное ребро на стене a-b"""
    a,d,n,L=frame3(a,b);u0,u1=(u-w/2,u+w/2) if u1 is None else(u,u1);p=[a+d*u0,a+d*u1,a+d*u1+n*o,a+d*u0+n*o];ext(poly(*p) if orient(poly(*p)).area else poly(*p),z0,z1,True)
def beam(p,q,w,h=None):
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);s=np.cross(d,[0,0,1.] if abs(d[2])<.95 else[1.,0,0]);s/=np.linalg.norm(s);t=np.cross(s,d);h=h or w;C=[-s*w/2-t*h/2,s*w/2-t*h/2,s*w/2+t*h/2,-s*w/2+t*h/2]
    for i in range(4):quad(p+C[i],p+C[(i+1)%4],q+C[(i+1)%4],q+C[i]) if 0 else T([[p+C[i],q+C[(i+1)%4],p+C[(i+1)%4]],[p+C[i],q+C[i],q+C[(i+1)%4]]])
    T([[p+C[0],p+C[1],p+C[2]],[p+C[0],p+C[2],p+C[3]],[q+C[0],q+C[2],q+C[1]],[q+C[0],q+C[3],q+C[2]]])
def lathe(cx,cy,prof,n=32,smooth=True,rot=0.,a0=0.,a1=2*np.pi):
    """тело вращения по профилю [(r,z),...] снизу вверх"""
    p=np.array(prof,float);t=np.linspace(a0,a1,n+1)+rot;c,s=np.cos(t),np.sin(t);dz=np.gradient(p[:,1]);dr=np.gradient(p[:,0])
    for i in range(len(p)-1):
        (r0,z0),(r1,z1)=p[i],p[i+1];A=np.c_[cx+r0*c,cy+r0*s,np.full(n+1,z0)];B=np.c_[cx+r1*c,cy+r1*s,np.full(n+1,z1)];P=np.stack([A[:-1],A[1:],B[1:],A[:-1],B[1:],B[:-1]],1).reshape(-1,3,3)
        if smooth:
            e=np.array([z1-z0,-(r1-r0)]);e/=np.linalg.norm(e)+1e-9;nr=np.c_[e[0]*c,e[0]*s,np.full(n+1,e[1])];N=np.stack([nr[:-1],nr[1:],nr[1:],nr[:-1],nr[1:],nr[:-1]],1).reshape(-1,3,3);T(P,N)
        else:T(P)
def dome(r,h,z,k=.55,n=14,bulge=1.03):
    """профиль стрельчатого купола"""
    o=[]
    for i in range(n+1):
        t=i/n;a=t*np.pi/2;rr=r*np.cos(a)**.82*(1+(bulge-1)*np.sin(np.pi*min(1,t*2.2))) if t<1 else 0;zz=z+h*(np.sin(a)*(1-k*.25)+k*.25*t**2.2);o.append((max(rr,0),zz))
    return o
def arch(u,z,w,h,point=.25,n=10):
    """стрельчатый или круглый проём: ось u, низ z, ширина w, полная высота h"""
    r=w/2;s=z+h-r*(1+point);p=[(u-r,z),(u+r,z),(u+r,s)]
    for i in range(1,n):a=i/n*np.pi/2;p.append((u+r*np.cos(a),s+r*(1+point)*np.sin(a)))
    p.append((u,z+h))
    for i in range(n-1,0,-1):a=i/n*np.pi/2;p.append((u-r*np.cos(a),s+r*(1+point)*np.sin(a)))
    return Polygon(p+[(u-r,s)])
def finial(x,y,z,s=1.):lathe(x,y,[(.12*s,z),(.12*s,z+.5*s),(.42*s,z+.9*s),(.12*s,z+1.3*s),(.28*s,z+1.6*s),(.08*s,z+1.9*s),(.05*s,z+3*s),(0,z+3.1*s)],10)
RES=[]
def done(i,name,cx,cy,**more):
    A=np.concatenate(OUT).reshape(-1,6);K=np.concatenate(KIND);assert len(K)*3==len(A),name;A=np.c_[A,np.repeat(K,3)];A[:,0]-=cx;A[:,1]-=cy;RES.append((i,name,cx,cy,A,more));print(name,len(A)//3,'треуг., высота',A[:,2].max().round(1));OUT.clear();KIND.clear()
def curtain(pl,z0,z1,fl=4.2,mu=1.6,fin=.28,skip=None,band=None):
    pl=orient(pl);c=np.array(pl.exterior.coords);glazing(pl,z0,z1,GLASS);nf=int(round((z1-z0)/fl));st=(z1-z0)/nf
    for a,b in zip(c[:-1],c[1:]):
        a_,d,n,L=frame3(a,b)
        if L<1:continue
        for k in range(1,int(round(L/mu))):
            u=k*L/round(L/mu);q=a_+d*u;w=.13 if k%3 else .2;o=fin if k%3 else fin*1.7;Q=[q-d*w/2,q-d*w/2+n*o,q+d*w/2+n*o,q+d*w/2]
            for e,g in zip(Q[:-1],Q[1:]):quad([*e,z0],[*g,z0],[*g,z1],[*e,z1]) if 0 else T([[[*e,z0],[*g,z1],[*g,z0]],[[*e,z0],[*e,z1],[*g,z1]]]) if 0 else T([[[*g,z0],[*e,z0],[*e,z1]],[[*g,z0],[*e,z1],[*g,z1]]][::1]) if 0 else quad([*e,z0],[*g,z0],[*g,z1],[*e,z1]) if np.cross(np.r_[g-e,0],[0,0,1.])@np.r_[(e+g)/2-q,0]>0 else quad([*g,z0],[*e,z0],[*e,z1],[*g,z1])
    for k in range(nf+1):
        zz=z0+k*st
        if band and band[0]<zz<band[1]:continue
        r=pl.buffer(.16,join_style=2);side(r,zz-.28,zz+.28);flat(r.difference(pl.buffer(-.05)),zz+.28);flat(r.difference(pl.buffer(-.05)),zz-.28,False)
def loft(p0,p1,z0,z1):
    for i in range(len(p0)):j=(i+1)%len(p0);quad([*p0[i],z0],[*p0[j],z0],[*p1[j],z1],[*p1[i],z1])
def build(f):   # один исходник в отдельном процессе
    import runpy,io,contextlib
    RES.clear()
    with contextlib.redirect_stdout(io.StringIO()):runpy.run_path(f)
    return list(RES)
def far_copies():
    """simplified copies for a distant view, only for models whose file changed (web/far.mjs)"""
    import subprocess
    subprocess.run(['node','web/far.mjs'],check=True)
def write(folder='web/public/detail',index='index.json',fresh=False):
    """каждый объект — свой файл; в общем списке строка обновляется по id, остальные не трогаются"""
    import os
    os.makedirs(folder,exist_ok=True);p=f'{folder}/{index}';items=json.load(open(p))['items'] if os.path.exists(p) and not fresh else []
    for i,name,cx,cy,A,more in RES:
        for k in(150.,100.,80.,60.):
            q=np.c_[np.round(A[:,:3]*k),np.round(A[:,3:6]*120),A[:,6]].astype(int)
            if abs(q[:,:3]).max()<=32767:break
        u,inv=np.unique(q,axis=0,return_inverse=True);inv=inv.ravel();_,f=np.unique(inv,return_index=True);o=np.argsort(f);rk=np.empty_like(o);rk[o]=np.arange(len(o));u=u[o];ix=rk[inv];buf=bytearray(struct.pack('<fII',-k,len(u),len(ix))+u[:,:3].T.astype('<i2').tobytes()+u[:,3:6].T.astype('i1').tobytes()+u[:,6].astype('u1').tobytes())   # минус у шага — в файле есть материалы вершин
        while len(buf)%4:buf.append(0)
        buf+=np.diff(ix,prepend=0).astype('<i4').tobytes();g=gzip.compress(bytes(buf),9,mtime=0);open(f'{folder}/{i}.gzbin','wb').write(g)
        row=dict(id=i,name=name,x=float(cx),y=float(cy),h=round(float(A[:,2].max()),1),tris=len(ix)//3,kb=round(len(g)/1024),**more);at=next((n for n,a in enumerate(items) if a['id']==i),None)
        if at is None:items.append(row)
        else:items[at]=row
    json.dump(dict(v=1,items=items),open(p,'w'),ensure_ascii=False,indent=1);print('детализация:',len(items),'объектов, КБ',sum(a['kb'] for a in items))
