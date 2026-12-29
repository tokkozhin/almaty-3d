"""Исключения зоны «Кок-Тобе» для zone_ground.py."""
from shapely.geometry import Point,Polygon,LineString,box
# полотно Fast Coaster в лесу (те же точки, что в models_2_hill.py)
h=lambda px,py:(6719.5+(px-500)*.18,3720+(500-py)*.18-3.2)
TR=[(790,752),(835,690),(935,560),(972,490),(930,440),(868,447),(885,395),(900,345),(850,262),(815,212),(765,197),(680,150),(600,95),(545,90),(470,72),(440,130),(480,230),(565,320),(520,385),(430,408),(300,416),(200,402),(140,372),(88,366),(60,410),(48,500),(40,600),(10,650),(-30,720),(-20,800),(35,850),(90,822),(190,738),(300,712),(450,692),(640,666),(750,664),(790,752)]
NO_TREES=[LineString([h(*q) for q in TR]).buffer(2.6),
    # площадь, карусель, ресторан, двор куполов, Koktobe Hall и павильон
    Point(6799,3655).buffer(10),Polygon([(6806,3645),(6832,3640),(6838,3610),(6846,3550),(6843,3520),(6826,3520),(6812,3570),(6795,3595),(6800,3630)]),Polygon([(6729,3582),(6746,3543),(6782,3553),(6796,3606),(6758,3616),(6735,3590)]),
    Polygon([(6794,3403),(6830,3394),(6856,3398),(6851,3446),(6820,3452),(6800,3435)]),box(6826,3112,6893,3214),Polygon([(6886,3212),(6905,3214),(6915,3137),(6898,3128),(6890,3140)]),Point(6814,3500).buffer(4),Point(6751,3636).buffer(6),Point(6538.5,2334.7).buffer(3)]
# лес восточного склона дополнен по снимку: fill_trees.py
import json
with open('districts/medeu/site/kok-tobe-hill.trees_manual.json') as f:_r=json.load(f)['area']
MANUAL_TREES=dict(file='kok-tobe-hill.trees_manual.json',within=Polygon(_r[0],_r[1:]).buffer(0))
# тропа здоровья: деревянную лестницу, фонари и указатели ставит extra/kok_tobe.js. Грунтовые тропки без фонарей (в OSM нет lit)
STAIR=[(6555.6,3419.2),(6565.8,3420.4),(6577.7,3422.5),(6596.9,3432.6),(6604.5,3442.1),(6613.2,3449.),(6622.3,3458.8),(6637.2,3473.3),(6648.4,3484.5),(6657.9,3497.2),(6667.,3506.9),(6694.7,3530.7),(6698.3,3535.8)]
skip=lambda t,line:t.get('highway')=='steps' and t.get('surface')=='wood'
dark=lambda t,line:t.get('name')=='Денсаулық жолы' or t.get('lit')!='yes' and (t.get('highway')=='path' or t.get('surface')=='ground' or line.intersects(box(6400,3290,6660,3500)))   # и серпантин у круглой площадки
NO_TREES+=[LineString(STAIR).buffer(2.9),Point(6508,3382.9).buffer(13)]
# луга склонов по снимку: fill_grass.py
with open('districts/medeu/site/kok-tobe-hill.grass.json') as f:LAWNS=[Polygon(q[0],q[1:]).buffer(0) for q in json.load(f)]
# опоры канатной дороги (ropeways в district.json): вокруг них лес вырублен
NO_TREES+=[Point(6759.5,3645.9).buffer(6),Point(6649.,3720.3).buffer(9),Point(6336.2,3930.7).buffer(7.5)]
