# окно Алматы из интерферограмм LiCSAR (CEDA): python ifg.py track frame outdir
import rasterio,time,numpy as np,json,sys,os,datetime as D,collections
from rasterio.windows import from_bounds;from concurrent.futures import ThreadPoolExecutor as T
t,n,out=sys.argv[1:4];W=(76.62,43.02,77.18,43.44);f=lambda s:D.datetime.strptime(s,'%Y%m%d')
P=[p for p in json.load(open(n+'.pairs.json')) if p[:8]>='20160901'];d=lambda p:(f(p[9:])-f(p[:8])).days
Y=[p for p in P if 250<=d(p)<=800];S=[p for p in P if 24<=d(p)<=100]
rng=np.random.default_rng(1);pick=lambda a,k:list(rng.choice(a,min(k,len(a)),replace=False))
S.sort(key=lambda p:abs(d(p)-48));cnt=collections.Counter();s2=[]
for p in S:                     # короткие пары только для связности сети: до 4 на дату
    if cnt[p[:8]]<2 and cnt[p[9:]]<4:s2.append(p);cnt[p[:8]]+=1;cnt[p[9:]]+=1
Q=sorted(set(pick(Y,330)+s2));print(n,'всего',len(P),'длинных',len(Y),'коротких',len(s2),'берём',len(Q),flush=True)
B=f'/vsicurl/https://dap.ceda.ac.uk/neodc/comet/data/licsar_products/{t}/{n}/'
def g(p):
    fn=f'{out}/{n}_{p}.npz'
    if os.path.exists(fn):return'ok'
    for a in range(3):
        try:
            r=[]
            for e in('unw','cc'):
                with rasterio.open(f'{B}{p}/{p}.geo.{e}.tif') as s:w=from_bounds(*W,s.transform).round_offsets().round_lengths();r.append(s.read(1,window=w));tr=s.window_transform(w)
            np.savez(fn,u=r[0].astype('f4'),c=r[1],t=np.array(tr[:6]));return'ok'
        except Exception as x:m=str(x)[:60]
        time.sleep(2)
    return m
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT=40),T(4) as ex:print(collections.Counter(ex.map(g,Q)).most_common(5),flush=True)
