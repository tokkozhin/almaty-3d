"""Реальные текстуры: (1) вид сверху по видимым ракурсам (медиана убирает машины и тени), (2) кроны, (3) разность последнего снимка — машины."""
from views import *;from level import gl;import time,concurrent.futures as cf;from scipy import ndimage as nd;from rasterio.features import rasterize;from rasterio.transform import from_origin
T0=time.time();cv2.setNumThreads(2);K=1.25;F=json.load(open('data/final.json'));HALF=550;N=4096;R=1100/N
s0=np.median([(r['dx'],r['dy']) for r in F.values() if r['src']=='стерео' and r['m']>1.5],0);print('общий сдвиг',s0);json.dump(s0.tolist(),open('data/s0.json','w'))
import shapely
sh=[]
for e in OSM:
    i=str(e['id'])
    if i in F and e['tags'].get('shop')!='mall':
        r=F[i];p=polys(e);d=(r['dx'],r['dy']) if r['src']=='стерео' else s0;p=shapely.affinity.translate(p,*d);sh.append((p,r['h']))
        for c,h in r.get('up',[]):sh.append((Polygon(c),r['h']+h))
        for c,h in r.get('lo',[]):sh.append((Polygon(c).buffer(.1),-(r['h']+h)))
    elif e.get('tags',{}).get('shop')=='mall':
        p=shapely.affinity.translate(polys(e),*s0);ys=p.bounds[1]+194;sh+=[(p.intersection(box(-400,ys,400,400)),16),(p.intersection(box(-400,-400,400,ys)),17.5),(box(-24,-128,60,-12),12)]
sh.sort(key=lambda a:(a[1]<0,abs(a[1])));tr=from_origin(-HALF+s0[0],HALF+s0[1],R,R);H=np.abs(rasterize([a for a in sh if not a[0].is_empty],out_shape=(N,N),transform=tr,fill=0,dtype='float32'))
xs=-HALF+s0[0]+(np.arange(N)+.5)*R;ys=HALF+s0[1]-(np.arange(N)+.5)*R;X,Y=np.meshgrid(xs,ys)
g=np.zeros((9,9))
co=np.linspace(-HALF,HALF,9);g=np.array([[gl(a,b) for a in co] for b in co[::-1]],'f4');Zg=cv2.resize(g,(N,N),interpolation=cv2.INTER_LINEAR);np.save('data/hm.npy',H[::4,::4])
Hm=Zg+H/K;SM=cv2.resize(H,(2048,2048),interpolation=cv2.INTER_NEAREST)/K;SZ=cv2.resize(Zg,(2048,2048));R2=1100/2048
from shadow import sun,DT
TM={'2026-09-24':-1.1,'2018-03-28':-1.1,'2019-12-12':-.5,'2020-07-01':-1.1,'2021-02-24':-1.2,'2021-11-30':-1.,'2022-11-02':-.8,'2023-08-10':-1.2,'2024-12-12':-1.4,'2025-10-23':-1.1,'2026-04-30':-1.6}
def view(c):
    g=cv2.imread(f"data/wb/{c['d']}.jpg");u,v=proj(c,X,Y,Hm);m=cv2.remap(g,u,v,cv2.INTER_LINEAR)
    oc=np.zeros_like(SM,bool)     # заслонение высокими домами
    for dh in np.arange(1.5,62,1.2):
        dx,dy=-c['L']*dh;S=cv2.warpAffine(SM,np.array([[1,0,dx/R2],[0,1,-dy/R2]],'f4'),(2048,2048),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP);oc|=S>SM+dh-.3
    v=sun(DT[c['d']],TM[c['d']]);sl=v[:2]/v[2]*K
    for dh in np.r_[np.arange(1,12,1.),np.arange(12,72,1.6)]:
        dx,dy=sl*dh;S=cv2.warpAffine(SM,np.array([[1,0,dx/R2],[0,1,-dy/R2]],'f4'),(2048,2048),flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP);oc|=S>SM+dh-.3
    ok=~cv2.dilate(oc.astype('u1'),np.ones((3,3),'u1')).astype(bool);ok&=((X[::2,::2]>c['seam'][0])&(X[::2,::2]<c['seam'][1]));return m,cv2.resize(ok.astype('u1'),(N,N),interpolation=cv2.INTER_NEAREST).astype(bool)
G=[];OK=[];GR=[];last=None
def job(c):
    m,ok=view(c);f=m.astype('f4');l=f.mean(2);bl=cv2.GaussianBlur(l,(0,0),45);sd=np.sqrt(cv2.GaussianBlur((l-bl)**2,(0,0),45))+8;z=np.clip((l-bl)/sd,-3,3);exg=(2*f[...,1]-f[...,0]-f[...,2])/(f.sum(2)+30);mm=int(DM[c['d']]);return c,np.where(ok,z,np.nan).astype('f2'),(np.where(ok,exg,np.nan).astype('f2')[::2,::2] if 5<=mm<=8 else None),l if c is cams[0] else None
DM={'2026-09-24':3,'2018-03-28':8,'2019-12-12':5,'2020-07-01':8,'2021-02-24':5,'2021-11-30':5,'2022-11-02':7,'2023-08-10':3,'2024-12-12':7,'2025-10-23':5,'2026-04-30':9}
with cf.ThreadPoolExecutor(3) as ex:
    for c,z,e,l in ex.map(job,cams):
        G.append(z)
        if e is not None:GR.append(e)
        if l is not None:last=z
print('ракурсы',round(time.time()-T0),flush=True)
A=np.stack(G);med=np.empty((N,N),'f4')
def mr(i):
    a=A[:,i:i+256].astype('f4');n=(~np.isnan(a)).sum(0);s=np.sort(a,0);k=np.clip((n*.58).astype(int),0,len(a)-1);med[i:i+256]=np.nan_to_num(np.take_along_axis(s,k[None],0)[0])   # чуть выше медианы: тени темнее
import warnings;warnings.simplefilter('ignore')
with cf.ThreadPoolExecutor(6) as ex:list(ex.map(mr,range(0,N,256)))
df=np.nan_to_num(np.abs(last.astype('f4')-med));np.save('data/cardiff.npy',cv2.blur(df,(5,5))[::2,::2].astype('f2'))
gr=np.nanmedian(np.stack(GR).astype('f4'),0);np.save('data/green.npy',np.nan_to_num(gr).astype('f2'))
hp=med-.8*cv2.GaussianBlur(med,(0,0),22);hp=hp+.7*(hp-cv2.GaussianBlur(hp,(0,0),1.6));t=np.clip(128+hp*46,0,255).astype('u1');cv2.imwrite('data/top.png',t)
from PIL import Image
Image.fromarray(t).save('web/public/top.webp',quality=62,method=5);import os;print('top.webp МБ',os.path.getsize('web/public/top.webp')/1e6,round(time.time()-T0))
q=lambda x0,y1,w:t[int((HALF-y1)/R):int((HALF-y1+w)/R),int((x0+HALF)/R):int((x0+HALF+w)/R)]
cv2.imwrite('data/chk.png',np.hstack([cv2.resize(q(-150,60,260),(950,950)),cv2.resize(q(-460,-80,260),(950,950))]))
gg=np.nan_to_num(gr);cv2.imwrite('data/green.png',cv2.resize(np.clip(gg*900,0,255).astype('u1'),(1000,1000)))
