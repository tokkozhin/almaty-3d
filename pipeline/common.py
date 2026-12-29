import boot
import json,math,numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union,polygonize,linemerge
LAT0,LON0=43.2016,76.8920
KX=111320*math.cos(math.radians(LAT0));KY=111100.
def loc(lat,lon):return((lon-LON0)*KX,(lat-LAT0)*KY)
S=json.load(open('data/sat.json'));N19=2**19
def px(x,y):
    lat=LAT0+y/KY;lon=LON0+x/KX;r=np.radians(lat)
    return((lon+180)/360*N19-S['x0'])*256,((1-np.arcsinh(np.tan(r))/np.pi)/2*N19-S['y0'])*256
OSM=json.load(open('data/osm.json'))['elements']
def line(g):return[loc(p['lat'],p['lon']) for p in g]
def polys(e):
    try:
        if e['type']=='way':
            g=line(e['geometry'])
            if len(g)<4 or g[0]!=g[-1]:return None
            return Polygon(g).buffer(0)
        if e['type']=='relation':
            o=[LineString(line(m['geometry'])) for m in e['members'] if m.get('geometry') and m['role']!='inner']
            i=[LineString(line(m['geometry'])) for m in e['members'] if m.get('geometry') and m['role']=='inner']
            P=unary_union(list(polygonize(unary_union(o))))
            if i:P=P.difference(unary_union(list(polygonize(unary_union(i)))))
            return P.buffer(0)
    except Exception as x:print('bad',e['id'],x)
def lv(t):
    try:return float(t.get('building:levels','').split(';')[0])
    except:return None
