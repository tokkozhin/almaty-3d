import json,urllib.request,urllib.parse,concurrent.futures as cf,datetime
from shapely.geometry import Polygon,box,Point,mapping;from shapely.ops import unary_union
c=json.load(urllib.request.urlopen("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"));V=json.load(open('data/wb/versions.json'));B=box(76.8285,43.1550,76.9555,43.2482)
def g(a):
    d,k=a;p=urllib.parse.urlencode(dict(f='json',where='1=1',geometry='76.8285,43.1550,76.9555,43.2482',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='*',returnGeometry='true'))
    for l in(5,4,6):
        try:
            f=json.load(urllib.request.urlopen(c[k]['metadataLayerUrl']+f'/{l}/query?'+p,timeout=50)).get('features',[])
            if f:return d,f
        except Exception as e:err=e
    return d,[]
O={}
with cf.ThreadPoolExecutor(11) as ex:
    for d,f in ex.map(g,V):
        r={}
        for x in f:
            a=x['attributes'];s=a.get('SRC_DATE2') or a.get('SRC_DATE')
            if not isinstance(s,(int,float)):continue
            s=datetime.datetime.fromtimestamp(s/1000,datetime.UTC).date().isoformat() if s>3e8 else str(int(s));q=unary_union([Polygon(z).buffer(0) for z in x['geometry']['rings'] if len(z)>3]).intersection(B)
            r.setdefault(s+'|'+str(a.get('SRC_DESC')),[]).append(q)
        r={k:unary_union(v) for k,v in r.items()};O[d]={k:mapping(v) for k,v in r.items() if not v.is_empty};ce=Point(76.892,43.2016)
        print(d,{k:(round(v.area/B.area,2),'ЦЕНТР' if v.contains(ce) else '') for k,v in r.items() if v.area>.01*B.area})
json.dump(O,open('data/big/foot.json','w'))
