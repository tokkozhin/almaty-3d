"""Исключения зоны «Алматы-1»: на путях кроны не ставить — поиск принимает за них тени опор контактной сети. Пути берутся из extra.js."""
import json,re
from shapely.geometry import MultiLineString
def tracks():
    out=[]
    for t in json.loads(re.search(r'const TRACKS=(.*)',open('districts/turksib/extra/almaty-1.js').read())[1]):
        x=y=0;p=[]
        for a,b in zip(t[::2],t[1::2]):x+=a/10;y+=b/10;p.append((x,y))
        out.append(p)
    return out
NO_TREES=[MultiLineString(tracks()).buffer(6).buffer(-3)]
NO_RAILS=True   # пути рисует extra.js
