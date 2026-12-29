import io,math,urllib.request,numpy as np,concurrent.futures as cf,time
from PIL import Image
z=18;n=2**z;t0=time.time();W,E,S,N=76.8295,76.9545,43.1560,43.2472
tx=lambda l:(l+180)/360*n;ty=lambda l:(1-math.asinh(math.tan(math.radians(l)))/math.pi)/2*n
x0,x1,y0,y1=int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S));w,h=(x1-x0+1)*256,(y1-y0+1)*256
A=np.lib.format.open_memmap('data/big/z18.npy','w+','u1',(h,w,3));bad=[]
def g(a):
    x,y=a
    for k in range(4):
        try:
            im=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",headers={'User-Agent':'map-prototype/1.0'}),timeout=20).read())).convert('RGB'));A[(y-y0)*256:(y-y0)*256+256,(x-x0)*256:(x-x0)*256+256]=im;return 1
        except Exception:time.sleep(.5*k)
    bad.append(a);return 0
J=[(x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)];print(len(J),(h,w),flush=True)
with cf.ThreadPoolExecutor(32) as ex:print(sum(ex.map(g,J)),'ok',len(bad),'bad',round(time.time()-t0))
A.flush();import json;json.dump(dict(x0=x0,y0=y0,z=z),open('data/big/z18.json','w'))
