"""Серийные пятиэтажки (хрущёвки и похожие дома в 4–5 этажей) всего города → districts/series.json. Запуск: python district.py series, потом district.py cells.
Для каждого дома: [этажи, крыша, двор]. Крыша 1 — скатная, 0 — плоская. Двор — куда смотрят подъезды: угол наружу в градусах от востока против часовой, null — дом с углом или дорог рядом нет.
Фасад у всех один, его рисует series() в web/src/frontage.js; дома с точной моделью он не трогает.
Кого берём: вытянутый корпус шириной 9,5–17 м и от 24 м длиной, 4–5 этажей по базе, а где их нет — по высоте. Дом без назначения («Здание») — только с номером, без названия и ближе к типовым размерам.
Скат виден на снимке: половины крыши по сторонам конька разной яркости. Разницы нет или мешают деревья — крыша остаётся плоской. У корпусов вплотную крыша общая.
Подъезды — со стороны проезда, а если рядом большая улица, то с обратной от неё."""
import boot
import json,math,gzip,collections
import concurrent.futures as cf
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.strtree import STRtree
import zoneinfo as zi
OUT='districts/series.json'
def pick(p,rings):
    """этажи, если это серийный дом; иначе None"""
    kind,lv,h=p.get('kind'),p.get('levels'),p.get('height') or 0
    if kind not in('Жилой дом','Здание','Общежитие') or not 11.5<=h<=19.5 or lv not in(4,5,None) or len(rings)>1:return
    g=Polygon(rings[0])
    if not g.is_valid or g.area<250:return
    r=g.minimum_rotated_rectangle;a,b,c=list(r.exterior.coords)[:3];w,l=sorted([math.dist(a,b),math.dist(b,c)]);solid=g.area/r.area>.88
    if solid:ok=9.5<=w<=17 and l>=24 and l/w>=1.7
    else:ok=kind=='Жилой дом' and lv and 9<=2.15*g.area/g.length<=16.5 and g.length>110 and len(rings[0])<=15   # дом углом или буквой П: по средней ширине крыла
    if kind=='Здание':ok=ok and solid and p.get('house') and not p.get('name') and 10.5<=w<=15.5 and l>=30 and (lv or h>=12.5 or l>=45)
    return (lv or (5 if h>=15.4 else 4),g,solid) if ok else None
def axis(g):
    """середина, направление длинной стороны, длина, ширина"""
    a,b,c=[np.array(q) for q in list(g.minimum_rotated_rectangle.exterior.coords)[:3]]
    if math.dist(a,b)<math.dist(b,c):a,b,c=b,c,b+c-a
    return (a+c)/2,(b-a)/math.dist(a,b),math.dist(a,b),math.dist(b,c)
def pitched(I,px,g):
    m,u,l,w=axis(g);v=np.array([-u[1],u[0]]);S=np.linspace(-l*.42,l*.42,60);T=np.arange(-w/2-6,w/2+6.01,.4)
    x=m[0]+u[0]*S[None]+v[0]*T[:,None];y=m[1]+u[1]*S[None]+v[1]*T[:,None];c,r=px(x,y);H,W=I.shape[:2]
    Q=np.median(I[np.clip(r.astype(int),0,H-1),np.clip(c.astype(int),0,W-1)],1);P=Q@[.299,.587,.114];best=0   # полоса крыши вдоль дома → один цвет
    for s in np.arange(-5,5.01,.4):   # крыша на снимке сдвинута наклоном съёмки
        A,B=P[(T>s-w/2+1.2)&(T<s-.6)],P[(T>s+.6)&(T<s+w/2-1.2)]
        if len(A)<4 or len(B)<4:continue
        d=abs(np.median(A)-np.median(B));best=max(best,d/(4+2.2*max(A.std(),B.std())+.03*P.mean()))
    k=abs(T)<w/2-2;P=P[k].mean();Q=np.median(Q[k],0)   # цветной металл и светлый шифер бывают только на скатах, битум тёмно-серый
    return bool(best>=1.7 or max(Q[0],Q[2])>1.45*min(Q) or P>135 and best>=1)
def yard(g,T,R):
    m,u,l,w=axis(g);s=[]
    for k in(1,-1):
        n=np.array([-u[1],u[0]])*k;L=LineString([m+n*(w/2+3)-u*l*.35,m+n*(w/2+3)+u*l*.35]);drive=street=60.
        for i in T.query(L.buffer(45)):
            q,rw,big=R[i];p=q.interpolate(q.project(L.centroid))
            if (p.x-m[0])*n[0]+(p.y-m[1])*n[1]<w/2:continue
            d=max(0,L.distance(q)-rw/2)
            if big or rw>=8:street=min(street,d)
            else:drive=min(drive,d)
        s.append((street-60)*.7+(60-drive))
    if abs(s[0]-s[1])<1:return None
    k=1 if s[0]>s[1] else -1;return round(math.degrees(math.atan2(u[0]*k,-u[1]*k)))
def sheet(id):
    from PIL import Image
    import zone_sat as S
    Image.MAX_IMAGE_PIXELS=None;Z=zi.Zone(id);J=[]
    for i,C,p in zi.buildings(Z.box,120):
        q=pick(p,C)
        if q:
            c=q[1].centroid
            if Z.x0<=c.x<Z.x1 and Z.y0<=c.y<Z.y1:J.append((i,*q))
    if not J:return {}
    gm,path=S.photo(Z);I=np.asarray(Image.open(path).convert('RGB'));N=2**gm.get('z',19);R=[]
    def px(x,y):
        la=np.radians(zi.LAT0+y/zi.KY);return(((zi.LON0+x/zi.KX+180)/360*N-gm['x0'])*256,((1-np.arcsinh(np.tan(la))/np.pi)/2*N-gm['y0'])*256)
    for o in json.loads(gzip.decompress(open(f'{Z.data}/ground.gzbin','rb').read()))['cells'].values():R+=[(LineString(p),w,m) for w,_,m,p in o['roads'] if len(p)>1]
    T=STRtree([r[0] for r in R]);O={}
    for i,lv,g,solid in J:O[i]=[lv,int(pitched(I,px,g)) if solid else 0,yard(g,T,R) if solid and R else None]
    # корпуса, стоящие вплотную, — один ряд под одной крышей: решает большинство по длине
    S=[(i,g) for i,_,g,solid in J if solid];Q=STRtree([g for _,g in S]);seen=set()
    for k in range(len(S)):
        if k in seen:continue
        row=[k];seen.add(k)
        for a in row:
            for b in Q.query(S[a][1].buffer(1.5)):
                if b not in seen and S[b][1].distance(S[a][1])<1.5:seen.add(b);row.append(b)
        n=int(sum((1 if O[S[a][0]][1] else -1)*S[a][1].length for a in row)>=0)
        if len(row)>1:
            for a in row:O[S[a][0]][1]=n
    return O
def main():
    O={}
    with cf.ProcessPoolExecutor(6) as ex:
        for o in ex.map(sheet,zi.every()):O.update(o)
    O=dict(sorted(O.items()))
    with open(OUT,'w') as f:f.write('{\n'+',\n'.join(f'"{k}":{json.dumps(v,separators=(",",":"))}' for k,v in O.items())+'\n}\n')
    n=collections.Counter((v[0],v[1]) for v in O.values());print('серийных домов',len(O),'пять этажей',n[5,0]+n[5,1],'четыре',n[4,0]+n[4,1],'скатных крыш',n[5,1]+n[4,1],'двор известен',sum(v[2] is not None for v in O.values()))
if __name__=='__main__':main()
