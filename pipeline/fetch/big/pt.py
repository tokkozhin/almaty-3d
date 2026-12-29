import urllib.request,urllib.parse,json,time
q='[out:json][timeout:60];(way["building:part"](43.1560,76.8295,43.2472,76.9545);relation["building:part"](43.1560,76.8295,43.2472,76.9545);way["man_made"](43.1560,76.8295,43.2472,76.9545);way(id:1458250211,1458250144,51826333,1458250211);way["historic"](43.1560,76.8295,43.2472,76.9545);nwr["tourism"~"attraction|artwork"](43.1800,76.8700,43.1960,76.9000););out body geom;'
for u in["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter","https://overpass-api.de/api/interpreter"]:
    try:d=json.loads(urllib.request.urlopen(urllib.request.Request(u,urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=70).read());break
    except Exception as e:print(e);time.sleep(5)
json.dump(d,open('data/big/parts.json','w'))
import collections
for e in d['elements']:
    t=e['tags'];b=e.get('bounds',{});print(e['type'][0],e['id'],{k:v for k,v in t.items() if k in('building:part','name','height','min_height','building:levels','building:min_level','roof:shape','man_made','tourism','historic','building')},round(b.get('minlat',0),5),round(b.get('minlon',0),5),len(e.get('geometry',[])))
