"""Точные модели зоны «Сайран»: автовокзал, торговые центры ADK, Grand Park и Riviera Park."""
import zonekit;zonekit.footprints('sairan')
from districts.kits.sairan import *
# ==================== автовокзал: огромная плита кровли со скошенным низом, стеклянный зал, галерея и лестницы
p=orient(fp('w159955644').simplify(.6));C=mid(p);b=low(C,p);F=Fr(C,16.2);U,V=80.5,23.5;H=14.4
R=[F(-U,-V),F(U,-V),F(U,V),F(-U,V)];I=[F(-U+9,-V+8.5),F(U-9,-V+8.5),F(U-9,V-8.5),F(-U+9,V-8.5)]
for k in range(4):j=(k+1)%4;quad((*R[k],12.6),(*I[k],9.8),(*I[j],9.8),(*R[j],12.6))
r=orient(Polygon(R));side(r,12.6,H);roof(r,H,.5,.6);[Face(a,q,12.6,H).mull(1.6,.18,0,.12) for a,q in edges(r)]
g=orient(F.box(-U+10,U-10,-V+9.5,V-9.5));glass(g,4.9,9.9,3.,2.5,.2);base=orient(F.box(-U+7,U-7,-V+6,V-6));glazing(base.buffer(-1.2,join_style=2),b,4.2);ext(base,4.2,5.,True);[f.mull(3.,.3,0,.3) for f in[Face(a,q,b,4.2) for a,q in edges(base.buffer(-1.2,join_style=2))]]
c=list(base.exterior.coords)[:-1];rail([q[:2] for q in c],5.,1.1,3.,True)
for u in np.linspace(-U+12,U-12,14):
    for v in(-V+6.6,V-6.6):ext(rect(*F(u,v),.8,.8,16),b,4.2)
for u in(-52,-20,20,52):           # каменные вставки между витражами
    for v in(-V+9.2,V-9.2):ext(F.box(u-5,u+5,v-.4,v+.4),5.,9.8)
for s in(-1,1):                    # наружные лестницы по торцам
    for k in range(12):ext(F.box(*sorted((s*(U-7),s*(U-4))),-6+k*.9,-5.1+k*.9),b,.4+k*.4)
for k in range(15):
    if k!=8:q=F.box(-14+k*1.9,-12.6+k*1.9,-V+.4,-V+.7);ext(q,H+.6,H+2.2,True)
for u,v in((-50,2),(-15,-3),(10,4),(44,0)):hvac(*F(u,v),3,6,2,16,H)
done('w159955644','Автовокзал «Сайран»',*C)
# ==================== ADK: стеклянные скруглённые углы в вертикальных рёбрах, глухие корпуса между ними
p0=fp('w219232718');p=orient(p0.buffer(-1.5).buffer(3,quad_segs=6).buffer(-1.5,quad_segs=6).simplify(.25));C=mid(p);b=low(C,p);H=18.6;side(p,b,H);roof(p,H,1.1,.5)
for a,q in edges(p):
    L=math.dist(a,q);f=Face(a,q,b,H)
    if L<16:f.mull(1.7 if L>1.7 else L,.16,0,.3,5.);f.rows(np.arange(5.,H,2.7),.25,0,.22)
    else:m=max(1,round(L/7));f.rows((5.,9.4,13.8),.18,0,.14);[f.box((k+.08)/m,(k+.92)/m,5.8,12.8 if k%3 else 9.,0,.25) for k in range(m) if k%2==0];[f.box(k/m-.1/L,k/m+.1/L,b,H,0,.18) for k in range(1,m)]
belt(p,4.4,.7,.8);belt(p,H-.8,.8,.35);vents(p,H,9,4,10)
for x,y,w,l in((-1075,3480,46,9),(-1062,3466,48,8),(-1012,3494,9,16),(-985,3500,44,12),(-990,3482,46,8)):q=rect(x,y,w,l,9);q.within(p) and ext(q,H,H+2.6)
x,y=-1118.,3472.;q=rect(x,y,13,10,9);ext(q,H,H+1.2);T([[(*a,H+1.2),(*c,H+1.2),(x,y,H+4.)] for a,c in loop(ccw(q.exterior.coords[:-1]))])
done('w219232718','ТРЦ ADK',*C)
# ==================== Grand Park и Riviera Park
p=orient(fp('w386983315').simplify(.8));C=mid(p);b=panels(p,C,12.6,9,3.2,4.4,.5,6);F=Fr(C,17.7)
for u,v,w,l in((-120,-108,26,9),(0,-108,34,9),(120,-108,26,9),(-180,0,9,34),(180,10,9,34),(-60,108,26,9),(90,108,26,9)):
    q=F.box(u-w/2,u+w/2,v-l/2,v+l/2);ext(q,b,15.2);belt(q,14.4,.8,.5);[f.mull(2.2,.2,0,.3) for f in[Face(a,c,b,14.) for a,c in edges(orient(q))]]
for k in range(-3,4):ext(F.box(k*42-.5,k*42+.5,-100,100),12.6,13.1)
vents(p,12.6,26,8,17.7);done('w386983315','ТРЦ Grand Park',*C)
p=orient(fp('w263327237').simplify(.8));C=mid(p);panels(p,C,15.1,7,3.4,4.6,.6,9);vents(p,15.1,6,3,10);done('w263327237','ТРЦ Riviera Park',*C)
