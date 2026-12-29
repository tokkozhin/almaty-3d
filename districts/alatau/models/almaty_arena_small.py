"""«Алматы Арена», малая: овальная оболочка с лентами."""
import zonekit;zonekit.footprints('alatau-16')
from zonetools import *
p=fp('w448941080');C=mid(p);b=low(C,p);glazing(p.buffer(-5),b,5)
_,R,A,Q=shell(p,[(.88,4.),(.96,5.5),(1.,10.),(1.,15.)],80,lambda t:1.4*math.sin(t+2))
shell(p,[(1.,15.),(1.,15.9),(.9,17.),(.7,18.6),(.4,20.),(0,20.6)],80,lambda t:1.4*math.sin(t+2))
for k in range(0,80,2):
    for q,r in zip(Q[:-1],Q[1:]):beam(q[k],r[k],.2)
for z in(7,9.5,12):swoosh(p,z,.8,2,.2,.22,1.,k=1)
for z,ph,h in((7,.4,1.2),(12.,2.2,1.1)):swoosh(p,z,1.8,ph,h,.9,1.005)
t=2.6;r=np.interp(t,A,R);F=Fr((C[0]+r*np.cos(t),C[1]+r*np.sin(t)),math.degrees(t)-90);ext(F.box(-11,11,-6,6),8.5,9.4,True);[ext(Point(*F(u,4.6)).buffer(.4,quad_segs=3),b,8.5) for u in(-9,0,9)]
done('w448941080','Алматы Арена, малый лёд',*C)
