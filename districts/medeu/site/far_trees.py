"""Кроны восточной половины зоны. Снимок z19 у Esri кончается у x≈15326, дальше есть только z17 (0,87 м/пиксель), поэтому пороги zone_trees.py не годятся.
Ель на таком снимке — тёмное пятно в 3–6 пикселей. Запуск из корня: .venv/bin/python districts/medeu/site/far_trees.py → trees_far.json (его читает site.py)."""
import sys,os,io,json,math,urllib.request,concurrent.futures as cf
sys.path[:0]=['pipeline','.']
import numpy as np,cv2
from PIL import Image
import zone_sat as S
from zoneinfo import Zone
WEST=15318;DATE='2023-08-10';z=Zone('shymbulak');png=z.data+'/z17.png';ref=z.data+'/z17.json'
def load():
    if not os.path.exists(png):
        c=json.load(urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json',timeout=20));url=c[str(dict(json.load(open('data/wb/versions.json')))[DATE])]['itemURL']
        a,b=S.tile(WEST-20,z.y1+20),S.tile(z.x1+20,z.y0-20);x0,y0,x1,y1=[int(v)>>2 for v in(*a,*b)];im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256))
        def get(t):
            for _ in range(4):
                try:return t,Image.open(io.BytesIO(urllib.request.urlopen(url.format(level=17,row=t[1],col=t[0]),timeout=20).read())).convert('RGB')
                except Exception as e:err=e
            raise err
        with cf.ThreadPoolExecutor(16) as ex:
            for (x,y),q in ex.map(get,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]):im.paste(q,((x-x0)*256,(y-y0)*256))
        im.save(png);json.dump([x0,y0],open(ref,'w'))
    return cv2.imread(png).astype(np.float32),json.load(open(ref))
def run():
    I,(x0,y0)=load();m=4*.2979*math.cos(math.radians(S.LAT0+z.center[1]/S.KY));K=2;I=cv2.resize(I,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC);m/=K
    b,g,r=cv2.split(I);G=lambda a,s:cv2.GaussianBlur(a,(0,0),s/m);L=G((b+g+r)/3,.8);wide=G(L,9);gr=G(g-r,.8);gb=G(g-b,.8)
    tree=(L<62)&(gr>1)&(gb>-6)&((L<wide-7)|(L<40))   # тёмное, не рыжее и темнее окружения; в сплошном лесу хватает темноты
    tree=cv2.morphologyEx(tree.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));D=cv2.distanceTransform(tree,cv2.DIST_L2,5)*m
    f=-L+3*np.minimum(D,3);k=int(10.5/m)|1;P=(f>=cv2.dilate(f,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))))&(D>.6)
    y,x=np.nonzero(P);w=np.clip(D[y,x]*.8+1.4,1.8,3.6);N=2**S.Z;X=((x+.5)/K/64+x0*4)/N*360-180;X=(X-S.LON0)*S.KX;v=(1-2*((y+.5)/K/64+y0*4)/N)*math.pi;Y=(np.degrees(np.arctan(np.sinh(v)))-S.LAT0)*S.KY
    q=(X>=WEST)&(X<z.x1+5)&(Y>z.y0-5)&(Y<z.y1+5);X,Y,w=X[q],Y[q],w[q];h=np.clip(w*(3.6+1.2*(np.abs(np.sin(X*12.9+Y*78.2)*43758.5)%1))+1.5,6,16)   # тянь-шаньская ель узкая и высокая
    return np.round(np.c_[X,Y,h,w],1)
if __name__=='__main__':
    T=run();json.dump(dict(cover=[[WEST,z.y0-5,z.x1+5,z.y1+5]],trees=T.tolist()),open(z.code+'/shymbulak.trees_far.json','w'),separators=(',',':'));print('крон',len(T),'радиус',np.percentile(T[:,3],[10,50,90]))
