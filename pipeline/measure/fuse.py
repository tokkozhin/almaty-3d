"""Сверка источников по каждому зданию: OSM/Overture этажность, стерео, тень, статистическая оценка -> data/big/h.json"""
import boot
from common import *;import pickle,collections;from scipy.spatial import cKDTree
B=pickle.load(open('data/big/bld.pkl','rb'));P,M=B['P'],B['M'];n=len(P);me={int(k):v for k,v in json.load(open('data/big/meas.json')).items()};TG=json.load(open('data/big/btags.json'));xy=np.array([p.centroid.coords[0] for p in P]);ar=np.array([p.area for p in P])
tg=[TG.get('w'+m['id']) or TG.get('r'+m['id']) or {} if not m['ms'] else {} for m in M]
def num(s):
    try:v=float(str(s).replace(',','.').split()[0]);return v if v>0 else None
    except:return None
lev=np.array([num(t.get('building:levels')) or (m['f'] or np.nan) for t,m in zip(tg,M)],float);lev[(lev<1)|(lev>50)]=np.nan
hh=np.array([num(t.get('height')) or np.nan for t in tg],float);FL=lambda f:f*3.0+np.where(f>=12,2.5,np.where(f>2,1.2,.6))
fin=json.load(open('data/final.json'));st=np.full((n,2),np.nan);sh=np.full((n,2),np.nan)
for i,r in me.items():st[i]=r[0],r[1];sh[i]=r[2],r[3]
# калибровка замеров по домам с известной этажностью: линейная связь + местная поправка (без самого дома)
def calib(v,thr,nm):
    k=np.where(~np.isnan(v[:,0])&(v[:,1]>thr)&~np.isnan(lev)&(ar>200))[0];t=FL(lev[k]);a=v[k,0];w=np.ones(len(k));c=np.array([1.,0.])
    for _ in range(40):A=np.c_[a,np.ones(len(a))];s=np.sqrt(w);c=np.linalg.lstsq(A*s[:,None],t*s,rcond=None)[0];r=t-A@c;w=1/(1+(r/3.)**2)**1.5
    c[0]=np.clip(c[0],.85,1.12);c[1]=np.median((t-c[0]*a)[abs(t-c[0]*a-np.median(t-c[0]*a))<6]);r=t-c[0]*a-c[1];g=abs(r)<8;T=cKDTree(xy[k[g]]);rr=r[g]
    d,j=T.query(xy,k=min(16,g.sum()));q=np.where(d<1.,np.nan,1.)*np.where(d<900,1.,np.nan);loc_=np.nanmedian(rr[j]*q,1);loc_=np.nan_to_num(loc_)*np.minimum(1,np.nansum(q,1)/8)
    o=v[:,0]*c[0]+c[1]+loc_;e=o[k]-FL(lev[k]);print(nm,'домов для сверки',len(k),'коэф',c.round(2),'медиана |ошибки|',np.median(abs(e)).round(1),'м; в пределах 3 м',(abs(e)<3).mean().round(2),'6 м',(abs(e)<6).mean().round(2));return np.maximum(o,2.5)
import warnings;warnings.simplefilter('ignore')
S1=calib(st,1.0,'стерео');S2=calib(sh,1.2,'тень');src_old=B['src'];ml=np.array([h for h in B['H']]);Q=[];H=np.zeros(n);SR=[];cnt=collections.Counter()
isml=np.array([s=='оценка' for s in src_old]);dis=[]
for i in range(n):
    c=[]
    if not np.isnan(hh[i]) and 2<hh[i]<200:c.append((hh[i],3.,'OSM высота'))
    elif not np.isnan(lev[i]):c.append((float(FL(lev[i])),2.6,'OSM этажность'))
    r=fin.get(M[i]['id'])
    if r and r['src']=='вручную':H[i]=r['h'];Q.append(3);SR.append([['вручную по снимку',r['h'],1]]);cnt[3]+=1;continue
    if r and r['src']=='стерео' and r['m']>1. and ar[i]>150:c.append((r['h'],3.,'стерео 0,3 м'))
    elif not np.isnan(S1[i]) and st[i,1]>.7:c.append((S1[i],min(2.4,.5+.75*st[i,1]),'стерео'))
    if not np.isnan(S2[i]) and sh[i,1]>.9:c.append((S2[i],min(1.8,.75*sh[i,1]),'тень'))
    if isml[i]:c.append((ml[i],.9 if ar[i]>140 else 2.,'оценка'))
    if not c:c=[(ml[i],.5,'оценка')]
    a=np.array([x[0] for x in c]);w=np.array([x[1] for x in c]);tol=lambda v:max(3.2,.17*v);sc=[(w[abs(a-v)<=tol(v)].sum(),k) for k,v in enumerate(a)];k=max(sc)[1];g=abs(a-a[k])<=tol(a[k]);h=float((a[g]*w[g]).sum()/w[g].sum())
    if c[0][2]=='OSM высота' and g[0]:h=c[0][0]
    elif c[0][2]=='OSM этажность' and g[0]:h=.6*c[0][0]+.4*h
    ind={x[2].split()[0] for x,q in zip(c,g) if q};real=ind-{'оценка'};q_=3 if fin.get(M[i]['id'],{}).get('src')=='вручную' and 0 else 2 if len(real)>=2 else 1 if real else 0
    if real and (~g).any() and w[~g].max()>=1.6:
        q_=4;dis.append(i)
    if M[i]['c']=='roof':h=min(h,5)
    H[i]=round(h,1);Q.append(q_);SR.append([[x[2],round(float(x[0]),1),int(q)] for x,q in zip(c,g)]);cnt[q_]+=1
nm=['оценка','один источник','подтверждена','вручную','источники спорят'];tot=ar.sum();print({nm[k]:(v,f'{ar[np.array(Q)==k].sum()/tot:.0%} площади') for k,v in cnt.items()})
old=B['H'];b=ar>300;d=abs(H-old);print('крупных',b.sum(),'изменились >3 м:',(d[b]>3).sum(),'>10 м:',(d[b]>10).sum())
print('спор OSM против замеров, примеры:');
for i in sorted(dis,key=lambda i:-ar[i])[:14]:print('  ',tg[i].get('addr:street',''),tg[i].get('addr:housenumber',''),tg[i].get('name','')[:25],'→',H[i],SR[i])
json.dump(dict(H=H.tolist(),Q=Q,S=SR),open('data/big/h.json','w'),ensure_ascii=False)
