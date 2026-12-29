"""«Нурлы-Тау», восточная половина и стеклянный пассаж между корпусами. Западная половина — zones/esentai/models_3_nurly.py."""
import zonekit;zonekit.footprints('alfarabi-east')
from districts.kits.nurly_tau import *
a=lambda **k:{i:(h,'arm') for i,h in k.items()}
block('w1455765208','«Нурлы-Тау», юго-восточный корпус',(4448.,3130.),{'w1455765208':(110,'peak'),'p459':(30,'hub'),'p458':(40,'hub'),'p454':(70,'hub'),**a(p457=44,p456=47,p455=50,p451=84,p449=95,p448=95,p452=84,p450=95,p453=84)})
block('w1455765222','«Нурлы-Тау», северо-восточный корпус',(4448.,3280.),{'w1455765222':(119,'peak'),'p466':(74,'hub'),**a(p464=93,p460=104,p463=93,p461=104,p462=104,p465=93)})
p=orient(fp('w1282123750').simplify(.5));C=(4390.,3121.);g=lambda x,y:gz(x,y)-gz(*C);lo=min(g(*q[:2]) for q in p.exterior.coords)-1.5;side(p,lo,8.4)      # стеклянный пассаж
for u,v in edges(p):f=Face(u,v,lo,8.4);f.mull(2.8,.16,0,.22);f.rows([1.5,4.6,7.7],.3,0,.25)
c=ccw(p);k=max(range(4),key=lambda i:math.dist(c[i],c[(i+1)%4]));A,B,D,E=[np.array(c[(k+i)%4]) for i in range(4)]      # A→B и D→E — длинные стороны
R=lambda s,t:[*((A*(1-s)+B*s)*(1-t)+(E*(1-s)+D*s)*t),8.4+3.4*math.sin(math.pi*t)]
for j in range(8):quad(R(0,j/8),R(1,j/8),R(1,(j+1)/8),R(0,(j+1)/8))
for i in range(15):
    for j in range(8):beam(R(i/14,j/8),R(i/14,(j+1)/8),.2)
for s in(0,1):
    q=[R(s,j/8) for j in range(9)];m=[*((np.array(q[0])+q[8])/2)[:2],8.4]
    for j in range(8):T([[m,q[j],q[j+1]] if s==0 else [m,q[j+1],q[j]]]);T([[m,q[j+1],q[j]] if s==0 else [m,q[j],q[j+1]]])
done('w1282123750','Пассаж «Нурлы-Тау»',*C)
