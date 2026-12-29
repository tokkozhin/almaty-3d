import sys,json,re,os,requests,time
from concurrent.futures import ThreadPoolExecutor as T
out=sys.argv[1];O='https://openaltimetry.earthdatacloud.nasa.gov/data/api/icesat2'
g=[]
for p in(1,2,3):
    e=requests.get('https://cmr.earthdata.nasa.gov/search/granules.json',params=dict(short_name='ATL08',bounding_box='76.6,43.0,77.2,43.45',page_size=200,page_num=p),timeout=60).json()['feed']['entry'];g+=e
    if len(e)<200:break
J=sorted({(x['time_start'][:10],int(re.search(r'_(\d{4})\d{4}_\d{3}_\d\d',x['title'])[1])) for x in g});print('dates',len(J),J[0],J[-1])
def f(j):
    d,t,p=j;fn=f'{out}/{p}_{d}_{t}.json'
    if os.path.exists(fn):return p,1
    for a in range(3):
        try:
            r=requests.get(f'{O}/{p}',params=dict(date=d,minx=76.6,miny=43.0,maxx=77.2,maxy=43.45,trackId=t,client='portal',outputFormat='json'),timeout=40)
            if r.ok:json.loads(r.text);open(fn,'w').write(r.text);return p,1
            m=r.status_code
        except Exception as x:m=type(x).__name__
        time.sleep(1)
    return p,f'{d} {m}'
import collections
with T(6) as ex:print(collections.Counter(ex.map(f,[(d,t,p) for d,t in J for p in('atl08','atl06')])).most_common(12))
