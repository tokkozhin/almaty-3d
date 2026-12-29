import json,urllib.request,hashlib,concurrent.futures as cf,math
c=json.load(urllib.request.urlopen("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"))
n=2**18;lat,lon=43.2016,76.8920
x=int((lon+180)/360*n);y=int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
def g(k):
    u=c[k]['itemURL'].format(level=18,row=y,col=x)
    for _ in range(3):
        try:
            b=urllib.request.urlopen(u,timeout=30).read();return k,hashlib.md5(b).hexdigest(),len(b),b
        except Exception as e:err=str(e)
    return k,'ERR '+err,0,b''
by={}
with cf.ThreadPoolExecutor(8) as ex:
    for k,h,l,b in ex.map(g,c):by.setdefault(h,[]).append((c[k]['itemTitle'][-11:-1],k,l,b))
out=[]
for h,v in sorted(by.items(),key=lambda a:min(a[1])[0]):
    v.sort(key=lambda a:a[0]);print(h[:12],len(v),v[0][0],v[-1][0],v[0][1],v[0][2])
    if v[0][2]>3000:
        open(f'data/wb/t_{v[0][0]}.jpg','wb').write(v[0][3]);ml=c[v[-1][1]]['metadataLayerUrl']
        q=f"{ml}/0/query?f=json&geometry={lon},{lat}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&returnGeometry=false"
        try:print('   ',[f['attributes'] for f in json.load(urllib.request.urlopen(q,timeout=30))['features']][:2])
        except Exception as e:print('   meta',e)
        out.append((v[0][0],v[0][1]))
json.dump(out,open('data/wb/versions.json','w'))
