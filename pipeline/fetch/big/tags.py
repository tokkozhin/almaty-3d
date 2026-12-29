import urllib.request,urllib.parse,json,time,sys
S,W,N,E=43.1560,76.8295,43.2472,76.9545;M=["https://overpass-api.de/api/interpreter","https://overpass.private.coffee/api/interpreter","https://overpass.kumi.systems/api/interpreter"]
def q(body):
    for k in range(6):
        try:
            d=json.loads(urllib.request.urlopen(urllib.request.Request(M[k%3],urllib.parse.urlencode({'data':'[out:json][timeout:80];('+body+');out tags center qt;' if not body.startswith('rel') else '[out:json][timeout:80];('+body+');out body qt;'}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=85).read())
            if 'remark' not in d or d['elements']:return d['elements']
        except Exception as e:print(M[k%3][:30],e,flush=True);time.sleep(4)
    return None
out={}
for i in range(2):
    b=f"({S+(N-S)*i/2:.5f},{W},{S+(N-S)*(i+1)/2:.5f},{E})";r=q(f'way["building"]{b};relation["building"]{b};')
    if r is None:print('FAIL',i);continue
    for e in r:out[f"{e['type'][0]}{e['id']}"]=e['tags']
    print('b',i,len(r),flush=True)
json.dump(out,open('data/big/btags.json','w'))
b=f"({S},{W},{N},{E})";p=q("".join(f'nwr["{k}"]["name"]{b};' for k in('amenity','shop','office','tourism','leisure','healthcare','public_transport'))+f'node["addr:housenumber"]{b};node["place"]{b};');json.dump(p,open('data/big/poi.json','w'));print('poi',len(p or []))
r=q(f'relation["type"="restriction"]{b};');r2=None
for u in M:
    try:r2=json.loads(urllib.request.urlopen(urllib.request.Request(u,urllib.parse.urlencode({'data':f'[out:json][timeout:60];relation["type"="restriction"]{b};out body;node["highway"~"traffic_signals|crossing"]{b};out;'}).encode(),{'User-Agent':'map-prototype/1.0'}),timeout=70).read())['elements'];break
    except Exception as e:print(e);time.sleep(3)
json.dump(r2,open('data/big/restr.json','w'));print('restr',len(r2 or []))
import collections
T=list(out.values());print(len(T),{k:sum(k in t for t in T) for k in('addr:housenumber','addr:street','name','building:levels','height','start_date','roof:shape','building:material')})
