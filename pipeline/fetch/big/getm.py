import urllib.request,urllib.parse,json,time,numpy as np,concurrent.futures as cf,sys
sys.path.insert(0,'pipeline');from common import *
P=np.load('data/big/skyline.npz')['p'];ll=[(LAT0+y/KY,LON0+x/KX) for x,y in P[::3]];poly=' '.join(f'{a:.4f} {b:.4f}' for a,b in ll)
M=["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter","https://overpass.kumi.systems/api/interpreter"]
F=f'(poly:"{poly}")'
Q=dict(mb=('way["building"]F;relation["building"]F;','out tags geom qt'),mr=('way["highway"]F;way["aerialway"]F;way["piste:type"]F;','out body geom qt'),ml=('way["landuse"]F;way["leisure"]F;way["natural"~"wood|water|glacier|scree|bare_rock|grassland|scrub|cliff|beach|tree_row"]F;relation["natural"]F;relation["landuse"="forest"]F;way["waterway"~"river|stream|dam|canal"]F;way["amenity"="parking"]F;way["man_made"]F;','out body geom qt'),mp=('node["natural"~"peak|saddle|cave_entrance|spring"]F;node["place"]F;nwr["tourism"]["name"]F;nwr["amenity"]["name"]F;node["aerialway"]F;node["man_made"~"tower|mast"]F;nwr["leisure"]["name"]F;nwr["sport"]["name"]F;','out tags center qt'),mx=('relation["type"="restriction"]F;node["highway"="traffic_signals"]F;','out body qt'))
def go(k):
    b,o=Q[k];q='[out:json][timeout:170][maxsize:900000000];('+b.replace('F',F)+');'+o+';'
    for i in range(6):
        try:
            d=urllib.request.urlopen(urllib.request.Request(M[(i+(k in('ml','mp')))%3],urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=175).read();e=json.loads(d)['elements']
            if e:open(f'data/big/{k}.json','wb').write(d);print(k,len(e),round(len(d)/1e6,1),flush=True);return
        except Exception as x:print(k,i,str(x)[:60],flush=True);time.sleep(6+6*i)
    print(k,'FAIL')
for g in(('mb','ml'),('mr','mp'),('mx',)):
    with cf.ThreadPoolExecutor(2) as ex:list(ex.map(go,g))
