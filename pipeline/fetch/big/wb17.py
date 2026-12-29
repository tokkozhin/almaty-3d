import io,json,urllib.request,numpy as np,concurrent.futures as cf,time,math,threading
from PIL import Image
c=json.load(urllib.request.urlopen("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"));V=json.load(open('data/wb/versions.json'));z=17;n=2**z
W,E,S,N=76.8285,76.9555,43.1550,43.2482;tx=lambda l:(l+180)/360*n;ty=lambda l:(1-math.asinh(math.tan(math.radians(l)))/math.pi)/2*n
x0,x1,y0,y1=int(tx(W)),int(tx(E)),int(ty(N)),int(ty(S));w,h=(x1-x0+1)*256,(y1-y0+1)*256;t0=time.time();json.dump(dict(x0=x0,y0=y0,z=z),open('data/big/wb/grid.json','w'))
A={d:np.zeros((h,w),'u1') for d,_ in V};bad={d:0 for d,_ in V}
def g(a):
    d,k,x,y=a
    for q in range(5):
        try:
            im=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(c[k]['itemURL'].format(level=z,row=y,col=x),timeout=20).read())).convert('L'));A[d][(y-y0)*256:(y-y0)*256+256,(x-x0)*256:(x-x0)*256+256]=im;return
        except Exception:time.sleep(.4*q)
    bad[d]+=1
for d,k in V[::-1]:
    with cf.ThreadPoolExecutor(48) as ex:list(ex.map(g,[(d,k,x,y) for y in range(y0,y1+1) for x in range(x0,x1+1)]))
    np.save(f'data/big/wb/{d}.npy',A.pop(d));print(d,(h,w),'bad',bad[d],round(time.time()-t0),flush=True)
