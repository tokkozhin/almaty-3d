"""Лес восточного склона: крона к кроне без теней, zone_trees.py видит там одно дерево из трёх. Дополняет найденные кроны там, где OSM даёт лес, а снимок — зелень.
Запуск после district.py trees: .venv/bin/python districts/medeu/site/fill_trees.py → trees_manual.json (его читает site.py)."""
import sys,json,pickle,math;sys.path[:0]=['pipeline','.']
import numpy as np,cv2
from shapely import transform,contains_xy;from scipy.spatial import cKDTree
import zone_sat as S;from zoneinfo import Zone,xy
z=Zone('kok-tobe-hill');W='1139132465'
with open('data/all/osm.pkl','rb') as f:wood=next(g for s,i,t,g in pickle.load(f)['area'] if str(i)==W and t.get('natural')=='wood')
wood=transform(wood,lambda c:np.c_[xy(c[:,0],c[:,1])]).buffer(0)
from shapely.geometry import box
wood=wood.intersection(box(*z.box)).buffer(-1.5)
g,path=S.photo(z);I=cv2.imread(path).astype(np.float32);m=.2979*math.cos(math.radians(S.LAT0));b,gr,r=cv2.split(I);s=b+gr+r+1
veg=cv2.GaussianBlur((2*gr-r-b)/s,(0,0),1.5/m)
old=np.array([t for t in json.load(open(z.data+'/trees.json'))['trees']]);old=old[contains_xy(wood,old[:,0],old[:,1])]
rng=np.random.default_rng(7);x0,y0,x1,y1=wood.bounds;C=rng.uniform((x0,y0),(x1,y1),(90000,2));C=C[contains_xy(wood,C[:,0],C[:,1])]
def green(x,y):u,v=S.tile(x,y);return veg[int((v-g['y0'])*256),int((u-g['x0'])*256)]>.075
C=np.array([c for c in C if green(*c)]);T=cKDTree(old[:,:2]);C=C[T.query(C)[0]>6.4];new=[];grid={}
for x,y in C:   # новые не ближе 6,4 м друг к другу и к найденным
    k=(int(x//6.4),int(y//6.4))
    if any(math.hypot(x-a,y-b)<6.4 for i in(-1,0,1) for j in(-1,0,1) for a,b in grid.get((k[0]+i,k[1]+j),[])):continue
    grid.setdefault(k,[]).append((x,y));w=rng.uniform(2.9,4.4);new.append([round(x,1),round(y,1),round(min(w*rng.uniform(2.3,2.9)+1,13),1),round(w,2)])
p=lambda q:[[round(float(a),1),round(float(b),1)] for a,b in q.coords]
big=max(getattr(wood,'geoms',[wood]),key=lambda q:q.area).simplify(.5)
json.dump(dict(area=[p(big.exterior)]+[p(q) for q in big.interiors],cover=[[round(v,1) for v in big.bounds]],trees=np.round(old,2).tolist()+new),open(z.code+'/kok-tobe-hill.trees_manual.json','w'),separators=(',',':'));print('найдено',len(old),'добавлено',len(new))
