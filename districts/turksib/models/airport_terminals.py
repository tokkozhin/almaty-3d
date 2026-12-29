"""Терминалы аэропорта: Т2 с взлетающим карнизом, порталами и крытыми мостами; Т1 с кровлей-волной и кристаллами; телетрапы.
Планы кровель, телетрапы, фонари и переходы — по снимкам Esri 2025–2026 годов; фасады — по рендерам TAV и фото 2024–2026. Высоты оценены по фото."""
import zonekit;zonekit.footprints('airport')
from districts.kits.airport import *
def off(P,ds):   # контур против часовой, у каждой стороны свой сдвиг внутрь
    n=len(P);P=[np.array(p,float) for p in P];N=[]
    for i in range(n):d=P[(i+1)%n]-P[i];d/=np.hypot(*d);N.append(np.array([-d[1],d[0]]))
    R=[]
    for i in range(n):
        a,b=N[i-1],N[i];M=np.array([a,b]);R.append(tuple(P[i]+(np.linalg.solve(M,[ds[i-1],ds[i]]) if abs(np.linalg.det(M))>.2 else b*ds[i])))
    return R
def tube(p,q,z0,z1,w,h,step=2.2):   # крытый переход: стеклянные бока в рамах, пол и крыша
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.hypot(*(q-p));n=np.array([-d[1],d[0]])*w/2;L=np.hypot(*(q-p));at=lambda s,o,z:(*(p+d*s+n*o),z0+(z1-z0)*s/L+z)
    for a,b in((0,.55),(h-.5,h)):   # пол и крыша толще стекла
        for o in(-1.06,1.06):quad(*((at(0,o,a),at(L,o,a),at(L,o,b),at(0,o,b))[::1 if o<0 else -1]))
        quad(at(0,-1.06,b),at(L,-1.06,b),at(L,1.06,b),at(0,1.06,b));quad(at(0,1.06,a),at(L,1.06,a),at(L,-1.06,a),at(0,-1.06,a))
    for o in(-1,1):quad(*((at(0,o,.5),at(L,o,.5),at(L,o,h-.4),at(0,o,h-.4))[::1 if o<0 else -1]))
    for s in(0,L):quad(*((at(s,1,0),at(s,-1,0),at(s,-1,h),at(s,1,h))[::1 if s==0 else -1]))
    for k in range(max(1,round(L/step))+1):
        s=L*k/max(1,round(L/step));[beam(at(s,o*1.03,.5),at(s,o*1.03,h-.4),.16) for o in(-1,1)]
def pier(x,y,z,zb,r=.5):lathe(x,y,[(r,zb),(r,z)],8)
STROKE=dict(А=[((0,0),(.5,1)),((.5,1),(1,0)),((.2,.36),(.8,.36))],Л=[((0,0),(.45,1)),((.45,1),(.9,1)),((.9,1),(.9,0))],М=[((0,0),(0,1)),((0,1),(.5,.35)),((.5,.35),(1,1)),((1,1),(1,0))],Т=[((.5,0),(.5,1)),((0,1),(1,1))],Ы=[((0,0),(0,1)),((0,.55),(.55,.55)),((.55,.55),(.55,0)),((.55,0),(0,0)),((.95,0),(.95,1))],L=[((0,1),(0,0)),((0,0),(.85,0))])
STROKE['A']=STROKE['А']
def sign(t,at,h,w,gap,th):   # буквы брусками; at(s,z) — точка на плоскости вывески
    for k,c in enumerate(t):[beam(at(k*(w+gap)+a[0]*w,a[1]*h),at(k*(w+gap)+b[0]*w,b[1]*h),th) for a,b in STROKE[c]]
# ==================== Т2: Г-образный корпус под одной кровлей; у города она взлетает, карниз выгнут чашей и обшит рёбрами
p0=fp('w1180396891');C=mid(p0);b=low(C,p0);F=Fr(C,25.3);UV=lambda x,y:((np.array([x,y])-F.C)@F.d,(np.array([x,y])-F.C)@F.n)
g_=lambda x,y:gz(x,y)-gz(*C)
S,E,NE,NW,K,W=[UV(*q) for q in((9709.5,16196.7),(9846,16258.5),(9747,16479.6),(9711,16466),(9751,16374.5),(9650,16328))]
u0,v0,v1,ue=(S[0]+W[0])/2,(S[1]+E[1])/2,(W[1]+K[1])/2,(E[0]+NE[0])/2;uk,vn=(NW[0]+K[0])/2,(NE[1]+NW[1])/2;us=u0+64;ZG=14.6
top=lambda u:18.2+max(0,(us-u)/(us-u0))**1.5*3.4
Q=[(u0,v0),(us,v0),(ue,v0),(ue,vn),(uk,vn),(uk,v1),(us,v1),(u0,v1)];D=[3.4,3.4,2.2,2.6,2.6,3.2,3.2,6.4]   # вынос карниза по сторонам: юг, перрон, север, двор, город
A=off(Q,D);PR=[(0,0),(.34,.07),(.64,.24),(.86,.55),(1,1)]
rg=lambda t:[(q[0]+(a[0]-q[0])*(1-t[0]),q[1]+(a[1]-q[1])*(1-t[0]),ZG+(top(q[0])-ZG)*t[1]) for q,a in zip(Q,A)];R=[rg(t) for t in PR];X=lambda q:F(*q)
for lo,hi in zip(R[:-1],R[1:]):
    for i in range(8):j=(i+1)%8;quad(X(lo[i]),X(lo[j]),X(hi[j]),X(hi[i]))
for i in range(8):     # рёбра карниза идут по его изгибу
    j=(i+1)%8;L=math.dist(Q[i],Q[j]);m=round(L/1.5);e=np.array(F(*Q[j]))-np.array(F(*Q[i]));e/=np.hypot(*e);n=np.array([e[1],-e[0]])
    for k in range(1,m):
        c=[np.array(X(np.array(r[i])*(1-k/m)+np.array(r[j])*k/m)) for r in R[1:]]
        for p,q in zip(c[:-1],c[1:]):
            o=np.array([*(n*.13),-.1]);s=np.array([*(e*.2),0]);quad(p-s+o,p+s+o,q+s+o,q-s+o);quad(p-s,p-s+o,q-s+o,q-s);quad(p+s+o,p+s,q+s,q+s+o)
N=12;US=np.linspace(u0,us,N+1)
for a,c in zip(US[:-1],US[1:]):quad(F(a,v0,top(a)),F(c,v0,top(c)),F(c,v1,top(c)),F(a,v1,top(a)))
for a,c in zip(US[:-1],US[1:]):   # торцы изогнутой части: между прямой кромкой карниза и дугой кровли
    l=lambda u:top(u0)+(top(us)-top(u0))*(u-u0)/(us-u0)
    for v,s in((v0,1),(v1,-1)):quad(*((F(a,v,top(a)),F(a,v,l(a)),F(c,v,l(c)),F(c,v,top(c)))[::s]))
flat(orient(Polygon([F(*q) for q in((us,v0),(ue,v0),(ue,vn),(uk,vn),(uk,v1),(us,v1))])),top(ue));ext(F.box(us-.25,us+.25,v0+1,v1-1),top(us)-.1,top(us)+.18)
wl=lambda i:(F(*A[i]),F(*A[(i+1)%8]))
def curtain2(a,c,z0,z1,step=2.5,big=4):f=Face(a,c,z0,z1);f.pane();f.mull(step,.13,0,.22,big=big);f.rows([z for z in(4.9,8.1,11.3) if z>z0+1],.2,0,.2);return f
# перрон: белое глухое основание с окнами и воротами багажа, выше — сплошное стекло
f=Face(*wl(2),b,5.4);f.box(0,1,b,5.4,-.3,.5);curtain2(*wl(2),5.3,ZG+.1)
for k in range(int(f.L/7)):
    u=(k*7+3.5)/f.L;v=u*f.L
    if 74<v<128 and k%2:f.box(u-3/f.L,u+3/f.L,.1,4.6,.5,1.9);f.box(u-2.2/f.L,u+2.2/f.L,.2,3.8,1.9,2.)
    else:f.box(u-.8/f.L,u+.8/f.L,2.2,3.5,.5,.6)
# юг: у перрона как на перроне, у города стекло до земли
f=Face(*wl(1),b,5.4);f.box(0,1,b,5.4,-.3,.4);curtain2(*wl(1),5.3,ZG+.1);curtain2(*wl(0),b,ZG+.1)
# север и двор: светлые панели, под карнизом лента окон
for i in(3,4,5,6):
    f=Face(*wl(i),b,ZG+.1);f.pane();f.mull(3.,.14,0,.12);f.rows([5.2,10.2],.18,0,.14)
    if f.L>20:[f.box((k+.12)/round(f.L/6),(k+.88)/round(f.L/6),11.2,13.6,0,.2) for k in range(round(f.L/6))]
# город: стекло в два света, три портала из рифлёных пилонов, от каждого — крытый мост на уровне вылета
town=curtain2(*wl(7),b,ZG+.1,1.7,5);uw=A[0][0];PV=[]
for v in[UV(*q)[1] for q in((9667,16256),(9678,16234.6),(9690,16204))]:
    v=max(v,A[0][1]+7.5);PV.append(v);zb=g_(*F(uw-3,v));W0=uw-3.6
    for s in(-1,1):
        q=orient(F.box(W0,uw+.3,v+s*5.2-1.5,v+s*5.2+1.5));ext(q,b,ZG+.6)
        for p,c in edges(q):Face(p,c,zb,ZG).mull(.6,.2,0,.16)
    ext(F.box(W0,uw+.3,v-3.8,v+3.8),12.,ZG+.6,True);ext(F.box(W0+.6,uw,v-3.8,v+3.8),8.9,9.5,True);ext(F.box(W0+.4,uw,v-3.8,v+3.8),5.1,5.7,True)
    e0,e1=F(uw-22,v),F(W0+.5,v);z0=g_(*e0)+5.05;tube(e0,e1,z0,z0,6.4,4.4)
    for u in(uw-19.5,uw-11):
        for s in(-2.2,2.2):x,y=F(u,v+s);pier(x,y,z0,g_(x,y)-1,.42)
va,vb=PV[2]-7,PV[0]+5;pl=orient(F.box(uw-30.5,uw-22,va,vb));zp=g_(*F(uw-26,(va+vb)/2))+5.05;ext(pl,zp,zp+.6,True)   # площадка высадки у эстакады
for v in np.linspace(va+3,vb-3,8):x,y=F(uw-24,v);pier(x,y,zp,g_(x,y)-1,.45)
gaps=sorted(PV);seg=[(va,gaps[0]-3.4),(gaps[0]+3.4,gaps[1]-3.4),(gaps[1]+3.4,gaps[2]-3.4)];[rail([F(uw-22.2,p),F(uw-22.2,q)],zp+.6) for p,q in seg if q-p>2]
sv=(PV[1]+PV[2])/2;sign('ALA',lambda s,z:F(uw-.75,sv+5.7-s-z*.16,9.2+z),3.6,3.2,.9,.55)   # буквы ALA между порталами
# кровля: четыре ромбовидных фонаря и вентиляция на своих местах по снимку
for x,y in((9726.3,16284),(9744.7,16292.7),(9763.4,16301),(9781.4,16308.9)):
    z=top(UV(x,y)[0]);q=[(x,y-4.3),(x+3.9,y),(x,y+4.3),(x-3.9,y)];ext(orient(Polygon(q)),z-.2,z+.7);q=ccw(orient(Polygon(q)).buffer(-.35,join_style=2).exterior.coords[:-1]);T([[(*p,z+.72),(*c,z+.72),(x,y,z+1.7)] for p,c in loop(q)])
for px,py,w,l in((465,405,3,8),(452,442,2.6,9),(520,392,2.4,5),(473,475,3,4),(507,515,2,5),(530,500,2,3),(543,660,3,5),(580,715,3,5),(632,708,3,7),(683,682,4,8),(711,680,1.6,7),(687,547,2,3),(448,122,2.5,5),(488,205,2.4,9),(530,287,2.4,5)):
    x,y=9560+.36*px,16500-.3586*py;hvac(x,y,w,l,2.,25,top(UV(x,y)[0]))
done('w1180396891','Терминал Т2, международный',*C)
# ==================== Т1: симметричная волна — гребень в середине с двумя кристаллами, провалы по четвертям, приподнятые концы
p0=fp('r3061093');C=mid(p0);b=low(C,p0);F=Fr(C,-65.2);UV=lambda x,y:((np.array([x,y])-F.C)@F.d,(np.array([x,y])-F.C)@F.n);g_=lambda x,y:gz(x,y)-gz(*C)
U0,U1,V0,V1=-90.,97.,-31.,34.5;um=(U0+U1)/2;DK=5.6
sn=lambda u:min(1,abs((u-um)/((U1-U0)/2)))
zu=lambda u:14.2+6.8*(1+math.cos(math.pi*sn(u)/.6))/2 if sn(u)<.6 else 14.2+3.2*(1-math.cos(math.pi*(sn(u)-.6)/.4))/2
zz=lambda u,v:16+(zu(u)-16)*(.78+.22*((v-(V0+V1)/2)/((V1-V0)/2))**2)
hf=lambda u:3.4+1.7*(zu(u)-14.2)/6.8      # высота белого борта
U=np.linspace(U0,U1,45);V=np.linspace(V0,V1,9)
for a,c in zip(U[:-1],U[1:]):
    for d,e in zip(V[:-1],V[1:]):quad(F(a,d,zz(a,d)),F(c,d,zz(c,d)),F(c,e,zz(c,e)),F(a,e,zz(a,e)))
def brow(P,n,h,inn):   # выпуклый борт вдоль кромки P; n — наружу, inn — насколько низ уходит под кровлю
    o=(0,.75,.95,.35,-1.,-inn);z_=(0,.12,.42,.78,1.,1.)
    for (p,hp),(q,hq) in zip(zip(P[:-1],h[:-1]),zip(P[1:],h[1:])):
        c=[]
        for r,k_ in((p,hp),(q,hq)):c.append([(r[0]+n[0]*o[k],r[1]+n[1]*o[k],r[2]-k_*z_[k]) for k in range(6)])
        for k in range(5):quad(c[0][k+1],c[1][k+1],c[1][k],c[0][k])
IN=5.5;h=[hf(u) for u in U]
brow([F(u,V0,zz(u,V0)) for u in U],-F.n,h,IN);brow([F(u,V1,zz(u,V1)) for u in U[::-1]],F.n,h[::-1],IN)
Y=np.linspace(V0,V1,13);brow([F(U0,v,zz(U0,v)) for v in Y[::-1]],-F.d,[hf(U0)]*13,IN);brow([F(U1,v,zz(U1,v)) for v in Y],F.d,[hf(U1)]*13,IN)
under=lambda u,v:zz(u,V0 if v<0 else V1)-hf(u)
G0,G1=V0+IN-.6,V1-IN+.6;H0,H1=U0+IN-.6,U1-IN+.6;Wn=np.linspace(H0,H1,61)     # стекло до самого борта
for v,s in((G0,1),(G1,-1)):
    for a,c in zip(Wn[:-1],Wn[1:]):quad(*((F(a,v,b),F(c,v,b),F(c,v,under(c,v)+.1),F(a,v,under(a,v)+.1))[::s]));beam(F(a,v-s*.12,0),F(a,v-s*.12,under(a,v)),.2)
    for z in(3.2,DK,8.6,11.6,14.):
        r=[u for u in Wn if under(u,v)>z+.4]
        for a,c in zip(Wn[:-1],Wn[1:]):
            if a in r and c in r:beam(F(a,v-s*.12,z),F(c,v-s*.12,z),.17)
Yn=np.linspace(G0,G1,15)
for u,s in((H0,-1),(H1,1)):
    z=lambda v:zz(U0 if s<0 else U1,v)-hf(u)+.1
    for a,c in zip(Yn[:-1],Yn[1:]):quad(*((F(u,a,b),F(u,c,b),F(u,c,z(c)),F(u,a,z(a)))[::s]));beam(F(u+s*.12,a,0),F(u+s*.12,a,z(a)),.2)
    for q in(5.6,9.2):beam(F(u+s*.12,G0,q),F(u+s*.12,G1,q),.17)
# перронная сторона: белое основание, на нём стекло посадочной галереи
f=Face(F(H1,G1),F(H0,G1),b,4.8);f.box(0,1,b,4.8,-.2,1.6);m=22;[f.box((k+.3)/m,(k+.7)/m,.2,3.4,1.6,1.75) for k in range(m)]
# тротуар вылета между эстакадой и фасадом, под ним колонны нижнего уровня
e=np.linspace(-68,90,14);z=lambda u:g_(*F(u,-36))+DK
for a,c in zip(e[:-1],e[1:]):
    if c>78:continue
    q=[F(a,-38.6,z(a)),F(c,-38.6,z(c)),F(c,G0,z(c)),F(a,G0,z(a))];quad(*q);quad(*[(x,y,w-.7) for x,y,w in q[::-1]]);quad((*q[0][:2],q[0][2]-.7),(*q[1][:2],q[1][2]-.7),q[1],q[0]);x,y=F(a,-35);pier(x,y,z(a)-.6,g_(x,y)-1,.45)
cu=um+3;zc=z(cu);cn=F.box(cu-19,cu+19,-38,G0);ext(cn,zc+4.3,zc+5.5,True)     # чёрный навес входа на колоннах
for u in np.linspace(cu-18,cu+18,8):ext(rect(*F(u,-37.2),.7,.7,25),zc,zc+4.3);ext(rect(*F(u,-31),.5,.5,25),zc,zc+4.3)
ext(F.box(cu-12,cu+12,-29,G0+.2),zc,zc+3.6)
for v,s in((V0,-1),(V1,1)):      # гранёные кристаллы на гребне с обеих сторон
    z1=zu(um);c=v+s*.9;o=[F(um+2.9*math.cos(t),c+2.*math.sin(t),z1+.4) for t in np.linspace(0,2*np.pi,7)[:-1]];up,dn=F(um,c,z1+4.),F(um,c+s*.3,z1-6.4)
    T([[o[k],o[(k+1)%6],up] for k in range(6)]);T([[o[(k+1)%6],o[k],dn] for k in range(6)]);[beam(o[k],up,.12) for k in range(6)];[beam(o[k],dn,.12) for k in range(6)]
def lens(x,y,L,w,hh):   # линзовидный фонарь поперёк кровли
    u,v=UV(x,y);t=np.linspace(-1,1,17);z=lambda q,p:zz(u+q,p)
    for a,c in zip(t[:-1],t[1:]):
        p=lambda k,s:F(u+s*w*(1-k*k),v+k*L/2,zz(u+s*w*(1-k*k),v+k*L/2)-.05);r=lambda k:F(u-w*.35*(1-k*k),v+k*L/2,zz(u,v+k*L/2)+hh*(1-k*k));quads((p(a,1),p(c,1),r(c),r(a)),(p(c,-1),p(a,-1),r(a),r(c)))
lens(9719,16163,46,2.6,1.7);lens(9747.5,16107,52,2.6,1.9);lens(9772,16054.5,38,2.4,1.6)
for x,y,a0,a1 in((9736,16135,.35,3.6),(9760,16079,3.9,6.1)):     # серповидные фонари между ними
    u,v=UV(x,y);r=10.5;t=np.linspace(a0,a1,19)
    for p,q in zip(t[:-1],t[1:]):
        k=lambda a:math.sin(math.pi*(a-a0)/(a1-a0));P=lambda a,s,h_:(lambda uu,vv:F(uu,vv,zz(uu,vv)+h_))(*UV(x+(r+s*1.5*k(a))*math.cos(a),y+(r+s*1.5*k(a))*math.sin(a)));quads((P(p,1,0),P(q,1,0),P(q,0,1.3*k(q)),P(p,0,1.3*k(p))),(P(p,0,1.3*k(p)),P(q,0,1.3*k(q)),P(q,-1,0),P(p,-1,0)))
def name(u,v,s,h_):   # буквы стоят на кромке кровли
    sign('АЛМАТЫ',lambda q,z:F(u+s*q,v,zz(u+s*q,v)+.7+z),h_,2.7,.9,.42);[beam(F(u+s*q,v,zz(u+s*q,v)-.2),F(u+s*q,v,zz(u+s*q,v)+.9),.14) for q in np.arange(.5,21,3.4)]
name(-66,V0+1.4,1,3.3);name(72,V1-1.4,-1,3.3)
# крытый переход с парковки к вылету и связка с Т2
p,q=(9631,16057.5),(9693,16085);zp=g_(*q)+DK-.6;tube(p,q,g_(*p)+DK-.6,zp,8.4,4.4,3.);d=np.subtract(q,p)
for k in(.08,.28,.48,.68):
    for s in(-2.6,2.6):x,y=np.array(p)+d*k+np.array([-d[1],d[0]])/np.hypot(*d)*s;pier(x,y,zp,g_(x,y)-1,.5)
tube(F(-86,8),(9743.5,16214.5),DK-.6,DK-.8,7,4.6)
done('r3061093','Терминал Т1, внутренние рейсы',*C,also=['w389894175','w389894174','w389894172'])
# ==================== телетрапы: неподвижная галерея над проездом, поворотный узел, раздвижной рукав к двери самолёта
C=(9820.,16250.);zc=gz(*C);H=lambda x,y:gz(x,y)-zc
def gate(wall,node,arms):
    wall,node=np.array(wall,float),np.array(node,float);z=H(*wall)+5.3;tube(wall,node,z,z,3.6,3.7,3.);lathe(*node,[(2.9,z-.3),(2.9,z+4.1),(0,z+4.6)],14,False);pier(*node,z-.2,H(*node)-1,.8);m=wall+(node-wall)*.55;pier(*m,z,H(*m)-1,.55)
    for e in arms:
        e=np.array(e,float);d=e-node;L=np.hypot(*d);d/=L;h=H(*e);mid_=node+d*L*.55;zm=z+(h+3.1-z)*.55;tube(node+d*2,mid_+d*1.2,z,zm,3.1,3.1,40);tube(mid_,e,zm-.1,h+3.,2.6,2.6,40);n=np.array([-d[1],d[0]])
        k=node+d*L*.8;zk=z+(h+3.1-z)*.8;ext(rect(*k,3.2,.7,math.degrees(math.atan2(d[1],d[0]))),h+.5,h+1.,True);[beam((*(k+n*s*1.3),h+.8),(*(k+n*s*1.3),zk+.6),.32) for s in(-1,1)];[limb((*(k+n*s*1.3-n*.25),h+.5),(*(k+n*s*1.3+n*.25),h+.5),.5,.5,10) for s in(-1,1)]
        lathe(*e,[(2.1,h+2.7),(2.1,h+5.7),(0,h+6.)],12,False);flat(Point(*e).buffer(2.1,quad_segs=3),h+2.7,False)
gate((9745.5,16482),(9776.6,16495.5),[(9765.8,16528),(9803.6,16505.7)])
gate((9781,16398),(9804.5,16408.5),[(9803.6,16438),(9831.5,16421)])
for w,n,a in(((9803,16352.5),(9829.7,16364.5),(9847.5,16386)),((9822.5,16305.5),(9848,16317),(9864.5,16342)),((9841.5,16264),(9868,16275.5),(9886,16311)),((9760,16144),(9787,16156.3),(9802,16179.5)),((9785,16092),(9809,16102.5),(9825,16127)),((9806,16045.5),(9832,16057),(9853,16075))):gate(w,n,[a])
done('apt-gates','Телетрапы',*C)
