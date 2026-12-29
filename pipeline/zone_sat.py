"""Спутниковая мозаика Esri Wayback (z19, около 0,22 м/пиксель) на лист: python district.py sat <id> [дата]. Нужен летний снимок: по нему zone_trees.py ищет кроны и сверяются модели."""
import boot
import sys,io,json,math,urllib.request,concurrent.futures as cf
from PIL import Image
from zoneinfo import Zone,LAT0,LON0,KX,KY
Z=19;DATE='2025-10-23'   # обычным кварталам хватает z18: поиск крон всё равно уменьшает z19 вдвое
def tile(x,y,Z=Z):
    N=2**Z;la=math.radians(LAT0+y/111100);return((LON0+x/KX+180)/360*N,(1-math.asinh(math.tan(la))/math.pi)/2*N)
def photo(z):
    with open(z.data+'/sat.json') as f:g=json.load(f)
    return g,z.data+'/'+g['date']+'.jpg'
def main(id,d=DATE):
    z=Zone(id);X0,Y0,X1,Y1=z.box;p=32;c=json.load(urllib.request.urlopen('https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json'));k=dict(json.load(open('data/wb/versions.json')))[d];url=c[k]['itemURL']
    Z=18 if z.meta.get('auto') else 19;x0,y1=map(int,tile(X0-p,Y0-p,Z));x1,y0=map(int,tile(X1+p,Y1+p,Z));J=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)];im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256));miss=0
    def g(a):
        for _ in range(4):
            try:return a,Image.open(io.BytesIO(urllib.request.urlopen(url.format(level=Z,row=a[1],col=a[0]),timeout=30).read())).convert('RGB')
            except Exception:pass
        return a,None
    with cf.ThreadPoolExecutor(24) as ex:
        for (x,y),t in ex.map(g,J):
            if t:im.paste(t,((x-x0)*256,(y-y0)*256))
            else:miss+=1
    im.save(f'{z.data}/{d}.jpg',quality=92);json.dump(dict(x0=x0,y0=y0,w=im.width,h=im.height,version=k,date=d,z=Z),open(z.data+'/sat.json','w'));print(len(J),'плиток, нет',miss,im.size)
if __name__=='__main__':main(*sys.argv[1:])
