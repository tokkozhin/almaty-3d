"""Собирает сцену: OSM + Copernicus DEM + измерения по снимку -> web/public/scene.bin, ao.png"""
from common import *
import shapely, mapbox_earcut as ec, struct, time
from shapely.strtree import STRtree
from shapely import affinity
from scipy import ndimage as nd
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
rng=np.random.default_rng(7);T0=time.time()
S0=np.array(json.load(open('data/s0.json')));FIN=json.load(open('data/final.json'));WL=json.load(open('data/walls.json'));WM=WL['m']
HALF=550;SQ=box(-HALF,-HALF,HALF,HALF);BIG=SQ.buffer(60,join_style=2)
def log(*a):print(f'{time.time()-T0:5.1f}s',*a,flush=True)
# ---------- рельеф: DSM -> земля (итеративно отбрасываем крыши и кроны)
d=np.load('data/dem.npz');A=d['a'];t=d['t']
c,r=np.meshgrid(np.arange(A.shape[1])+.5,np.arange(A.shape[0])+.5)
X=(t[2]+c*t[0]-LON0)*KX;Y=(t[5]+r*t[4]-LAT0)*KY
m=(abs(X)<1000)&(abs(Y)<950);x,y,z=X[m]/1000,Y[m]/1000,A[m].astype(float)
PW=[(i,j) for i in range(5) for j in range(5) if i+j<=4]
V=np.stack([x**i*y**j for i,j in PW],1);w=np.ones(len(z))
for _ in range(40):
    co=np.linalg.lstsq(V*w[:,None],z*w,rcond=None)[0];e=z-V@co;w=np.where(e>0,np.exp(-e/2.5),1.)
Z0=sum(k*0**i*0**j for k,(i,j) in zip(co,PW))
def H(x,y):
    x=np.asarray(x,float)/1000;y=np.asarray(y,float)/1000
    return sum(k*x**i*y**j for k,(i,j) in zip(co,PW))-Z0
cs=H([-550,550,-550,550],[-550,-550,550,550]);log('центр',round(Z0,1),'м; углы ЮЗ,ЮВ,СЗ,СВ',cs.round(1))
# ---------- сборка треугольников
PLAIN,GRASS,ASPH,WALK,ROOF,APT,SHOP,HOUSE,WATER,CONC,PLAZA,PITCH,GLASS,MARK,BALC,DIRT=range(16)
OUT=[]
def tri(P,kind,uv=None,N=None):
    P=np.asarray(P,float).reshape(-1,3,3)
    if len(P)==0:return
    if N is None:
        N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);L=np.linalg.norm(N,axis=1);k=L>1e-7;P,N=P[k],N[k]/L[k,None]
        if uv is not None:uv=np.asarray(uv,float).reshape(-1,3,2)[k]
        N=np.repeat(N[:,None],3,1)
    uv=np.zeros((len(P),3,2)) if uv is None else np.asarray(uv,float).reshape(-1,3,2)
    OUT.append(np.concatenate([P.reshape(-1,3),N.reshape(-1,3),uv.reshape(-1,2),np.full((len(P)*3,1),kind)],1))
def parts(g):
    if g is None or g.is_empty:return[]
    return[p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>.02]
def cut(p):
    p=shapely.geometry.polygon.orient(p);rs=[np.array(q.coords)[:-1,:2] for q in[p.exterior,*p.interiors]]
    v=np.vstack(rs);i=ec.triangulate_float64(v,np.cumsum([len(q) for q in rs]).astype(np.uint32)).reshape(-1,3)
    a=v[i];s=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,1,1]-a[:,0,1])*(a[:,2,0]-a[:,0,0])
    a[s<0]=a[s<0][:,::-1];return a
def flat(g,zv,kind):
    for p in parts(g):
        a=cut(p);tri(np.dstack([a,np.full(a.shape[:2],zv)]),kind)
CELL=25;CELLS=[box(i,j,i+CELL,j+CELL) for i in range(-HALF,HALF,CELL) for j in range(-HALF,HALF,CELL)];CT=STRtree(CELLS)
def drape(g,dz,kind,skirt=.7):
    for p in parts(g):
        p=shapely.geometry.polygon.orient(p)
        for k in CT.query(p,predicate='intersects'):
            for q in parts(p.intersection(CELLS[k])):
                a=cut(q);tri(np.dstack([a,H(a[...,0],a[...,1])+dz]),kind)
        if skirt:
            for ring in[p.exterior,*p.interiors]:
                l=ring.segmentize(CELL);c=np.array(l.coords)[:,:2]
                h=H(c[:,0],c[:,1])+dz;quad(c,h-skirt,h,PLAIN)
def quad(c,z0,z1,kind,u=None,v0=0,v1=0):
    a,b=c[:-1],c[1:];n=len(a);z0=np.broadcast_to(z0,len(c));z1=np.broadcast_to(z1,len(c))
    A0=np.c_[a,z0[:-1]];B0=np.c_[b,z0[1:]];A1=np.c_[a,z1[:-1]];B1=np.c_[b,z1[1:]]
    P=np.stack([A0,B0,B1,A0,B1,A1],1)
    if u is None:tri(P,kind);return
    o=np.zeros(n);U=np.stack([np.c_[o,o+v0],np.c_[u,o+v0],np.c_[u,o+v1],np.c_[o,o+v0],np.c_[u,o+v1],np.c_[o,o+v1]],1);tri(P,kind,U)
def walls(p,zb,zt,kind,g0=None,bay=3.2,fl=3.):
    p=shapely.geometry.polygon.orient(p);g0=zb if g0 is None else g0
    for r in[p.exterior,*p.interiors]:
        c=np.array(r.coords)[:,:2];L=np.hypot(*(c[1:]-c[:-1]).T);u=np.maximum(np.round(L/bay),(L>1.8)*1.)
        nf=max(1,round((zt-g0-.9)/fl));f=(zt-g0-.9)/nf
        quad(c,zb,zt,kind,u,(zb-g0)/f,(zt-g0)/f)
def prism(p,zb,zt,kind,top=ROOF,g0=None,**k):
    for q in parts(p):walls(q,zb,zt,kind,g0,**k);flat(q,zt,top)
def fwalls(i,p,zb,g0,h):
    """стены по полному контуру, обрезка по краю макета; u,v — пиксели атласа*4"""
    c=np.array(p.exterior.coords)[:,:2]
    for k,(a,b) in enumerate(zip(c[:-1],c[1:])):
        l=LineString([a,b]).intersection(SQ)
        if l.is_empty or l.geom_type!='LineString' or l.length<.05:continue
        a1,b1=np.array(l.coords[0]),np.array(l.coords[-1]);L=np.hypot(*(b-a));t0,t1=np.dot(a1-a,b-a)/L/L,np.dot(b1-a,b-a)/L/L
        if t1<t0:t0,t1,a1,b1=t1,t0,b1,a1
        P=lambda q,z:np.r_[q,z];m=WM.get(str(i),{}).get(str(k));tri([P(a1,zb),P(b1,zb),P(b1,g0),P(a1,zb),P(b1,g0),P(a1,g0)],PLAIN)
        T=[P(a1,g0),P(b1,g0),P(b1,g0+h),P(a1,g0),P(b1,g0+h),P(a1,g0+h)]
        if m:
            x,y,w,hh=m;u0,u1=(x+.5+t0*(w-1))*4,(x+.5+t1*(w-1))*4;v0,v1=(y+hh-.5)*4,(y+.5)*4;tri(T,APT,np.array([[u0,v0],[u1,v0],[u1,v1],[u0,v0],[u1,v1],[u0,v1]])/200)
        else:tri(T,PLAIN)
    for r_ in p.interiors:                  # дворы-колодцы: фасады на снимках не видны, стены гладкие
        c=np.array(r_.segmentize(20).coords)[:,:2]
        if (abs(c)<=HALF).all():quad(c,zb,g0+h,PLAIN)
    for q in parts(p.intersection(SQ)):     # срез по краю макета
        e=np.array(shapely.geometry.polygon.orient(q).exterior.coords)[:,:2]
        for a,b in zip(e[:-1],e[1:]):
            if min(abs(abs(a)-HALF).max(),1)>=0 and any(abs(abs(a[d])-HALF)<.01 and abs(a[d]-b[d])<.01 for d in(0,1)):quad(np.array([a,b]),zb,g0+h,PLAIN)
def rect(cx,cy,w,l,a=0):return affinity.rotate(box(cx-w/2,cy-l/2,cx+w/2,cy+l/2),a,origin=(cx,cy))
def dome(cx,cy,r,z,h,kind,n=20,m=5):
    for i in range(m):
        q0,q1=i/m*np.pi/2,(i+1)/m*np.pi/2;th=np.linspace(0,2*np.pi,n+1)
        R=lambda q:np.c_[cx+r*np.cos(q)*np.cos(th),cy+r*np.cos(q)*np.sin(th),np.full(n+1,z+h*np.sin(q))]
        a,b=R(q0),R(q1);tri(np.stack([a[:-1],a[1:],b[1:],a[:-1],b[1:],b[:-1]],1),kind)
def beam(a,b,w,kind=PLAIN):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);s=np.cross(d,[0,0,1] if abs(d[2])<.9 else[1,0,0]);s/=np.linalg.norm(s);q=np.cross(s,d)
    C=[(-s-q)*w/2,(s-q)*w/2,(s+q)*w/2,(-s+q)*w/2]
    for i in range(4):
        o,p=C[i],C[(i+1)%4];tri([a+o,b+p,b+o,a+o,a+p,b+p][::1],kind)
def ridge(p,z,h,kind,hip=True):
    mr=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]
    if np.hypot(*(mr[1]-mr[0]))<np.hypot(*(mr[2]-mr[1])):mr=np.roll(mr,-1,0)
    cen=mr.mean(0);W=np.hypot(*(mr[2]-mr[1]));ax=mr[1]-mr[0];ax/=np.hypot(*ax);mr=cen+(mr-cen)*(1+.6/W)
    a,b,c,d=mr;s=W*.45 if hip else 0;e,f=(a+d)/2+ax*s,(b+c)/2-ax*s
    q=lambda v,k:np.r_[v,k];z0,z1=z,z+h
    T=[[q(a,z0),q(b,z0),q(f,z1)],[q(a,z0),q(f,z1),q(e,z1)],[q(c,z0),q(d,z0),q(e,z1)],[q(c,z0),q(e,z1),q(f,z1)],[q(b,z0),q(c,z0),q(f,z1)],[q(d,z0),q(a,z0),q(e,z1)]]
    for t in T:
        n=np.cross(t[1]-t[0],t[2]-t[0]);tri([t if n[2]>=-1e-6 else t[::-1]],ROOF if n[2] else PLAIN)
# ---------- слои из OSM
el=[];Bd=[]
for e in OSM:
    t=e.get('tags',{})
    if 'building' in t or 'building:part' in t:
        p=polys(e)
        if p is not None and not p.is_empty and p.intersects(SQ):Bd.append([e['id'],t,p])
    else:el.append((e,t))
RW={'primary':15,'primary_link':7,'secondary':12,'secondary_link':6,'tertiary':8.5,'unclassified':6,'residential':6.5,'living_street':5.5,'service':4.2}
roads=[];bridges=[];walks=[];cross=[];steps=[];rl=[];ways=[]
def num(s,d=None):
    try:return float(str(s).split()[0])
    except:return d
for e,t in el:
    h=t.get('highway')
    if not h or e['type']!='way' or len(e.get('geometry',[]))<2:continue
    c=line(e['geometry']);l=LineString(c)
    if not l.intersects(BIG) or t.get('tunnel') in('yes','building_passage') or h=='corridor':continue
    if t.get('area')=='yes' and len(c)>3:walks.append(Polygon(c).buffer(0));continue
    if h in RW:
        w=RW[h];n=num(t.get('lanes'));ow=t.get('oneway')=='yes'
        if n:w=n*3.3+.6
        elif ow and h in('primary','secondary'):w*=.7
        w=num(t.get('width'),w);p=l.buffer(w/2,cap_style=1)
        roads.append(p);rl.append((l,w,h,n or max(1,round(w/3.4)),ow))
        if t.get('bridge') and t.get('bridge')!='no':bridges.append(p)
    elif t.get('footway')=='crossing':cross.append(l)
    else:
        walks.append(l.buffer(num(t.get('width'),2.4 if h!='pedestrian' else 5)/2))
        if h=='steps':steps.append(l)
def areas(f):
    r=[]
    for e,t in el:
        if e['type']!='node' and f(t) and 'highway' not in t:
            p=polys(e)
            if p is not None and not p.is_empty and p.intersects(SQ):r.append(p)
    return r
park=areas(lambda t:t.get('amenity')=='parking' and t.get('parking') not in('underground','multi-storey'))
pitch=areas(lambda t:t.get('leisure') in('pitch','track'));play=areas(lambda t:t.get('leisure')=='playground')
wood=areas(lambda t:t.get('natural')=='wood' or t.get('landuse')=='forest');grass=areas(lambda t:t.get('landuse')=='grass' or t.get('natural')=='grassland' or t.get('leisure')=='garden')
resid=unary_union(areas(lambda t:t.get('landuse')=='residential'))
def full(p,i):
    q=p if p.geom_type=='Polygon' else max(p.geoms,key=lambda a:a.area);f=FIN.get(str(i));d=np.array([f['dx'],f['dy']])-S0 if f and f['src']=='стерео' else np.zeros(2);return shapely.geometry.polygon.orient(affinity.translate(q,*d).simplify(.35))
# ---------- река: ступенчатый бетонный канал
rv=[e for e,t in el if e['id']==31097884][0];cu=[e for e,t in el if e['id']==27321416][0];nx=[e for e,t in el if e['id']==27321417][0]
R1=np.vstack([line(rv['geometry']),line(cu['geometry'])[1:],line(nx['geometry'])[1:]]);rls=LineString(R1)
S_=np.arange(0,rls.length,3.);C=np.array([rls.interpolate(s).coords[0] for s in S_]);C=nd.gaussian_filter1d(C,2.5,axis=0,mode='nearest')
D=np.gradient(C,axis=0);D/=np.hypot(*D.T)[:,None];NR=np.c_[-D[:,1],D[:,0]]
rlc=LineString(C);cul=LineString(line(cu['geometry']));cu0,cu1=rlc.project(Point(cul.coords[0])),rlc.project(Point(cul.coords[-1]))
weirs=[0.]
for e,t in el:
    if t.get('waterway')=='weir' and e['type']=='way':
        p=LineString(line(e['geometry'])).centroid
        if rlc.distance(p)<9:weirs.append(rlc.project(p))
    elif t.get('waterway')=='weir' and e['type']=='node':
        p=Point(loc(e['lat'],e['lon']))
        if rlc.distance(p)<9:weirs.append(rlc.project(p))
weirs=sorted(weirs);ww=[weirs[0]]
for s in weirs[1:]:
    if s-ww[-1]>9:ww.append(s)
ds=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];log('перекатов',len(ww))
W_=11.5
rivP=Polygon(np.vstack([C+NR*W_,(C-NR*W_)[::-1]])).buffer(0)
cov=LineString([rlc.interpolate(s) for s in np.linspace(cu0-1,cu1+1,8)]).buffer(W_+3,cap_style=2)
hole=rivP.difference(cov).difference(unary_union(bridges)) if bridges else rivP.difference(cov)
hole=unary_union([p for p in parts(hole) if p.area>80])
def strip(P,Q,k):
    tri(np.concatenate([np.stack([P[:-1],P[1:],Q[1:]],1),np.stack([P[:-1],Q[1:],Q[:-1]],1)]),k)
ins=np.array([SQ.buffer(-.2).contains(Point(p)) for p in C]);i0,i1=np.where(ins)[0][[0,-1]];sl=slice(i0,i1+1)
c,n,s=C[sl],NR[sl],ds[sl];g=H(*c.T)
def P3(o,z):q=c+n*o;return np.c_[q,z]
for sg in(1,-1):
    pr=[(W_,0.02),(W_-.3,.02),(7.6,-2.1),(5.2,-2.2),(5.2,-1.9),(4.9,-1.9),(4.9,-5.6)]
    for (o0,z0),(o1,z1) in zip(pr[:-1],pr[1:]):
        a=P3(sg*o0,H(*(c+n*sg*o0).T)+z0 if o0>11 else g+z0);b=P3(sg*o1,H(*(c+n*sg*o1).T)+z1 if o1>11 else g+z1)
        strip(b,a,CONC) if sg>0 else strip(a,b,CONC)
for a,b in zip(ww,ww[1:]+[ds[-1]]):
    k=np.where((s>=a-3)&(s<=b))[0]
    if len(k)<2:continue
    zb=min(g[k])-3.0;q0=np.c_[(c+n*4.95)[k],np.full(len(k),zb)];q1=np.c_[(c-n*4.95)[k],np.full(len(k),zb)];strip(q0,q1,WATER) if 0 else strip(q1,q0,WATER)
    j=k[-1];up=(c[j]);nn=n[j];dd=D[sl][j]
    wl=Polygon([up+nn*5,up-nn*5,up-nn*5+dd*.7,up+nn*5+dd*.7]);prism(wl,zb-2,zb+.3,CONC,CONC)
for p in parts(hole):   # торцы канала у мостов
    q=p.exterior.intersection(cov.buffer(.1).union(unary_union(bridges).buffer(.1) if bridges else Point(0,0)))
    for l in (q.geoms if hasattr(q,'geoms') else[q]):
        if l.geom_type=='LineString' and l.length>3:
            a=np.array(l.coords)[:,:2];h=H(*a.T);quad(a,h-6,h,CONC);quad(a[::-1],h[::-1]-6,h[::-1],CONC)
# ---------- разбиение поверхности на слои
U=lambda a:unary_union([p for p in a]) if a else Polygon()
hole=hole.intersection(SQ);free=SQ.difference(hole);bu=unary_union([b[2] if b[1].get('shop')=='mall' else full(b[2],b[0]) for b in Bd])
plaza=box(96,-28,188,8).union(box(96,-178,186,-90))   # площадь у фонтана и амфитеатр
R=U(roads).intersection(free);free1=free.difference(R)
curb=R.buffer(.35).intersection(free1)
PK=U(park).buffer(-.3).difference(curb).intersection(free1);free2=free1.difference(PK).difference(curb)
PZ=plaza.difference(U(roads+park).buffer(.4)).intersection(free2);WK=U(walks).intersection(free2).difference(PZ)
side=U([l.buffer(w/2+3.2,cap_style=2) for l,w,h,*_ in rl if h in('primary','secondary','tertiary')]).intersection(free2).difference(WK).difference(PZ)
free3=free2.difference(WK).difference(PZ).difference(side)
PT=U(pitch).intersection(free3);PL=U(play).intersection(free3).difference(PT);free4=free3.difference(PT).difference(PL)
G1=U(grass+wood).intersection(free4);G0=free4.difference(G1)
no=bu.buffer(-1.3)   # под домами землю не рисуем
for g_,dz,k in[(R,-.32,ASPH),(PK,-.24,ASPH),(curb,.03,CONC),(PZ,0,PLAZA),(WK,-.07,WALK),(side,-.03,WALK),(PT,-.05,PITCH),(PL,-.05,PLAZA),(G1,.1,GRASS),(G0,0,DIRT)]:
    drape(g_.difference(no).simplify(.05),dz,k)
log('поверхность',sum(map(len,OUT))//3)
# борт макета
e=np.linspace(-HALF,HALF,45);zbot=cs.min()-14
for c0 in(np.c_[e,e*0-HALF],np.c_[e*0+HALF,e],np.c_[e[::-1],e*0+HALF],np.c_[e*0-HALF,e[::-1]]):
    top=H(*c0.T)-.3
    quad(c0,np.full(len(c0),zbot),top,PLAIN)
# разметка
nb=R.difference(hole)
def dash(l,o,on,off,w=.18):
    try:q=l.offset_curve(o) if o else l
    except:return
    s=3
    while s+on<q.length-3:
        g=shapely.ops.substring(q,s,s+on).buffer(w/2,cap_style=2).intersection(SQ)
        for p in parts(g):a=cut(p);tri(np.dstack([a,H(a[...,0],a[...,1])-.28]),MARK)
        s+=on+off
jn=unary_union([l.boundary.buffer(5) for l,*_ in rl])
for l,w,h,n_,ow in rl:
    if h in('primary','secondary','tertiary') and l.intersects(SQ):
        n_=int(max(2 if not ow else 1,n_))
        for i in range(1,n_):
            o=-w/2+w*i/n_;mid=(not ow and abs(o)<.4);dash(l,round(o,2),*( (12,.01) if mid and n_>2 else (3,5)))
for l in cross:
    s=.4
    q=l.intersection(R)
    for l1 in (q.geoms if hasattr(q,'geoms') else[q]):
        if l1.geom_type!='LineString' or not l1.within(SQ):continue
        s=.5
        while s<l1.length-.5:
            for p in parts(shapely.ops.substring(l1,s,s+.5).buffer(1.8,cap_style=2)):
                a=cut(p);tri(np.dstack([a,H(a[...,0],a[...,1])-.27]),MARK)
            s+=1.1
# ---------- здания
hj=json.load(open('data/heights.json'));MH=hj['h']
F=lambda n:n*3+1.5
FIX={}
for i in(437276293,437276301,437276304,437276347,437276351,700481068,700481069,700481070):FIX[i]=F(16)
for i in(250274798,250274813,250274811):FIX[i]=F(14)
FIX|={1192378705:F(20),250274799:F(16),1192352144:F(15),902014104:3,1165307927:17,1165307928:22,1165341476:3,1165341475:3,196855080:13,249911420:10,250285186:15,428025699:9,
 51917809:F(5),51917894:F(5),51917896:F(5),51917811:7,51917875:7,51917878:7,51917897:7,51917900:7,51917821:8,51917823:8,760699842:5,1576777741:14,1192378701:5,1569505556:3,3396378:8,
 1120792302:8,759594049:9,253315399:10,1431695234:12,6375938:13,51917919:10,1582378259:12,250274800:9,1165307929:6,51917822:7,428502618:5}
for i in(1576777743,1576777744,1576777745,1576777748,1576777750):FIX[i]=F(12)
MEGA=[];cnt=dict.fromkeys(['стерео','этажность','вручную','типовая'],0);HB=[];blds=[]
MT=[];pr=0
for i,t,p in Bd:
    if t.get('shop')!='mall' and p.area>0:p=full(p,i)
    for q in parts(p.intersection(SQ)):
        L=lv(t);h=num(t.get('height'))
        if t.get('name')=='MEGA Alma-Ata' or (t.get('shop')=='mall'):MEGA.append((i,q));continue
        if str(i) in FIN:h=FIN[str(i)]['h'];s=FIN[str(i)]['src']
        else:h=3.2;s='типовая'
        cnt[s]+=1;blds.append((i,t,q,float(h),L or max(1,round((h-1.5)/3))))
tr=STRtree([b[2] for b in Bd]);blk=unary_union([R,PK,PT,PL]);nm=0
for e in json.load(open('data/overture.json')):
    if e['src'].startswith('Micro'):
        for q in(e['g']['coordinates'] if e['g']['type']=='MultiPolygon' else[e['g']['coordinates']]):
            p=Polygon([loc(b,a) for a,b in q[0]]).buffer(0)
            if 35<p.area<400 and p.within(SQ) and len(tr.query(p,predicate='intersects'))==0 and p.intersection(blk).area<.08*p.area and p.intersection(resid).area>.8*p.area and p.distance(rlc)>60:
                blds.append((e['id'],{'building':'house'},p,4.8,1));nm+=1
log('здания',len(blds),cnt,'из Microsoft ML',nm,'MEGA',[(i,int(q.area)) for i,q in MEGA])
def gz(p):
    c=np.array(p.exterior.coords);h=H(c[:,0],c[:,1]);return h.min()-1.2,h.mean()
def longedges(p,mn):
    c=np.array(shapely.geometry.polygon.orient(p).exterior.simplify(.3).coords)
    for a,b in zip(c[:-1],c[1:]):
        L=np.hypot(*(b-a))
        if L>=mn:yield a,b,L,(b-a)/L
done=set();nu=0
for i,t,p,h,L in blds:
    b=t.get('building');nme=t.get('name','');f=FIN.get(str(i),{});src=[x for x in Bd if x[0]==i];fp=full(src[0][2],i) if src else shapely.geometry.polygon.orient(p);zb,g0=gz(p);zt=g0+h;HB.append((p,h))
    if b=='roof':
        flat(p,zt,ROOF)
        for q in parts(p):walls(q,zt-.5,zt,PLAIN)
        a=cut(p);tri(np.dstack([a[:,::-1],np.full(a.shape[:2],zt-.5)]),PLAIN)
        if not p.buffer(-.6).is_empty and p.buffer(-.6).geom_type=='Polygon':
            for x_,y_ in list(p.buffer(-.6).exterior.coords)[:-1]:prism(rect(x_,y_,.35,.35),zb,zt-.5,PLAIN)
        continue
    if i not in done:fwalls(i,fp,zb,g0,h);done.add(i)
    mr=p.minimum_rotated_rectangle;sd=np.array(mr.exterior.coords);WD=min(np.hypot(*(sd[1]-sd[0])),np.hypot(*(sd[2]-sd[1])));isr=p.area/max(mr.area,1)>.86;small=p.area<320 and h<9
    if isr and small and b not in('garages','garage','service') and p.area>30:
        flat(p,zt-.01,ROOF);ridge(p,zt-.1,min(WD*.3,2.6),ROOF,hip=p.area>90);continue
    if isr and 9<h<17 and 9<WD<17 and not f.get('up') and b=='apartments':
        flat(p,zt-.01,ROOF);ridge(p,zt-.1,WD*.15,ROOF);continue
    inn=p.buffer(-.35,join_style=2);pd=.4 if small else .8
    if inn.is_empty:flat(p,zt,ROOF);continue
    flat(p.difference(inn),zt,PLAIN);flat(inn,zt-pd,ROOF)
    for q in map(shapely.geometry.polygon.orient,parts(inn)):
        for r_ in[q.exterior,*q.interiors]:c=np.array(r_.coords)[::-1,:2];quad(c,zt-pd,zt,PLAIN)
    for c,dh in f.get('up',[]):     # измеренные надстройки: лифтовые, выходы на кровлю, вентблоки
        q=affinity.translate(Polygon(c),*-S0).intersection(inn)
        if q.is_empty or q.area<5:continue
        dh=min(dh,4.5 if q.area>14 else 3.2);prism(q,zt-pd,zt+dh,PLAIN);HB.append((q,h+dh)) if q.geom_type=='Polygon' else 0;nu+=1
    if 'Тауэр' in nme:              # угловые башенки со шпилями — по фотографиям
        c=np.array(mr.exterior.coords)[:4];cen=c.mean(0)
        for q in c:
            o=cen+(q-cen)*.94;oc=Point(o).buffer(2.1,quad_segs=3);prism(oc,zt-10.5,zt+1.6,PLAIN,PLAIN);prism(Point(o).buffer(1.35,quad_segs=3),zt+1.6,zt+3.8,PLAIN)
            k=np.array(shapely.geometry.polygon.orient(Point(o).buffer(1.6,quad_segs=3)).exterior.coords);tri([[np.r_[a,zt+3.8],np.r_[b_,zt+3.8],np.r_[o,zt+6]] for a,b_ in zip(k[:-1],k[1:])],PLAIN)
        prism(p.buffer(.5,join_style=2).difference(p.buffer(-.1)),zt-10.9,zt-10.3,PLAIN,PLAIN);prism(p.buffer(.4,join_style=2).difference(p.buffer(-.1)),zt-.9,zt-.2,PLAIN,PLAIN)
log('надстроек',nu)
log('дома',sum(map(len,OUT))//3)
# ---------- MEGA по снимку: координаты в пикселях data/mega.jpg (ширина показа 1736)
o0=px(*loc(43.2038,76.8898));sc=1752/1736
gx_=px(100.,0.)[0]-px(0.,0.)[0];gy_=px(0.,-100.)[1]-px(0.,0.)[1];cx0,cy0=px(0.,0.)
CA=json.load(open('data/calib.json'))['cams'][0];from level import gl
def M(u,v,h=0):
    hm=gl(20,0)+h/1.25;return((int(o0[0])+u*sc-cx0)/gx_*100-CA['L'][0]*hm-CA['O'][0]-S0[0],-(int(o0[1])+v*sc-cy0)/gy_*100-CA['L'][1]*hm-CA['O'][1]-S0[1])
def MB(u0,v0,u1,v1,h=0):return Polygon([M(u0,v0,h),M(u1,v0,h),M(u1,v1,h),M(u0,v1,h)])
ga=float(H(*M(840,800)));gb=float(H(*M(930,1550)));ex=[q for _,q in MEGA]
log('MEGA контуры',[tuple(map(int,q.bounds)) for q in ex],'M1',[tuple(map(int,q.bounds)) for q in[MB(440,130,1270,1090,14)]],'M2',tuple(map(int,MB(640,1095,1235,1980,20).bounds)))
allm=unary_union(ex);ys=M(0,1092,16)[1];m1=allm.intersection(box(-400,ys,400,400));m2=allm.intersection(box(-400,-500,400,ys))
def block(p,g,h,kind=SHOP,par=1.,base=None,**k):
    for q in parts(p):
        zb=(gz(q)[0] if base is None else base);zt=g+h;walls(q,zb,zt,kind,g,bay=6,fl=4.8);i_=q.buffer(-.5,join_style=2);flat(q.difference(i_),zt,PLAIN);flat(i_,zt-par,ROOF)
        for w_ in map(shapely.geometry.polygon.orient,parts(i_)):
            for r_ in[w_.exterior,*w_.interiors]:
                c=np.array(r_.coords)[:,:2];c=c[::-1];quad(c,zt-par,zt,PLAIN)
    HB.append((p,h))
va=MB(400,540,1270,745,18);vx0,vy0,vx1,vy1=va.bounds;vm=(vy0+vy1)/2;vr=(vy1-vy0)/2
vault=va.intersection(box(vx0+7,vy0,vx1-7,vy1)).union(affinity.scale(Point(vx0+14,vm).buffer(1,quad_segs=16),14,vr)).union(affinity.scale(Point(vx1-14,vm).buffer(1,quad_segs=16),14,vr)).intersection(va)
block(m1.difference(vault.buffer(-1.5)),ga,15.)
south=MB(443,750,1133,1088,16);cs_=MB(822,745,928,1088,15)
for u0,v0,u1,v1,h in[(443,812,598,1085,18.5),(600,745,812,930,18.5),(600,938,812,1078,18.2),(930,745,1040,1005,18.5),(1044,745,1133,950,18),(950,1010,1133,1070,17.5)]:block(MB(u0,v0,u1,v1,h),ga,h,SHOP)
for u,v in((853,790),(853,900),(853,980),(853,1045)):
    x_,y_=M(u,v,16);prism(Point(x_,y_).buffer(5.6),ga+14,ga+15.8,PLAIN);dome(x_,y_,5.2,ga+15.8,2,GLASS)
for u0,v0,u1,v1,h in[(630,145,938,300,17.6),(630,308,1095,480,16.4),(945,145,1095,300,18.2)]:block(MB(u0,v0,u1,v1,h),ga,h,PLAIN,par=.5,base=ga+11)
for u,v,w_,l_ in((770,155,5,2),(815,155,5,2),(890,170,4,2),(1045,175,3,5),(890,255,2.5,3),(1050,240,2.5,3),(870,325,5,2),(1070,410,2.5,4),(560,455,7,2.4),(850,410,1.4,2),(1000,295,14,1.6),(760,390,1.6,14)):prism(rect(*M(u,v,18),w_,l_),ga+14,ga+18.9,PLAIN)
# бочкообразная крыша
xs=np.linspace(vx0,vx1,61);bp=np.array([[xx,*(lambda b:(b.bounds[1],b.bounds[3]) if not b.is_empty else(vm,vm))(LineString([(xx,vy0-5),(xx,vy1+5)]).intersection(vault))] for xx in xs])
zv=lambda yy:ga+17.4+6*(1-((yy-vm)/vr)**2)
tt=np.linspace(0,1,17);G=np.array([[(xx,a+(b-a)*k,zv(a+(b-a)*k)) for k in tt] for xx,a,b in bp])
for j in range(16):
    a,b=G[:,j],G[:,j+1]
    for k in range(60):
        rib=.28*(k%2);o=np.array([0,0,rib]);tri([a[k]+o,a[k+1]+o,b[k+1]+o,a[k]+o,b[k+1]+o,b[k]+o],16)
        if k:
            f_=[a[k],a[k]+[0,0,.28],b[k]+[0,0,.28],a[k],b[k]+[0,0,.28],b[k]];tri(f_,PLAIN);tri(f_[::-1],PLAIN)
vo=shapely.geometry.polygon.orient(vault.simplify(.2));co_=np.array(vo.exterior.segmentize(4).coords)
quad(co_,zv(co_[:,1])-1.1,zv(co_[:,1])+.28,PLAIN)
vi=np.array(shapely.geometry.polygon.orient(vault.buffer(-2.2)).exterior.segmentize(4).coords);L_=np.hypot(*np.diff(vi,axis=0).T);quad(vi,ga-3,zv(vi[:,1]),GLASS,np.maximum(1,np.round(L_/3.)),-1,7)
aa=cut(vault);tri(np.dstack([aa[:,::-1],np.full(aa.shape[:2],ga+16.4)]),PLAIN)
x_,y_=M(888,630,24);prism(Point(x_,y_).buffer(6),ga+21.5,ga+24.2,GLASS,PLAIN);dome(x_,y_,6.2,ga+24.2,2.2,GLASS)
HB.append((vault,21))
# MEGA 2 (2013)
ter=MB(726,1108,1096,1632,12);block(m2.difference(ter),gb,17.5);flat(ter,gb+12,ROOF)
c=np.array(shapely.geometry.polygon.orient(ter).exterior.coords)[::-1];quad(c,gb+12,gb+17.5,PLAIN);HB.append((ter,12))
block(MB(762,1122,1043,1180,17),gb,17.3,PLAIN,par=.4,base=gb+11)
half=lambda u0,u1,v0,v1,h,up:Polygon([M((u0+u1)/2+(u1-u0)/2*np.cos(a),(v1-(v1-v0)*np.sin(a)) if up else(v0+(v1-v0)*np.sin(a)),h) for a in np.linspace(0,np.pi,25)])
sk=half(790,1065,1180,1265,14,True);prism(sk,gb+12,gb+15,PLAIN,GLASS)
for u0,v0,u1,v1 in((797,1285,838,1500),(1018,1285,1060,1500),(797,1530,838,1632),(1018,1530,1060,1632)):q=MB(u0,v0,u1,v1,13.5);prism(q,gb+12,gb+12.8,PLAIN);ridge(q,gb+12.8,1.6,GLASS)
q=MB(890,1282,970,1600,14);walls(q,gb+12,gb+13.4,PLAIN);ridge(q,gb+13.4,1.3,ROOF,hip=False)
for v in range(1325,1490,28):prism(MB(730,v,782,v+14,13),gb+12,gb+13.7,PLAIN)
for u0,v0,u1,v1 in((728,1590,788,1632),(1068,1575,1098,1630),(728,1510,748,1560)):prism(MB(u0,v0,u1,v1,14),gb+12,gb+14.8,PLAIN)
l0=half(800,1085,1728,1860,19,False);l1=half(820,1064,1735,1842,19,False);prism(l0.difference(l1),gb+16,gb+19.4,PLAIN,PLAIN);flat(l1,gb+18.6,GLASS)
# амфитеатр, фонтан, колесо обозрения 60 м
cx,cy=M(1205,1555);gp=lambda a,b:float(H(a,b))
for a in np.radians(np.linspace(-62,62,15)):
    b=np.array([np.cos(a),np.sin(a)]);p0,p1=np.array([cx,cy])+b*6,np.array([cx,cy])+b*21;zz=gp(*p0)
    beam(np.r_[p0,zz+4.6],np.r_[p1,zz+4.2],.35);beam(np.r_[p1,zz-1],np.r_[p1,zz+4.2],.35)
for r_ in(23.5,25.5):
    arc=np.array([[cx+r_*np.cos(a),cy+r_*np.sin(a)] for a in np.radians(np.linspace(-70,70,40))]);
    for q in parts(LineString(arc).buffer(.7 if r_<25 else .5,cap_style=2)):prism(q,gp(cx+15,cy)-1,gp(cx+15,cy)+(.5 if r_<25 else 1.),CONC,CONC)
fx,fy=M(1400,668);zz=gp(fx,fy)
for r_,h_ in((6.5,.6),(3,1.1)):
    q=Point(fx,fy).buffer(r_);i_=q.buffer(-.5);prism(q.difference(i_),zz-1,zz+h_,CONC,CONC);flat(i_,zz+h_-.2,WATER)
for o in(-8.5,8.5):q=Point(fx+o,fy).buffer(3);prism(q.difference(q.buffer(-.4)),zz-1,zz+.5,CONC,CONC);flat(q.buffer(-.4),zz+.3,WATER)
wx,wy=M(1490,1440);wz=gp(wx,wy);hub=np.array([wx,wy,wz+33.]);RW_=26.5
ring=lambda r,o,n=48:[hub+np.array([r*np.cos(a),o,r*np.sin(a)]) for a in np.linspace(0,2*np.pi,n+1)]
for o in(-1.3,1.3):
    for r_,w_ in((RW_,.45),(RW_-2.6,.3)):
        k=ring(r_,o)
        for a,b in zip(k[:-1],k[1:]):beam(a,b,w_)
    A_,B_=ring(RW_,o,24),ring(1.6,o*2.2,24)
    for a,b in zip(A_[:-1],B_[:-1]):beam(a,b,.2)
    for s_ in(-1,1):beam([wx+s_*15,wy+o*6.5,wz-1],hub+[0,o*2.6,0],1.0)
for a,b in zip(ring(RW_,-1.3,24)[:-1],ring(RW_,1.3,24)[:-1]):beam(a,b,.2)
beam(hub+[0,-4,0],hub+[0,4,0],1.8)
for k in ring(RW_+1.9,0,30)[:-1]:prism(rect(k[0],k[1],2,2),k[2]-1.2,k[2]+1,PLAIN,PLAIN);aa=cut(rect(k[0],k[1],2,2));tri(np.dstack([aa[:,::-1],np.full(aa.shape[:2],k[2]-1.2)]),PLAIN)
prism(rect(wx,wy,34,14),wz-1.5,wz+.8,CONC,CONC);prism(rect(wx,wy-3,19,6),wz+.8,wz+4.5,PLAIN)
log('MEGA готова',sum(map(len,OUT))//3)
# заборы и подпорные стены
for e,t in el:
    if t.get('barrier') in('fence','wall','retaining_wall','guard_rail') and e['type']=='way':
        l=LineString(line(e['geometry'])).intersection(SQ)
        for l1 in(l.geoms if hasattr(l,'geoms') else[l]):
            if l1.geom_type!='LineString' or l1.length<2:continue
            c=np.array(l1.segmentize(8).coords)[:,:2];h_={'fence':1.7,'guard_rail':.8}.get(t['barrier'],2.3)
            for a,b in zip(c[:-1],c[1:]):
                q=LineString([a,b]).buffer(.09 if h_<2 else .16,cap_style=2);z_=float(H(*((a+b)/2)));prism(q,z_-1,z_+h_,PLAIN,PLAIN)
# ---------- деревья
GR=np.load('data/green.npy').astype('f4');GR=np.nan_to_num(GR);n0=len(GR);gm=lambda x,y:(np.clip(((HALF+S0[1]-y)/(1100/n0)).astype(int),0,n0-1),np.clip(((x-S0[0]+HALF)/(1100/n0)).astype(int),0,n0-1))
trees=[];cell={}
hard=unary_union([R.buffer(.8),PK,PT.buffer(.5),bu.buffer(2.2),hole.buffer(1),PZ,U([q for q in ex]).buffer(3)]);wk=WK.buffer(.4);bad=hard.union(wk);shapely.prepare(bad);shapely.prepare(hard)
def add(x,y,dmin,h,kind,strict=True):
    if abs(x)>HALF-1 or abs(y)>HALF-1:return
    if (bad if strict else hard).contains(Point(x,y)):return
    k=(int(x//4),int(y//4))
    for i in range(-2,3):
        for j in range(-2,3):
            for a,b in cell.get((k[0]+i,k[1]+j),()):
                if (a-x)**2+(b-y)**2<dmin**2:return
    cell.setdefault(k,[]).append((x,y));trees.append((x,y,float(H(x,y)),h,kind))
CR=GR-.55*nd.gaussian_filter(GR,16);S3=nd.gaussian_filter(CR,2.6);mxf=nd.maximum_filter(S3,size=9);V_=nd.gaussian_filter(GR,2.);TG=float(np.percentile(V_,72));TX=np.load('data/dsm.npz')
loc_sd=np.sqrt(np.maximum(nd.uniform_filter(GR**2,13)-nd.uniform_filter(GR,13)**2,0));pk=np.argwhere((S3==mxf)&(V_>TG*.8));pk=pk[np.argsort(-S3[pk[:,0],pk[:,1]])];gl_=U(grass+pitch);shapely.prepare(gl_);n1=n2=0
hard2=unary_union([PT.buffer(.5),bu.buffer(.6),hole.buffer(-.5),U([q for q in ex]).buffer(1)]);R3=R.buffer(-2.2);hard=unary_union([hard2,R3]);shapely.prepare(hard)
half_=V_>TG*.75;rad=nd.distance_transform_edt(half_)*1100/n0
for i_,j_ in pk:
    x_,y_=-HALF+(j_+.5)*1100/n0+S0[0]-S0[0],HALF-(i_+.5)*1100/n0
    k=float(np.clip(rad[i_,j_],.9,3.6));big=k>2.4;add(x_,y_,3.0+k*.5,float(np.clip(4.2+k*2.3+rng.uniform(-.8,.8),4.5,13)),int(rng.random()<.05),False)
log('деревья по фактической зелени',len(trees))
# ---------- машины
CD=np.load('data/cardiff.npy').astype('f4');nc_=len(CD);cd=lambda o:float(CD[min(nc_-1,max(0,int((HALF-o[1])/(1100/nc_)))),min(nc_-1,max(0,int((o[0]+HALF)/(1100/nc_))))]);CT_=float(np.percentile(CD,80));cars=[];tz=np.array([(a,b) for a,b,*_ in trees]);from scipy.spatial import cKDTree;kt=cKDTree(tz);cb=unary_union([bu,hole])
for p in park:
    p=p.intersection(SQ).difference(cb.buffer(.5))
    for q in parts(p):
        c=np.array(q.minimum_rotated_rectangle.exterior.coords);a,b=c[1]-c[0],c[2]-c[1]
        if np.hypot(*a)<np.hypot(*b):a,b=b,a
        if 80<q.centroid.x<195 and -240<q.centroid.y<220:a=np.array([1.,0]);
        a=a/np.hypot(*a);b=np.array([-a[1],a[0]]);cen=np.array(q.centroid.coords[0]);rad=np.hypot(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])/2;qq=q.buffer(-.3);W=np.ptp([np.dot(v,b) for v in np.array(q.exterior.coords)])
        lo=min(np.dot(v-cen,b) for v in np.array(q.exterior.coords));rows=[]
        y_=lo+2.8
        while y_<rad:rows+=[y_]+([y_+5.1] if W>14 else[]);y_+=16.4 if W>14 else 11
        for y_ in rows:
            for x_ in np.arange(-rad,rad,2.65):
                o=cen+a*x_+b*y_
                bx=affinity.rotate(box(o[0]-.9,o[1]-2.2,o[0]+.9,o[1]+2.2),np.degrees(np.arctan2(a[1],a[0])),origin=tuple(o))
                if qq.contains(bx):
                    k=np.array(affinity.rotate(LineString([(o[0]-1.32,o[1]-2.5),(o[0]-1.32,o[1]+2.5)]),np.degrees(np.arctan2(a[1],a[0])),origin=tuple(o)).buffer(.06,cap_style=2).exterior.coords)
                    aa=cut(Polygon(k));tri(np.dstack([aa,H(aa[...,0],aa[...,1])-.21]),MARK)
                    if cd(o)>CT_*.62 and kt.query(o)[0]>1.8:cars.append((*o,float(H(*o))-.24,np.arctan2(b[1],b[0])))
for l,w,h,n_,ow in rl:
    if h=='service' or l.length<12:continue
    for s in np.arange(4,l.length-3,2.5):
        if True:
            p,q=np.array(l.interpolate(s).coords[0]),np.array(l.interpolate(s+1).coords[0]);dv=(q-p)/np.hypot(*(q-p));n_=int(max(1,n_));os_=[-w/2+w*(k+.5)/n_ for k in range(n_)];o=max(os_,key=lambda o:cd(p+np.array([-dv[1],dv[0]])*o));fw=ow or o<0
            c_=p+np.array([-dv[1],dv[0]])*o
            if cd(c_)>CT_*1.35 and SQ.buffer(-3).contains(Point(c_)):
                a_=np.arctan2(dv[1],dv[0])+(0 if fw else np.pi)
                if not cars or min((c_[0]-k_[0])**2+(c_[1]-k_[1])**2 for k_ in cars[-400:])>34:cars.append((*c_,float(H(*c_))-.32,a_))
log('машин',len(cars))
# ---------- AO: видимость неба по карте высот 1 м
from rasterio.features import rasterize;from rasterio.transform import from_origin
n_=2*HALF;hm=np.zeros((n_,n_),'f4');rs=sorted([(p,h) for p,h in HB if not p.is_empty],key=lambda a:a[1]);hm=rasterize(rs,out_shape=(n_,n_),transform=from_origin(-HALF,HALF,1,1),fill=0,dtype='float32')
pit=rasterize([(p,1) for p in parts(hole)],out_shape=(n_,n_),transform=from_origin(-HALF,HALF,1,1),fill=0,dtype='uint8') if not hole.is_empty else 0
hm=hm-2.*pit
th=hm.copy();yy,xx=np.mgrid[-4:5,-4:5];
sky=np.zeros_like(hm);ND=12;pad=np.pad(hm,64)
for a in np.arange(ND)*2*np.pi/ND+.13:
    mx=np.zeros_like(hm)
    for r_ in(1.2,2.4,4,6,9,13,18,25,34,46,60):
        i,j=int(round(r_*np.sin(a))),int(round(r_*np.cos(a)));mx=np.maximum(mx,(pad[64+i:64+i+n_,64+j:64+j+n_]-hm)/np.hypot(i,j))
    sky+=1-mx/np.sqrt(1+mx*mx)
sky/=ND;tm=np.zeros_like(hm)
for x_,y_,_,h_,_ in trees:
    i,j=int(HALF-y_),int(x_+HALF)
    tm[max(0,i-1):i+2,max(0,j-1):j+2]+=.5
sky*=1-.42*np.clip(nd.gaussian_filter(tm,2.2)*1.6,0,1)*(hm<2)
Image.fromarray((np.clip(nd.gaussian_filter(sky,.7),0,1)*255).astype('u1')).save('web/public/ao.png',optimize=True)
# ---------- упаковка: Int16 позиции (2 см), Int8 нормали, индексы
A=np.vstack(OUT);k=(np.abs(A[:,0])<=HALF+.6)&(np.abs(A[:,1])<=HALF+.6);k=k.reshape(-1,3).all(1).repeat(3);A=A[k]
q=np.zeros((len(A),9),'i2');q[:,:3]=np.round(A[:,:3]*50);q[:,3:6]=np.round(A[:,3:6]*127);q[:,6:8]=np.clip(np.round(A[:,6:8]*200),-32767,32767);q[:,8]=A[:,8]
uq,inv=np.unique(q,axis=0,return_inverse=True)
# порядок вершин по первому использованию — лучше для кэша GPU и gzip
inv=inv.ravel();_,first=np.unique(inv,return_index=True);order=np.argsort(first);rank=np.empty_like(order);rank[order]=np.arange(len(order));uq=uq[order];idx=rank[inv].astype('u4')
tr_=np.array(trees,'f4');ca=np.array(cars,'f4');nv=len(uq)
hd=np.array([0x4D414C41,nv,len(idx),len(tr_),len(ca),0],'u4')
with open('web/public/scene.bin','wb') as f:
    f.write(hd.tobytes());f.write(idx.tobytes());f.write(tr_.tobytes());f.write(ca.tobytes())
    f.write(np.c_[uq[:,:3],uq[:,8]].astype('<i2').tobytes());f.write(uq[:,6:8].astype('<i2').tobytes());f.write(np.c_[uq[:,3:6],np.clip(np.round(uq[:,2]/50-H(uq[:,0]/50,uq[:,1]/50)),0,127).astype('i2')].astype('i1').tobytes())
import os,gzip;open('web/public/scene.gzbin','wb').write(gzip.compress(open('web/public/scene.bin','rb').read(),9));os.replace('web/public/scene.bin','data/scene.bin');log('треугольников',len(idx)//3,'вершин',nv,'МБ',round(os.path.getsize('web/public/scene.gzbin')/1e6,1))
