"""Скорость верха из data/insar/vel.npz на сетку карты -> web/public/motion.json. Показаны только надёжные ячейки."""
import boot
from common import *;import base64;from terrain import Land;import shapely
d=np.load('data/insar/vel.npz');up=d['up'].copy();dif=abs(d['u1']-d['u2']);C=np.minimum(d['ca'],d['cb']);k=np.isfinite(up)&(C>.4)&(dif<3)   # вне застройки растительность и влажность почвы дают ложное оседание
err=float(np.round(1.4826*np.median(dif[k]),1));err=max(err,1.)     # расхождение двух половин периода, как порог доверия
G=Land();X0,Y0,X1,Y1=G.zone.bounds;ST=100;w,h=int((X1-X0)/ST),int((Y1-Y0)/ST);gx,gy=np.meshgrid(X0+(np.arange(w)+.5)*ST,Y0+(np.arange(h)+.5)*ST)
j=np.floor((LON0+gx/KX-76.62)/1e-3).astype(int);i=np.floor((43.44-LAT0-gy/KY)/1e-3).astype(int);q=(i>=0)&(j>=0)&(i<up.shape[0])&(j<up.shape[1]);o=np.full((h,w),-128,np.int8);a,b=i[q],j[q];o[q]=np.where(k[a,b],np.clip(np.round(np.nan_to_num(up[a,b])*10),-127,127),-128)
y=lambda s:f'{str(s)[:4]}';json.dump(dict(x0=float(X0),y0=float(Y0),w=w,h=h,step=ST,k=.1,per=f"{y(d['per'][0])}–{y(d['per'][1])}",err=err,d=base64.b64encode(o.tobytes()).decode()),open('web/public/motion.json','w'),ensure_ascii=False)
print('ячеек',(o>-128).sum(),'порог',err,'период',d['per'],'перцентили',np.percentile(o[o>-128]/10,[1,5,50,95,99]))
