import urllib.request,urllib.parse,json,time,concurrent.futures as cf
M=["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter","https://overpass.kumi.systems/api/interpreter"]
S,W,N,E=42.953,76.655,43.242,77.195
J=[('air',f'way["aerialway"]({S},{W},{N},{E});way["piste:type"]({S},{W},{N},{E});')]
sl=[(42.953,43.10,76.655,77.195),(43.10,43.16,76.655,76.80),(43.10,43.16,76.80,76.92),(43.10,43.16,76.92,77.04),(43.10,43.16,77.04,77.195),(43.16,43.20,76.655,76.80),(43.16,43.20,76.92,77.00),(43.16,43.20,77.00,77.195),(43.20,43.242,76.945,77.04),(43.20,43.242,77.04,77.195)]
J+=[(f'h{i}',f'way["highway"]({a},{c},{b},{d});') for i,(a,b,c,d) in enumerate(sl)]+[('x',f'relation["type"="restriction"]({S},{W},{N},{E});node["highway"="traffic_signals"]({S},{W},{N},{E});')]
def go(a):
    n,j=a;k,b=j
    for i in range(7):
        try:
            d=json.loads(urllib.request.urlopen(urllib.request.Request(M[(i+n)%3],urllib.parse.urlencode({'data':'[out:json][timeout:60];('+b+');out body'+('' if k=='x' else ' geom')+' qt;'}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=65).read())
            if 'remark' in d and not d['elements']:raise RuntimeError(d['remark'][:40])
            print(k,len(d['elements']),flush=True);return k,d['elements']
        except Exception as e:print(k,i,str(e)[:50],flush=True);time.sleep(4+4*i)
    return k,None
with cf.ThreadPoolExecutor(3) as ex:R=dict(ex.map(go,enumerate(J)))
bad=[k for k,v in R.items() if v is None];r={}
for k,v in R.items():
    if k!='x':
        for e in v or []:r[e['id']]=e
json.dump(dict(elements=list(r.values())),open('data/big/mr.json','w'));json.dump(dict(elements=R['x'] or []),open('data/big/mx.json','w'));print('дорог',len(r),'не удалось',bad)
