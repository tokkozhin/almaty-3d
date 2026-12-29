"""Точные модели зоны «Шымбулак». Контуры — OSM, этажность и форма крыш — на глаз по фотографиям, высоты оценочные."""
import zonekit;zonekit.footprints('shymbulak')
from zonekit import *
# ==================== Shymbulak Resort Hotel: галереи на склон, над ними крутая тёмная кровля, пологий скат к парковке
C=(15426,-8115);W=A2((15392.8,-8122.2));E=A2((15450.5,-8091.7));L=math.dist(W,E);d=(E-W)/L;s=np.array([d[1],-d[0]]);D=18.
P=lambda u,v,z:[*(W+d*u+s*v),z]
def out(pts,o,m=AUTO):   # выпуклая грань, наружу — в сторону o (вдоль, к склону, вверх)
    o=np.array([*(d*o[0]+s*o[1]),o[2]]);q=[np.array(P(*p)) for p in pts]
    if np.cross(q[1]-q[0],q[2]-q[0])@o<0:q=q[::-1]
    with made(m):
        for k in range(1,len(q)-1):T([q[0],q[k],q[k+1]])
R=16.3;M=10.7   # стена за галереями, низ крутой кровли
out([(0,0,-6),(L,0,-6),(L,0,11),(0,0,11)],(0,-1,0));out([(0,R,-3),(L,R,-3),(L,R,M),(0,R,M)],(0,1,0))
out([(0,0,11),(L,0,11),(L,15.5,16.5),(0,15.5,16.5)],(0,0,1),GRAPHITE);out([(0,D,M),(L,D,M),(L,15.5,16.5),(0,15.5,16.5)],(0,1,0),GRAPHITE);out([(0,R,M),(L,R,M),(L,D,M),(0,D,M)],(0,0,-1))
for u,o in((0,-1),(L,1)):out([(u,0,-6),(u,R,-6),(u,R,M),(u,15.5,16.5),(u,0,11)],(o,0,0));out([(u,R,M),(u,D,M),(u,15.5,16.5)],(o,0,0))
f=Face(W+s*R,E+s*R,-3,M);NOW.append(TIMBER)   # галереи и подпоры деревянные: видео, декабрь 2026
for z in(1.9,4.85,7.8):
    f.box(0,1,z,z+.25,0,1.7);f.box(0,1,z+1.15,z+1.27,1.55,1.7);f.box(0,1,z+.6,z+.68,1.58,1.68)
n=20
for k in range(n+1):
    u=min(max(k/n,.004),.996);f.box(u-.003,u+.003,-3,M,1.4,1.7)
    if k%2==0:beam(P(u*L,D+1.6,-1),P(u*L,D-.1,M),.35)   # наклонные деревянные подпоры
    if k<n:
        for z in(2.15,5.1,8.05):f.box(u+.012,u+.03,z,z+2.2,0,.08)
for k in range(26):u=(k+.5)*L/26;beam(P(u,D+.05,M+.1),P(u,15.55,16.4),.14)   # фальцы кровли
NOW.pop()
with made(LIGHT):
    for z in(2.05,5.):f.box(.01,.99,z-.12,z-.04,1.45,1.55)
q=fp('r18088738');side(q,-5,7.5);roof(q,7.5,.4)
done('r18088741','Shymbulak Resort Hotel',*C,also=['r18088738'])
# ==================== круглый ресторан: зал на опорах, гранёный тёмный венец, фонарь на крыше
c=(15369.2,-8144.);N=16;ring=lambda r:Polygon([(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.arange(N)*2*np.pi/N])
ext(ring(12),-4,4.5);ext(ring(17.2),4.5,5.1,True);glazing(ring(14.6),5.1,8.8,SHOP);flat(ring(17.6).difference(ring(14)),8.8,False)
NOW.append(GRAPHITE);lathe(*c,[(17.6,8.8),(17.8,9.3),(15.2,13)],N,False);NOW.pop();roof(ring(15.2),12.9,.3)
for k in range(N):
    t=k*2*np.pi/N;p=lambda r,z:[c[0]+r*math.cos(t),c[1]+r*math.sin(t),z]
    beam(p(16.4,-4),p(16.4,4.5),.45);beam(p(13,.5),p(16.8,4.5),.3);beam(p(16.4,5.1),p(16.4,8.8),.3);beam(p(17.8,9.2),p(15.2,13),.2)
with made(LIGHT):ext(ring(17.7).difference(ring(17.45)),8.72,8.86,True)
for a,b in edges(ring(14.6)):Face(a,b,5.1,8.8).mull(1.9,.12,0,.12)
for a,b in edges(ring(17)):beam([*a,6.2],[*b,6.2],.1);beam([*a,5.7],[*b,5.7],.06)
ext(ring(5.5),12.9,15.2);ext(ring(5.9),15.2,15.6,True);hvac(c[0]+9,c[1]+3,2.2,4,1.8,20,12.9)
done('r18088739','Круглый ресторан',*c)
