"""Чистая белая модель, радиус 5 км. Контуры зданий и слои земли -> web/public/city.gzbin, ao.webp"""
from common import *;import pickle,shapely,time,gzip,os,struct,mapbox_earcut as ec,collections;from scipy import ndimage as nd;from shapely import affinity;from shapely.strtree import STRtree
T0=time.time();RAD=5000;TILE=1000;GC=40;rng=np.random.default_rng(3);log=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True)
disc=Point(0,0).buffer(RAD,quad_segs=64);z=np.load('data/big/dtm.npz');Zc=None
def dtm(x,y):return nd.map_coordinates(z['g'],[(z['y0']-np.asarray(y,float))/z['dy'],(np.asarray(x,float)-z['x0'])/z['dx']],order=1,mode='nearest')
NG=2*(RAD+GC)//GC+1;ax=-(RAD+GC)+np.arange(NG)*GC;gx,gy=np.meshgrid(ax,ax);Z=dtm(gx,gy);Z0=float(dtm([0],[0])[0]);Z=Z-Z0;log('рельеф',Z.shape,Z.min().round(),Z.max().round())
def H(x,y):   # высота на тех же треугольниках, что и сетка рельефа
    u=(np.asarray(x,float)+RAD+GC)/GC;v=(np.asarray(y,float)+RAD+GC)/GC;i=np.clip(u.astype(int),0,NG-2);j=np.clip(v.astype(int),0,NG-2);a,b=u-i,v-j;p,q,r,s=Z[j,i],Z[j,i+1],Z[j+1,i],Z[j+1,i+1]
    return np.where(a>=b,p+(q-p)*a+(s-q)*b,p+(s-r)*a+(r-p)*b)
def parts(g):
    if g is None or g.is_empty:return[]
    return[p for p in(g.geoms if hasattr(g,'geoms') else[g]) if p.geom_type=='Polygon' and p.area>.05]
U=lambda a:shapely.union_all([p for p in a if p is not None and not p.is_empty]) if a else Polygon()
EL=json.load(open('data/big/l.json'))['elements'];RE=json.load(open('data/big/r.json'))['elements'];W=json.load(open('data/big/w.json'))
def area(f):
    o=[]
    for e in EL:
        if e['type']!='node' and f(e['tags']):
            try:p=polys(e)
            except Exception:p=None
            if p is not None and not p.is_empty and p.intersects(disc):o.append(p)
    return o
B=pickle.load(open('data/big/bld.pkl','rb'));bt=STRtree(B['P'])
# --- дороги по измеренной ширине
MJ=('motorway','trunk','primary','secondary','tertiary','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link');maj=[];loc_=[];walk=[];lines=[]
for e in RE:
    t=e['tags'];k=t.get('highway');g=e.get('geometry')
    if e['type']!='way' or not g or len(g)<2:continue
    c=line(g);l=LineString(c)
    if not l.intersects(disc) or t.get('tunnel') in('yes','building_passage') or k in('corridor','construction','proposed'):continue
    w=W.get(str(e['id']))
    if w:
        (maj if k in MJ else loc_).append(l.buffer(w['w']/2,quad_segs=4));lines.append((l,w['w'],w['s'],t.get('name',''),t.get('lanes',''),k in MJ,t.get('oneway')=='yes'))
    elif k in('pedestrian',) or (k in('footway','path','cycleway') and t.get('footway')!='crossing'):
        if t.get('area')=='yes' and len(c)>3:walk.append(Polygon(c).buffer(0))
        else:walk.append(l.buffer({'pedestrian':3}.get(k,1.1),cap_style=2,quad_segs=2))
isl=U([polys(e) for e in RE if e['tags'].get('area:highway')=='traffic_island'])
R1=U(maj).difference(isl).intersection(disc);R2=U(loc_).difference(R1).intersection(disc);log('дороги км2',round(R1.area/1e6,2),round(R2.area/1e6,2))
PK=U(area(lambda t:t.get('amenity')=='parking' and t.get('parking') not in('underground','multi-storey'))).intersection(disc)
rv=[LineString(line(e['geometry'])).buffer({'river':5,'canal':3,'stream':1.5}[e['tags']['waterway']],quad_segs=3) for e in EL if e['type']=='way' and e['tags'].get('waterway') in('river','canal','stream') and not e['tags'].get('tunnel')]
WA=U(area(lambda t:t.get('natural')=='water' or t.get('leisure')=='swimming_pool')+rv).intersection(disc).difference(R1)
woodL=area(lambda t:t.get('natural')=='wood' or t.get('landuse') in('forest','orchard'));GR=U(woodL+area(lambda t:t.get('landuse') in('grass','meadow','cemetery','flowerbed') or t.get('natural') in('grassland','scrub') or t.get('leisure') in('park','garden')));PT=U(area(lambda t:t.get('leisure') in('pitch','track')))
top=R1.union(R2);PK=PK.difference(top);GR=GR.intersection(disc).difference(top.union(PK).union(WA));PT=PT.intersection(disc).difference(top);GR=GR.difference(PT);WK=U(walk).intersection(disc).difference(top.union(WA));log('слои готовы')
# --- разрезка по треугольникам рельефа, чтобы слои лежали строго на земле
TR=[];
for j in range(NG-1):
    for i in range(NG-1):
        a,b=ax[i],ax[j]
        if min(np.hypot(a+GC*u,b+GC*v) for u in(0,1) for v in(0,1))>RAD:continue
        TR+=[((a,b),(a+GC,b),(a+GC,b+GC)),((a,b),(a+GC,b+GC),(a,b+GC))]
TP=shapely.polygons(np.array([t+(t[0],) for t in TR],float));TT=STRtree(TP);log('треугольников земли',len(TP))
tiles=collections.defaultdict(lambda:collections.defaultdict(list));key=lambda x,y:(int((x+6000)//TILE),int((y+6000)//TILE))
def layer(g,k,tol=.12):
    n=0
    for p in parts(g):
        p=p.simplify(tol)
        for q in parts(p if p.is_valid else p.buffer(0)):
            I=TT.query(q,predicate='intersects');shapely.prepare(q)
            for r,tp in zip(shapely.intersection(q,TP[I]),TP[I]):
                for s in parts(r):
                    if s.area<.15:continue
                    s=shapely.geometry.polygon.orient(s);rs=[np.array(a.coords)[:-1,:2] for a in[s.exterior,*s.interiors]];v=np.vstack(rs)
                    ix=ec.triangulate_float64(v,np.cumsum([len(a) for a in rs]).astype(np.uint32)).reshape(-1,3)
                    if len(ix)==0:continue
                    c=v[ix];sg=(c[:,1,0]-c[:,0,0])*(c[:,2,1]-c[:,0,1])-(c[:,1,1]-c[:,0,1])*(c[:,2,0]-c[:,0,0]);ix[sg<0]=ix[sg<0][:,::-1];tc=tp.centroid;tiles[key(tc.x,tc.y)][k].append((v,ix));n+=len(ix)
    log('слой',k,n)
for k,g,tol in((1,GR,.5),(2,PK,.3),(3,WK,.25),(4,PT,.3),(5,WA,.3),(6,R2,.12),(7,R1,.08)):layer(g,k,tol)
# --- здания: контур + высота
def shp(p):
    p=p.simplify(.25);return shapely.geometry.polygon.orient(p) if p.geom_type=='Polygon' and p.is_valid else None
mega=affinity.translate(polys([e for e in OSM if e.get('tags',{}).get('shop')=='mall' and e['id']==207798752][0]),0,0);bld=collections.defaultdict(list);HB=[];nb=0;NI=[k for k in('1165307927','1165307928')]
for p,h,m,s in zip(B['P'],B['H'],B['M'],B['src']):
    if m['id']=='207798752' or m['id'] in NI:continue
    if m['ms'] and (p.area<25 or p.intersection(R1).area>.15*p.area):continue
    q=shp(p)
    if q is None:continue
    if p.area<14:continue
    c=q.centroid;zb=float(H(*np.array(q.exterior.coords).T[:2]).min()) ;zt=float(H(c.x,c.y))+h;bld[key(c.x,c.y)].append((q,zb-1.,zt));HB.append((q,h));nb+=1
log('зданий',nb)
# --- деревья только из OSM
trees=[];cell=set();bad=U([top.buffer(.5),WA,PT]);shapely.prepare(bad)
def cand(P,hmin,hmax,d,strict=True):
    P=np.asarray(P,float).reshape(-1,2);P=P[np.hypot(*P.T)<RAD-3]
    if len(P)==0:return
    if strict:P=P[~shapely.contains_xy(bad,*P.T)]
    hit=set(bt.query(shapely.points(P),predicate='intersects')[0].tolist())
    for i,(x,y) in enumerate(P):
        k=(int(x//d),int(y//d))
        if i in hit or (k,d) in cell:continue
        cell.add((k,d));trees.append((x,y,rng.uniform(hmin,hmax)))
cand([loc(e['lat'],e['lon']) for e in EL if e['type']=='node' and e['tags'].get('natural')=='tree'],6,10,1,False)
for e in EL:
    if e['tags'].get('natural')=='tree_row' and e['type']=='way':l=LineString(line(e['geometry']));cand([l.interpolate(s).coords[0] for s in np.arange(0,l.length,7)],7,11,4,False)
for p in woodL:
    x0,y0,x1,y1=p.bounds;n=int(min(p.area/70*(p.envelope.area/max(p.area,1)),60000));P=rng.uniform([x0,y0],[x1,y1],(n,2));P=P[shapely.contains_xy(p,*P.T)];cand(P,6,12,8)
log('деревьев',len(trees))
# --- MEGA и колесо: отдельная геометрия без текстур
S_=np.load('data/mega_mesh.npy');S_=S_[(S_[:,3:6]!=0).any(1)] if 0 else S_
S_[:,2]+=H(S_[:,0],S_[:,1])*0+float(H(20,0))
# --- запись
out=bytearray();tb=[];I2=lambda a:np.asarray(np.round(a),'<i2').tobytes()
def pad():
    while len(out)%4:out.append(0)
hdr=[];ks=sorted(set(tiles)|set(bld))
tt=collections.defaultdict(list)
for t in trees:tt[key(t[0],t[1])].append(t)
for k in ks:
    ox,oy=k[0]*TILE-6000+TILE/2,k[1]*TILE-6000+TILE/2;r=dict(x=ox,y=oy,L={})
    for ly in sorted(tiles[k]):
        V=[];I=[];n=0
        for v,ix in tiles[k][ly]:V.append(v);I.append(ix+n);n+=len(v)
        V=np.round((np.vstack(V)-[ox,oy])*50).astype('i4');I=np.vstack(I);u,inv=np.unique(V,axis=0,return_inverse=True);I=inv.ravel()[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
        _,f=np.unique(I.ravel(),return_index=True);o=np.argsort(f);rk=np.empty(len(o),int);used=np.unique(I.ravel());mp=np.full(len(u),-1);mp[used[o]]=np.arange(len(o));u=u[used[o]];I=mp[I]
        pad();r['L'][ly]=[len(out),len(u),I.size];out+=np.diff(u,axis=0,prepend=0).T.astype('<i4').astype('<i2').tobytes();pad();out+=np.diff(I.ravel(),prepend=0).astype('<i4').tobytes()
    b=bld.get(k,[]);rn=[];pt=[];hh=[]
    for q,zb,zt in b:
        rs=[q.exterior,*q.interiors];rn.append(len(rs));hh+=[round(zb*10),round(zt*10)]
        for a in rs:c=np.array(a.coords)[:-1,:2];rn.append(len(c));pt.append(c-[ox,oy])
    P=np.vstack(pt)*20 if pt else np.zeros((0,2));pad();r['B']=[len(out),len(b),len(rn),len(P)];out+=np.array(rn,'<u2').tobytes();out+=np.array(hh,'<i2').tobytes();P=np.round(P).astype(int);out+=np.diff(P,axis=0,prepend=0).T.astype('<i2').tobytes()
    a=np.array(tt.get(k,[]),float).reshape(-1,3);pad();r['T']=[len(out),len(a)];out+=np.c_[(a[:,:2]-[ox,oy])*20,a[:,2]*20].T.round().astype('<i2').tobytes();hdr.append(r)
pad();zz=len(out);q=np.round(Z*10).astype(int);out+=np.diff(q,axis=1,prepend=0).astype('<i2').tobytes();pad();mm=len(out);u,inv=np.unique(np.c_[np.round(S_[:,:3]*40),np.round(S_[:,3:6]*120)].astype(int),axis=0,return_inverse=True);inv=inv.ravel();_,f=np.unique(inv,return_index=True);o=np.argsort(f);rk=np.empty_like(o);rk[o]=np.arange(len(o));u=u[o];out+=u.astype('<i2').tobytes();pad();mi=len(out);out+=rk[inv].astype('<u4').tobytes()
# справочник улиц для подсказки
nm={};rd=[]
pad();ln=len(out);src=['замер участка','замер улицы','полосы x норма','типовая','тег OSM'];pc=0;buf=[]
for l,w,s,n,L,mj,ow in lines:
    c=np.round(np.array(l.simplify(.8).coords)[:,:2]*2).astype(int)
    if abs(c).max()>32000:continue
    rd.append([nm.setdefault(n,len(nm)),round(w*10),src.index(s),int(L) if str(L).isdigit() else 0,int(ow),len(c)]);buf.append(c)
c=np.vstack(buf);out+=c.T.astype('<i2').tobytes()
H_=json.dumps(dict(ng=NG,gc=GC,rad=RAD,z=zz,mega=[mm,len(u),mi,len(inv)],tiles=hdr,names=list(nm),src=src,roads=rd,rp=[ln,len(c)]),ensure_ascii=False,separators=(',',':')).encode();H_+=b' '*((-len(H_))%4)
raw=struct.pack('<I',len(H_))+H_+bytes(out);os.makedirs('web/public',exist_ok=True);g=gzip.compress(raw,9);open('web/public/city.gzbin','wb').write(g);log('city МБ',round(len(raw)/1e6,1),'сжато',round(len(g)/1e6,2))
# --- мягкое затенение земли
from rasterio.features import rasterize;from rasterio.transform import from_origin;from PIL import Image
n=4096;R=2*RAD/n;hm=rasterize(sorted(HB+[(mega,16)],key=lambda a:a[1]),out_shape=(n,n),transform=from_origin(-RAD,RAD,R,R),fill=0,dtype='float32');sky=np.zeros_like(hm);p=np.pad(hm,32)
for a in np.arange(10)*2*np.pi/10+.2:
    mx=np.zeros_like(hm)
    for r in(3,6,10,16,25,38,55):i,j=int(round(r/R*np.sin(a))),int(round(r/R*np.cos(a)));mx=np.maximum(mx,(p[32+i:32+i+n,32+j:32+j+n]-hm)/r)
    sky+=1-mx/np.sqrt(1+mx*mx)
Image.fromarray((np.clip(nd.gaussian_filter(sky/10,.8),0,1)*255).astype('u1')).save('web/public/ao.webp',quality=45,method=5);log('ao МБ',os.path.getsize('web/public/ao.webp')/1e6)
