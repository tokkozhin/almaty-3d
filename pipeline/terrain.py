"""Единый рельеф: весь Алматы и видимые из города горы одной сеткой без швов.
Источник FABDEM (30 м, без зданий и деревьев). Сетка — дерево прямоугольных треугольников: мельче на склонах, крупнее на равнине.
python terrain.py -> data/all/terrain.npz, web/public/land.gzbin"""
import boot
from common import *;import corridor,shapely,time,pickle,gzip,struct;from scipy import ndimage as nd
GC=26;K=11;N=2**K+1;TILE=1664;MAXLEG=32
MARGIN=1800   # запас вокруг границы города, м
def _zone():
    """карта — ровный прямоугольник: весь город с запасом и горы, видимые из него"""
    a=pickle.load(open('data/all/adm.pkl','rb'))['city'];a=shapely.transform(a,lambda c:np.c_[(c[:,0]-LON0)*KX,(c[:,1]-LAT0)*KY]).buffer(0)
    sk=Polygon(np.load('data/big/skyline.npz')['p']).buffer(0);z=box(*shapely.union_all([a.buffer(MARGIN),sk]).bounds);assert z.contains(a);return z,a
# Водохранилище Сайран: в источнике дно и берега сглажены, поэтому вода лезла на склоны, а плотина (проспект Толе би) лежала ниже озера.
# Контур из OSM (упрощён), высота берега, ось гребня плотины с высотами; ниже по реке (y<4110) рельеф прежний
SAIRAN=dict(z=-186.3,shore=[(-2565,4702),(-2544,4622),(-2494,4550),(-2409,4467),(-2330,4372),(-2269,4322),(-2239,4316),(-2210,4344),(-2190,4348),(-2116,4318),(-2050,4320),(-2050,4290),(-2034,4227),(-2006,4167),(-1964,4124),(-1849,4090),(-1876,4166),(-1897,4234),(-1901,4336),(-1855,4550),(-1858,4675),(-1867,4725),(-1886,4753),(-1921,4767),(-1992,4778),(-2019,4804),(-2040,4892),(-2042,4952),(-2071,5039),(-2095,5058),(-2164,5052),(-2222,5072),(-2250,5066),(-2301,5019),(-2394,4975),(-2470,4958),(-2552,4959),(-2564,4923),(-2553,4855),(-2553,4740)],
    crest=[(-2660,4990,-182.6),(-2600,5006,-183.2),(-2440,5042,-183.3),(-2240,5092,-183.6),(-2060,5140,-184.2),(-1990,5160,-184.2)])
def sairan(gx,gy,Z):
    """ровный берег вокруг озера, гребень плотины, плавный переход к рельефу; второе — где держать сетку точнее"""
    m=(abs(gx+2210)<800)&(abs(gy-4600)<900);x,y,h=gx[m],gy[m],Z[m].copy();P=shapely.points(x,y);s=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
    d=shapely.distance(P,Polygon(SAIRAN['shore']));C=np.array(SAIRAN['crest'],float);L=LineString(C[:,:2]);u=shapely.line_locate_point(L,P);c=np.interp(u,[L.project(Point(q)) for q in C[:,:2]],C[:,2]);e=shapely.distance(P,L)
    w=(1-s((d-32)/46))*s((y-4020)/80);h=h*(1-w)+SAIRAN['z']*w          # берег
    k=(1-s((e-15)/np.where(y>np.interp(x,C[:,0],C[:,1]),62,24)))*s((d-24)/8);k*=s((u-0)/50)*s((L.length-u)/50);h=np.maximum(h,h*(1-k)+c*k)   # гребень только поднимает
    Z[m]=h;near=np.zeros(Z.shape,bool);near[m]=(d<90)|(e<60);return Z,near
class Land:
    """высота и треугольник сетки в любой точке"""
    def __init__(s,f='data/all/terrain.npz'):
        d=np.load(f);s.X0,s.Y0,s.Z0=float(d['x0']),float(d['y0']),float(d['z0']);s.st=d['st'];s.ch=d['ch'];s.tri=d['tri'];s.vx=d['vx'];s.zone=Polygon(d['zone']);s.city=shapely.from_wkb(d['city'].tobytes())
    def leaf(s,x,y):
        u=(np.asarray(x,float).ravel()-s.X0)/GC;v=(np.asarray(y,float).ravel()-s.Y0)/GC;k=np.where(u>=v,0,1)
        for _ in range(2*K+1):
            m=s.st[k]==1
            if not m.any():break
            t=s.tri[k[m]];a,b,c=s.vx[t[:,0],:2],s.vx[t[:,1],:2],s.vx[t[:,2],:2];mm=(a+b)/2;d=c-mm;p=np.c_[u[m],v[m]]-mm;q=a-mm   # половина со стороны a — первый ребёнок
            k[m]=s.ch[k[m]]+((p*q).sum(1)<0)
        return k,u,v
    def H(s,x,y):
        k,u,v=s.leaf(x,y);t=s.tri[k];a,b,c=s.vx[t[:,0]],s.vx[t[:,1]],s.vx[t[:,2]];q,w=a[:,:2]-c[:,:2],b[:,:2]-c[:,:2];L=(q*q).sum(1);p=np.c_[u,v]-c[:,:2];i=(p*q).sum(1)/L;j=(p*w).sum(1)/L
        return (c[:,2]+i*(a[:,2]-c[:,2])+j*(b[:,2]-c[:,2])).reshape(np.shape(x))
if __name__=='__main__':
    T0=time.time();log=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True);Zn,adm=_zone();x0,y0,x1,y1=Zn.bounds;log('зона км2',round(Zn.area/1e6),'город',round(adm.area/1e6),'границы',[round(v) for v in Zn.bounds]);span=GC*(N-1);assert max(x1-x0,y1-y0)<span
    al=lambda v:float(np.floor(v/TILE)*TILE);X0=al((x0+x1-span)/2+TILE/2);Y0=al((y0+y1-span)/2+TILE/2);assert X0<x0 and Y0<y0 and X0+span>x1 and Y0+span>y1
    f=np.load('data/all/fab.npz');F=f['a'].astype('f8');t=f['t'];base=nd.gaussian_filter(F,2.2);r=np.sqrt(nd.gaussian_filter((F-base)**2,2.));w=np.clip((r-.5)/.9,0,1);w=w*w*(3-2*w);F=base*(1-w)+nd.gaussian_filter(F,.55)*w   # шум равнины убран, овраги и террасы остаются
    gx,gy=np.meshgrid(X0+np.arange(N)*GC,Y0+np.arange(N)*GC);Z=nd.map_coordinates(F,[(LAT0+gy/KY-t[5])/t[4]-.5,(LON0+gx/KX-t[2])/t[0]-.5],order=1,mode='nearest')
    Z0=float(nd.map_coordinates(F,[[(LAT0-t[5])/t[4]-.5],[(LON0-t[2])/t[0]-.5]],order=1)[0]);Z-=Z0;d=np.hypot(gx-13552,gy+4890);h=np.median(Z[d<90]);w=np.clip((d-190)/130,0,1);Z=h*(1-w)+Z*w;Z,lake=sairan(gx,gy,Z);Z,road=corridor.shape(gx,gy,Z);lake|=road   # дорога сквозь отрог: corridor.py
    sl=nd.gaussian_filter(np.hypot(*np.gradient(Z,GC)),10);w=np.clip((sl-.08)/.35,0,1);tol=np.where(lake,.12,.55+4.2*w)
    for q in((0,0),(-1,-1),(0,-1),(-1,0)):Z[q]=min(Z[q],3250)   # углы сетки далеко за краем карты; в файле высота корня — 16 бит
    # ошибка каждого узла и её подъём к родителям: гарантия сетки без щелей
    E=np.zeros((N,N));lv=[]
    A=np.array([[0,0],[N-1,N-1]]);B=np.array([[N-1,N-1],[0,0]]);C=np.array([[N-1,0],[0,N-1]]);full=[(A,B,C)]
    # корни: гипотенуза — диагональ
    for _ in range(2*K):
        a,b,c=full[-1];m=(a+b)//2;full.append((np.concatenate([c,b]) if 0 else np.stack([c,b],1).reshape(-1,2),np.stack([a,c],1).reshape(-1,2),np.repeat(m,2,0)))
    for l in range(2*K-1,-1,-1):
        a,b,c=full[l];m=(a+b)//2;e=abs((Z[a[:,1],a[:,0]]+Z[b[:,1],b[:,0]])/2-Z[m[:,1],m[:,0]])/tol[m[:,1],m[:,0]]
        if max(abs(a-c).max(),abs(b-c).max())>MAXLEG:e[:]=1e9
        if l<2*K-1:
            for p,q in((a,c),(b,c)):n=(p+q)//2;e=np.maximum(e,E[n[:,1],n[:,0]])
        np.maximum.at(E,(m[:,1],m[:,0]),e)
    del full;log('ошибки')
    vid=np.full((N,N),-1);VX=[];zq=[]
    def new(P,pred):
        k=vid[P[:,1],P[:,0]]<0;P=P[k];pred=pred[k];_,i=np.unique(P[:,1]*N+P[:,0],return_index=True);i=np.sort(i);P=P[i];pred=pred[i];z=np.round(Z[P[:,1],P[:,0]]*10).astype(int);n=sum(map(len,VX));vid[P[:,1],P[:,0]]=np.arange(n,n+len(P));VX.append(np.c_[P,z]);zq.append(z-pred)
    a=np.array([[0,0],[N-1,N-1]]);b=np.array([[N-1,N-1],[0,0]]);c=np.array([[N-1,0],[0,N-1]]);new(np.array([[0,0],[N-1,N-1],[N-1,0],[0,N-1]]),np.zeros(4,int));ST=[];TR=[];CH=[];n=0;cur=2
    shapely.prepare(Zn);z_=lambda P:np.vstack(VX)[vid[P[:,1],P[:,0]],2]
    while len(a):
        W=lambda p:np.c_[X0+p[:,0]*GC,Y0+p[:,1]*GC];tp=shapely.polygons(np.stack([W(a),W(b),W(c),W(a)],1));hit=shapely.intersects(Zn,tp);m=(a+b)//2;can=abs(a-b).max(1)>1;sp=hit&can&(E[m[:,1],m[:,0]]>1);st=np.where(sp,1,0);lf=hit&~sp;st[lf]=np.where(shapely.contains_properly(Zn,tp[lf]),2,3)
        TR.append(np.c_[vid[a[:,1],a[:,0]],vid[b[:,1],b[:,0]],vid[c[:,1],c[:,0]]]);ST.append(st);n+=len(a);CH.append(np.where(sp,n+2*(np.cumsum(sp)-1),-1));a,b,c,m=a[sp],b[sp],c[sp],m[sp]
        if len(a)==0:break
        new(m,(z_(a)+z_(b))>>1);a,b,c=np.stack([c,b],1).reshape(-1,2),np.stack([a,c],1).reshape(-1,2),np.repeat(m,2,0)
    st=np.concatenate(ST);tri=np.vstack(TR);ch=np.concatenate(CH);vx=np.vstack(VX).astype(float);vx[:,2]/=10;log('узлов',len(st),'треугольников',(st>=2).sum(),'краевых',(st==3).sum(),'вершин',len(vx))
    np.savez('data/all/terrain.npz',x0=X0,y0=Y0,z0=Z0,st=st,tri=tri,ch=ch,vx=vx,zone=np.array(Zn.exterior.coords),city=np.frombuffer(shapely.to_wkb(adm),'u1'));G=Land();rng=np.random.default_rng(1);P=rng.uniform([x0,y0],[x1,y1],(200000,2));P=P[shapely.contains_xy(Zn,*P.T)];tru=nd.map_coordinates(Z,[(P[:,1]-Y0)/GC,(P[:,0]-X0)/GC],order=1);e=abs(G.H(*P.T)-tru);ci=shapely.contains_xy(adm,*P.T)&(nd.map_coordinates(sl,[(P[:,1]-Y0)/GC,(P[:,0]-X0)/GC],order=1)<.1);log('ошибка сетки: город медиана',np.median(e[ci]).round(2),'95%',np.percentile(e[ci],95).round(2),'горы',np.median(e[~ci]).round(2),np.percentile(e[~ci],95).round(2))
    # край карты
    import mapbox_earcut as ec;ed=[];el=[];W=lambda q:np.c_[X0+q[:,0]*GC,Y0+q[:,1]*GC]
    for i in np.where(st==3)[0]:
        g=Polygon(W(vx[tri[i]])).intersection(Zn)
        for p in(g.geoms if hasattr(g,'geoms') else[g]):
            if p.geom_type!='Polygon' or p.area<1:continue
            c=np.array(p.exterior.coords)[:-1,:2];q=c[ec.triangulate_float64(c,np.array([len(c)],'u4')).reshape(-1,3)];s=(q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]);q[s<0]=q[s<0][:,::-1];ed.append(q);el+=[i]*len(q)
    ed=np.round((np.vstack(ed).reshape(-1,2)-[X0,Y0])*10).astype('<i4');pb=np.packbits(np.stack([(st>>1)&1,st&1],1).astype('u1').ravel()).tobytes();rz=np.concatenate(zq);assert abs(rz).max()<32767
    out=bytearray();o={}
    for k,v in dict(st=pb,z=rz.astype('<i2').tobytes(),ed=ed.tobytes(),el=np.array(el,'<u4').tobytes(),rim=np.round((np.array(shapely.segmentize(Zn.exterior,40).coords)-[X0,Y0])*10).astype('<i4').tobytes()).items():
        while len(out)%4:out.append(0)
        o[k]=len(out);out+=v
    h=json.dumps(dict(n=len(st),nv=len(vx),ne=len(el),nr=len(shapely.segmentize(Zn.exterior,40).coords),N=N,g=GC,x0=X0,y0=Y0,z0=Z0,tile=TILE,o=o,zone=np.round(np.array(Zn.simplify(20).exterior.coords)).astype(int).tolist()),separators=(',',':')).encode();h+=b' '*(-len(h)%4);g=gzip.compress(struct.pack('<I',len(h))+h+bytes(out),9);open('web/public/land.gzbin','wb').write(g);log('land МБ',round(len(g)/1e6,2))
