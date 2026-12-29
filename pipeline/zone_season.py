"""Те же места в другие сезоны (Esri Wayback, z18) → data/zones/<id>/spring.jpg, autumn.jpg и season.json. По ним zone_trees.py отличает породы:
на съёмке 20–21 марта 2026 листвы нет и зелены только хвойные, в сентябре–октябре 2025 рано желтеют берёзы и клёны. Запуск: python district.py season <id>…
В горах (Медеу, Шымбулак) других сезонов нет: там вернётся тот же летний кадр, same=true."""
import boot
import sys,io,os,json,time,urllib.request,concurrent.futures as cf,requests
from PIL import Image
from zone_sat import tile
from zoneinfo import Zone
DATES=dict(spring='2026-09-24',autumn='2026-04-30');Z=18   # дата версии Wayback, а не съёмки
def bare(c,V):
    """Где весенний снимок и правда без листвы: контуры мартовских съёмок → data/wb/bare.json (метры). На окраинах и в горах версия собрана из летних кадров."""
    from shapely.geometry import Polygon,mapping
    from shapely.ops import unary_union
    from zoneinfo import every,lonlat,xy
    B=[Zone(i).box for i in every()];a=lonlat(min(b[0] for b in B),min(b[1] for b in B));b=lonlat(max(b[2] for b in B),max(b[3] for b in B));on,off=[],[]
    p=dict(f='json',where='1=1',geometry=json.dumps(dict(xmin=a[0],ymin=a[1],xmax=b[0],ymax=b[1],spatialReference=dict(wkid=4326))),geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,spatialRel='esriSpatialRelIntersects',outFields='SRC_DATE2',returnGeometry='true',geometryPrecision=6)
    for f in requests.get(c[V[DATES['spring']]]['metadataLayerUrl']+'/4/query',params=p,timeout=60).json()['features']:
        R=[[xy(*q) for q in g] for g in f['geometry']['rings']];g=Polygon(R[0],R[1:]).buffer(0);(on if time.gmtime(f['attributes']['SRC_DATE2']/1000)[:2]==(2026,3) else off).append(g)
    on,off=unary_union(on),unary_union(off);print('без листвы',round(on.area/1e6),'км², с перекрытием других съёмок',round(on.intersection(off).area/1e6,1))
    with open('data/wb/bare.json','w') as f:json.dump(mapping(on.difference(off).buffer(-10).simplify(2)),f)
def main(ids):
    c=json.load(urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json'));V=dict(json.load(open('data/wb/versions.json')))
    if ids==['bare'] or not os.path.exists('data/wb/bare.json'):bare(c,V)
    if ids==['bare']:return
    net=requests.Session();net.mount('https://',requests.adapters.HTTPAdapter(pool_connections=4,pool_maxsize=32))   # соединения держим открытыми: так в разы быстрее
    def get(a):
        url,x,y=a
        for n in range(5):
            try:
                q=net.get(url.format(level=Z,row=y,col=x),timeout=20)
                if q.ok:return a,q.content
            except Exception:time.sleep(.3*n)
        return a,None
    with cf.ThreadPoolExecutor(32) as ex:
        for id in ids:
            z=Zone(id);p=32;x0,y1=map(int,tile(z.x0-p,z.y0-p,Z));x1,y0=map(int,tile(z.x1+p,z.y1+p,Z));t0=time.time();miss=0
            if os.path.exists(z.data+'/season.json'):continue
            for name,d in DATES.items():
                url=c[V[d]]['itemURL'];im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
                for (_,x,y),b in ex.map(get,[(url,x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
                    if b:im.paste(Image.open(io.BytesIO(b)).convert('RGB'),((x-x0)*256,(y-y0)*256))
                    else:miss+=1
                im.save(f'{z.data}/{name}.jpg',quality=90)
            json.dump(dict(x0=x0,y0=y0,z=Z,dates=DATES,miss=miss),open(z.data+'/season.json','w'));print(id,im.size,'нет плиток',miss,round(time.time()-t0),'с',flush=True)
if __name__=='__main__':main(sys.argv[1:])
