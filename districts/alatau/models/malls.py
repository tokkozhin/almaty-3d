"""Grand Park (второй корпус), Asia Park, Domillion. Контуры — OSM, кровля — снимок Esri 2025-10-23, фасады по фотографиям; высота Asia Park — лазер ICESat-2, остальные оценочные."""
import zonekit;zonekit.footprints('alatau-17')
from zonetools import *
# ==================== Grand Park: кремовые рифлёные стены, лента витрин, тёмные порталы с номерами входов
p=orient(fp('w386983316').simplify(.5));C=mid(p);H=8.6;b=low(C,p);F=Fr(C,17.4);glazing(p.buffer(-.4,join_style=2),b,H);roof(p,H,.8,.5)
for s,t in edges(p):
    f=Face(s,t,b,H);L=f.L;south=f.n[1]<-.5;m=max(1,round(L/12))
    for k in range(m):
        shop=south or k%3==0
        if shop:f.box(k/m,(k+1)/m,3.8,H+.4,-.4,0);[f.box((k+j/4)/m-.08/L,(k+j/4)/m+.08/L,b,3.8,-.4,-.1) for j in(1,2,3)];f.box(k/m,min(1,k/m+.9/L),b,3.8,-.4,0)
        else:f.box(k/m,(k+1)/m,b,H+.4,-.4,0)
        z=4.2 if shop else .4;n=max(1,int(L/m/1.5));[f.box((k+(j+.5)/n)/m-.22/L,(k+(j+.5)/n)/m+.22/L,z,H,0,.28) for j in range(n)]
def gate(u,v,s,w,h,o=5.):
    B=lambda u0,u1,a,c:F.box(u0,u1,*sorted((v+s*a,v+s*c)));ext(B(u-w/2,u-w/2+2.2,-1,o),b,h);ext(B(u+w/2-2.2,u+w/2,-1,o),b,h);ext(B(u-w/2,u+w/2,-1,o),h-2.,h,True);glass(orient(B(u-w/2+2.2,u+w/2-2.2,-.9,.3)),b,h-2.,1.8,2.8,.12)
q0=[(q[0]-C[0])*F.d[0]+(q[1]-C[1])*F.d[1] for q in p.exterior.coords];V=lambda u,s:max((s*((x-C[0])*F.n[0]+(y-C[1])*F.n[1]) for x,y in [LineString([F(u,-200),F(u,200)]).intersection(p).bounds[i:i+2] for i in(0,2)]))
for u in(-170,-95,-20,55,130):gate(u,-V(u,-1),-1,20,9.4);gate(u,V(u,1),1,14,7.4,3.5)
r=F.box(-228,190,-9,9).intersection(p.buffer(-2));[(ext(g,H,H+1.6),belt(g,H+1.3,.35,.25)) for g in pp(r)]
for u in np.arange(-190,190,42.):
    for v in(-42,42):[ext(g,H,H+.45) for g in pp(F.box(u-.4,u+.4,*sorted((math.copysign(10,v),v*1.6))).intersection(p.buffer(-1)))]
vents(p,H,22,12,17);done('w386983316','ТРЦ Grand Park, западный корпус',*C)
# ==================== Asia Park: зелёное стекло с наклоном наружу под широкой плитой, навес на колоннах, панельный корпус с кинозалом
p=orient(fp('w130052422').simplify(.5));C=mid(p);b=low(C,p);H=16.4;T4=orient(Polygon([(-4544,4718),(-4488,4738),(-4478,4772),(-4570,4796)]));w=orient(max(pp(p.difference(T4.buffer(-6,join_style=2))),key=lambda g:g.area).simplify(.5));w=orient(max(pp(p.difference(T4.buffer(.3,join_style=2))),key=lambda g:g.area).simplify(.5))
panels(w,C,H,6.5,3.,5.,.55,41);belt(w,5.3,1.,.7);belt(w,H-.6,.6,.4)
t0,t1=[ccw(T4.buffer(d,join_style=2).exterior.coords[:-1]) for d in(-3.4,-.6)];loft(t0,t1,6.6,18.6);bot=orient(Polygon(t0));flat(bot,6.6,False);ext(orient(T4.buffer(-3.,join_style=2)),5.4,6.7,True)
for(a,q),(a1,q1) in zip(loop(t0),loop(t1)):
    f=Face(a,q,6.6,18.6,None,a1,q1);f.mull(2.3,.14,0,.2);f.rows(np.arange(8.6,18.4,2.),.14,0,.2)
g=orient(T4.buffer(-8.,join_style=2));glass(g,b,5.4,2.6,2.7,.15);cc=T4.buffer(-4.2,join_style=2).exterior
for s in np.arange(4,cc.length,11.):q=cc.interpolate(s);x,y=q.x,q.y;lathe(x,y,[(.62,b),(.62,5.4)],12,False)
o=orient(T4.buffer(2.2,join_style=2));ext(o,18.6,19.5,True);z=o.buffer(-7,join_style=2);ext(z,19.5,20.4);belt(o,19.2,.35,.3)
A=Polygon([(-4568,4766),(-4539,4757.5),(-4571,4742)]).buffer(5.5,quad_segs=6);ext(A,H-.5,21.2);belt(A,20.4,.7,.4);ext(A.buffer(-2.5),21.2,22.3);ext(A.buffer(-6),22.3,22.9)    # атриум
q=orient(affinity.rotate(box(-4622,4757,-4587,4793),-161+180,origin=(-4604,4775)).intersection(w.buffer(-1.2)));[(ext(k,H,H+3.4),belt(k,H+3.,.4,.3)) for k in pp(q)]  # кинозалы
for x,y in((-4600,4722),(-4590,4726),(-4562,4732),(-4553,4734),(-4576,4785)):hvac(x,y,2.6,6,2.1,19,H if w.contains(Point(x,y)) else 20.4)
done('w130052422','ТРЦ Asia Park',*C)
# ==================== Domillion: стеклянный шар на колоннах между двумя крыльями с рядами окон
p=orient(fp('w164215097').simplify(.6));C=mid(p);b=low(C,p);H=16.4;c=(-4316.,5749.);R=18.
w=[orient(g) for g in pp(p.difference(Point(c).buffer(R-1.5)))];w=orient(max(w,key=lambda g:g.area).simplify(.5));glazing(w.buffer(-.4,join_style=2),b,H);roof(w,H,1.,.5)
for s,t in edges(w):
    L=math.dist(s,t);f=Face(s,t,b,H)
    if L<7:f.box(0,1,b,H,-.4,0);continue
    m=max(1,round(L/7.2));st=L/m;wall(s,t,b,H,[box((k+.16)*st,.3,(k+.84)*st,3.9) for k in range(m)]+[box((k+q)*st,z,(k+q+.2)*st,z+1.5) for k in range(m) for q in(.16,.4,.64) for z in(6.,9.3,12.6)],.38)
    [f.box(max(0,k/m-.45/L),min(1,k/m+.45/L),b,H+.8,0,.5) for k in range(m+1)];f.box(0,1,4.4,5.1,0,.6);f.box(0,1,H-.8,H-.1,0,.35)
z0=5.6;zc=9.5;h=15.6;pr=[(R*.965*0+R*math.sqrt(1-((z0-zc)/h)**2),z0)]+[(R*math.cos(a),zc+h*math.sin(a)) for a in np.linspace(0,math.pi/2,13)];lathe(*c,pr,48)
for k in range(24):
    a=2*math.pi*k/24;q=[(c[0]+(x+.06)*math.cos(a),c[1]+(x+.06)*math.sin(a),y) for x,y in pr[:-2]];[beam(u,v,.16) for u,v in zip(q[:-1],q[1:])]
for x,y in pr[1:-2]:lathe(*c,[(x,y-.07),(x+.14,y-.07),(x+.14,y+.07),(x,y+.07)],48,False)
lathe(*c,[(R-1,4.2),(R+1.,4.2),(R+1.,z0),(R-1,z0)],48,False);lathe(*c,[(R-3.6,b),(R-3.6,4.3)],40,False)
for k in range(20):a=2*math.pi*k/20;x,y=c[0]+(R-.3)*math.cos(a),c[1]+(R-.3)*math.sin(a);ext(Point(x,y).buffer(.5,quad_segs=3),b,4.2);x,y=c[0]+(R-3.5)*math.cos(a),c[1]+(R-3.5)*math.sin(a);beam([x,y,b],[x,y,4.2],.2)
[ext(rect(-4338+i*2.6,5756-j*4,1.8,3.2,24),H,H+1.7) for i in range(3) for j in range(4) if w.contains(Point(-4338+i*2.6,5756-j*4))]
for x,y in((-4340,5700),(-4322,5690),(-4306,5800),(-4310,5822)):w.contains(Point(x,y)) and hvac(x,y,2.6,6,2.1,24,H)
done('w164215097','ТРЦ Domillion',*C)
