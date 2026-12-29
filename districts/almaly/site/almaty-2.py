"""Исключения зоны «Алматы-2»: на путях кроны не ставить — поиск принимает за них тени опор контактной сети. Пути берутся из extra.js."""
import json,re
from shapely.geometry import MultiLineString
def tracks():
    out=[]
    for t in json.loads(re.search(r'const TRACKS=(.*)',open('districts/almaly/extra/almaty-2.js').read())[1]):
        x=y=0;p=[]
        for a,b in zip(t[::2],t[1::2]):x+=a/10;y+=b/10;p.append((x,y))
        out.append(p)
    return out
NO_TREES=[MultiLineString(tracks()).buffer(6).buffer(-3)]
NO_RAILS=True   # пути рисует extra.js
# ---- КазНПУ, Толе би, 84: газоны у стен и клумба на площадке, деревья у портала. Спутник 23.10.2025 и панорамы Яндекса 2023–2024. Метры от северо-восточного угла (3574.4, 5805.6), u на восток, v на север
from shapely.geometry import Polygon,box
from shapely import affinity
K=lambda *q:affinity.translate(affinity.rotate(Polygon(q),4.07,origin=(0,0)),3574.4,5805.6)
LAWNS=[K((1.3,-44),(9.5,-44),(9.5,-1),(1.3,-1)),K((-12.,14),(-6.2,14),(-6.2,17),(-13,17),(-13,14))]
MANUAL_TREES=dict(file='almaty-2.kaznpu_trees.json',within=box(3553,5806,3580,5840))
FORECOURT=box(3556,5808,3583,5845)
def dark(tags,line):return line.intersection(FORECOURT).length>.3*min(line.length,60)   # на площадке фонарей нет (панорамы 2022–2024), её освещают уличные
