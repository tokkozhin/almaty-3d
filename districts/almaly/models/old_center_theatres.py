"""Театры и залы: опера имени Абая, ТЮЗ, филармония имени Жамбыла, театр кукол, большой зал консерватории.
Контуры и высоты частей — OSM, сверены по снимку Esri 2025-10-23; членение фасадов — на глаз по фотографиям, сами фотографии в проект не копировались."""
import zonekit;zonekit.footprints('old-center')
from districts.kits.old_center import *
# ==================== театр оперы и балета: портал с лоджией на шесть колонн, ярусный корпус, сценическая коробка
A=At(4364.6,5238,5.1);C=A(0,0);bt=-4.2;W=26.2;V0,V1=-42.6,41.
main=A.box(-W,V0,W,V1)
for k in'sew':
    a,b=A.side(k,-W,V0,W,V1);wall(a,b,bt,1.2);win(a,b,1.2,6.4,1,4.4,.32,.25,.72,.35);win(a,b,6.4,16.2,2,4.4,.36,.2,.8,.4,'arch',trim=.16);pil(a,b,6.4,16.2,4.4,.7,.28)
for u0,u1 in((-W,-19.4),(19.4,W)):   # крылья главного фасада
    a,b=A(u1,V1),A(u0,V1);wall(a,b,bt,1.2);win(a,b,1.2,6.4,1,3.4,.36,.25,.72,.35);win(a,b,6.4,16.2,1,6.8,.36,.16,.78,.4,'arch',trim=.2)
band(main,6.2,6.7,.25);band(main,16.2,17.3,.9);roof(main,17.2,.6,.5);hip(A,-W+1.4,V0+1.4,W-1.4,V1-1.2,17.4,3.2,0)
F0,F1=-19.4,19.4;VF=48.8;fr=A.box(F0,V1-1,F1,VF);Z0,Z1=6.2,15.6
for k in'ew':a,b=A.side(k,F0,V1-1,F1,VF);wall(a,b,bt,19);
a,b=A(F1,VF),A(F0,VF);L=F1-F0;wall(a,b,bt,Z0,[box(L/2+(k-2)*4.6-1.1,1.,L/2+(k-2)*4.6+1.1,4.6) for k in range(5)]+[box(L/2+s*15.6-.8,2,L/2+s*15.6+.8,4.4) for s in(-1,1)],.7)
wall(a,b,Z0,19,[box(L/2-12.6,Z0,L/2+12.6,Z1)],3.4,False)   # лоджия
r0,r1=A(12.6,VF-3.4),A(-12.6,VF-3.4);win(r0,r1,Z0,Z1,1,5.04,.42,.06,.74,.35,'all')
for k in range(6):sq(*A((k-2.5)*4.35,VF-.75),Z0+.35,Z1,1.05,A.a,.4)
for k in range(5):q=A((k-2)*4.35,VF-.5);ext(rect(*q,3.2,.16,A.a),Z0+1.15,Z0+1.32,True);[ext(rect(*A((k-2)*4.35+j*.42,VF-.5),.13,.13,A.a),Z0,Z0+1.15) for j in range(-3,4)]
for s in(-1,1):   # пилоны с картушами
    c=L/2+s*16.1;pan(a,b,box(c-1.9,7.4,c+1.9,14.6).difference(box(c-1.5,7.8,c+1.5,14.2)),0,.25);pan(a,b,box(c-.9,9,c+.9,12.6),0,.18)
    for e in(-2.9,2.9):pan(a,b,box(c+e-.35,Z0,c+e+.35,Z1),0,.3)
band(fr,5.9,6.4,.3);band(fr,15.6,16.1,.35)
for k in range(24):u=(k+.5)*L/24;pan(a,b,box(u-.5,16.35,u+.5,17.55).difference(Point(u,16.95).buffer(.32,4)),0,.16)   # фриз
band(fr,17.8,18.9,1.);ext(fr.buffer(-.3,join_style=2),18.9,19.6);at_=A.box(F0+.6,VF-3,F1-.6,VF-.6);ext(at_,19.6,20.9)
for k in range(31):ext(rect(*A(F0+1+k*(L-2)/30,VF-1.2),.75,.5,A.a),20.9,21.7)
hip(A,F0+1,V1-8,F1-1,VF-3.2,19.6,2.2,0);beam(A(0,VF-2,20.9),A(0,VF-2,27),.14)
steps(A,'n',-21,VF-.5,21,VF+4,.6,13,.42,.17)
for s in(-1,1):   # торшеры у лестницы
    q=A(s*20,VF+5.5);ext(rect(*q,1.6,1.6,A.a),bt-1,1.6);rd(*q,1.6,5,.22,8);[lathe(*pol(q,.55 if k else 0,k*TAU/4),[(0,5.+(k==0)*.6),(.3,5.3+(k==0)*.6),(0,5.7+(k==0)*.6)],8) for k in range(5)]
for u0,v0,u1,v1,h in((-17.4,-24,17.8,2.6,28.4),(-16.6,-41,18.6,-24,24.6)):
    q=A.box(u0,v0,u1,v1);[win(a,b,17,h,1,5,.24,.35,.7,.25) for a,b in edges(q)];band(q,h-.9,h,.6);flat(q,h);hip(A,u0,v0,u1,v1,h,3.4,.4)
for i,h in(('p831',9.),('p832',9.),('p833',7.)):
    p=fp(i);block(p,bt,-.2+3.2,h+3.2,2,3.4,None);u=A.bounds(p);flat(p,h+3.2);hip(A,*u,h+3.2,2.6,.4)
for i in('p834','p835'):p=fp(i);ext(p,bt,10);
p=fp('p836');ext(p,bt,6.6)
finish('r6609239','Театр оперы и балета имени Абая',C,['p828','p829','p830','p831','p832','p833','p834','p835','p836'])
# ==================== ТЮЗ: облицованный корпус под двускатной крышей, фронтон с рельефом, высокие проёмы к скверу
A=At(4020,7160.6,5.4);C=A(0,0);u0,v0,u1,v1=-37.6,-18.2,35.4,18.2;bt=-2.4;H=11.6;body=A.box(u0,v0,u1,v1)
for k in'sn':a,b=A.side(k,u0,v0,u1,v1);wall(a,b,bt,1);win(a,b,1,H,1,6.6,.16,.18,.78,.4)
a,b=A.side('e',u0,v0,u1,v1);wall(a,b,bt,H)
a,b=A.side('w',u0,v0,u1,v1);L=v1-v0;wall(a,b,bt,H,[box(L/2+k*5-1.75,.8,L/2+k*5+1.75,10.3) for k in(-1,0,1)],2.6,False);wall(*[tuple(np.array(q)+A.e*2.6) for q in(A(u0,8.4),A(u0,-8.4))],.8,10.4)
for k in(-1,0,1):   # витражи в глубине и двери
    c=L/2+k*5;f=Face(tuple(np.array(a)+A.e*2.5),tuple(np.array(b)+A.e*2.5),0,10);[f.box((c+x-.07)/L,(c+x+.07)/L,.8,10.2,0,.16) for x in(-1.6,-.55,.55,1.6)];[f.box((c-1.7)/L,(c+1.7)/L,z,z+.14,0,.16) for z in(3.6,5.8,8.)]
for s in(-1,1):   # боковые окна с мелким переплётом
    c=L/2+s*12.6;pan(a,b,box(c-1.7,2,c+1.7,10).difference(U([box(c-1.5+i*1.02,2.2+j*1.55,c-1.5+i*1.02+.9,2.2+j*1.55+1.4) for i in range(3) for j in range(5)])),0,.12)
gb=Polygon([(-.9,H),(L+.9,H),(L/2,H+5.1)]);pan(a,b,gb,-1,.5);pan(a,b,gb.difference(gb.buffer(-.7,join_style=2)),.5,.95);r=np.random.default_rng(7)
for k in range(34):   # рельеф фронтона
    x=r.uniform(3,L-3);t=H+.9+(1-abs(x-L/2)/(L/2))*3.3*r.uniform(.05,1);pan(a,b,Point(x,t).buffer(r.uniform(.3,.75),2).intersection(gb.buffer(-.8)),.5,.62+r.uniform(0,.2))
band(body,H-.7,H,.5);hip(A,u0+.4,v0,u1,v1,H,5.1,.8,(0,0));ext(A.box(4,-10,30,10),H,H+6.4);steps(A,'w',u0-3,v0+4,u0,v1-4,.7,6,.45,.16);beam(A(u0+1.5,0,16),A(u0+1.5,0,23),.13)
p=fp('p34');ext(p,bt,6);pd=A(-62,0);zb=gz(*pd)-gz(*C)
finish('w50652258','Театр юного зрителя имени Мусрепова',C,['p34'])
# ==================== филармония: портик из восьми столбов между глухими пилонами
p=fp('w50648311');A=At(5358,6096,3.7);C=mid(p);zc=gz(*A(0,-20))-gz(*C);bt=rise(C,p);w=A.bounds(p)
hall=orient(p.intersection(A.box(-28,-60,40,60)));hall=max(pp(hall),key=lambda g:g.area);wing=max(pp(p.difference(hall.buffer(.02))),key=lambda g:g.area)
H=13.2;q=orient(hall.simplify(.5));side(q,bt,1.6)
for a,b in edges(q):
    n=np.array([b[1]-a[1],a[0]-b[0]])/math.dist(a,b);sth=n@A.f<-.9 and A.inv(a)[1]<-40 and math.dist(a,b)>20
    if not sth:win(a,b,1.6,H,1,5.2,.3,.24,.7,.35,trim=.15)
    else:
        L=math.dist(a,b);wall(a,b,1.6,H,[box(1.6,1.6,L-1.6,11)],4.2,False);A2_=[tuple(np.array(e)-n*4.2) for e in(a,b)];win(*A2_,1.6,11,1,3.1,.5,.02,.72,.4);PA,PB=a,b
        for k in range(8):t=(1.6+.6+(k+.0)*(L-4.4)/7)/L;x,y=np.array(a)*(1-t)+np.array(b)*t-n*.7;sq(x,y,1.6,11,1.25,A.a,.25)
        for s in(0,1):x=.0 if s==0 else L-1.6;Face(a,b,1.6,H).box(x/L,(x+1.6)/L,1.6,H+.8,0,.7)
band(q,11,11.5,.3);band(q,H-.6,H+.1,.8);roof(q,H,1.1,.6);ext(A.box(-19,-12,17,30),H,H+3.6);hip(A,-19,-12,17,30,H+3.6,2.4,.3)
g=orient(wing.simplify(.5));block(g,bt,1.2,8.6,2,3.2,.6);d=np.array(PB)-PA;m=(np.array(PA)+PB)/2;B=At(*m,A.a);steps(B,'s',-11,-1.5,11,.5,1.4,7,.45,.18)
o=B(0,-31);zf=gz(*o)-gz(*C);oc=disc(o,8.6,8);ext(oc.difference(disc(o,7.6,8)),zf-1,zf+.75);flat(disc(o,7.6,8),zf+.4);lathe(*o,[(.9,zf),(.9,zf+.9),(0,zf+1.1)],10)   # восьмигранный фонтан
for k in range(10):t=k*TAU/10;beam([*pol(o,1.2,t),zf+.5],[*pol(o,.5,t),zf+3.2],.07);beam([*pol(o,.5,t),zf+3.2],[*o,zf+3.6],.06)
finish('w50648311','Казахская государственная филармония имени Жамбыла',C)
# ==================== театр кукол: бревенчатый фасад с башенкой и стеклянные крылья
A=At(4919,6638,5.);C=A(0,0);bt=-2.;Z=1.5
for i,h in(('p987',9.),('p988',8.6),('p989',8.6)):
    p=orient(fp(i).simplify(.4));side(p,bt,Z);glass(p,Z,h,1.7,[Z+k*1.45 for k in range(1,5)],.09,.13);roof(p,h,.35,.25)
    for a,b in edges(p):   # цветные панели — выпуклые квадраты
        L=math.dist(a,b);r=np.random.default_rng(int(L*10))
        for k in range(int(L/1.7)):
            j=int(r.integers(0,3));f=Face(a,b,Z,h)
            if r.random()<.45 and L>6:f.box((k*1.7+.1)/L,min(.99,(k*1.7+1.55)/L),Z+j*1.45+.1,Z+j*1.45+1.4,0,.07)
u0,v0,u1,v1=-5.4,-5.2,7.4,5.2;H=9.2;q=A.box(u0,v0,u1,v1);side(q,bt,Z)
for k in'sen':
    a,b=A.side(k,u0,v0,u1,v1);L=math.dist(a,b);w=[box(L*t-.6,z,L*t+.6,z+1.9) for t in(.2,.5,.8) for z in(2.5,6.2)] if k=='e' else[box(L*.55-.55,z,L*.55+.55,z+1.8) for z in(2.6,6.2)]
    if k=='e':w[2]=box(L/2-1,Z,L/2+1,4.6)
    wall(a,b,Z,H,w,.3);f=Face(a,b,Z,H)
    for z in np.arange(Z+.3,H-.1,.36):   # брёвна
        for s0,s1 in zip(*(lambda e:(e[::2],e[1::2]))([0,*[t for h_ in sorted((h for h in w if h.bounds[1]-.1<z<h.bounds[3]),key=lambda h:h.bounds[0]) for t in(h_.bounds[0]-.22,h_.bounds[2]+.22)],L])):f.box(s0/L,s1/L,z,z+.2,0,.1)
    for h in w:x0,y0,x1,y1=h.bounds;pan(a,b,box(x0-.22,y0-.2,x1+.22,y1+.3).difference(h),0,.2)
    if k=='e':pan(a,b,Polygon([(-.4,H),(L+.4,H),(L/2,H+2.3)]),-.4,.25)
wall(*A.side('w',u0,v0,u1,v1),Z,H);hip(A,u0,v0,u1,v1,H,2.3,.7,(0,0));t=A.box(-1.2,-1.5,1.8,1.5);ext(t,H+1,H+3.6);hip(A,-1.2,-1.5,1.8,1.5,H+3.6,2.4,.5);finial(*A(.3,0),H+5.8,.5)
steps(A,'e',u1,-5,u1+2.5,5,Z,9,.4,.17);finish('w27482822','Государственный театр кукол',C,['p987','p988','p989'])
# ==================== зал имени Рахмадиева: овальный купол над стеклянным барабаном и гранёный вестибюль
o=orient(fp('w1525165333').simplify(.2));C=mid(o);bt=-2.2;p=orient(fp('p1052').simplify(.5));block(p,bt,1,7.4,2,3.,.9,w=.62,lo=.2,hi=.84)
band(p,7.2,7.9,.35);o2=orient(o.buffer(3).buffer(-3));side(o2,bt,9.4)
for a,b in edges(o2.simplify(.4)):Face(a,b,1,9.4).mull(1.6,.14,0,.2,4)
band(o2,8.9,9.6,1.1);band(o2,3.8,4.3,.5);R=[(1.0,9.6),(.985,11),(.93,12.8),(.83,14.4),(.68,15.8),(.48,16.9),(.25,17.5)];c=np.array(C);E=[np.array(q[:2])-c for q in o2.simplify(.25).segmentize(2.6).exterior.coords[:-1]]
for (s0,z0),(s1,z1) in zip(R[:-1],R[1:]):loft([c+e*s0 for e in E],[c+e*s1 for e in E],z0,z1)
flat(Polygon([c+e*.25 for e in E]),17.5)
for e in E[::1]:
    for (s0,z0),(s1,z1) in zip(R[:-1],R[1:]):beam([*(c+e*s0),z0+.04],[*(c+e*s1),z1+.04],.13)
for s,z in R[1:]:
    q=[[*(c+e*s),z+.04] for e in E];[beam(a,b,.12) for a,b in zip(q,q[1:]+q[:1])]
m=(4128,5580)
finish('w1525165333','Большой концертный зал имени Рахмадиева',C,['p1052'])
