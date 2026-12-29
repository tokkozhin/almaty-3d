import sys,time,numpy as np,rasterio
from rasterio.windows import from_bounds
T=time.time();B=(76.48,42.86,77.36,43.52);k=sys.argv[1]
U=dict(gedtm='/vsicurl/https://s3.opengeohub.org/global/edtm/gedtm_rf_m_30m_s_20060101_20151231_go_epsg.4326.3855_v1.2.tif',
 gedtm0='/vsicurl/https://s3.opengeohub.org/global/edtm/legendtm_rf_30m_m_s_20000101_20231231_go_epsg.4326_v20250130.tif',
 fab='/vsizip//vsicurl/https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/N40E070-N50E080_FABDEM_V1-2.zip/N43E076_FABDEM_V1-2.tif')
with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='2'):
    try:
        s=rasterio.open(U[k]);print(k,s.crs,s.res,s.dtypes,s.nodata,s.scales)
        if k!='fab':
            w=from_bounds(*B,s.transform);a=s.read(1,window=w);t=s.window_transform(w);np.savez(f'data/all/{k}.npz',a=a,t=np.array(t)[:6]);print(a.shape,a.min(),a.max())
    except Exception as e:print(k,'ERR',str(e)[:200])
print(k,round(time.time()-T),'s')
