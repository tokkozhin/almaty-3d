"""Измерения по панораме Яндекса, открытой в браузере. Сам ничего не скачивает: берёт координаты точек, снятые глазами со скриншота.
  pano.py link <id дома | x y> [курс наклон]          ссылка на ближайшую панораму; без курса она сама повернётся к точке
  pano.py fix <lon,lat> <вид:px,py=X,Y[,z]>…          где на самом деле стояла камера: по 3+ предметам, видным и на спутнике
  pano.py at <X,Y,h,поправка> <вид:px,py>…            точка на земле → координаты карты
  pano.py high <X,Y,h,поправка> <вид:px,py=X,Y>…      высота точки, стоящей над известным местом карты
вид — курс/наклон из адреса панорамы (panorama[direction]), px,py — пиксели картинки. X,Y — метры карты, z — высота над землёй у камеры.
--size 1211x635 — размер самой панорамы на экране (без карты под ней), --fov 60 — второе число panorama[span].
Земля считается ровной: на склоне и дальше 15 м от камеры ошибка быстро растёт."""
import sys,os,math,argparse
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from zoneinfo import LON0,LAT0,KX,KY,lonlat
def url(x,y,head=None,pitch=0):
    lo,la=lonlat(x,y);d='' if head is None else f'&panorama%5Bdirection%5D={head}%2C{pitch}'
    return f'https://yandex.kz/maps/?ll={lo:.6f}%2C{la:.6f}&z=18&panorama%5Bpoint%5D={lo:.6f}%2C{la:.6f}{d}&panorama%5Bfull%5D=true&panorama%5Bspan%5D=105%2C60'
def ray(view,px,W,H,fov):
    """пиксель → курс и угол над горизонтом, радианы"""
    hd,pt=(math.radians(float(v)) for v in view.split('/'));f=H/2/math.tan(math.radians(fov/2));r,u=px[0]-W/2,H/2-px[1]
    F,V=f*math.cos(pt)-u*math.sin(pt),u*math.cos(pt)+f*math.sin(pt);return hd+math.atan2(r,F),math.atan2(V,math.hypot(F,r))
def parse(s):
    v,r=s.split(':');a,_,b=r.partition('=');n=lambda t:[float(k) for k in t.split(',')];return v,n(a),n(b) if b else None
def ground(cam,b,e):
    x,y,h,d=cam
    if e>-.02:return None
    k=h/math.tan(-e);b+=math.radians(d);return x+k*math.sin(b),y+k*math.cos(b),k
def fix(start,C,size):
    from scipy.optimize import least_squares
    R=[(*ray(v,p,*size),q) for v,p,q in C]
    def err(c):
        o=[]
        for b,e,q in R:
            dx,dy=q[0]-c[0],q[1]-c[1];D=math.hypot(dx,dy)+1e-6;z=q[2] if len(q)>2 else 0
            o+=[math.sin(math.atan2(dx,dy)-b-math.radians(c[3]))*D,(math.atan2(z-c[2],D)-e)*D*2]   # поперёк луча — метры, по высоте строже
        return o+[(c[0]-start[0])/8,(c[1]-start[1])/8,(c[2]-1.9)/.4,c[3]/2]   # отметка панорамы ошибается на метры, высота камеры и курс — мало
    s=least_squares(err,[*start,1.9,0],loss='soft_l1');return s.x
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);a.add_argument('cmd',choices=['link','fix','at','high']);a.add_argument('args',nargs='+');a.add_argument('--size',default='1211x635');a.add_argument('--fov',type=float,default=60)
    # отрицательный наклон и координаты не должны читаться как ключи
    known=[];rest=[];it=iter(sys.argv[1:])
    for t in it:
        if t in('--size','--fov'):known+=[t,next(it)]
        elif t in('-h','--help'):known.append(t)
        else:rest.append(t)
    o=a.parse_args(known+['--']+rest);size=(*map(float,o.size.split('x')),o.fov);A=o.args
    if o.cmd=='link':
        if A[0][0].isalpha():
            import brief;at=brief.locate({A[0]})
            if A[0] not in at:sys.exit('нет такого дома в dataset: '+A[0])
            x,y=at[A[0]][:2];A=A[1:]
        else:x,y=map(float,A[:2]);A=A[2:]
        print(url(x,y,*A[:2]));return
    if o.cmd=='fix':
        lo,la=map(float,A[0].split(','));s=((lo-LON0)*KX,(la-LAT0)*KY);C=[parse(t) for t in A[1:]]
        if len(C)<3 or any(q is None for *_,q in C):sys.exit('нужно не меньше трёх точек вида курс/наклон:px,py=X,Y')
        c=fix(s,C,size);print('камера','%.1f,%.1f,%.2f,%.1f'%tuple(c),'— сдвиг от отметки Яндекса %.1f м'%math.dist(c[:2],s))
        for t,(v,p,q) in zip(A[1:],C):
            g=ground(c,*ray(v,p,*size)) if len(q)<3 else None;print(' ',t,'ошибка %.1f м, до точки %.0f м'%(math.dist(g[:2],q[:2]),g[2]) if g else 'точка не на земле')
        return
    c=[float(v) for v in A[0].split(',')]
    for t in A[1:]:
        v,p,q=parse(t);b,e=ray(v,p,*size)
        if o.cmd=='at':g=ground(c,b,e);print(t,'%.1f,%.1f до точки %.0f м%s'%(*g,' — далеко, ненадёжно' if g[2]>15 else '') if g else 'выше горизонта: это не земля')
        else:
            D=math.dist(c[:2],q[:2]);off=abs((math.degrees(math.atan2(q[0]-c[0],q[1]-c[1])-b)-c[3]+180)%360-180);print(t,'высота %.1f м, до места %.0f м, луч мимо на %.1f°%s'%(c[2]+D*math.tan(e),D,off,' — точка не над этим местом' if off>4 else ''))
if __name__=='__main__':main()
