"""Снимок Sentinel-2 на территорию карты: data/all/s2.npz (нужен один раз, для relief.py).
Contains modified Copernicus Sentinel data 2026. Данные открытые, в рекламе нужна эта подпись. Хранилище: sentinel-cogs (Earth Search, Element 84)."""
import boot
from common import *;import rasterio,concurrent.futures as cf,time;from rasterio.vrt import WarpedVRT;from rasterio.transform import Affine;from rasterio.enums import Resampling
G=10;X0,Y0,X1,Y1=-18470,-27490,24110,24280;W,H=(X1-X0)//G,(Y1-Y0)//G   # сетка карты, метры; строка 0 — север
URL='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/43/T/{0}/2026/8/S2C_43T{0}_20260827_0_L2A/{1}.tif'
def get(q):
    t,b=q
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_MULTIPLEX='YES',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_MAX_RETRY=3),rasterio.open('/vsicurl/'+URL.format(t,b)) as s:
        T=Affine(G/KX,0,LON0+X0/KX,0,-G/KY,LAT0+Y1/KY)
        with WarpedVRT(s,crs='EPSG:4326',transform=T,width=W,height=H,resampling=Resampling.nearest if b=='SCL' else Resampling.cubic,nodata=0) as v:return q,v.read(1),s.tags(),s.scales,s.offsets
if __name__=='__main__':
    t0=time.time();B=['B02','B03','B04','B08','SCL'];out={b:np.zeros((H,W),'u2') for b in B}
    with cf.ThreadPoolExecutor(5) as e:
        for (t,b),a,tg,sc,of in e.map(get,[(t,b) for t in('FH','FJ') for b in B]):
            m=(out[b]==0)&(a>0);out[b][m]=a[m];print(t,b,sc,of,round(time.time()-t0),'с',flush=True)
    np.savez_compressed('data/all/s2.npz',x0=X0,y1=Y1,g=G,**out);print({b:np.percentile(v,[0,1,50,99]).tolist() for b,v in out.items()},'пусто',(out['B04']==0).mean())
