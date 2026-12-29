"""Royal Tulip Almaty: корпуса с карнизами и парадная ротонда с колоннами и куполом. По фотографиям и контуру OSM."""
import zonekit;zonekit.footprints('medeu-r-17')
from zonetools import *
p=orient(fp('r6781790').simplify(.5));C=mid(p);b=low(C,p);H=20.4;side(p,b,.8);grid(p,.8,5.2,1,4.2,1.,.12,.45);grid(p,5.2,H,4,3.6,1.5,.34,.4,loggia=3);belt(p,5.,.6,.6);belt(p,16.6,.4,.45);belt(p,H-.4,.8,.9);roof(p,H,1.2,.5)
x,y=C[0]+8.,C[1]+51.;r=14.3;c=Point(x,y).buffer(r,quad_segs=12);glazing(c.buffer(-2.2),b,H);ext(c,b,1.);ext(c,5.,6.,True);ext(c.buffer(.7),H-1.6,H+.2,True);roof(c.buffer(.4),H+.2,1.,.4)
for k in range(24):t=2*np.pi*k/24;X,Y=x+(r-.8)*np.cos(t),y+(r-.8)*np.sin(t);lathe(X,Y,[(.8,1.),(.8,1.5),(.55,1.6),(.55,5.)],8);lathe(X,Y,[(.75,6.),(.75,6.6),(.55,6.8),(.48,H-2.4),(.8,H-1.6)],10)
for z in(9.6,13.2,16.6):glazing(c.buffer(-1.8),z,z+.5);flat(c.buffer(-1.8),z+.5)
c2=Point(x,y).buffer(9.,quad_segs=10);ext(c2,H,H+3.4);belt(c2,H+2.9,.6,.4);lathe(x,y,[(9.,H+3.4)]+[(9.*math.cos(t),H+3.4+6.2*math.sin(t)) for t in np.linspace(0,1.45,12)]+[(1.1,H+9.7),(1.1,H+11.4),(0,H+12.6)],40)
boxes(p.buffer(-4),H,3,8);done('r6781790','Отель Royal Tulip',*C)
