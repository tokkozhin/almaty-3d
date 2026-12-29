"""Подробная земля для режима «Фотореализм»: python relief.py → web/public/relief/ (color.webp, kind.webp, z.gzbin).
color — цвет поверхности со снимка Sentinel-2 (sentinel_get.py), около 10–13 м на точку, коэффициент отражения × GAIN, sRGB.
kind — R: можно ли брать цвет со снимка (вне застройки), G: хвойный лес, B: камень и осыпи.
z — высоты FABDEM: сетка карты режет мелкие гребни (terrain.py, до 4,75 м), здесь они все. По ним считается нормаль, форма сетки не меняется.
Contains modified Copernicus Sentinel data 2026."""
import boot
from common import *;import corridor,glob,gzip,struct,os,io;from scipy import ndimage as nd;from PIL import Image,ImageDraw
GAIN=2.3;OUT='web/public/relief/';ZW,ZH=1800,1720;Q=.25
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);d=np.load('data/all/s2.npz');G=int(d['g']);X0,Y1=int(d['x0']),int(d['y1']);H,W=d['B04'].shape;X1,Y0=X0+W*G,Y1-H*G
    r,g,b,n=[d[k].astype('f4')/1e4 for k in('B04','B03','B02','B08')]
    ndvi=(n-r)/(n+r+1e-3);ndsi_snow=(b>.32)&(r>.3);lum=.3*r+.6*g+.1*b
    # цвет: отражение × усиление. Яркое сжимается, чтобы снег не терял рельеф
    c=np.stack([r,g,b],2)*GAIN;c=np.where(c>.7,.7+.3*(1-np.exp(-(c-.7)/.9)),c);c=np.clip(c,0,1);c=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,1e-6,1)**(1/2.4)-.055)
    img=lambda a,s,q:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).resize(s,Image.LANCZOS)
    im=img(c,(4096,4096),0);im.save(OUT+'color.webp',quality=80,method=6)
    # застройка: доля площади домов вокруг точки
    B=np.load('data/all/buildings_index.npy');u=((B[:,0]-X0)/G).astype(int);v=((Y1-B[:,1])/G).astype(int);ok=(u>=0)&(v>=0)&(u<W)&(v<H);D=np.zeros((H,W),'f4');np.add.at(D,(v[ok],u[ok]),1);D=nd.gaussian_filter(D,7)*2*np.pi*49
    free=1-ss(nd.gaussian_filter(D,6),1.2,6);fir=ss(ndvi,.55,.72)*(1-ss(lum,.030,.052));rock=(1-ss(ndvi,.12,.34))*(~ndsi_snow);snow=ndsi_snow.astype('f4')
    # луга, проверенные по снимку (site/*.grass.json): там свой газон карты, а не выгоревший цвет Sentinel
    for f in glob.glob('districts/*/site/*.grass.json'):
        M=Image.new('L',(W,H));D2=ImageDraw.Draw(M)
        for q in json.load(open(f)):
            for i,l in enumerate(q):D2.polygon([((x-X0)/G,(Y1-y)/G) for x,y in l],fill=0 if i else 255)
        free=free*(1-np.clip(nd.gaussian_filter(np.asarray(M)/255.,1.2),0,1))
    img(np.stack([free,fir,rock],2),(2048,2048),0).save(OUT+'kind.webp',quality=70,method=6)
    # высоты
    f=np.load('data/all/fab.npz');t=f['t'];F=nd.gaussian_filter(f['a'].astype('f8'),.5);z0=float(np.load('data/all/terrain.npz')['z0'])
    x=X0+(np.arange(ZW)+.5)*(X1-X0)/ZW;y=Y1-(np.arange(ZH)+.5)*(Y1-Y0)/ZH;yi=(LAT0+y/KY-t[5])/t[4]-.5;xi=(LON0+x/KX-t[2])/t[0]-.5
    Z=nd.map_coordinates(F,np.meshgrid(yi,xi,indexing='ij'),order=3)-z0;Z,_=corridor.shape(*np.meshgrid(x,y),Z);Z=np.round(Z/Q).astype('i4');lo=int(Z.min());Z-=lo;P=np.pad(Z,((1,0),(1,0)));E=(P[1:,1:]-P[:-1,1:]-P[1:,:-1]+P[:-1,:-1]).astype('<i2').ravel()
    e=E.astype('<u2');h=json.dumps(dict(v=1,x0=X0,y0=Y0,x1=X1,y1=Y1,w=ZW,h=ZH,q=Q,lo=lo),separators=(',',':')).encode();h+=b' '*(-(len(h))%4)
    z=gzip.compress(struct.pack('<I',len(h))+h+(e&255).astype('u1').tobytes()+(e>>8).astype('u1').tobytes(),9);open(OUT+'z.gzbin','wb').write(z)
    print({k:round(os.path.getsize(OUT+k)/1e6,2) for k in sorted(os.listdir(OUT))},'МБ; доли: вне застройки',round(float(free.mean()),2),'хвойный лес',round(float(fir.mean()),3),'камень',round(float(rock.mean()),3),'снег',round(float(snow.mean()),3))
