"""Официальные границы: город и его районы из выгрузки OSM -> data/all/adm.pkl (градусы). Запуск из корня проекта: python data/all/adm.py"""
import osmium,pickle,shapely,shapely.wkb as W
from osmium.filter import KeyFilter
CITY=2465058;f=osmium.geom.WKBFactory();A=[]
for o in osmium.FileProcessor('data/all/kz.osm.pbf').with_areas(KeyFilter('boundary')).with_filter(KeyFilter('boundary')):
    if not o.is_area() or o.tags.get('boundary')!='administrative':continue
    if o.orig_id()!=CITY and o.tags.get('admin_level')!='6':continue
    try:A.append((o.orig_id(),dict(o.tags),W.loads(f.create_multipolygon(o),hex=True)))
    except Exception:continue
city=next(g for i,_,g in A if i==CITY);D=[(i,t.get('name:ru') or t['name'],g) for i,t,g in A if i!=CITY and g.representative_point().within(city)]
D.sort(key=lambda d:d[1]);k=111.32*.729*111.1;un=shapely.union_all([d[2] for d in D])
print('город км2',round(city.area*k,1),'районов',len(D),{n:round(g.area*k,1) for _,n,g in D},'город без района км2',round(city.difference(un).area*k,2),'районы вне города',round(un.difference(city).area*k,2))
assert len(D)==8;pickle.dump(dict(city=city,districts=D),open('data/all/adm.pkl','wb'))
