import boot
import math,io,urllib.request,concurrent.futures as cf,numpy as np,json
from PIL import Image
import rasterio
from rasterio.windows import from_bounds
S,W,N,E=43.1945,76.8830,43.2085,76.9015
z=19;n=2**z
def tx(lon):return (lon+180)/360*n
def ty(lat):r=math.radians(lat);return (1-math.asinh(math.tan(r))/math.pi)/2*n
x0,x1,y0,y1=int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S))
def g(a):
    x,y=a
    for _ in range(3):
        try:
            u=f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
            return x,y,Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'map-prototype/1.0'}),timeout=30).read())).convert('RGB')
        except Exception as e: err=e
    print(x,y,err);return x,y,None
im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
with cf.ThreadPoolExecutor(8) as ex:
    for x,y,t in ex.map(g,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):
        if t: im.paste(t,((x-x0)*256,(y-y0)*256))
im.save('sat.jpg',quality=90);json.dump(dict(z=z,x0=x0,y0=y0),open('sat.json','w'));print('sat',im.size)
u='/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N43_00_E076_00_DEM/Copernicus_DSM_COG_10_N43_00_E076_00_DEM.tif'
with rasterio.open(u) as d:
    b=(W-.004,S-.004,E+.004,N+.004);w=from_bounds(*b,d.transform);a=d.read(1,window=w);t=d.window_transform(w)
    np.savez('dem.npz',a=a,t=np.array(t)[:6]);print('dem',a.shape,a.min(),a.max());print(a[::6,::6].round())
