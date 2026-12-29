"""Земля листа: дороги, площадки, вода, тоннели, дома, деревья по клеткам → data/zones/<лист>/ground.gzbin. На карту их раскладывает cells.py.
Запуск: python district.py ground <лист>. Та же сетка метров и тот же снимок OSM, что в build_all.py. Исключения места — в districts/<район>/site/<лист>.py."""
import boot
import json, math, gzip, sys, os
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union
from zoneinfo import Zone, CELL, GX, GY, xy, lonlat, buildings
Z=Zone(sys.argv[1]);SITE=Z.site();area=box(*Z.box);x0_,y0_,x1_,y1_=Z.box
def parts(g):
    if g.is_empty:return
    if g.geom_type in ('LineString','Polygon'):yield g
    for item in getattr(g,'geoms',[]):yield from parts(item)
def coords(g):
    return [[round(x,2),round(y,2)] for x,y in g.coords]
LON,LAT=zip(lonlat(x0_-60,y0_-60),lonlat(x1_+60,y1_+60))
import roads as net
osm=net.osm();NET=net.load(Z.id);LINE=NET['lines'];MAJOR,TYPICAL=net.MAJOR,net.TYPICAL   # оси, ширины, разметка: roads.py
num_=lambda v,d:float(v.split(' ')[0].replace(',','.')) if v and v.split(' ')[0].replace(',','.').replace('.','',1).isdigit() else d
PW=lambda t:min(12.,max(1.2,num_(t.get('width') or t.get('cycleway:width'),dict(steps=3.6,pedestrian=5.,cycleway=3.4,path=1.6).get(t['highway'],2.2 if t.get('footway')=='sidewalk' else 2.8))))
# ширина рек без контура и без тега — по снимкам Esri от 20 марта 2026 (листвы нет): [(до какого y, ширина), …]
RIVER={'Есентай':[(1200,5),(7000,10),(1e9,6)],'Кіші Алматы':[(2500,5.5),(1e9,9)],'Үлкен Алматы':[(-2500,4.5),(5000,11),(1e9,8)],'Үлкен Алматы каналы':[(1e9,7)],'БАК':[(1e9,7)],'Қарғалы':[(1e9,4)],'Ақсай':[(1e9,4.5)],'Боралдай':[(1e9,5)],'Бутаковка':[(1e9,5)],'Сұлтанқарасу':[(1e9,5)]}
PATH=('footway','path','steps','cycleway','pedestrian','bridleway')
TUNNELS=SITE.get('TUNNELS',[]);APPROACH={i for t in TUNNELS for i in t[1:3]}   # подходы к тоннелям рисует underpasses.js
rows=[];dirt=[];hardroad=[];mouth=[]   # грунтовые дороги, асфальт, места, где асфальт переходит в грунт
skip=SITE.get('skip',lambda tags,line:False);skip_area=SITE.get('skip_area',lambda tags,area:False);dark=SITE.get('dark',lambda tags,line:False)   # dark — дорожки без общих фонарей
out=dict(roads=[],paths=[],walls=[],parking=[],fields=[],buildings=[],tunnels=[],garages=[],bridges=[],footbridges=[],weirs=[],crossings=[],courts=[],trees=[],rails=[],hedges=[],rims=[],props=[])
brook=[];play=[];lawns=[];deep=[];pond=[];plaza=[];major=[];minor=[]
# эстакады, путепроводы и тоннели (levels.py): поднятые и подземные куски дорог на земле не рисуются
with open('data/levels.json') as f:LV=json.load(f)
CUT={int(k):v for k,v in LV['cut'].items()};near=lambda *L:any(area.intersects(LineString([q[:2] for q in p]).buffer(8)) for p in L)
def ground_parts(i,p):   # что от линии осталось на земле
    s=0;out_=[]
    for a,b in sorted(CUT[i])+[[p.length,p.length]]:
        if a-s>1:out_.append(substring(p,s,a))
        s=max(s,b)
    return unary_union(out_) if out_ else LineString()
# лётное поле: полосы, рулёжки и перроны — те же слои, что на обычной карте; служебные проезды на нём без бордюров и фонарей
strips=[];apron=[];runway=[];ends=[]
for i,t,pts in osm['way']:
    if t.get('aeroway') not in('runway','taxiway') or len(pts)<2 or pts[0][0]==pts[-1][0]:continue
    p=LineString([xy(x,y) for _,x,y in pts])
    if area.distance(p)<60:
        w=t.get('width','').split(' ')[0]
        if t['aeroway']=='runway' and p.length>700:
            W_=float(w) if w.replace('.','',1).isdigit() else 45
            runway+=[[W_,coords(g)] for g in parts(p.intersection(area)) if g.length>1]
            for a,b in((0,40),(p.length,p.length-40)):
                a,b=p.interpolate(a),p.interpolate(b);q=p.interpolate(24 if a.distance(Point(p.coords[0]))<1 else p.length-24)
                if area.contains(q):ends.append([round(q.x,2),round(q.y,2),W_,round(math.atan2(b.y-a.y,b.x-a.x),4)])
        strips.append(p.buffer((float(w) if w.replace('.','',1).isdigit() else 45 if t['aeroway']=='runway' else 20)/2,cap_style=2))
for s,i,t,g in osm['area']:
    if t.get('aeroway') in('apron','runway','taxiway','helipad'):
        x0,y0,x1,y1=g.bounds
        if x1<LON[0] or x0>LON[1] or y1<LAT[0] or y0>LAT[1]:continue
        g=g.__class__([[xy(*c) for c in g.exterior.coords],*[[xy(*c) for c in r.coords] for r in g.interiors]][0],[[xy(*c) for c in r.coords] for r in g.interiors]).buffer(0) if g.geom_type=='Polygon' else unary_union([Polygon([xy(*c) for c in q.exterior.coords],[[xy(*c) for c in r.coords] for r in q.interiors]).buffer(0) for q in g.geoms])
        (apron if t['aeroway']=='apron' else strips).append(g)
strips=unary_union(strips).intersection(area);apron=unary_union(apron).intersection(area);field=unary_union([strips,apron]);airside=[]
ways={};out.update(runways=runway,thresholds=ends)
for i,t,pts in osm['way']:
    if len(pts)<2 or not any(LON[0]<x<LON[1] and LAT[0]<y<LAT[1] for _,x,y in pts):continue
    p=LINE[i]['g'] if i in LINE else LineString([xy(x,y) for _,x,y in pts])
    if not area.intersects(p):continue
    ways[i]=p
    h=t.get('highway')
    if h:
        if (t.get('tunnel') in ('yes','building_passage') and i not in CUT) or i in APPROACH or t.get('area')=='yes':continue
        if skip(t,p):continue
        path=h in PATH
        if not path and h not in TYPICAL:continue
        if path and t.get('footway')=='crossing':continue
        ln=LINE.get(i) if not path else None;w=ln['w'] if ln else 2.6 if path else TYPICAL[h];lifted=i in CUT;whole=p
        if lifted:p=ground_parts(i,p)
        if not field.is_empty and h=='service' and p.intersection(field.buffer(12)).length>.5*p.length:airside.append(p.buffer(w/2,quad_segs=3));continue
        for g in parts(p.intersection(area)):
            if g.length<1:continue
            if path and t.get('bridge')!='yes':out['paths'].append([h=='steps' or (None if dark(t,p) else False),PW(t),coords(g)])
            if not path:
                raw=bool(ln and ln['dirt']);out['roads'].append([w,0 if raw else ln['lanes'][0] if ln else 1,h in ('primary','trunk','secondary'),coords(g)])   # 0 полос — грунт
        if not path:
            for g in parts(p):
                if g.length<.5 or not area.intersects(g.buffer(w)):continue
                q=net.body(ln,g,whole.project(Point(g.coords[0]))) if ln else g.buffer(w/2,quad_segs=6)
                if ln and ln['dirt']:dirt.append((i,q))
                else:hardroad.append((i,q));(major if h in MAJOR else minor).append(q)
        for g in parts(p.intersection(area)):
            if g.length<1:continue
            if t.get('bridge')=='yes' and not lifted:out['footbridges' if path else 'bridges'].append([w,coords(g)] if not path else [w,h=='steps',coords(g)])
    elif t.get('barrier') in ('wall','fence','retaining_wall') and not SITE.get('skip_wall',lambda line:False)(p):
        for g in parts(p.intersection(area)):out['walls'].append(coords(g))
    elif t.get('railway') in('rail','light_rail','narrow_gauge','tram') and t.get('tunnel') in(None,'no') and not SITE.get('NO_RAILS'):
        for g in parts(p.intersection(area)):out['rails'].append(coords(g))
    elif t.get('waterway')=='weir':
        for g in parts(p.intersection(area)):out['weirs'].append(coords(g))
    elif t.get('waterway') in ('river','canal','stream','drain','ditch','tidal_channel') and t.get('tunnel') in (None,'no') and t.get('intermittent')!='yes':   # подземные русла не рисуем
        brook.append((t,p))
    elif t.get('barrier')=='hedge':
        for g in parts(p.intersection(area)):out['hedges'].append(coords(g))
    elif t.get('natural')=='tree_row':rows.append(p)
from shapely import transform
import numpy as np
basin=[];wild=lambda lat:xy(0,lat)[1]>-2500   # выше по ущелью русло природное: без бетонных стен и перил
for s,i,t,g in osm['area']:
    x0,y0,x1,y1=g.bounds
    if x1<LON[0] or x0>LON[1] or y1<LAT[0] or y0>LAT[1] or t.get('building') or t.get('boundary'):continue
    n,l,le=t.get('natural'),t.get('landuse'),t.get('leisure')
    if n=='water' or le=='swimming_pool' or l=='reservoir':k=deep if t.get('water') in ('river','canal') and wild(y0) else pond
    elif t.get('amenity')=='parking' and t.get('parking') not in ('underground','multi-storey'):k=out['parking']
    elif le in ('pitch','track','ice_rink'):k=out['fields']
    elif le=='playground':k=play
    elif t.get('amenity')=='fountain':k=basin
    elif t.get('highway') in ('pedestrian','footway') and t.get('area')=='yes':k=plaza
    elif n in ('wood','grassland','scrub') or l in ('forest','orchard','grass','meadow','cemetery','flowerbed','village_green','recreation_ground') or le in ('park','garden','golf_course'):k=lawns
    else:continue
    g=transform(g,lambda c:np.c_[xy(c[:,0],c[:,1])]).buffer(0)
    for g in parts(g.intersection(area)):
        if g.geom_type!='Polygon' or g.area<=2 or skip_area(t,g):continue
        k.append(g)
        if le=='pitch' and t.get('sport')!='ski_jumping':
            c=list(g.minimum_rotated_rectangle.exterior.coords)
            if math.dist(c[0],c[1])<math.dist(c[1],c[2]):c=c[1:]+[c[1]]
            out['courts'].append([t.get('sport',''),[round((c[0][0]+c[2][0])/2,2),round((c[0][1]+c[2][1])/2,2)],round(math.dist(c[0],c[1]),2),round(math.dist(c[1],c[2]),2),round(math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]),4)])
# Trace the actual centreline past each portal onto the adjacent approach roads.
for tunnel,start,end,width,drop,length in TUNNELS:
    p=ways[tunnel]
    def ramp(i,pt):
        q=ways[i]
        if Point(q.coords[-1]).distance(Point(pt))<.1:q=q.reverse()
        assert Point(q.coords[0]).distance(Point(pt))<.1
        return coords(substring(q,0,min(length,q.length)))
    q=LINE[tunnel]['lanes'] if tunnel in LINE else (1,1,True);out['tunnels'].append([width,drop,ramp(start,p.coords[0]),coords(p),ramp(end,p.coords[-1]),[q[0],q[1],int(q[2]),4],1])   # 1 — над рампой распорки
for i,t,lon,lat in osm['node']:
    if t.get('amenity')!='parking_entrance':continue
    q=Point(*xy(lon,lat))
    if not area.contains(q):continue
    p=min((g for g in ways.values() if not g.is_closed and min(Point(g.coords[j]).distance(q) for j in (0,-1))<.2),key=lambda g:g.length,default=None)
    if p is None or p.length<9:continue
    if Point(p.coords[-1]).distance(q)<.2:p=p.reverse()
    out['garages'].append(coords(substring(p,0,min(27,p.length))))
def heads(t):   # ширина дороги, с которой начинается каждая рампа: спуск расширяется к ней клином
    o=[]
    for p in(t[2],t[4]):
        a,b=Point(p[-1]),Point(p[-2]);u=math.atan2(a.y-b.y,a.x-b.x);w=0
        for i,g in ways.items():
            if i in LINE and g.distance(a)<.6:
                for e in(0,-1):
                    q=Point(g.coords[e]);k=1 if e==0 else -2
                    if q.distance(a)<.6:
                        d=math.atan2(g.coords[k][1]-q.y,g.coords[k][0]-q.x)
                        if abs((d-u+math.pi)%(2*math.pi)-math.pi)<.7:w=max(w,LINE[i]['e'][0 if e==0 else 1])
                if g.project(a)>1 and g.project(a)<g.length-1:w=max(w,LINE[i]['w'])
        o.append(round(min(max(w or t[0],t[0]*.75),t[0]*1.5),2))
    return o
for w,p in SITE.get('ROADS',[]):   # проезды, которых ещё нет в OSM
    out['roads'].append([w,1,False,coords(LineString(p))]);minor.append(LineString(p).buffer(w/2,quad_segs=6))
out['tunnels']+=[[*t,0] for t in LV['tunnels'] if near(*t[2:5])]
for t in out['tunnels']:t.append(heads(t))
for n,t in enumerate(out['tunnels']):   # соседние рампы не заходят друг на друга
    for e,k in((0,2),(1,4)):
        d=min([LineString(q[j]).distance(Point(t[k][-1])) for m,q in enumerate(out['tunnels']) if m!=n for j in(2,4)],default=99)
        if d<t[7][e]:t[7][e]=round(max(t[0]*.75,min(t[7][e],d)),2)
out['viaducts']=[v for v in LV['viaducts'] if near(v[3])]
# Match exact runtime IDs to support visibility filters, edits and picking.
FP=[]
around=[]   # соседние листы тоже мешают деревьям у края, но дом принадлежит только тому листу, где его середина
for i,C,pr in buildings(Z.box,300):
    poly=Polygon(C[0]).buffer(0)
    if not poly.intersects(area):continue
    around.append(poly);c=poly.centroid
    if x0_<=c.x<x1_ and y0_<=c.y<y1_:FP.append((i,poly,pr));out['buildings'].append([i,c.x,c.y])
CUTTING=[c for c in LV.get('cuttings',()) if near(c[0])];BRIDGE=[]
if CUTTING:   # сооружение со своим профилем (corridor.py): земля под выемкой вырезана, под мостом остаётся
    import corridor;out['cuttings']=CUTTING;PIT=corridor.area((0,),.3);BRIDGE=[corridor.area((2,),2.)];hide=unary_union([PIT.buffer(2),*BRIDGE]);out['walls']=[coords(g) for w in out['walls'] for g in parts(LineString(w).difference(hide)) if g.length>1];out['paths']=[[*p[:2],coords(g)] for p in out['paths'] for g in parts(LineString(p[2]).difference(PIT)) if g.length>.5]
from shapely.strtree import STRtree
# Земля делится на непересекающиеся куски: проезжая часть, тротуары, газоны, вода. Каждый кусок лежит на своей высоте, на стыках — бордюры.
flat=lambda p,w:LineString(p).buffer(w/2,cap_style=2,join_style=1,quad_segs=4)
def flared(p,w,m):   # рампа с раструбом: та же форма, что flare() в underpasses.js
    l=LineString(p);L=l.length;S=sorted({*np.arange(0,L,2.),L,*(l.project(Point(q)) for q in p)});o=[]
    for s in S:
        a,b=l.interpolate(max(0,s-.5)),l.interpolate(min(L,s+.5));c=l.interpolate(s);u,v=b.x-a.x,b.y-a.y;h=math.hypot(u,v);t=min(1,(L-s)/min(18,L*.5));k=(m+(w-m)*t*t*(3-2*t)-.1)/2/h;o.append(((c.x-v*k,c.y+u*k),(c.x+v*k,c.y-u*k)))
    return unary_union([Polygon([a[0],a[1],b[1],b[0]]).buffer(.01) for a,b in zip(o,o[1:])])
ramps=unary_union([flared(q,w,m) for w,_,a,_,b,_,_,M_ in out['tunnels'] for q,m in((a,M_[0]),(b,M_[1]))]+[flat(p,4.5) for p in out['garages']]+([PIT] if CUTTING else []))
smooth=lambda g:g.buffer(1.1,quad_segs=4).buffer(-1.1,quad_segs=4)
from shapely import prepared
house=unary_union(around);hq=prepared.prep(house)
solid_=lambda g:unary_union([q.buffer(0) for q in parts(g) if q.geom_type=='Polygon' and q.area>1e-4])   # без линий и точек, которые остаются от вычитания
def corners(g,R):
    """закруглённые бордюры: в каждый угол вписывается дуга самого большого радиуса, который туда входит. Узкие газоны между дорогами остаются"""
    g=g.simplify(.03);add=[];H=[Polygon(r) for p in parts(g) for r in p.interiors];HT=STRtree(H)   # островок целиком не заливается
    for r in R:
        for q in parts(g.buffer(r,quad_segs=3).buffer(-r,quad_segs=4).difference(g)):
            if q.geom_type=='Polygon' and .02<q.area<1.15*r*r and not hq.intersects(q) and not any(abs(H[k].area-q.area)<.05*q.area+.1 for k in HT.query(q,predicate='intersects')):add.append(q.buffer(.02))
        g=unary_union([g,*add]).simplify(.02);add=[]
    return smooth(g)
def ramp_mouth(p,w):   # улица у начала спуска шире на раздвинутые рампы и сходится к своей ширине клином
    (ax,ay),(bx,by)=p[-2],p[-1];l=math.hypot(bx-ax,by-ay) or 1;c,s=(bx-ax)/l,(by-ay)/l
    if any(g.distance(Point(bx+c*16,by+s*16))<.1 for g in major):major.append(Polygon([(bx-s*v+c*u,by+c*v+s*u) for u,v in((-.3,-w/2),(16,-1.5),(16,1.5),(-.3,w/2))]))
for v in out['viaducts']:   # под низким концом эстакады тоже асфальт: иначе тротуар проступает сквозь полотно
    if not v[1]:
        for a,b in zip(v[3],v[3][1:]):
            if min(a[2],b[2])<.7 and math.dist(a[:2],b[:2])>.05:major.append(LineString([a[:2],b[:2]]).buffer(v[0]/2+.1,cap_style=2))
for t in out['tunnels']:ramp_mouth(t[2],t[7][0]);ramp_mouth(t[4],t[7][1])
major+=[l.buffer(1.3,cap_style=2) for q in NET['marks'] if q[0]==2 for l in [q[2]] if l.intersects(area.buffer(40))]   # узкая щель между встречными половинами закрашена двойной сплошной: под ней асфальт
big=corners(unary_union(major),(9,6.5,4));road=corners(unary_union([big,*minor]),(5,3.2,2));raw=unary_union([q for _,q in dirt])
# грунт: примыкает к асфальту через 12 м, где щебень выходит на полотно
if not raw.is_empty:
    raw=corners(raw,(4,2.4)).difference(road)
    for i,q in dirt:   # каждый кусок оси от асфальта вглубь грунта — отдельный переход
        g=LINE[i]['g'];w=LINE[i]['w']
        if not g.intersects(road) and g.distance(road)>.3:continue
        for l in parts(g.difference(road)):
            for k in(l,l.reverse()):
                p=Point(k.coords[0])
                if k.length<4 or road.distance(p)>.3:continue
                n=k.interpolate(min(k.length,6));L=min(12,k.length/2 if road.distance(Point(k.coords[-1]))<.3 else k.length);mouth.append([round(p.x,2),round(p.y,2),round(math.atan2(n.y-p.y,n.x-p.x),4),round(L,1),w])
# узкие островки между полосами — разделительные газоны
from shapely import prepared
hp=prepared.prep(house);island=[]
for g in parts(road):
    for r in g.interiors:
        h=Polygon(r)
        if h.area<6000 and h.buffer(-7).is_empty and (not hp.intersects(h) or h.intersection(house).area<20):island.append(h)
basin+=SITE.get('BASINS',[])
for i,t,lon,lat in osm['node']:
    q=Point(*xy(lon,lat))
    if t.get('amenity')=='fountain' and area.contains(q) and not any(b.distance(q)<4 for b in basin):basin.append(q.buffer(2.6))
basin=[g for b in basin for g in parts(b.simplify(.1)) if g.geom_type=='Polygon' and g.area>1.5 and g.within(area)]
known=unary_union([*deep,*[g for g in pond if g.area>60]]).buffer(.3)      # где есть контур берегов, ось реки не нужна
for t,p in brook:
    k=t['waterway'];y=p.centroid.y
    w=num_(t.get('width'),None) or next((b for a,b in RIVER.get(t.get('name'),[(1e9,dict(river=4,canal=4,stream=1.8,drain=1.1,ditch=1.).get(k,1.2))]) if y<a),4)
    q=p.difference(known)
    if q.length>.5:(deep if w>=6 and 1200<y<12000 or w>=8 and y>-2500 and k=='river' and y<12000 else pond).append(q.buffer(min(w,30)/2,cap_style=2,join_style=1,quad_segs=4))
pond+=basin
for g in basin:out['rims'].append(coords(g.exterior))
deep=unary_union(deep).difference(unary_union([house,*[g for g in pond if g.area>2e4]]));pond=unary_union(pond).difference(unary_union([house,deep]))
water=unary_union([deep,pond]).intersection(area);fields=unary_union(out.pop('fields')+SITE.get('FIELDS',[]));parking=unary_union(out.pop('parking')+SITE.get('PARKING',[]));lawn=unary_union([*lawns,*island,*SITE.get('LAWNS',[])])
for w,p in SITE.get('WALKS',[]):out['paths'].append([False,w,coords(LineString(p))])
plaza+=SITE.get('SQUARES',[]);play+=SITE.get('PLAY',[])
walks=unary_union([LineString(p).buffer(w/2,cap_style=1) for s,w,p in out['paths']]+plaza).difference(unary_union(basin))
# слои совпадают с обычной картой (KEYS в city.js): 7 магистраль, 6 улица, 5 вода, 4 площадка, 3 тротуар, 2 парковка, 1 зелень, 0 земля
full=road.difference(ramps);road=full.intersection(area);raw=solid_(raw.intersection(area).difference(ramps));big=smooth(big);left=solid_(area.difference(ramps).difference(road).difference(raw))
def strips_(g):   # переход режется поперёк через 3 м: в вершинах лежит доля грунта
    for x,y,a,l,w in mouth:
        c,s=math.cos(a),math.sin(a);cut=[[(x+c*u-s*v,y+s*u+c*v) for v in(-w,w)] for u in(0,l/4,l/2,l*3/4,l)]
        for p,q in zip(cut,cut[1:]):yield Polygon([p[0],p[1],q[1],q[0]])
if raw.is_empty:gravel=[]
else:
    Z_=list(strips_(raw));mixed=[q for z in Z_ for q in parts(raw.intersection(z)) if q.geom_type=='Polygon'];zone=unary_union(Z_);gravel=[q for q in(*parts(raw.difference(zone)),*mixed) if q.geom_type=='Polygon' and q.area>.05]
road_all=unary_union([road,raw]);G={7:road.intersection(big),6:road.difference(big)}
lane=left.intersection(unary_union([strips,*airside]));G[6]=unary_union([G[6],lane]);left=left.difference(lane);deep=deep.difference(lane);pond=pond.difference(lane)   # полосы вровень с дорогой, без бордюров; ручьи под ними в трубе
span=unary_union([flat(p,w+1) for w,p in out['bridges']]);pond=unary_union([q.difference(road.difference(span)) if q.area>2e4 else q for q in parts(pond)])   # дорога по дамбе: под ней не вода
for k,g in((5,water),(4,unary_union([fields.difference(walks),unary_union(play).difference(fields)])),(2,unary_union([parking.difference(walks),apron])),(3,walks),(1,lawn),(0,area)):G[k]=left.intersection(g);left=left.difference(g)
road=road_all
G[0]=G[0].difference(house.buffer(-.6));del G[5]
rings=lambda g:[coords(r)[:-1] for r in(g.exterior,*g.interiors) if Polygon(r).area>.05]
# разметка и износ полотна: готовые линии из roads.py
def inside(L,at):   # записи, чья линия задевает лист
    return [q for q in L if (b:=q[at].bounds)[0]<x1_ and b[2]>x0_ and b[1]<y1_ and b[3]>y0_]
out['crossings']=[list(q) for q in NET['zebra'] if x0_<=q[0]<x1_ and y0_<=q[1]<y1_];out['arrows']=[list(q) for q in NET['arrows'] if x0_<=q[0]<x1_ and y0_<=q[1]<y1_]
marks=inside(NET['marks'],2);wear=inside(NET['wear'],8)
# скатные крыши: прямоугольные частные дома, корпуса общежитий из двух сдвинутых половин, шатры спортзалов
out['gables']=[];gable=SITE.get('gable',lambda id,kind,area:None)
for i,g,pr in FP:
        g=g.simplify(.3)
        if g.geom_type!='Polygon':continue
        kd=pr.get('kind');h=pr.get('height') or 0;n=len(g.exterior.coords)-1;special=gable(i,kd,g.area);tent=special=='tent';dorm=special=='dorm'
        house1=n==4 and g.area/g.minimum_rotated_rectangle.area>.88 and h<10 and g.area<330 and kd in('Частный дом','Жилой дом','Здание') and g.area>35
        if not(tent or dorm or house1):continue
        c=list(g.minimum_rotated_rectangle.exterior.coords);a,b=(c[0],c[1]) if math.dist(c[0],c[1])>math.dist(c[1],c[2]) else (c[1],c[2])
        if dorm:
            e=list(g.exterior.coords);a,b=max(zip(e[:-1],e[1:]),key=lambda s:math.dist(*s))
        an=math.atan2(b[1]-a[1],b[0]-a[0]);co,si=math.cos(an),math.sin(an);uv=[(x*co+y*si,y*co-x*si) for x,y in list(g.exterior.coords)[:-1]];U=[p[0] for p in uv];m=(min(U)+max(U))/2;Q=Polygon(uv)
        for lo,hi in([(min(U),m),(m,max(U))] if dorm else [(min(U),max(U))]):
            z=Q.intersection(box(lo+.1,-1e6,hi-.1,1e6)).buffer(-.6).bounds;v0,v1=z[1]-.6,z[3]+.6
            if dorm:   # у половин общий стык короче лестничной клетки: берём преобладающую ширину
                sl=Q.intersection(box((lo*3+hi)/4 if lo!=m else (lo+3*hi)/4-1,-1e6,((lo*3+hi)/4 if lo!=m else (lo+3*hi)/4-1)+1,1e6)).bounds;v0,v1=sl[1],sl[3]
            out['gables'].append([i,[[round(u*co-v*si,2),round(u*si+v*co,2)] for u,v in((lo,v0),(hi,v0),(hi,v1),(lo,v1))],round((v1-v0)*(.16 if tent else .22),2)])
# деревья: по снимку (zone_trees.py); где есть сверенные вручную — они
with open(Z.data+'/trees.json') as f:N=json.load(f)['trees']
M=SITE.get('MANUAL_TREES');T=[];old=Polygon()
if M:
    with open(f"{Z.code}/{M['file']}") as f:q=json.load(f)
    T=q['trees'];old=unary_union([box(*b) for b in q['cover']]).intersection(M['within'])
op=prepared.prep(old)
bad=prepared.prep(unary_union([house.buffer(.6),road.buffer(.2),ramps.buffer(.5),water.buffer(.3),field.buffer(110).buffer(-100),*[LineString(p).buffer(240) for w,p in runway if w>=45],*[LineString(p).buffer(2.4) for p in out['rails']],*[LineString([q[:2] for q in v[3]]).buffer(v[0]/2+1.2) for v in out['viaducts'] if len(v[3])>1],fields.buffer(-.5),*SITE.get('NO_TREES',[]),*basin,*BRIDGE]));ap=prepared.prep(area)
trees=[t for t in T if op.contains(Point(t[:2]))]+[t for t in N if not op.contains(Point(t[:2]))]
# посаженные деревья и аллеи из OSM — там, где на снимке кроны не нашлось
from scipy.spatial import cKDTree
have=cKDTree([t[:2] for t in trees] or [(0,0)]);own=[(*xy(a,b),num_(t.get('height'),0)) for i,t,a,b in osm['node'] if t.get('natural')=='tree' and LON[0]<a<LON[1] and LAT[0]<b<LAT[1]]+[(q.x,q.y,0) for p in rows for q in(p.interpolate(s) for s in np.arange(1,p.length,6.5))]
for x,y,h in own:
    if have.query((x,y))[0]>2.6:k=abs(math.sin(x*12.9+y*78.2)*43758.5)%1;h=min(18,h) or 5+3*k;trees.append([x,y,h,min(4,max(1.6,h*.3))]);have=cKDTree([t[:2] for t in trees]) if len(own)<400 else have
trees=[[*(round(v,1) for v in t[:4]),int(t[4]) if len(t)>4 else -1] for t in trees]   # порода — номер в KINDS из zone_trees.py
if any(t[4]<0 for t in trees):   # у сверенных вручную и взятых из OSM породы нет: берём у ближайшей кроны со снимка
    near=cKDTree([t[:2] for t in N] or [(0,0)])
    for t in trees:
        if t[4]<0:d,i=near.query(t[:2]);t[4]=int(N[i][4]) if N and d<6 else 8 if t[3]<1.9 else 3 if t[3]>4 else 4
out['trees']=[t for t in trees if ap.contains(Point(t[:2])) and not bad.contains(Point(t[:2]))]
# ---- парковая мелочь из OSM: [вид, x, y, поворот, размер]
hard=prepared.prep(unary_union([house,road,water]));PL=[LineString(p) for _,_,p in out['paths']];PT=STRtree(PL)
def prop(k,x,y,a=0.,s=1.):
    if ap.contains(Point(x,y)) and not hard.contains(Point(x,y)):out['props'].append([k,round(x,2),round(y,2),round(a,3),round(s,2)])
def facing(q):   # спинкой от ближайшей дорожки
    j=PT.nearest(q) if PL else None
    if j is None or PL[j].distance(q)>12:return 0.
    c=PL[j].interpolate(PL[j].project(q));s=PL[j].project(q);a,b=PL[j].interpolate(max(0,s-1)),PL[j].interpolate(min(PL[j].length,s+1));t=math.atan2(b.y-a.y,b.x-a.x)
    return t if (c.x-q.x)*-math.sin(t)+(c.y-q.y)*math.cos(t)>=0 else t+math.pi      # местная ось v смотрит на дорожку
for i,t,lon,lat in osm['node']:
    if not(LON[0]<lon<LON[1] and LAT[0]<lat<LAT[1]):continue
    q=Point(*xy(lon,lat));am=t.get('amenity');d=t.get('direction','')
    k='bench' if am=='bench' else 'bin' if am=='waste_basket' else 'table' if t.get('leisure')=='picnic_table' else 'shelter' if am=='shelter' or t.get('shelter')=='yes' and t.get('highway')=='bus_stop' else 'tap' if am=='drinking_water' else 'statue' if t.get('memorial') in('statue','bust','stele','obelisk') or t.get('artwork_type') in('statue','sculpture','bust') else 'gym' if t.get('leisure')=='fitness_station' else 'slide' if t.get('leisure')=='playground' else None
    if k and not SITE.get('skip_prop',lambda kind,at:False)(k,q):prop(k,q.x,q.y,-math.radians(float(d)) if d.isdigit() else facing(q))
for x in SITE.get('PROPS',[]):prop(*x)
for g in [g for p in play for g in parts(p.intersection(area)) if g.geom_type=='Polygon' and g.area>25]:   # игровые комплексы по площадке
    q=g.buffer(-1.8);c=list(g.minimum_rotated_rectangle.exterior.coords);a=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]);n=0;x0,y0,x1,y1=q.bounds if not q.is_empty else (0,0,0,0)
    for y in np.arange(y0+1,y1,6.2):
        for x in np.arange(x0+1,x1,6.2):
            if n<14 and q.contains(Point(x,y)):prop(('slide','swing','climb','spring','table')[n%5],x,y,a);n+=1
# ---- раскладка по клеткам
from shapely.geometry.polygon import orient
def seams(g):   # кромки с сохранением направления: внутренность слева
    return [LineString(r.coords) for p in parts(g) if p.geom_type=='Polygon' for r in(orient(p).exterior,*orient(p).interiors)]
def lines(L,c,ln=.05):
    return [coords(g) for l in L if l.intersects(c) for g in parts(l.intersection(c)) if g.geom_type=='LineString' and g.length>ln]
G={k:g.simplify(.06).buffer(0) for k,g in G.items()};RP=ramps.buffer(.25);soil=unary_union([Polygon([(x+c*u-s_*v,y+s_*u+c*v) for u,v in((l*.9,-w),(l*.9,w),(-2,w),(-2,-w))]) for x,y,a,l,w in mouth for c,s_ in[(math.cos(a),math.sin(a))]]) if mouth else Polygon()
kerb=[q for l in seams(full.simplify(.06)) for q in(parts(l.difference(RP)) if l.intersects(RP) else(l,))];G[11]=raw   # G[11] раскладывается по клеткам кусками (gravel)
if not raw.is_empty:   # у грунта бордюра нет, у перехода он сходит на нет
    rb,fb=raw.buffer(.12),full.buffer(.12).intersection(soil.buffer(2));RB,SO=prepared.prep(rb),prepared.prep(soil)
    kerb=[q for l in kerb for q in(parts(l.difference(rb)) if RB.intersects(l) else(l,))]+[q for l in seams(raw.simplify(.04)) if SO.intersects(l) for q in parts(l.intersection(soil).difference(fb))]
GT=STRtree(gravel) if gravel else None;bank=[seams(g.intersection(area)) for g in(deep,pond)]
num=lambda v:[round(x,2) for x in v]
cells={}
C0,R0,NW,NH=Z.rect
for a in range(C0,C0+NW):
    for b in range(R0,R0+NH):
        c=box(GX+a*CELL,GY+b*CELL,GX+(a+1)*CELL,GY+(b+1)*CELL)
        poly=lambda g:[rings(q) for q in parts(g.intersection(c)) if q.geom_type=='Polygon' and q.area>.3]
        has=lambda x,y:a==min(C0+NW-1,max(C0,math.floor((x-GX)/CELL))) and b==min(R0+NH-1,max(R0,math.floor((y-GY)/CELL)))
        mid=lambda p:has(*LineString(p).interpolate(.5,normalized=True).coords[0])
        cut=lambda k,at:[[*r[:at],q] for r in out[k] for q in lines([LineString(r[at])],c,1)]
        ids=[i for i,x,y in out['buildings'] if has(x,y)];s=set(ids)
        ox,oy=GX+a*CELL,GY+b*CELL;flat_=lambda p:[round((v-o)*100) for x,y in p for v,o in((x,ox),(y,oy))]   # сантиметры от угла клетки
        def pieces(L,at,least):   # куски линий внутри клетки: путь от начала сохраняется, поэтому штрихи не сбиваются на стыках
            o=[]
            for q in L:
                l=q[at];e=l.bounds
                if e[0]>c.bounds[2] or e[2]<c.bounds[0] or e[1]>c.bounds[3] or e[3]<c.bounds[1]:continue
                g=l if c.contains(l) else l.intersection(c)
                if at==2 and RP.intersects(g):g=g.difference(RP)      # краска улицы не висит над спуском и не лезет на парапет
                for p in parts(g):
                    if p.geom_type=='LineString' and p.length>least:o.append((q,p,0. if p is l else l.project(Point(p.coords[0])),l.length))
            return o
        paint=[[q[0],round(q[1]+s,1),*flat_(p.coords)] for q,p,s,_ in pieces(marks,2,.05)]
        cloth=[]
        for q,p,u0,l in pieces(wear,8,.4):
            k,w0,w1,sd,age,n,s0,ends=q[:8];f=lambda u:round((w0+(w1-w0)*u/l)*10)
            cloth.append([k,f(u0),f(u0+p.length),sd,age,n,round(s0+u0,1),*(round(min(v,25)*10) if ends&e else 250 for v,e in((u0,1),(l-u0-p.length,2))),*flat_(p.coords)])
        soil_=[rings(q) for k in(GT.query(c) if GT else ()) for q in parts(gravel[k].intersection(c)) if q.geom_type=='Polygon' and q.area>.05]
        cells[f'{a},{b}']=dict(ground={k:poly(g) if k!=11 else soil_ for k,g in G.items() if k!=11 or soil_},marks=paint,wear=cloth,mouths=[m for m in mouth if box(m[0]-14,m[1]-14,m[0]+14,m[1]+14).intersects(c)],arrows=[p for p in out['arrows'] if has(p[0],p[1])],kerbs=lines(kerb,c),beds=[poly(deep),poly(pond)],banks=[lines(l,c) for l in bank],roads=cut('roads',3),runways=cut('runways',1),thresholds=[p for p in out['thresholds'] if has(p[0],p[1])],rails=lines([LineString(p) for p in out['rails']],c,.5),paths=cut('paths',2),hedges=lines([LineString(p) for p in out['hedges']],c,.5),rims=[p for p in out['rims'] if has(*Polygon(p).centroid.coords[0])],props=[p for p in out['props'] if has(p[1],p[2])],walls=lines([LineString(p) for p in out['walls']],c,1),
            weirs=[p for p in out['weirs'] if mid(p)],bridges=[p for p in out['bridges'] if mid(p[1])],footbridges=[p for p in out['footbridges'] if mid(p[2])],crossings=[p for p in out['crossings'] if has(p[0],p[1])],courts=[p for p in out['courts'] if has(*p[1])],
            buildings=ids,gables=[g for g in out['gables'] if g[0] in s],trees=[t for t in out['trees'] if has(t[0],t[1])])
print({k:len(v) for k,v in out.items()},'клеток',len(cells))
raw=json.dumps(dict(tunnels=out['tunnels'],viaducts=out['viaducts'],garages=out['garages'],**({'cuttings':CUTTING} if CUTTING else {}),cells=cells),separators=(',',':'),default=bool).encode();packed=gzip.compress(raw,9,mtime=0)
with open(Z.data+'/ground.gzbin','wb') as f:f.write(packed)
print(Z.id,round(len(raw)/1e6,1),'МБ, сжато',round(len(packed)/1e6,2))
