"""ТЮЗ имени Наталии Сац и торговый центр «Москва». По фотографиям и контурам OSM."""
import zonekit;zonekit.footprints('auezov-2')
from zonetools import *
# театр: стеклянный низ, нависающий рельефный пояс, терраса и верхний ярус с частыми рёбрами
p0=orient(fp('w142750074'));C=mid(p0);b=low(C,p0);F=Fr(C,46.1);l,w=47.9,21.7;H=19.
p=orient(F.box(-l+4,l-4,-w+4,w-4));glass(p,b,5.6,2.6,5.,.2);[ext(Point(*F(u,s*(w-1.4))).buffer(.55,quad_segs=3),b,5.6) for u in np.linspace(-l+2,l-2,12) for s in(-1,1)]
q=orient(F.box(-l,l,-w,w));ext(q,5.6,10.8,True)
r=np.random.default_rng(4)
for s,t in edges(q):          # скульптурный рельеф поясом
    f=Face(s,t,5.6,10.8);n=round(f.L/1.7)
    for k in range(n):u=(k+.5)/n;h=r.uniform(1.2,3.6);z=r.uniform(6.1,10.4-h);f.box(u-.6/f.L,u+.6/f.L,z,z+h,0,r.uniform(.25,.8))
rail([F(*c) for c in((-l+.5,-w+.5),(l-.5,-w+.5),(l-.5,w-.5),(-l+.5,w-.5))],10.8,1.,2.4,True)
q=orient(F.box(-l+3.5,l-3.5,-w+3.5,w-3.5));glazing(q.buffer(-.7,join_style=2),10.8,16.2);ribs(ccw(q.exterior.coords[:-1]),10.8,16.2,1.9,.1,.45);e=orient(F.box(-l+1.2,l-1.2,-w+1.2,w-1.2));ext(e,16.2,18.,True);roof(e,18.,.7,.4)
ext(F.box(-14,20,-12,13),18,25.5);belt(F.box(-14,20,-12,13),24.6,.6,.35);[hvac(*F(u,v),3,6,2,46,18) for u,v in((-30,-6),(-24,8),(32,4))]
for k in range(7):ext(F.box(-22,22,-w-1.6-k*.5,-w+5) if 0 else F.box(-22,22,-w-3+k*.45,-w+3),b if k==0 else k*.17-.17,k*.17)
done('w142750074','Театр имени Наталии Сац',*C)
# «Москва»: длинный корпус, стеклянные вставки между глухими объёмами разной высоты
p=orient(fp('w313843694').simplify(.6));C=mid(p);b=low(C,p);panels(p,C,16.4,9.,4.,5.,.75,3,.25)
F=Fr(C,46.)
for u in(-118,-60,0,62,122):
    g=pp(F.box(u-13,u+13,-60,60).intersection(p.buffer(1.2,join_style=2)))
    for q in g:
        if q.area>120:side(orient(q),5.2,19.4);roof(orient(q),19.4,.8,.4);flat(q,5.2,False);belt(q,18.6,.6,.3)
vents(p,16.4,14,3,46);done('w313843694','ТРЦ «Москва»',*C)
