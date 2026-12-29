import osmium,time,pickle,shapely,shapely.wkb as W,collections
from osmium.filter import KeyFilter
T=time.time();B=(76.60,42.93,77.24,43.47);K=('building','building:part','highway','landuse','natural','leisure','amenity','waterway','aerialway','piste:type','man_made','railway','place','tourism','shop','office','healthcare','addr:housenumber','boundary','public_transport','barrier','historic')
f=osmium.geom.WKBFactory();out=dict(node=[],way=[],area=[],rel=[]);inb=lambda x,y:B[0]<x<B[2] and B[1]<y<B[3]
fp=osmium.FileProcessor('data/all/kz.osm.pbf').with_locations().with_areas(KeyFilter('building','landuse','natural','leisure','amenity','boundary','tourism','place','highway','aeroway','waterway')).with_filter(KeyFilter(*K,'type','aeroway'))
for o in fp:
    t=dict(o.tags)
    if o.is_node():
        if inb(o.location.lon,o.location.lat):out['node'].append((o.id,t,o.location.lon,o.location.lat))
    elif o.is_way():
        try:p=[(n.ref,n.lon,n.lat) for n in o.nodes]
        except Exception:continue
        if p and any(inb(a,b) for _,a,b in p[::max(1,len(p)//6)]):out['way'].append((o.id,t,p))
    elif o.is_relation():
        if t.get('type')=='restriction':out['rel'].append((o.id,t,[(m.type,m.ref,m.role) for m in o.members]))
    elif o.is_area():
        if t.get('boundary') and not(t.get('boundary')=='administrative' and t.get('admin_level') in('4','6') and 'лматы' in t.get('name','')):continue
        try:g=W.loads(f.create_multipolygon(o),hex=True)
        except Exception:continue
        a,b,c,d=g.bounds
        if a>B[2] or c<B[0] or b>B[3] or d<B[1]:continue
        if c-a>2 and not t.get('boundary'):continue
        out['area'].append(('w' if o.from_way() else 'r',o.orig_id(),t,g))
pickle.dump(out,open('data/all/osm.pkl','wb'));print({k:len(v) for k,v in out.items()},round(time.time()-T),'s')
for s,i,t,g in out['area']:
    if t.get('boundary'):print(s,i,t.get('name'),t.get('admin_level'),g.bounds,round(g.area*111*81))
