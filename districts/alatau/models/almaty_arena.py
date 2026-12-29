"""«Алматы Арена», большая: стеклянный изогнутый фасад, пояса-ленты, пологая белая крыша. По фотографиям и контуру OSM."""
import zonekit;zonekit.footprints('alatau-12')
from zonetools import *
p=fp('w728795819');C=mid(p);b=low(C,p);glazing(p.buffer(-7),b,6)
_,R,A,Q=shell(p,[(.86,5.),(.95,7.),(1.,13.),(1.01,19.),(.985,24.)],96,lambda t:2.2*math.sin(t+.6))
shell(p,[(.985,24.),(.99,25.),(.9,26.3),(.72,28.2),(.45,30.),(.2,30.8),(0,31.)],96,lambda t:2.2*math.sin(t+.6))
for k in range(0,96,2):      # переплёт стекла
    for q,r in zip(Q[:-1],Q[1:]):beam(q[k],r[k],.22)
for z in(9,12,15,18,21):swoosh(p,z,1.2,.6,.22,.25,1.,k=1)
for z,ph,h in((8.5,.4,1.5),(14.5,1.9,1.2),(20.,3.4,1.4)):swoosh(p,z,2.6,ph,h,1.1,1.005)
for k in range(24):t=2*np.pi*k/24;r=R[k*4]*.95;ext(Point(C[0]+r*np.cos(t),C[1]+r*np.sin(t)).buffer(.6,quad_segs=3),b,8)
for t in(-1.15,1.95):         # два входа с лестницей и козырьком
    r=np.interp(t%(2*np.pi),A,R);F=Fr((C[0]+r*np.cos(t),C[1]+r*np.sin(t)),math.degrees(t)-90)
    for k in range(8):ext(F.box(-16,16,-6,12-k*1.1),b if k==0 else k*.5-.5,k*.5+.1)
    ext(F.box(-13,13,-8,7),12.5,13.6,True);[ext(Point(*F(u,5.5)).buffer(.5,quad_segs=3),b,12.5) for u in(-11,-4,4,11)]
done('w728795819','Алматы Арена',*C)
