"""Здания всего города: контуры OSM + Microsoft, высоты: замеры центра > OSM > оценка, обученная на домах с известной высотой -> data/all/bld.pkl"""
import boot
from common import *;import pickle,re,time,shapely,collections,pyarrow.parquet as pq;from terrain import Land,KX,KY;from scipy.spatial import cKDTree;from sklearn.ensemble import HistGradientBoostingRegressor as GB;from sklearn.model_selection import GroupKFold,cross_val_predict;from scipy import ndimage as nd
T0=time.time();log=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True);G=Land();shapely.prepare(G.zone)
t=pq.read_table('data/all/ov.parquet').to_pydict();g=shapely.from_wkb(np.array(t['g'],object));g=shapely.transform(g,lambda c:np.c_[(c[:,0]-LON0)*KX,(c[:,1]-LAT0)*KY]);k=shapely.contains(G.zone,shapely.centroid(g));ix=np.where(k)[0];g=g[ix];b=~shapely.is_valid(g);g[b]=shapely.buffer(g[b],0)
for i in np.where(shapely.get_type_id(g)!=3)[0]:g[i]=max(getattr(g[i],'geoms',[Polygon()]),key=lambda a:a.area,default=Polygon())
A=shapely.area(g);ms=np.array([t['src'][i][0]=='M' for i in ix]);k=A>=np.where(ms,25,14);g,A,ms,ix=g[k],A[k],ms[k],ix[k];log('зданий в зоне',len(g),'из них Microsoft',ms.sum())
O=pickle.load(open('data/all/osm.pkl','rb'));TG={s+str(i):t_ for s,i,t_,_ in O['area'] if 'building' in t_};del O
rid=[(re.match(r'([wr]\d+)@',t['rid'][i] or '') or [None,None])[1] for i in ix];ids=[r or 'm'+t['id'][i].replace('-','')[:20] for r,i in zip(rid,ix)];T=[TG.get(r,{}) for r in rid]
def num(s):
    try:v=float(str(s).replace(',','.').split()[0]);return v if v>0 else np.nan
    except:return np.nan
fl=np.array([num(a.get('building:levels')) if 'building:levels' in a else (t['f'][i] or np.nan) for a,i in zip(T,ix)],float);fl[(fl<1)|(fl>50)]=np.nan;hh=np.array([num(a.get('height')) if 'height' in a else (t['height'][i] or np.nan) for a,i in zip(T,ix)],float);hh[(hh<2)|(hh>400)]=np.nan;cl=[a.get('building') or t['class'][i] or '' for a,i in zip(T,ix)]
# замеры центрального района
B=pickle.load(open('data/big/bld.pkl','rb'));HJ=json.load(open('data/big/h.json'));old={}
for m,h,q,s in zip(B['M'],HJ['H'],HJ['Q'],HJ['S']):old.setdefault('m'+m['id'].replace('-','')[:20] if m['ms'] else m['id'],(h,q,s))
del B;O_=[old.get(i if i[0]=='m' else i[1:]) for i in ids];log('совпало с замеренным центром',sum(o is not None for o in O_),'с OSM тегами',sum(bool(a) for a in T))
xy=shapely.get_coordinates(shapely.centroid(g));f=np.load('data/all/fab.npz');z=np.load('data/all/dem.npz');D=z['a']-f['a'];tt=f['t'];sm=lambda a:nd.map_coordinates(a,[(LAT0+xy[:,1]/KY-tt[5])/tt[4]-.5,(LON0+xy[:,0]/KX-tt[2])/tt[0]-.5],order=1,mode='nearest')
gb=pickle.load(open('data/all/gba.pkl','rb'));GBA=np.array([gb.get(int(i[1:]),(np.nan,np.nan)) if i[0]=='w' else (np.nan,np.nan) for i in ids],float);del gb
mr=shapely.minimum_rotated_rectangle(g);c=[shapely.get_coordinates(m) for m in mr];sd=np.array([sorted((np.hypot(*(q[1]-q[0])),np.hypot(*(q[2]-q[1]))))[::-1] if len(q)>3 else (0,0) for q in c]);nn=cKDTree(xy).query(xy,40)[1]
y=fl.copy();wt=np.ones(len(g));m=np.array([o is not None and o[1] in(1,2,3) and any(a[2] and a[0]!='оценка' for a in o[2]) for o in O_]);k=m&np.isnan(y);y[k]=np.array([max(1,(O_[i][0]-1)/3.05) for i in np.where(k)[0]]);k=np.isnan(y)&~np.isnan(hh);y[k]=np.maximum(1,(hh[k]-1)/3.05)
CL=['apartments','house','detached','residential','retail','commercial','school','kindergarten','office','garages','industrial','warehouse','university','hospital'];X=np.c_[np.log(A),sd,A/np.maximum(sd.prod(1),1),shapely.get_num_coordinates(g),GBA,sm(nd.gaussian_filter(D,.6)),sm(nd.maximum_filter(D,3)),sm(nd.gaussian_filter(D,4)),A[nn[:,1:12]].mean(1),(A[nn]>300).mean(1),np.nanmedian(np.where(np.isnan(GBA[nn[:,1:20],0]),0,GBA[nn[:,1:20],0]),1),[[q==v for v in CL] for q in cl],ms,xy/1000]
K=np.where(~np.isnan(y))[0];rng=np.random.default_rng(2)
if len(K)>45000:K=np.sort(rng.choice(K,45000,False))
mk=lambda:GB(loss='absolute_error',max_iter=260,learning_rate=.07,max_leaf_nodes=28,min_samples_leaf=15);gr=(np.floor(xy[K,0]/600)*1000+np.floor(xy[K,1]/600)).astype(int);cv=np.exp(cross_val_predict(mk(),X[K],np.log(y[K]),groups=gr,cv=GroupKFold(4),n_jobs=4))
R=np.hypot(*xy[K].T);kn=~np.isnan(fl[K]);log('обучение на',len(K))
for n_,q in(('центр',kn&(R<5000)),('остальной город',kn&(R>=5000))):
    e=abs(cv-y[K])[q];print(' ',n_,q.sum(),'домов: медиана ошибки, этажей',np.median(e).round(2),'в пределах 1',(e<=1).mean().round(2),'2',(e<=2).mean().round(2),{f'{a}-{b}':(int((s:=(y[K][q]>=a)&(y[K][q]<=b)).sum()),np.median(cv[q][s]).round(1)) for a,b in((1,2),(3,5),(6,9),(10,16),(17,50))})
pr=np.exp(mk().fit(X[K],np.log(y[K])).predict(X));FL=lambda n:n*3.0+(2.5 if n>=12 else 1.2 if n>2 else .6);H=np.zeros(len(g));Q=np.zeros(len(g),int);S=[]
for i in range(len(g)):
    o=O_[i]
    if o and o[1]>0:H[i],Q[i]=o[0],o[1];S.append('; '.join(f"{a.replace('стерео 0,3 м','стерео детальное')}: {v:g} м"+('' if u else ' (отброшено)') for a,v,u in o[2] if a!='оценка'));continue
    if hh[i]==hh[i]:H[i]=hh[i];Q[i]=1;S.append(f'OSM высота: {hh[i]:g} м')
    elif fl[i]==fl[i]:H[i]=FL(fl[i]);Q[i]=1;S.append(f'OSM этажность: {H[i]:g} м')
    else:
        n=pr[i]
        if A[i]<45:n=1
        elif A[i]<130 and sd[i,0]<18:n=min(n,2)
        H[i]=FL(max(1,round(n)));S.append('')
        if cl[i] in('garages','garage'):H[i]=min(H[i],3.6)
    if cl[i]=='roof':H[i]=min(H[i],5)
tot=A.sum();log({n_:f'{A[Q==q].sum()/tot:.0%}' for q,n_ in enumerate(('оценка','один источник','подтверждена','вручную','спор'))},'домов с источником',(Q>0).sum());pickle.dump(dict(P=list(g),H=H,Q=Q,S=S,id=ids,ms=ms,T=T,name=[t['name'][i] for i in ix],cl=cl,fl=np.nan_to_num(fl).astype(int)),open('data/all/bld.pkl','wb'));log('готово')
