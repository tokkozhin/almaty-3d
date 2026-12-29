import numpy as np,rasterio;from rasterio.windows import from_bounds,Window;from concurrent.futures import ThreadPoolExecutor
W_,S_,E_,N_=76.48,42.86,77.36,43.52;r=1/3600;H=round((N_-S_)*3600);Wd=round((E_-W_)*3600);A=np.full((H,Wd),np.nan,'f4')
def f(k):
    n,e=k
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='60',GDAL_HTTP_MAX_RETRY='3'):
        s=rasterio.open(f'/vsizip//vsicurl/https://data.bris.ac.uk/datasets/s5hqmjcdj8yo2ibzi9b4ew3sn/N40E070-N50E080_FABDEM_V1-2.zip/N{n}E0{e}_FABDEM_V1-2.tif');t=s.transform
        c0=round((max(W_,e)-t[2])/r);c1=round((min(E_,e+1)-t[2])/r);r0=round((t[5]-min(N_,n+1))/r);r1=round((t[5]-max(S_,n))/r);a=s.read(1,window=Window(c0,r0,c1-c0,r1-r0))
    y=round((N_-min(N_,n+1))*3600);x=round((max(W_,e)-W_)*3600);A[y:y+a.shape[0],x:x+a.shape[1]]=a;return k,a.shape,t[2],t[5]
with ThreadPoolExecutor(4) as p:print(list(p.map(f,[(42,76),(42,77),(43,76),(43,77)])))
A[A<-100]=np.nan;print(A.shape,np.isnan(A).sum(),np.nanmin(A),np.nanmax(A));np.savez('data/all/fab.npz',a=A,t=np.array([r,0,W_-r/2,0,-r,N_+r/2]))   # значения FABDEM стоят в узлах сетки, край пикселя на полпикселя левее и выше; проверено по ICESat-2
