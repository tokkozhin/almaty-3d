import requests,json,glob,os,re,time,sys,collections
from concurrent.futures import ThreadPoolExecutor as T
O='https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2/atl03';B=dict(minx=76.74,miny=43.16,maxx=77.05,maxy=43.40)
J=[]
for f in glob.glob('is2/atl08_*'):
    j=json.load(open(f));n=sum(B['miny']<a[0]<B['maxy'] and B['minx']<a[1]<B['maxx'] for s in j['series'] for a in s['lat_lon_elev_canopy'])
    if n>20:J.append((f[10:20],f[21:-5]))
print(len(J),flush=True)
def g(j):
    fn=f'ph/{j[0]}_{j[1]}.json'
    if os.path.exists(fn):return'ok'
    for a in range(2):
        try:
            r=requests.get(O,params=dict(date=j[0],trackId=j[1],client='portal',outputFormat='json',photonConfidence='high',**B),timeout=80)
            if r.ok:json.loads(r.text);open(fn,'w').write(r.text);return'ok'
            m=str(r.status_code)+r.text[:80]
        except Exception as x:m=type(x).__name__
    return m
os.makedirs('ph',exist_ok=True)
with T(3) as ex:print(collections.Counter(ex.map(g,sorted(J))).most_common(5))
