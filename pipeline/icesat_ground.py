"""Сверка рельефа карты с лазером ICESat-2 (ATL08: высота земли, отрезки 100 м; ATL06 только для контроля).
python icesat_ground.py ПАПКА_С_JSON -> data/icesat/ground.json"""
import boot
import sys,glob,os,json,collections;from common import *;from terrain import Land;import rasterio,shapely;from rasterio.windows import from_bounds;from scipy import ndimage as nd
src=sys.argv[1];G=Land();os.makedirs('data/icesat',exist_ok=True)
# геоид EGM2008: ICESat-2 меряет от эллипсоида, FABDEM — от геоида
gf='data/icesat/egm08.npz'
if not os.path.exists(gf):
    with rasterio.open('/vsicurl/https://cdn.proj.org/us_nga_egm08_25.tif') as s:
        w=from_bounds(76.3,42.7,77.5,43.7,s.transform).round_offsets().round_lengths();np.savez(gf,a=s.read(1,window=w),t=np.array(s.window_transform(w)[:6]))
g=np.load(gf);smp=lambda a,t,la,lo,o=1:nd.map_coordinates(a,[(la-t[5])/t[4]-.5,(lo-t[2])/t[0]-.5],order=o,mode='nearest')
f=np.load('data/all/fab.npz');R=[]
for p in glob.glob(src+'/atl08_*.json'):
    d=os.path.basename(p)[6:16]
    for s in json.load(open(p))['series']:
        for a in s['lat_lon_elev_canopy']:
            if a[2] is not None and a[2]<1e5:R.append((a[0],a[1],a[2],bool(s['isStrongBeam']),int(d.replace('-','')),hash(s['beam'])%997))
R=np.array(R,float);la,lo,z=R[:,0],R[:,1],R[:,2];x,y=(lo-LON0)*KX,(la-LAT0)*KY;N=smp(g['a'],g['t'],la,lo);h=z-N
k=shapely.contains_xy(G.zone,x,y);R,la,lo,h,x,y,N=[v[k] for v in(R,la,lo,h,x,y,N)]
F=smp(f['a'].astype(float),f['t'],la,lo);M=G.H(x,y)+G.Z0;e=30;sl=np.degrees(np.arctan(np.hypot(G.H(x+e,y)-G.H(x-e,y),G.H(x,y+e)-G.H(x,y-e))/(2*e)));city=shapely.contains_xy(G.city,x,y)
print('геоид',N.min().round(2),N.max().round(2),'точек',len(h),'дат',len(set(R[:,4])))
out={}
def st(n,q,m):
    d=(m-h)[q]
    if len(d)<30:return print(n,'мало',len(d))
    md=np.median(d);o=dict(n=int(q.sum()),bias=round(float(md),2),nmad=round(float(1.4826*np.median(abs(d-md))),2),p50=round(float(np.median(abs(d))),2),p90=round(float(np.percentile(abs(d),90)),2),gt10=round(float((abs(d)>10).mean()),4));out[n]=o;print(f'{n:34}',o)
for nm,m in(('карта',M),('FABDEM',F)):
    st(nm+' всё',h==h,m);st(nm+' город',city,m);st(nm+' город сильный луч',city&(R[:,3]==1),m)
    for a,b in((0,2),(2,5),(5,15),(15,30),(30,90)):st(f'{nm} уклон {a}-{b}',(sl>=a)&(sl<b),m)
d=M-h;q=city&(sl<5);print('город ровный, по годам',{int(yy):(int((qq:=q&(R[:,4]//10000==yy)).sum()),float(np.median(d[qq]).round(2))) for yy in sorted(set(R[:,4]//10000)) if (q&(R[:,4]//10000==yy)).sum()>20})
# карта смещения по клеткам 3 км
c=collections.defaultdict(list)
for i in np.where(city&(sl<8))[0]:c[int(x[i]//3000),int(y[i]//3000)].append(d[i])
print('клетки 3 км (центр, n, смещение)',sorted([(a*3+1.5,b*3+1.5,len(v),round(float(np.median(v)),1)) for (a,b),v in c.items() if len(v)>=25],key=lambda t:-abs(t[3]))[:12])
json.dump(out,open('data/icesat/ground.json','w'),ensure_ascii=False,indent=1);np.savez_compressed('data/icesat/ground.npz',x=x,y=y,h=h,d=d,sl=sl,city=city,date=R[:,4],strong=R[:,3])
