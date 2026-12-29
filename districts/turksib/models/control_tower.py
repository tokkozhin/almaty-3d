"""Контрольная башня аэропорта: дуговой корпус в шесть этажей, два цилиндра по концам, на северном — диспетчерский зал. По фотографиям и контуру OSM."""
import zonekit;zonekit.footprints('turksib-12')
from zonetools import *
p=orient(fp('w1212182963').simplify(.7));C=mid(p);b=low(C,p);B=24.;side(p,b,.6);grid(p,.6,B-1.,6,3.4,.9,.4,.4);belt(p,B-1.4,.6,.5);roof(p,B-1.,1.,.4);boxes(p,B-1,5,6)
for u,v,H,r in((-14.5,-42.,B+2,6.6),(-13.7,43.3,50.,5.4)):
    x,y=C[0]+u,C[1]+v;q=Point(x,y).buffer(r,quad_segs=8);ext(q,b,H)
    for k in range(12):t=2*np.pi*k/12;beam([x+r*np.cos(t),y+r*np.sin(t),0],[x+r*np.cos(t),y+r*np.sin(t),H],.5)
    for z in np.arange(4,H,4.2):belt(q,z,.35,.3)
x,y=C[0]-13.7,C[1]+43.3
lathe(x,y,[(5.4,46),(9.6,50),(9.6,51.2),(8.2,51.2),(8.2,53.6),(9.9,53.8),(9.9,54.6)],24,False);rail([(x+9.7*np.cos(t),y+9.7*np.sin(t)) for t in np.linspace(0,2*np.pi,25)[:-1]],54.6,1.1,2.,True)
lathe(x,y,[(9.9,54.6),(7.3,54.6),(8.6,59.4),(9.4,59.6),(9.4,60.4),(0,61.)],24,False)
for k in range(24):t=2*np.pi*k/24;beam([x+7.35*np.cos(t),y+7.35*np.sin(t),54.6],[x+8.65*np.cos(t),y+8.65*np.sin(t),59.5],.22)
beam([x,y,61],[x,y,70],.35);lathe(x+2.4,y+1,[(1.6,61),(1.6,62.2),(1.3,63.6),(0,64.2)],14)
done('w1212182963','Контрольная башня аэропорта',*C)
