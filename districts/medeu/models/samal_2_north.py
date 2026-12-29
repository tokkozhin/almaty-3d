"""Самал-2, северный ряд: панельные дома 76–90 в 9 и 12 этажей между Мендикулова и Достыком, серый бетон, гранёные балконы, рыжие вставки.
Контуры и этажность — OSM, фасады — панорамы Яндекса 2024 (samal_2_north.sources.json)."""
import zonekit;zonekit.footprints((4830,3340,5160,3450))
from districts.kits.bays import *
def house(i,no,n):
    p=orient(fp(i).simplify(.12));C=mid(p);lo=low(C,p);G=1.;H=G+n*2.95;E=list(edges(p));r=np.array(p.minimum_rotated_rectangle.exterior.coords);k=int(np.argmax(np.hypot(*(r[1:]-r[:-1]).T)));ax=(r[k+1]-r[k])/np.hypot(*(r[k+1]-r[k]))
    for a,b in E:
        L=math.dist(a,b);long_=abs(np.dot(np.subtract(b,a)/L,ax))>.9
        with made(STONE):wall(a,b,lo,G)
        if L<1.3:spec='c'
        elif L<2.6:spec='c@R'
        elif L<4.6:spec='w'
        elif not long_:spec='w w' if L<8.5 else 'w w w'
        elif L<9.5:spec='B4.4 w'if L>6 else 'w w'
        else:spec='c.5 B4.6 c.8@R d w c.8@R B4.6 c.5'
        facade(a,b,G,H,n,spec,AUTO,win=(1.35,1.4));wall(a,b,H,H+1.1)
    roof(p,H+1.1,.2,.3);c=p.centroid;an=math.degrees(math.atan2(ax[1],ax[0]))
    with made(CONCRETE):ext(rect(c.x,c.y,5.4,4.2,an),H+1.1,H+3.9);x,y=np.array([c.x,c.y])+ax*5;ext(rect(x,y,2.,1.6,an),H+1.1,H+2.6)
    done(i,f'Самал-2, дом {no}',*C)
for i,no,n in(('w51214879',86,12),('w51214878',87,12),('w51214877',88,12),('w51214876','89А',12),('w240947884',79,12),('w439077635',78,12),('w439077634',77,12),('w439077633',76,12),('w51214869',85,9),('w1426800819',84,9),('w51214875',90,9),('w439077636',80,9),('w439077638',81,9)):house(i,no,n)
