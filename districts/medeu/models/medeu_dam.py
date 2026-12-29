"""Плотина Медеу: «Лестница здоровья» (842 ступени), терраса с пятью бетонными «крыльями», навесы и парапеты гребня; башенно-щелевой водосброс с мостиком и малые водосбросы.
Оси маршей и число ступеней — OSM; терраса и навесы сверены по снимку Esri; форма крыльев, башни и ограждений — по фотографиям. Сама насыпь плотины есть в рельефе."""
import zonekit;zonekit.footprints('medeu')
from zonekit import *
C=(13810.,-5474.);Z0=gz(*C);G=lambda x,y:gz(x,y)-Z0
# ==================== марши: (точки оси, число ступеней)
FL=[([(13804,-5297),(13805,-5322),(13805,-5347)],103),([(13805,-5347),(13806,-5364),(13806,-5374)],49),([(13806,-5374),(13807,-5409),(13809,-5450.5)],196),
    ([(13809,-5457.5),(13810,-5492.5)],88),([(13810,-5499.5),(13811,-5542),(13812,-5551)],141),([(13812,-5571),(13812.6,-5580.5)],40),([(13813,-5587.5),(13813,-5607),(13815,-5645)],172)]
HW=1.75
for P,n in FL:
    L=LineString(P);D=np.linspace(0,L.length,n+1);q=np.array([L.interpolate(d).coords[0] for d in D]);d=q[-1]-q[0];d/=np.hypot(*d);s=np.array([d[1],-d[0]])   # s — вправо по ходу вверх
    zz=np.maximum.accumulate([G(*p)+.35 for p in q]);last=[]
    for k in range(n):   # подступенок и проступь
        a,b=q[k],q[k+1];z0,z1=zz[k],zz[k+1];l0,r0,l1,r1=a-s*HW,a+s*HW,b-s*HW,b+s*HW
        quad([*l0,z0],[*r0,z0],[*r0,z1],[*l0,z1]);quad([*l0,z1],[*r0,z1],[*r1,z1],[*l1,z1])
    m=max(2,round(L.length/6))
    for e in(-1,1):   # бетонный борт по обеим сторонам, поверх него перила
        for i in range(m):
            k0,k1=round(i*n/m),round((i+1)*n/m);a,b=q[k0]+s*e*(HW+.22),q[k1]+s*e*(HW+.22);u0,u1=zz[k0],zz[k1]
            beam([*a,u0-.55],[*b,u1-.55],.44,2.);beam([*(a),u0+1.25],[*(b),u1+1.25],.07);beam([*a,u0+.3],[*a,u0+1.25],.07)
# ==================== терраса с крыльями
T0=G(13812,-5569.3);ZT=T0-.1   # уровень площадки
ext(box(13784,-5570,13846,-5561.4),ZT-9,ZT)
for x0,x1 in((13784,13787.6),(13795.2,13800.2),(13807.,13809.8),(13835.,13835.9)):rail([(x0,-5561.6),(x1,-5561.6)],ZT)
def wing(x,long=0):   # лоток на консоли, пилон и две сужающиеся лопасти
    w=3.35;y0,y1=-5562.2-long*3.4,-5552.6;zb=ZT-.25;fr=ZT-2.9
    flat(box(x-w,y0,x+w,y1),zb)
    for sx in(-1,1):   # щёки лотка: низ поднимается к носу
        xo,xi=x+sx*w,x+sx*(w-.42);p=[(y0,zb+1.05),(y0,fr-1.5),(y0+3.5,fr-1.5),(y1,zb-1.6),(y1,zb+1.05)]
        for X,o in((xo,sx),(xi,-sx)):
            t=cut(Polygon(p));t=np.dstack([np.full(t.shape[:2],X),t[...,0],t[...,1]]);T(t if o>0 else t[:,::-1])
        quad([min(xo,xi),y0,zb+1.05],[max(xo,xi),y0,zb+1.05],[max(xo,xi),y1,zb+1.05],[min(xo,xi),y1,zb+1.05])
    quad([x+w,y1,zb-1.6],[x-w,y1,zb-1.6],[x-w,y1,zb+1.05],[x+w,y1,zb+1.05]);quad([x-w,y1-.42,zb],[x+w,y1-.42,zb],[x+w,y1-.42,zb+1.05],[x-w,y1-.42,zb+1.05]);quad([x-w,y1-.42,zb+1.05],[x+w,y1-.42,zb+1.05],[x+w,y1,zb+1.05],[x-w,y1,zb+1.05])
    quad([x-w,y0+3.5,fr-1.5],[x-w,y1,zb-1.6],[x+w,y1,zb-1.6],[x+w,y0+3.5,fr-1.5])   # днище консоли
    ext(box(x-2.3,y1-5.2,x+2.3,y1-3.2),fr-7,fr+.6)   # опора под консолью
    yc=-5556.2;ext(box(x-1.05,yc-1.,x+1.05,yc+.9),zb,zb+1.15);R=zb+1.1
    for sx in(-1,1):   # лопасть: корень толстый, конец тонкий и поднят; гребень сверху
        r=[[x,yc+1.35,R],[x,yc-1.35,R],[x,yc-.95,R+1.65],[x,yc+1.05,R+1.65]];tx=x+sx*5.35;tz=R+3.55
        e=[[tx,yc-.55,tz],[tx,yc-1.2,tz],[tx,yc-1.1,tz+.32],[tx,yc-.65,tz+.32]]
        for i in range(4):
            j=(i+1)%4;f=(r[i],e[i],e[j],r[j]);quad(*(f if sx>0 else f[::-1]))
        quad(*(e if sx<0 else e[::-1]))
for k,x in enumerate((13791.,13803.4,13818.2,13829.6,13841.)):wing(x,k==2)
# ==================== гребень: парапеты с двух сторон, навесы, фонари
N_=[(13602,-5646.2),(13696,-5646.),(13779,-5646.),(13811.5,-5646.)],[(13818.5,-5646.),(13894,-5645.6),(13984,-5644.2),(14070,-5644.2),(14138,-5650)]
S_=[(13601,-5668.),(13660,-5665.),(13726,-5664.),(13900,-5664.),(14050,-5663.),(14130,-5661.)],
for P in(*N_,*S_):
    L=LineString(P);m=round(L.length/9);q=[L.interpolate(i/m,normalized=True).coords[0] for i in range(m+1)]
    for a,b in zip(q[:-1],q[1:]):za,zb=G(*a),G(*b);beam([*a,za+.1],[*b,zb+.1],.45,1.9);beam([*a,za+1.12],[*b,zb+1.12],.62,.16)
for i in('w227770462','w227770459','w227770461','w227770455'):
    c=fp(i).centroid;x,y=c.x+3.5,c.y+4.;z=G(x,-5650);p=box(x-9.2,y-3.4,x+9.2,y+3.4)
    ext(p,G(x,y+3.4)-2.5,z+.12)
    for u in np.linspace(-8.4,8.4,6):
        for v,h in((-2.7,2.9),(2.7,3.5)):ext(box(x+u-.13,y+v-.13,x+u+.13,y+v+.13),z,z+h)
        beam([x+u,y-3.3,z+2.9],[x+u,y+3.4,z+3.65],.16,.26)
    a=[(x-9.4,y-3.6),(x+9.4,y-3.6),(x+9.4,y+3.6),(x-9.4,y+3.6)];zt=[z+3.05,z+3.05,z+3.85,z+3.85];cap(a,zt);cap(a,[t-.16 for t in zt],False)
    for j in range(4):k=(j+1)%4;quad([*a[j],zt[j]-.16],[*a[k],zt[k]-.16],[*a[k],zt[k]],[*a[j],zt[j]])
    rail([(x-9,y+3.2),(x+9,y+3.2)],z+.1)
    for u in(-5,0,5):ext(box(x+u-1.1,y+1.6,x+u+1.1,y+2.1),z,z+.55)
for x in range(13625,14130,36):
    z=G(x,-5662.6);lathe(x,-5662.6,[(.09,z-1),(.07,z+7)],6);beam([x,-5662.6,z+7],[x,-5660.6,z+7.25],.09);ext(box(x-.16,-5661.1,x+.16,-5660.2),z+7.15,z+7.3,True)
done('medeu-dam','Плотина Медеу и Лестница здоровья',*C,also=['w255190132','w1427053180','w1427053181','w1427053182','w1427053183','w227770462','w227770459','w227770461','w227770455'])
# ==================== башенно-щелевой водосброс
C=(13641.2,-5794.7);Z0=gz(*C);B0=(13609.,-5788.);HB=gz(*B0)-Z0+.4   # пол кабины — на уровне начала мостика
A=np.array([B0[0]-C[0],B0[1]-C[1]]);A/=np.hypot(*A);PR=np.array([-A[1],A[0]]);Q=lambda u,v:(C[0]+A[0]*u+PR[0]*v,C[1]+A[1]*u+PR[1]*v);Rm=lambda u0,v0,u1,v1:orient(Polygon([Q(u0,v0),Q(u1,v0),Q(u1,v1),Q(u0,v1)]))
top=HB-1.6
for sx in(-1,1):ext(Rm(-2.3,sx*2.5-.65,2.3,sx*2.5+.65),-9,top)   # два пилона, между ними стена со щелями
core=Rm(-1.6,-1.9,1.6,1.9);side(core,-9,top)
for (a,b) in((Q(2.,1.9),Q(2.,-1.9)),(Q(-2.,-1.9),Q(-2.,1.9))):
    if (b[0]-a[0])*(C[1]-a[1])-(b[1]-a[1])*(C[0]-a[0])<0:a,b=b,a   # здание слева от a→b
    wall(a,b,-9,top,[box(1.05,z,2.75,z+.55) for z in np.arange(-7.6,top-1,1.35)],.38)
def ring(r,n=6,rot=.5):return ccw([Q(r*math.cos((k+rot)*2*math.pi/n),r*math.sin((k+rot)*2*math.pi/n)) for k in range(n)])
loft(ccw(Rm(-2.3,-3.15,2.3,3.15).exterior.coords[:-1]),ccw(Rm(-3.4,-3.6,3.4,3.6).exterior.coords[:-1]),top,HB-.5);ext(Polygon(ring(4.7)),HB-.5,HB,True)
r0,r1=ring(4.),ring(4.75);H1=lambda p:HB+4.6+.28*float(np.dot(np.array(p)-C,-A))   # стены расширяются вверх, крыша скатная
for i in range(6):
    j=(i+1)%6;za,zb=H1(r1[i]),H1(r1[j]);f=Face(r0[i],r0[j],HB,za,zb,r1[i],r1[j]);mid=np.dot((np.array(r0[i])+r0[j])/2-C,A)
    f.pane(m=AUTO)
    for u in np.linspace(.06,.94,9):f.box(u-.012,u+.012,HB,f.top(u),0,.09)   # рёбра металлической обшивки
    if mid<2.5:   # лента окон с трёх сторон, кроме входа с мостика
        f.box(.05,.95,HB+1.5,HB+1.65,0,.22);f.box(.05,.95,HB+3.1,HB+3.25,0,.22)
        for u in(.05,.27,.5,.73,.95):f.box(u-.02,u+.02,HB+1.5,HB+3.2,0,.2)
    else:f.box(.36,.64,HB,HB+2.2,0,.14)
e=ring(5.35);ze=[H1(p) for p in e];cap(e,[z+.25 for z in ze]);cap(e,ze,False)
for i in range(6):j=(i+1)%6;quad([*e[i],ze[i]],[*e[j],ze[j]],[*e[j],ze[j]+.25],[*e[i],ze[i]+.25])
for u,v in((-2,-1.6),(-2,1.6),(.6,0)):x,y=Q(u,v);z=H1((x,y));ext(Polygon(rect(x,y,.7,.7).exterior.coords),z-.2,z+1.5)
L=math.dist(B0,C)-4.1;n=9   # мостик: две фермы, настил, перила
P=lambda u,v,z:[*Q(4.1+u,v),z]
beam(P(0,0,HB-.12),P(L,0,HB-.12),2.1,.2)
for v in(-1.,1.):
    beam(P(0,v,HB-.2),P(L,v,HB-.2),.2,.28);d=lambda k:HB-.2-1.9*min(1.,1.25-.9*k/n);beam(P(0,v,d(0)),P(L*.8,v,d(n*.8)),.2,.24)
    for k in range(n):
        u0,u1=L*k/n,L*(k+1)/n
        if k<n*.8-.5:um=(u0+u1)/2;beam(P(u0,v,HB-.2),P(um,v,d(k+.5)),.11);beam(P(um,v,d(k+.5)),P(u1,v,HB-.2),.11)
    for z in(.55,1.15):beam(P(0,v,HB+z),P(L,v,HB+z),.06)
    for k in range(17):beam(P(L*k/16,v,HB-.1),P(L*k/16,v,HB+1.15),.06)
done('w227760076','Башенно-щелевой водосброс',*C)
# ==================== малые водосбросы: бетонные лотки с уступами вдоль склона
def spill(i,name,teeth):
    p=fp(i);c=p.centroid;C=(c.x,c.y);z0=gz(*C);r=np.array(p.minimum_rotated_rectangle.exterior.coords)[:4];a,b,d=r[0],r[1],r[3]
    if math.dist(a,b)<math.dist(a,d):a,b,d=a,d,b
    if gz(*a)<gz(*b):a,b,d=b,a,d+b-a
    ax=(b-a)/math.dist(a,b);ay=(d-a)/math.dist(a,d);L,W=math.dist(a,b),math.dist(a,d);za,zb=gz(*(a+ay*W/2))-z0,gz(*(b+ay*W/2))-z0;X=lambda u,v:tuple(a+ax*u+ay*v);Zu=lambda u:za+(zb-za)*u/L
    for v in(.3,W-.3):   # боковые стены ступенями по уклону
        for k in range(8):u0,u1=L*k/8,L*(k+1)/8;ext(orient(Polygon([X(u0,v-.3),X(u1,v-.3),X(u1,v+.3),X(u0,v+.3)])),Zu(u1)-1.5,Zu(u0)+1.5)
    for k in range(teeth):u=L*(k+.5)/teeth;ext(orient(Polygon([X(u-.35,.5),X(u+.35,.5),X(u+.35,W-.5),X(u-.35,W-.5)])),Zu(u)-1.5,Zu(u)+1.1)
    done(i,name,*C)
spill('w227760077','Многоярусный водосброс, верхний',9);spill('w227760079','Многоярусный водосброс, средний',8);spill('w227760078','Многоярусный водосброс, нижний',4);spill('w227760080','Наклонно-щелевой водосброс',6)
