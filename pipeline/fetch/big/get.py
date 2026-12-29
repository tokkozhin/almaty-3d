import urllib.request,urllib.parse,json,sys,time
B="43.1560,76.8295,43.2472,76.9545";k=sys.argv[1]
Q={'b':'way["building"](B);relation["building"](B);way["building:part"](B);','r':'way["highway"](B);way["area:highway"](B);way["railway"](B);','l':'way["landuse"](B);way["leisure"](B);way["natural"](B);relation["natural"](B);relation["leisure"](B);relation["landuse"](B);way["amenity"="parking"](B);way["waterway"](B);node["natural"="tree"](B);way["barrier"~"wall|retaining_wall"](B);'}[k].replace('B',B)
q='[out:json][timeout:170];('+Q+');out body geom;'
for u in["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter","https://overpass.kumi.systems/api/interpreter"]:
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=100).read();d=json.loads(b)
        if d['elements']:open(f'data/big/{k}.json','wb').write(b);print(k,len(d['elements']),round(len(b)/1e6,1),'MB');break
    except Exception as e:print(k,u,e)
