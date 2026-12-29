"""Villa Boutiques & Restaurants: итальянские корпуса с аркадами, черепичными скатами по краям и утопленной плоской кровлей посередине. OSM, снимок Esri 2025-10-23, фотографии; высоты оценочные."""
import zonekit;zonekit.footprints('esentai')
from zonetools import *
def inset(c,d):   # сдвиг каждой вершины внутрь на d с сохранением их числа
    o=[]
    for a,b,e in zip(c[-1:]+c[:-1],c,c[1:]+c[:1]):
        p,q=[(lambda v:v/np.hypot(*v))(A2(k)-A2(j)) for j,k in((a,b),(b,e))];n,m=np.array([-p[1],p[0]]),np.array([-q[1],q[0]]);o.append(tuple(A2(b)+d*(n+m)/(1+n@m)))
    return o
def tiles(p,E_,w,well=True,o=.95,k=.4,n=2):
    """черепичный скат по периметру: o — свес, w — ширина ската; well — плоская середина с агрегатами, иначе вальма до гребня"""
    c=ccw(p);u,v=inset(c,-o),inset(c,w);z0,z1=E_-.1,E_+k*(w+o)-.1;loft(u,v,z0,z1);side(Polygon(u),z0-.22,z0);flat(Polygon(u).difference(p.buffer(-.05)),z0-.22,False)
    for a,b,q,r in zip(u,u[1:]+u[:1],v,v[1:]+v[:1]):
        beam([*q,z1+.05],[*r,z1+.05],.35);beam([*a,z0+.05],[*q,z1+.05],.3);L=math.dist(a,b);m=int(L/1.15);a,b,q,r=map(A2,(a,b,q,r));d=(b-a)/L;s=(q-a)@d;t=(r-a)@d;h=np.array([-d[1],d[0]])*(w+o)
        for i in range(1,m):
            x=i*L/m;f=min(1,x/s if s>.1 else 1,(L-x)/(L-t) if L-t>.1 else 1);e=a+d*x+h*f
            if f>.12:beam([*(a+d*x),z0+.05],[*e,z0+(z1-z0)*f+.05],.13)
        for x in np.arange(.6,L-.3,1.1):beam([*(a+d*x+h/(w+o)*.05),z0-.32],[*(a+d*x+h/(w+o)*o),z0-.32],.14,.18)     # концы стропил
    V=Polygon(v)
    if well:
        for a,b in loop(ccw(V)):quad([*b,E_+.5],[*a,E_+.5],[*a,z1],[*b,z1])
        flat(V,E_+.5);vents(V.buffer(3,join_style=2),E_+.5,n,int(p.area)%97,43)
    else:flat(V,z1)
def villa(p,b,E_,arc=(),up='sq',base=0.,shut=(),mid5=False):
    """стены: arc — номера граней с аркадой; верхний ряд — квадратные окна 'sq' или высокие 'win' с балконами"""
    p=orient(p);side(p,b,base)
    for i,(s,t) in enumerate(loop(ccw(p))):
        L=math.dist(s,t);f=Face(s,t,base,E_)
        if L<3 or i in shut:f.pane(m=AUTO);continue
        A=i in arc;m=max(1,round(L/(4.1 if A else 4.4)));st=L/m;ct=[(k+.5)*st for k in range(m)];Ar=[A and(not mid5 or abs(k-(m-1)/2)<2.6) for k in range(m)];low1=E_<6.2;wt=[(arch(x,base+.15,st*.7,min(4.7,E_-1.1),0,9),1.) if q else(box(x-.75,base+.35,x+.75,base+3.35),.35) for x,q in zip(ct,Ar)]
        if not low1:wt+=[(box(x-.5,E_-2.2,x+.5,E_-1.2),.3) if up=='sq' else(box(x-.65,E_-2.9,x+.65,E_-.9),.3) for x in ct]
        d=(A2(t)-A2(s))/L
        for k in range(m):   # каждая ось — своя стена: у арок откос глубже
            wall(A2(s)+d*k*st,A2(s)+d*(k+1)*st,base,E_,[affinity.translate(w,-k*st) for w,_ in wt[k::m]],1.1 if Ar[k] else .35)
        for x,q in zip(ct,Ar):
            if q:   # колонны на простенках, витрина в глубине арки
                f.box((x-.06)/L,(x+.06)/L,base+.2,base+4.2,-1.1,-1.);f.box((x-st*.33)/L,(x+st*.33)/L,base+2.9,base+3.05,-1.1,-1.)
            else:
                for g,h in((-.95,-.75),(.75,.95)):f.box((x+g)/L,(x+h)/L,base+.1,base+3.35,0,.12)
                f.box((x-1.05)/L,(x+1.05)/L,base+3.35,base+3.6,0,.22);f.box((x-.05)/L,(x+.05)/L,base+.35,base+3.35,-.33,-.2);[f.box((x-.75)/L,(x+.75)/L,z,z+.07,-.33,-.22) for z in(base+1.3,base+2.3)]
            if not low1:
                h,z0,z1=(.5,E_-2.2,E_-1.2) if up=='sq' else(.65,E_-2.9,E_-.9);f.box((x-h-.2)/L,(x+h+.2)/L,z0-.18,z0,0,.2);f.box((x-h-.15)/L,(x+h+.15)/L,z1,z1+.16,0,.14);[f.box((x+j-.08)/L,(x+j+.08)/L,z0,z1,0,.12) for j in(-h-.08,h+.08)]
        if A:
            for k in [k for k in range(m+1) if Ar[min(k,m-1)] or Ar[max(k-1,0)]]:
                x=min(max(k*st,.5),L-.5);q=f.at(x/L,0,.12);lathe(*q[:2],[(.46,base),(.46,base+.4),(.32,base+.5),(.28,base+3.1),(.44,base+3.35),(.44,base+3.6)],10,False)
        f.box(0,1,base-.1,base+.35 if not A else base+.12,0,.14)
        if not low1:f.box(0,1,E_-3.25 if up=='win' else E_-2.75,E_-3.05 if up=='win' else E_-2.6,0,.16)
def one(P,E_,w,**k):
    p=orient(P);C=mid(p);b=low(C,p);bs=max(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)+.1;villa(p,b,E_+bs,base=bs,**k);tiles(p,E_+bs,w);return C,bs
# главный дом (Villa dei Fiori): двухсветный объём с аркадой к фонтану и два низких крыла
M=Polygon([(2256.7,1046.8),(2280.4,1023.7),(2308.8,1053.4),(2284.4,1075.8)]);C=mid(M);U=fp('w383341321');b=low(C,U);B=.4
villa(M,b,9.2+B,arc=(3,),base=B,mid5=True);tiles(orient(M),9.2+B,8.5,n=5)
for W in([(2263.9,1040.0),(2256.5,1033.0),(2266.8,1023.2),(2273.9,1029.9)],[(2291.3,1069.4),(2301.8,1080.9),(2311.4,1071.8),(2300.8,1060.6)]):
    q=orient(Polygon(W));villa(q,b,5.4+B,base=B);tiles(q,5.4+B,3.6,False)
F=Fr(((2256.7+2284.4)/2,(1046.8+1075.8)/2),46.3)     # каскад фонтана на оси
for v,w,h in((17,3,1.5),(22,5,.9),(28,8,.5)):
    q=F.box(-w/2,w/2,v-1.6,v+1.6);ext(q.difference(q.buffer(-.35,join_style=2)),b,h+B);flat(q,h+B-.25)
done('w383341321','Villa Boutiques & Restaurants, главный дом',*C)
for id,E_,w,n in(('w383341337',8.4,4.4,'корпус 1'),('w383341338',8.2,4.4,'корпус 2')):
    p=orient(fp(id).simplify(.4));j=[i for i,(s,t) in enumerate(loop(ccw(p))) if t[0]-s[0]<-5 and t[1]-s[1]<-4];C,_=one(p,E_,w,arc=j,up='win');done(id,'Villa Boutiques & Restaurants, '+n,*C)
# северный ряд: корпуса ступенями по склону и низкая остеклённая вставка
I=['w466306487','w466306486','w466306485','w466306484','w466306483'];C0=(2442.,1238.)
for i,E_,w in zip(I,(8.,8.8,8.,7.8,8.6),(4.2,4.6,4.4,4.6,5.2)):
    p=orient(fp(i).simplify(.4));dz=gz(*mid(p))-gz(*C0);b=min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C0)-1.5;bs=max(gz(*q[:2]) for q in p.exterior.coords)-gz(*C0)+.1;J=[k for k,(s,t) in enumerate(loop(ccw(p))) if (t[0]-s[0])<-5 and (t[1]-s[1])<-4];villa(p,b,E_+bs,arc=J,up='win',base=bs);tiles(p,E_+bs,w,n=2)
p=orient(fp('w466306482'));b=low(C0,p);z=4.6;glass(p,b,z,2.2,4.,.2);roof(p,z,.5,.3);F=Fr(p.centroid.coords[0],47.2);[ext(F.box(u-.12,u+.12,-5.4,5.4),z,z+.25) for u in np.arange(-12,13,2.4)]
done('w466306487','Villa Boutiques & Restaurants, северный ряд',*C0,also=I[1:]+['w466306482'])
