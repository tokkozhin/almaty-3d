"""Аль-Фараби → ВОАД: мост над Луганской, тоннель под улицей Керея и Жанибека, мост над Жарбулаком — одно сооружение с общим продольным профилем.
Его читают terrain.py (рельеф вокруг), levels.py (полотно, выемки, тоннель → data/levels.json), рисует web/src/cuttings.js.
Ось — середина между половинами дороги (OSM), S — путь по ней от Достыка, метры. Сечение: оси половин ±8, проезжая часть 12,5 м, тротуары ±16, стены ±17,1.
Высоты: у концов — рельеф, между ними — по панорамам Яндекса 2024 года: полотно на 5,5 м выше Луганской, у портала на 4 м выше бокового проезда,
сквозь тоннель почти ровное, к мосту над Жарбулаком поднимается на 3,4 м; верх портала на 8,6 м выше полотна. Точность около метра."""
import boot
import numpy as np
from shapely import points,distance,line_locate_point
from shapely.geometry import LineString,Point,Polygon
from scipy.interpolate import PchipInterpolator
AXIS=LineString([(5597.5,3030.5),(5657.1,3036.4),(5970.5,3069.1),(6005.1,3073.0),(6019.6,3075.0),(6029.1,3076.8),(6038.6,3078.9),(6052.7,3082.6),(6062.0,3085.6),(6071.2,3088.8),(6084.5,3094.4),(6093.2,3098.6),(6105.5,3105.7),(6117.5,3113.9),(6128.8,3122.9),(6139.5,3132.4),(6146.5,3139.3),(6153.2,3146.4),(6162.4,3157.3),(6168.3,3165.1),(6173.9,3173.1),(6179.0,3181.2),(6184.0,3189.6),(6188.6,3198.1),(6192.9,3206.8),(6196.9,3215.7),(6200.6,3224.7),(6204.1,3233.8),(6207.3,3243.1),(6210.1,3252.7),(6215.8,3276.0),(6287.7,3608.4)])
START,END=240.,915.
Z=PchipInterpolator([240,262,290,320,350,385,454,525,600,680,755,833,900,930],[-18.75,-17.8,-16.0,-14.4,-13.3,-12.8,-13.2,-12.8,-11.2,-9.7,-9.1,-9.4,-10.0,-10.3])   # земля под полотном, если бы оно на ней лежало
COVER=PchipInterpolator([318,343,385,397,409,430,454,525,545,575,605,635,650,680,800,833,850,940],[-3.5,-5.4,-5.6,-4.5,0,5,9.2,9.4,8,4.5,2,0,-2.5,-4.5,-4.5,-2,-.1,-.1])   # настоящая земля относительно полотна
MODE=[(64,3),(240,0),(319,2),(402,0),(454,1),(525,0),(648,2),(833,0)]   # с этого места: 0 — насыпь или выемка со стенами, 1 — тоннель, 2 — мост, 3 — только бетонная разделительная между обычными улицами
PIERS=[361,676,704,745,773,801]      # между опорами — Луганская, разворот и русло Жарбулака
ROADS=[207810570,207810546,537039217,1347266354,671480438,207810569,207810563,258838491,258838485,124482965,1347266321,258838489,258838487,207810598,207810520,1347266353,1347266352,537448672]
WALKS=[1347266331,1347266332,1347266333,1347266334,1347266342,1347266343,1347266361,1347266363,1347266364,1347266367,1347266372]
# направляющие островки (красный фон, белые ёлочки) у съездов — по снимку Esri 2025-10-23; первая и последняя точка — острые концы или торец
GORES=[[(5805.2,3061.6),(5828,3067.7),(5861.8,3067.6),(5832,3063.6)],[(5801.3,3072.6),(5816,3075.8),(5839.8,3077.3),(5825,3073.4)],[(5840.6,3072.6),(5852.4,3075.7),(5853.1,3072.6)],[(5802,3066),(5802,3068.3),(5813,3068.3)],
    [(5813.9,3044.3),(5834,3047.4),(5868.8,3050.3),(5837.4,3042.4)],[(5848.4,3041.1),(5861,3044.6),(5861,3040.8)],[(5806,3036.4),(5806,3038.8),(5820,3038.3)],[(5820.9,3034.1),(5832.7,3036.9),(5853.1,3036.4),(5834.3,3033.3)]]
LINKS={207810567:(240,241),238791280:(240,241),1347266325:(262,312),1389981449:(262,312)}   # примыкают сбоку: полотно поднимается к общему профилю между этими S
GROUND=[537446678,539364648,537446677,238791273]    # идут под мостом по земле
ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1))
def mode(s):return [m for a,m in MODE if a<=s+1e-6][-1]
def edge(s):return 14.3 if s<292 else 14.75 if s<316 else 17.1      # до S=292 сбоку примыкают съезды
def shape(gx,gy,H):
    """рельеф вокруг дороги: исходный (30 м) сгладил отрог, не знает выемок и поднял Луганскую вместе с насыпью. Второе — где держать сетку точнее"""
    m=(gx>5820)&(gx<6400)&(gy>2950)&(gy<3560);h=H[m].copy();P=points(gx[m],gy[m]);d=distance(P,AXIS);s=line_locate_point(AXIS,P)
    w=ease(1-(d-21)/40)*ease((s-296)/24)*ease((945-s)/25);u=np.clip(s,318,930);H[m]=h*(1-w)+(Z(u)+COVER(u))*w;near=np.zeros(H.shape,bool);near[m]=(d<70)&(s>280)&(s<950);return H,near
def normal(s):
    a,b=AXIS.interpolate(max(0,s-1.5)),AXIS.interpolate(s+1.5);l=a.distance(b);return -(b.y-a.y)/l,(b.x-a.x)/l
def gores(gz):
    """краска островков четырёхугольниками: [1 — красный, 0 — белый, x, y, z × 4]; ёлочка — два косых штриха от середины"""
    o=[]
    for q in GORES:
        P=Polygon(q).buffer(0);x0,_,x1,_=P.bounds
        def span(x):
            l=LineString([(x,P.bounds[1]-9),(x,P.bounds[3]+9)]);g=l.intersection(P)
            return (g.bounds[1],g.bounds[3]) if not g.is_empty else None
        def at(x,y,h):
            p=Point(x,y);s=AXIS.project(p);z=gz(x,y)
            if s>START and AXIS.distance(p)<14.3:z=max(z,float(Z(s)))
            return round(x,2),round(y,2),round(z+.335+h,3)
        X=np.arange(x0+.05,x1,1.)
        for a,b in zip(X,X[1:]):
            u,v=span(a),span(b)
            if u and v:o.append([1,*at(a,u[0],.022),*at(b,v[0],.022),*at(b,v[1],.022),*at(a,u[1],.022)])
        for a in np.arange(x0+1.5,x1-1,2.6):
            m=span(a)
            if not m or m[1]-m[0]<.5:continue
            c=(m[0]+m[1])/2
            for e in(0,1):
                k=abs(m[e]-c);r=a-k*.7;w=span(r) if r>x0 else None
                if not w:continue
                y=min(max(c+(k if e else -k),w[0]),w[1]);A,B,C,D=at(a,c,.03),at(a+.7,c,.03),at(r+.7,y,.03),at(r,y,.03);o.append([0,*D,*C,*B,*A] if not e else [0,*A,*B,*C,*D])
    return o
def rows(gz):
    """[x, y, z полотна, вид куска после точки, полуширина]"""
    S=sorted({*np.arange(MODE[0][0],END,4.),END,*(a for a,_ in MODE),292.,316.});o=[]
    for s in S:
        p=AXIS.interpolate(s);o.append([round(p.x,2),round(p.y,2),round(float(Z(s)) if s>=START else gz(p.x,p.y),2),mode(s),edge(s)])
    return o,[int(np.argmin([abs(q-p) for q in S])) for p in PIERS]
def area(kinds,m=0.):
    """след сооружения на земле: куски выбранных видов"""
    from shapely.ops import unary_union
    S=[*np.arange(START,END,3.),END];o=[]
    for a,b in zip(S,S[1:]):
        for u,v in ([(a,b)] if mode(a)==mode(b-.01) else [(a,c:=next(q for q,_ in MODE if a<q<b)),(c,b)]):
            if mode(u) in kinds:
                p,q=AXIS.interpolate(u),AXIS.interpolate(v);(i,j),(k,l)=normal(u),normal(v);e,f=edge(u)+m,edge(u)+m;o.append(Polygon([(p.x+i*e,p.y+j*e),(p.x-i*e,p.y-j*e),(q.x-k*f,q.y-l*f),(q.x+k*f,q.y+l*f)]).buffer(.02))
    return unary_union(o)
def build(W,gz,width,paint):
    """эстакады съездов, вырезы, высоты линий над землёй, само сооружение. W: id → (теги, ось, узлы)"""
    via=[];cut={};prof={}
    for i in [*ROADS,*WALKS,*LINKS]:
        if i not in W:raise SystemExit(f'corridor.py: в OSM больше нет линии {i}, сверьте список')
        g=W[i][1];S=np.unique(np.r_[np.arange(0,g.length,3.),g.length]);P=[g.interpolate(q) for q in S];U=np.array([AXIS.project(p) for p in P]);F=np.array([gz(p.x,p.y) for p in P])
        if i in LINKS:
            a,b=LINKS[i];h=np.maximum(0,(Z(np.clip(U,START,END))-F)*ease((U-a)/(b-a))*(U>START));h[h<.05]=0
            if not h.any():continue
            k=np.flatnonzero(h);k0,k1=max(0,k[0]-1),min(len(S)-1,k[-1]+1);foot=i not in ROADS and W[i][0]['highway']=='footway'
            via.append([width(i),foot,False,[[round(P[n].x,2),round(P[n].y,2),round(float(h[n]),2)] for n in range(k0,k1+1)],paint(i)])
        else:
            k=np.flatnonzero((U>=START)&(U<=END))
            if not len(k):continue
            # границы точно по S: ось улицы и ось сооружения почти параллельны
            k0,k1=k[0],k[-1];h=Z(np.clip(U,START,END))-F
            def edge_at(n,m):t=np.clip(((START if min(U[n],U[m])<START else END)-U[n])/(U[m]-U[n]),0,1);return S[n]+(S[m]-S[n])*t
            lo=edge_at(k0,k0-1) if k0>0 else S[0];hi=edge_at(k1,k1+1) if k1<len(S)-1 else S[-1];cut[i]=[[round(float(lo),2),round(float(hi),2)]];prof[i]=[[round(float(S[n]),1),round(float(h[n]),2)] for n in range(k0,k1+1)];continue
        cut[i]=[[round(float(S[k0]),2),round(float(S[k1]),2)]];prof[i]=[[round(float(S[n]),1),round(float(h[n]),2)] for n in range(k0,k1+1)]
    return via,cut,prof,[[*rows(gz),gores(gz)]]
