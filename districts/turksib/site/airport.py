"""Исключения зоны «Аэропорт» для zone_ground.py."""
from shapely.geometry import box
# мосты к Т2, переход с парковки в Т1 и телетрапы построены в models_2_terminals.py, на земле их линии и лестницы не нужны
_front,_gates=box(9620,16040,9725,16275),box(9760,16040,9900,16200)
def skip(tags,line):
    h=tags.get('highway');return h=='footway' and tags.get('layer')=='1' and line.within(_front) or h=='steps' and line.within(_gates)
