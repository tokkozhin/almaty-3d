import json,urllib.request,urllib.parse,concurrent.futures as cf,datetime
c=json.load(urllib.request.urlopen("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"));V=json.load(open('data/wb/versions.json'))
J=[(d,k,l,x) for d,k in V for l in range(0,14) for x in(76.8885,76.8962)]
def g(a):
    d,k,l,x=a;p=urllib.parse.urlencode(dict(f='json',where='1=1',geometry=json.dumps(dict(x=x,y=43.2025,spatialReference=dict(wkid=4326))),geometryType='esriGeometryPoint',inSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='false'))
    try:return a,[f['attributes'] for f in json.load(urllib.request.urlopen(c[k]['metadataLayerUrl']+f'/{l}/query?'+p,timeout=25)).get('features',[])]
    except Exception as e:return a,str(e)[:60]
O={}
with cf.ThreadPoolExecutor(20) as ex:
    for (d,k,l,x),r in ex.map(g,J):
        if isinstance(r,list):
            for f in r:
                s=f.get('SRC_DATE2') or f.get('SRC_DATE');s=datetime.datetime.fromtimestamp(s/1000,datetime.UTC).isoformat() if isinstance(s,(int,float)) and s>3e7 else s
                O.setdefault((d,x),{}).setdefault((str(s),f.get('SRC_DESC'),f.get('SRC_RES'),f.get('SRC_ACC')),[]).append(l)
        elif l==0 and x<76.89:print(d,r)
for k in sorted(O):print(k,O[k])
