"""Высоты зданий на 5 км: стерео (центр) > OSM height > OSM этажность > оценка по обучению на домах с известной этажностью."""
import boot
from common import *;import re,time,shapely;from scipy import ndimage as nd;from scipy.spatial import cKDTree
from sklearn.ensemble import HistGradientBoostingRegressor as GB;from sklearn.model_selection import cross_val_predict
T0=time.time();RAD=5000
# рельеф: DSM -> земля
d=np.load('data/big/dem.npz');A=d['a'].astype('f8');t=d['t'];px_=np.array([t[0]*KX,-t[4]*KY]);x0=(t[2]+t[0]/2-LON0)*KX;y0=(t[5]+t[4]/2-LAT0)*KY
G=A.copy()
for _ in range(3):
    lo=nd.gaussian_filter(nd.percentile_filter(G,22,size=(9,11)),(2.2,2.9));w=np.where(A-lo>2.0,.02,1.);G=nd.gaussian_filter(np.where(w>.5,A,lo)*1.,1.0)
G=nd.gaussian_filter(nd.gaussian_filter(np.where(A-lo>2.5,lo,A),1.6),1.2);np.savez('data/big/dtm.npz',g=G.astype('f4'),x0=x0,y0=y0,dx=px_[0],dy=px_[1])
def samp(a,x,y,o=1):return nd.map_coordinates(a,[(y0-np.asarray(y))/px_[1],(np.asarray(x)-x0)/px_[0]],order=o,mode='nearest')
OV=json.load(open('data/big/ov.json'));gba=json.load(open('data/big/gba.json'));fin=json.load(open('data/final.json'));P=[];M=[]
for o in OV:
    g=o['g'];pl=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    for q in pl:
        R=[[loc(b,a) for a,b in r] for r in q]
        if len(R[0])<4:continue
        p=Polygon(R[0],R[1:]).buffer(0)
        if p.is_empty:continue
        if p.geom_type!='Polygon':p=max(p.geoms,key=lambda a:a.area)
        c=p.centroid
        if p.area<12 or np.hypot(c.x,c.y)>RAD:continue
        m=re.match(r'[wr](\d+)@',o['rid'] or '');P.append(p);M.append(dict(id=m[1] if m else o['id'],h=o['h'],f=o['f'],ms=o['src'][0]=='M',c=o['c'] or ''))
print('зданий в радиусе 5 км',len(P),round(time.time()-T0))
xy=np.array([p.centroid.coords[0] for p in P]);ar=np.array([p.area for p in P]);DZ=nd.maximum_filter(A-G,3)
CL=['apartments','house','detached','residential','retail','commercial','school','kindergarten','office','garages','industrial','roof','university','hospital'];mr=[p.minimum_rotated_rectangle for p in P]
def sides(m):
    c=np.array(m.exterior.coords) if m.geom_type=='Polygon' else np.zeros((4,2));a,b=np.hypot(*(c[1]-c[0])),np.hypot(*(c[2]-c[1]));return max(a,b),min(a,b)
sd=np.array([sides(m) for m in mr]);gb=np.array([gba.get(m['id'],[np.nan,np.nan]) for m in M],float)
f=np.array([m['f'] if m['f'] else np.nan for m in M],float);known=~np.isnan(f)&(f>0)&(f<45)
tr=cKDTree(xy);nn=tr.query(xy,60)[1];nb=np.stack([np.nanmean(np.where(ar[nn]>200,ar[nn],np.nan),1),ar[nn[:,1:12]].mean(1),(ar[nn]>300).mean(1),np.nanmedian(gb[nn[:,1:20],0],1)],1)
X=np.c_[np.log(ar),sd,ar/np.maximum(sd.prod(1),1),[len(p.exterior.coords) for p in P],gb,samp(A-G,*xy.T),samp(DZ,*xy.T),nb,[[m['c']==k for k in CL] for m in M],[m['ms'] for m in M],xy/1000]
k=np.where(known)[0];bl=(np.floor(xy[k,0]/400)*1000+np.floor(xy[k,1]/400)).astype(int)
from sklearn.model_selection import GroupKFold
mk=lambda:GB(loss='absolute_error',max_iter=350,learning_rate=.06,max_leaf_nodes=24,min_samples_leaf=12)
cv=np.exp(cross_val_predict(mk(),X[k],np.log(f[k]),groups=bl,cv=GroupKFold(5)));e=abs(cv-f[k]);print('проверка на чужих кварталах: медиана ошибки, этажей',np.median(e).round(2),'в пределах 1 эт',(e<=1).mean().round(2),'2 эт',(e<=2).mean().round(2))
for a,b in((1,2),(3,5),(6,9),(10,16),(17,40)):s=(f[k]>=a)&(f[k]<=b);print(f'  {a}-{b} эт n={s.sum()} медиана оценки {np.median(cv[s]):.1f} ошибка {np.median(e[s]):.1f}')
pr=np.exp(mk().fit(X[k],np.log(f[k])).predict(X));H=np.zeros(len(P));src=[]
for i,m in enumerate(M):
    r=fin.get(m['id'])
    if r and r['src'] in('стерео','вручную') and r['m']>1.:H[i]=r['h'];s='измерено'
    elif m['h'] and 2<m['h']<200:H[i]=m['h'];s='OSM высота'
    elif known[i]:H[i]=f[i]*3.05+(1. if f[i]>2 else .6);s='OSM этажность'
    else:
        n=pr[i]
        if ar[i]<45:n=1
        elif ar[i]<130 and sd[i,0]<18:n=min(n,2)
        n=max(1,round(n));H[i]=n*3.05+(1. if n>2 else .6);s='оценка'
        if m['c'] in('garages','garage','roof'):H[i]=min(H[i],3.6)
    if m['c']=='roof':H[i]=min(H[i],5)
    src.append(s)
import collections,pickle;print(collections.Counter(src));w=collections.Counter()
for s,a in zip(src,ar):w[s]+=a
print('по площади',{k:round(v/ar.sum(),2) for k,v in w.items()});pickle.dump(dict(P=P,H=H,src=src,M=M),open('data/big/bld.pkl','wb'));print(round(time.time()-T0),'s; рельеф под центром',samp(G,[0],[0]))
