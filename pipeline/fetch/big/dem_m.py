import rasterio,numpy as np;from rasterio.windows import from_bounds;from rasterio.merge import merge
b=(76.52,42.90,77.30,43.26);src=[rasterio.open(f'/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N{n}_00_E0{e}_00_DEM/Copernicus_DSM_COG_10_N{n}_00_E0{e}_00_DEM.tif') for n in(42,43) for e in(76,77)]
a,t=merge(src,bounds=b);a=a[0];np.savez('data/big/dem_m.npz',a=a,t=np.array(t)[:6]);print(a.shape,a.min(),a.max())
