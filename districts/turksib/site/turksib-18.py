"""Исключения листа turksib-18 для zone_ground.py: двор Немецкого театра, Папанина, 70/1."""
from shapely.geometry import Polygon,Point
from shapely import affinity
# метры от юго-восточного угла фойе (5217.7, 11216.7), u на восток, v на север; контуры — OSM, сверены с панорамами Яндекса 2023–2024 и спутником 23.10.2025
K=lambda *q:affinity.translate(affinity.rotate(Polygon(q),-17.03,origin=(0,0)),5217.7,11216.7)
YARD=K((-45,-28),(17,-28),(17,43.5),(-45,43.5));LOT=K((0,18.8),(0,0),(.4,-11),(9.5,-10.9),(8.9,10.5),(14.5,10.6),(15.7,10.9),(15.7,19.2))
SQUARES=[LOT,K((15.6,11.2),(17.9,11.2),(17.9,18.9),(15.6,18.9))]   # серая фигурная плитка площадки и въезда
LAWNS=[K((0,19),(12.6,19.6),(15.2,19.4),(15.4,42),(-3.8,42.2),(-4.1,39.2),(-4.1,22),(0,22)),K((9.6,-10.9),(9,10.4),(15.3,10.5),(15.3,-28),(1,-28),(.6,-11.2))]
def skip(tags,line):return tags.get('highway')=='service' and line.length<60 and line.intersection(LOT).length>10   # проезд по той же плитке
skip_area=lambda t,g:t.get('amenity')=='parking' and g.intersection(LOT).area>.7*g.area
skip_wall=lambda p:p.intersection(YARD.buffer(2)).length>.9*p.length and p.distance(Point(5232.9,11212.2))<62 and t_fence(p)   # кованые ограды ставит extra/german_theatre.js
def t_fence(p):return any(p.distance(Point(*K((u,v),(u+.1,v),(u,v+.1)).centroid.coords[0]))<.5 for u,v in((15.6,0),(6,42.4)))
FRONT=K((-3,-13),(16.6,-13),(16.6,43),(-3,43))
MANUAL_TREES=dict(file='turksib-18.theatre_trees.json',within=FRONT)
