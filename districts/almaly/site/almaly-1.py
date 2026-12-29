"""Исключения листа almaly-1 для zone_ground.py: двор католического собора, Тлендиева, 9."""
from shapely.geometry import Polygon,Point
from shapely import affinity
# метры от середины восточного фасада (-1744.3, 6100.95), u на восток, v на север; панорамы Яндекса 2024, спутник 23.10.2025
K=lambda *q:affinity.translate(affinity.rotate(Polygon(q),16.8,origin=(0,0)),-1744.3,6100.95)
R=lambda u0,v0,u1,v1:K((u0,v0),(u1,v0),(u1,v1),(u0,v1))
YARD=R(-66,-27,19,25)
SQUARES=[R(-27,-22.3,8,-10.5),R(8,-22.3,13,-13),R(-28.2,-22.3,-24.8,17),R(-24,-10.5,-21,-3),R(.5,-12,14.8,12.7),R(-39,-3.8,-29.5,4.5)]   # плитка двора, дорожка к гроту, паперть
LAWNS=[R(-38.5,-22,-29.5,-4.2),R(-38.5,5,-29.7,18),R(-20.8,8.8,.5,19),R(.5,12.8,14.5,19),R(-57,-22,-39.2,-17.2),R(15.2,-20,18,20)]
skip_wall=lambda p:p.intersection(YARD).length>.8*p.length   # ограды ставит extra/catholic_cathedral.js
MANUAL_TREES=dict(file='almaly-1.cathedral_trees.json',within=R(-60,-23,17,20))
skip_prop=lambda kind,at:kind=='statue' and at.within(YARD)   # статуя Девы Марии с гротом — в extra
