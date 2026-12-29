"""Горнолыжные трассы Шымбулака: .venv/bin/python pistes.py → districts/medeu/pistes.json (показ — web/src/pistes.js).
Оси, сложность и освещение (lit) — OSM; у освещённой площади 533564139 освещены и все трассы внутри неё. Ширина — оценка по снимку.
Мачты: шаг и сторона — оценка по видео ночного катания и фото 2012 года (высокие белые столбы вдоль края трассы), точных координат в OSM нет."""
import boot
from common import *;import pickle,shapely,terrain
AREA=533564139
WIDTH={'novice':22,'easy':26,'intermediate':30,'advanced':24}
SKIP={255904779,562653944,1319235119,1469487543}   # обрезки по 14 м, сноупарк площадью
def run():
    O=pickle.load(open('data/all/osm.pkl','rb'));L=terrain.Land();P={};lift=[]
    for i,t,p in O['way']:
        if not('piste:type' in t or t.get('aerialway') in('gondola','mixed_lift','chair_lift','t-bar','magic_carpet')) or len(p)<2:continue
        c=np.array([[(q[-2]-LON0)*KX,(q[-1]-LAT0)*KY] for q in p])
        if not((c[:,0]>15000)&(c[:,0]<19000)&(c[:,1]<-7800)&(c[:,1]>-10500)).all():
            if 'aerialway' in t and t['aerialway']=='gondola' and c[-1][0]>15000:lift.append(LineString(c))
            continue
        if 'aerialway' in t:lift.append(LineString(c))
        elif t['piste:type']=='downhill' or i==AREA:P[i]=(t,c)
    lit=Polygon(P[AREA][1]).buffer(6);runs=[]
    for i,(t,c) in P.items():
        if i in SKIP or t.get('area')=='yes':continue
        z=L.H(c[:,0],c[:,1]);c=c if z[0]>=z[-1] else c[::-1];l=LineString(c)
        on=t.get('lit')=='yes' or t.get('lit')!='no' and l.intersection(lit).length>.7*l.length
        q=np.array([l.interpolate(s).coords[0] for s in np.linspace(0,l.length,max(3,round(l.length/12)))])
        for _ in range(3):q[1:-1]=q[1:-1]*.5+(q[:-2]+q[2:])*.25   # поворот без изломов
        runs.append(dict(id=i,name=t.get('name:ru') or t.get('name') or t.get('int_name') or '',level=t.get('piste:difficulty',''),lit=bool(on),w=WIDTH.get(t.get('piste:difficulty'),26),pts=np.round(q,1).tolist()))
    lifts=shapely.union_all(lift).buffer(9);M=[]
    for r in sorted(runs,key=lambda r:-len(r['pts'])):
        if not r['lit']:continue
        l=LineString(r['pts']);side=1
        for s in np.arange(18,l.length-5,46):
            a,b=l.interpolate(s-3),l.interpolate(s+3);d=np.array([b.x-a.x,b.y-a.y]);d/=np.hypot(*d);n=np.array([-d[1],d[0]]);side=-side
            for k in(side,-side):
                x,y=np.array([(a.x+b.x)/2,(a.y+b.y)/2])+n*k*(r['w']/2+3)
                if lifts.contains(Point(x,y)) or any(math.dist((x,y),m[:2])<34 for m in M):continue
                if any(LineString(q['pts']).distance(Point(x,y))<q['w']*.38 for q in runs if q is not r):continue
                M.append([round(float(x),1),round(float(y),1),round(math.atan2(-n[1]*k,-n[0]*k),2)]);break
    json.dump(dict(area=np.round(P[AREA][1],1).tolist(),runs=runs,masts=M),open('districts/medeu/pistes.json','w'),ensure_ascii=False,separators=(',',':'))
    print('трасс',len(runs),'освещено',sum(r['lit'] for r in runs),'км',round(sum(LineString(r['pts']).length for r in runs)/1e3,1),'мачт',len(M))
    for r in runs:print(r['id'],r['name'],r['level'],r['lit'],round(LineString(r['pts']).length))
if __name__=='__main__':run()
