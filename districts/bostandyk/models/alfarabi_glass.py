"""Аль-Фараби, 34–40: стеклянные конторские корпуса за Театром Алматы — тёмный витраж в тонких горизонтальных ламелях, вогнутые длинные стороны, светлый навес над крышей.
Контуры и высоты — OSM, фасады — съёмка с дрона (ролик 4K, 3:22) и панорама Яндекса 2024 (alfarabi_glass.sources.json)."""
import zonekit;zonekit.footprints((4010,2620,4280,2880))
from zonetools import *
from zone_signs import sign
def office(ids,name,H,n,m,canopy=True):
    U=shapely.union_all([fp(i).buffer(.1,join_style=2) for i in ids]);C=mid(U)
    p=orient(max(pp(U.buffer(.4).buffer(-.5)),key=lambda q:q.area).simplify(.25));lo=low(C,p);G=4.6;t=H-1.2;fl=(t-G)/(n-1);base=orient(max(pp(p.buffer(-1.4,join_style=2)),key=lambda q:q.area))
    glazing(base,lo,G,SHOP);flat(p,G,False);[ext(Point(*p.exterior.interpolate(s).coords[0][:2]).buffer(.32,quad_segs=2),lo,G) for s in np.arange(2,p.length,7.5)];glazing(p,G,t,m)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,G,t)
        if L<.5:continue
        with made(METAL):f.rows([G+r*fl+e for r in range(n-1) for e in(.55,1.1,1.65)],.1,0,.32)
        with made(PLASTER):f.rows([G+r*fl for r in range(n-1)],.38,0,.18)
        f.mull(1.5 if L>1.5 else L,.07,0,.1)
    with made(PLASTER):belt(p,G-.3,.6,.35);belt(p,t-.35,.6,.45)
    roof(p,t,1.,.35);vents(p,t,6,len(ids)+n,38)
    if canopy:   # решётка над кровлей
        q=p.buffer(-3,join_style=2);q=max(pp(q),key=lambda s:s.area);x0,y0,x1,y1=q.bounds
        with made(SILVER):
            belt(orient(q),t+3.6,.3,.2);[beam([*c[:2],t],[*c[:2],t+3.7],.2) for c in q.exterior.coords[:-1:2]]
            for y in np.arange(y0+1.5,y1,3.):
                for g in getattr(q.intersection(LineString([(x0,y),(x1,y)])),'geoms',[q.intersection(LineString([(x0,y),(x1,y)]))]):
                    if g.geom_type=='LineString' and g.length>2:c=g.coords;beam([*c[0],t+3.75],[*c[-1],t+3.75],.14)
    done(ids[0],name,*C,also=ids[1:])
office(['w222212998'],'Бизнес-центр, аль-Фараби, 34',26.7,8,CLEAR)
office(['w234823413'],'Бизнес-центр, аль-Фараби, 36',23.7,7,GLASS,False);office(['w234823407'],'Бизнес-центр, аль-Фараби, 38',23.7,7,GLASS,False);office(['w234823405'],'Бизнес-центр, аль-Фараби, 40',23.7,7,GLASS)
