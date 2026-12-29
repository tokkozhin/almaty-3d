"""Течение рек и каналов: ось русла по точкам, у каждой точки скорость → web/src/flow.json. Запуск: .venv/bin/python flow.py (около 10 с).
Оси — OSM. Куда течёт вода, решает рельеф; на ровном месте — порядок точек OSM (линию рисуют по течению). Скорость — формула Маннинга
по уклону и типичной глубине, то есть оценка: глубин и расходов у нас нет. Озёра из осей вырезаны: там вода стоит. Малые бассейны и фонтаны —
записи из одной точки: зимой они пустые, а не подо льдом."""
import boot
import json,math
import numpy as np
from shapely import STRtree
from shapely.geometry import LineString,Point,Polygon
from shapely.ops import transform,unary_union
import roads as net
from zoneinfo import xy
from terrain import Land
LD=Land();H=lambda P:np.asarray(LD.H(P[:,0].astype(float),P[:,1].astype(float)),float)
# ширина, глубина, шероховатость по Маннингу, предел скорости
KIND=dict(river=(8,.4,.042,3.6),stream=(2.4,.22,.05,3.),canal=(6,.9,.022,1.6),drain=(2,.25,.025,2.2),ditch=(1.6,.2,.035,1.6),tidal_channel=(3,.3,.04,1.))
num=lambda v,d:float(v.replace(',','.').split(' ')[0]) if v and v.replace(',','.').split(' ')[0].replace('.','',1).isdigit() else d
lines=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>3]
def flat(g):return transform(lambda x,y,z=None:xy(np.asarray(x),np.asarray(y)),g)   # градусы → метры карты
def main():
    o=net.osm();W=[]
    for r in o['way']:
        t=r[1]
        if len(r[2])>1 and t.get('waterway') in KIND and t.get('tunnel') in(None,'no'):W.append((t,LineString(np.c_[xy(np.array([q[-2] for q in r[2]],float),np.array([q[-1] for q in r[2]],float))])))
    tree=STRtree([l for _,l in W]);lakes=[];pools=[];wide=[]
    def sort(t,g):
        if g.is_empty:return
        L=sum(W[i][1].intersection(g).length for i in tree.query(g))
        if t.get('water') in('river','canal','stream') or L>30 and g.area/L<34 and t.get('water') not in('lake','reservoir','pond'):wide.append(g)
        elif g.area<900:pools.append(g)
        else:lakes.append(g)
    for r in o['area']:
        t=r[2]
        if not(t.get('natural')=='water' or t.get('leisure')=='swimming_pool' or t.get('landuse')=='reservoir' or t.get('amenity')=='fountain'):continue
        for g in getattr(flat(r[3]).buffer(0),'geoms',[flat(r[3]).buffer(0)]):sort(t,g)
    still=unary_union(lakes);broad=STRtree(wide);out=[];total=0;turned=0;speeds=[]
    for t,l in W:
        w,h,n,cap=KIND[t['waterway']];w=num(t.get('width'),w)
        for q in lines(l.difference(still)):
            m=max(2,int(q.length/8)+1);P=np.array([q.interpolate(k/(m-1),normalized=True).coords[0] for k in range(m)]);z=H(P);d=q.length/(m-1)
            if z[-1]-z[0]>max(1.,q.length*.004):P,z,turned=P[::-1],z[::-1],turned+1
            z=np.minimum.accumulate(z);k=max(1,round(60/d));i=np.arange(m);a,b=np.maximum(0,i-k),np.minimum(m-1,i+k)
            v=np.clip(h**(2/3)/n*np.sqrt(np.maximum(0,(z[a]-z[b])/np.maximum(d,(b-a)*d))),.35,cap)
            r=w/2+3
            for i in broad.query(q):
                c=q.interpolate(.5,normalized=True);r=max(r,min(60,wide[i].boundary.distance(c)*1.7+4)) if wide[i].contains(c) else r
            keep=list(LineString(P).simplify(.8).coords);S=LineString(P);s=[S.project(Point(c)) for c in keep] if len(keep)<m else None
            K=np.array(keep);V=np.interp(s if s is not None else np.arange(m)*d,np.arange(m)*d,v)
            Q=np.round(np.c_[K*2,V*20]).astype(int);D=np.diff(Q[:,:2],axis=0)
            out.append([round(r*2),*Q[0].tolist(),*np.c_[D,Q[1:,2]].ravel().tolist()]);total+=q.length;speeds+=V.tolist()
    for g in pools:c=g.centroid;out.append([round((math.sqrt(g.area/math.pi)*1.7+1.5)*2),round(c.x*2),round(c.y*2),0])
    json.dump(out,open('web/src/flow.json','w'),separators=(',',':'))
    print(f'русел {len(out)-len(pools)}, {total/1000:.0f} км, развёрнуто по рельефу {turned}, озёр {len(lakes)}, бассейнов {len(pools)}, скорость м/с: медиана {np.median(speeds):.1f}, 90% {np.percentile(speeds,90):.1f}')
if __name__=='__main__':main()
