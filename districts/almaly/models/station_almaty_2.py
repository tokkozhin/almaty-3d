"""Точные модели зоны «Алматы-2»: вокзал Алматы-2 и памятник Абылай хану, аэровокзал, уйгурский театр."""
import zonekit;zonekit.footprints('almaty-2')
from districts.kits.almaty_2 import *
# ==================== вокзал: портал с колоннами и аркой, аттик, крылья с пилястрами, полукруглые павильоны
p=orient(fp('w142743485').simplify(.25));C=mid(p);b=low(C,p);F=Fr(C,5.3);u0,u1=-14.4,10.8;W=12.2;H=15.
for g in pp(p.difference(F.box(u0,u1,-40,40))):
    side(g,b,.9);windows(g,.9,W-1.4,2,4.1,.46,.16,.84,.5,1.4);belt(g,.6,.35,.25);belt(g,W-1.5,.45,.35);belt(g,W-.7,.7,.85);side(g,W-1.4,W);roof(g,W,1.,.4)
    for a,q in edges(g):
        L=math.dist(a,q)
        if L<9:continue
        f=Face(a,q,b,W);m=max(1,round(L/4.1))
        for k in range(m+1):u=min(max(k/m,.45/L),1-.45/L);f.box(u-.42/L,u+.42/L,.9,W-1.5,0,.32);f.box(u-.55/L,u+.55/L,W-2.1,W-1.5,0,.5)
q=F.box(u0,u1,-10.4,13.);side(q,b,H);roof(q,H,.8,.5);c=-1.8
A=[F(u0+1.5,-8,H+.3),F(u1-1.5,-8,H+.3),F(u1-1.5,12,H+.3),F(u0+1.5,12,H+.3)];r0,r1=F(-6,2,H+3.6),F(2.4,2,H+3.6)      # шатровая кровля зала
quads((A[0],A[1],r1,r0),(A[2],A[3],r0,r1));T([[A[1],A[2],r1],[A[3],A[0],r0]])
for s,v0,v1 in((-1,-13.4,-10.4),(1,13.,15.3)):       # южный и северный порталы
    e=v0 if s<0 else v1;i=v1 if s<0 else v0;lo,hi=min(e,i),max(e,i)
    for k in(-1,1):
        pl=F.box(c+k*10.9-1.8,c+k*10.9+1.8,lo,hi);side(pl,b,H-3.2);[belt(pl,z,.4,.2) for z in(1.,H-3.9)]
        for x in((5.6,7.9) if s<0 else()):o=F(c+k*x,e+1.);lathe(*o,[(.95,b),(.95,1.),(.72,1.2),(.6,H-4.2),(.9,H-3.6),(.9,H-3.2)],14)
    en=F.box(c-12.7,c+12.7,lo,hi);ext(en,H-3.2,H,True);belt(en,H-1.1,.5,.6);belt(en,H-.5,.5,.95)
    x,y=(F(c-4.4,i+s*.6),F(c+4.4,i+s*.6))[::1 if s<0 else -1];wall(x,y,b,H-3.2,[arch(4.4,.3,7.,9.6,0,12)],.5)
    for k in range(-2,3):B=F(c+k*1.4,i+s*.3);beam([*B,.3],[*B,9.6-abs(k)*.8],.16)
    for z in(3.4,6.2):beam([*F(c-3.4,i+s*.3),z],[*F(c+3.4,i+s*.3),z],.2)
    at=F.box(c-9.5,c+9.5,min(e,e-s*2.6),max(e,e-s*2.6));ext(at,H,H+3.);belt(at,H+2.6,.45,.45);[ext(F.box(c+k*8.4-1.3,c+k*8.4+1.3,min(e,e-s*2.8)-.15,max(e,e-s*2.8)+.15),H,H+3.3) for k in(-1,1)]
    v=e-s*1.;[beam([*F(c-8+k*2,v),H+3],[*F(c-8+k*2,v),H+3.7],.08) for k in range(9)]
    for k in range(22):                                # буквы на крыше — условными брусками
        if k in(6,7,15):continue
        ext(F.box(c-8+k*.75,c-8+k*.75+.5,v-.08,v+.08),H+3.7,H+4.7,True)
for k in range(4):a=1.6+k*1.2;ext(F.box(c-a-9,c+a+9,-13.4-k*.4-.4,-13.),b,.75-k*.2)
done('w142743485','Вокзал Алматы-2',*C)
# ==================== памятник Абылай хану: ступенчатый гранитный постамент и всадник, лицом на юг
def blob(c,r,yaw=0,pitch=0,n=12,m=8):   # эллипсоид
    t=np.linspace(0,2*np.pi,n+1);f=np.linspace(-np.pi/2,np.pi/2,m+1);y,q=np.radians([yaw,pitch]);R=np.array([[np.cos(y),-np.sin(y),0],[np.sin(y),np.cos(y),0],[0,0,1]])@np.array([[np.cos(q),0,-np.sin(q)],[0,1,0],[np.sin(q),0,np.cos(q)]])
    U=np.array([[[np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)] for a in t] for b in f]);P=(U*r)@R.T+c;N=(U/r)@R.T;N/=np.linalg.norm(N,axis=2,keepdims=True)
    for i in range(m):
        for j in range(n):k=[(i,j),(i,j+1),(i+1,j+1),(i,j),(i+1,j+1),(i+1,j)];T([P[a] for a in k],[N[a] for a in k])
def limb(p,q,r0,r1):   # сужающаяся конечность
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);s=np.cross(d,[0,1.,0] if abs(d[1])<.9 else[1.,0,0]);s/=np.linalg.norm(s);t=np.cross(d,s);a=np.linspace(0,2*np.pi,9);X=[s*np.cos(k)+t*np.sin(k) for k in a]
    for i in range(8):quad(p+X[i]*r0,p+X[i+1]*r0,q+X[i+1]*r1,q+X[i]*r1)
C=(3828.5,7928.5);b=-1.;M=Fr(C,5.3);sq=lambda r,l:M.box(-r,r,-l,l)
for r,l,z0,z1 in((5.6,6.4,b,.5),(4.6,5.4,.5,1.),(3.4,4.2,1.,2.2),(2.5,3.3,2.2,7.6),(2.9,3.7,7.6,8.3),(2.3,3.1,8.3,8.9)):ext(sq(r,l),z0,z1,z0>7)
for x in(-2.5,2.5):
    for y in(-3.3,3.3):lathe(*M(x,y),[(.42,2.2),(.35,2.6),(.35,7.2),(.5,7.6)],10)
Q=lambda f,s,z:np.array(M(s,-f,z));z=8.9;Y=5.3-90      # f — вперёд (на юг), s — вбок
blob(Q(0,0,z+2.45),np.array([1.75,.68,.82]),Y,6);blob(Q(-1.15,0,z+2.45),np.array([.85,.72,.86]),Y);limb(Q(1.15,0,z+2.7),Q(2.05,0,z+4.2),.62,.34);limb(Q(1.95,0,z+4.3),Q(2.75,0,z+3.75),.34,.2);[limb(Q(2.,s,z+4.3),Q(2.,s,z+4.7),.1,.03) for s in(-.15,.15)]
for f,s,kn,ft in((1.1,.38,(1.35,1.2),(1.3,0)),(1.1,-.38,(2.0,1.75),(1.75,.75)),(-1.3,.4,(-1.75,1.15),(-1.45,0)),(-1.3,-.4,(-1.35,1.1),(-1.05,0))):limb(Q(f,s,z+2.2),Q(kn[0],s,z+kn[1]),.36,.19);limb(Q(kn[0],s,z+kn[1]),Q(ft[0],s,z+ft[1]),.18,.14)
limb(Q(-1.9,0,z+2.7),Q(-2.6,0,z+1.7),.24,.3);limb(Q(-2.6,0,z+1.7),Q(-2.7,0,z+.6),.3,.08)
blob(Q(-.05,0,z+4.05),np.array([.52,.62,.98]),Y);blob(Q(.05,0,z+5.35),np.array([.31,.29,.38]),Y);lathe(*Q(.05,0,0)[:2],[(.5,z+5.5),(.5,z+5.6),(.33,z+5.62),(.36,z+6.15),(0,z+6.2)],14)
for s in(-1,1):limb(Q(.1,s*.55,z+3.3),Q(.55,s*.85,z+2.3),.33,.24);limb(Q(.55,s*.85,z+2.3),Q(.35,s*.85,z+1.3),.24,.17)
limb(Q(0,-.55,z+4.7),Q(1.1,-.95,z+5.),.24,.17);limb(Q(1.1,-.95,z+5.),Q(2.,-1.1,z+5.35),.17,.1);limb(Q(0,.55,z+4.7),Q(.45,.75,z+3.9),.24,.17);limb(Q(.45,.75,z+3.9),Q(1.1,.2,z+3.7),.17,.12)
done('w1248266563','Памятник Абылай хану',*C)
# ==================== аэровокзал: сужающиеся пилоны выше кровли, решётка второго этажа, белый пояс
p=orient(fp('w50654566').simplify(.4));C=mid(p);b=low(C,p);F=Fr(C,5.5);H=10.2;V=12.6;U=34.4;N=8;r=np.random.default_rng(4)
body=F.box(-U,U,-V,V);side(F.box(-U+.8,U-.8,-V+1.,V-1.),b,H-3.2);ext(body,H-3.2,H,True);roof(body,H,.5,.4)
for v0,v1 in((-V,-V+1.1),(V-1.1,V)):ext(F.box(-U,U,v0,v1),3.7,4.3,True)
st=2*U/N
for s in(-1,1):
    for k in range(N+1):
        u=-U+.45+k*(2*U-.9)/N;w0,w1=1.05,.5;Pp=lambda w,o,z:[F(u-w,s*(V-.4),z),F(u+w,s*(V-.4),z),F(u+w,s*(V+o),z),F(u-w,s*(V+o),z)];A,B=Pp(w0*.6,1.5,b),Pp(w1*.6,.6,H+1.9)
        for i in range(4):j=(i+1)%4;e=(A[i],A[j],B[j],B[i]);quad(*(e if s>0 else e[::-1]))
        quad(*(B if s>0 else B[::-1]))
    for k in range(N):              # декоративная решётка: ломаные линии
        L0=-U+st*k+1.1;w=st-2.2;gv=s*(V-.55)
        for i in range(5):z=4.5+i*.55;x0=L0+r.uniform(0,w*.3);x1=L0+w-r.uniform(0,w*.3);beam([*F(x0,gv),z],[*F(x1,gv),z],.12)
        for i in range(9):x=L0+r.uniform(0,w);z=4.4+r.integers(0,3)*.55;beam([*F(x,gv),z],[*F(x,gv),z+r.choice([.55,1.1,1.65])],.12)
        for i in range(1,4):x=-U+st*(k+i/4);beam([*F(x,s*(V-.95)),b],[*F(x,s*(V-.95)),3.7],.14)
cn=F.box(-U+st*1.05,-U+st*2.95,-V-6.,-V+.5);ext(cn,3.5,4.4,True);[ext(Point(*F(-U+st*x,-V-4.6)).buffer(.35,quad_segs=3),b,3.5) for x in(1.4,2.6)]
for k in range(10):u=-U+st*1.2+k*5.;ext(F.box(u,u+1.3,-V+.2,-V+.35),H+.9,H+2.7,True);beam([*F(u+.65,-V+.4),H],[*F(u+.65,-V+.4),H+1],.1)
for u,v in((-20,2),(-6,-3),(12,3),(24,-2)):hvac(*F(u,v),2,4,1.5,5,H)
done('w50654566','Аэровокзал',*C)
# ==================== уйгурский театр: стеклянный полукруг на колоннах, голубая кровля, сценическая коробка
p0=fp('w50878588');C=mid(p0);b=low(C,p0);F=Fr(C,3.);X=lambda x,y:(C[0]+x,C[1]+y)
def arc3(A,M,B,n=18):
    a,m,q=map(np.array,(A,M,B));D=2*np.linalg.det(np.c_[np.array([a,m,q]),np.ones(3)]);k=[v@v for v in(a,m,q)];o=np.array([k[0]*(m[1]-q[1])+k[1]*(q[1]-a[1])+k[2]*(a[1]-m[1]),k[0]*(q[0]-m[0])+k[1]*(a[0]-q[0])+k[2]*(m[0]-a[0])])/D;g=[math.atan2(*(v-o)[::-1]) for v in(a,m,q)];g=np.unwrap(g);R=np.hypot(*(a-o));return[tuple(o+R*np.array([math.cos(t),math.sin(t)])) for t in np.linspace(g[0],g[2],n)]
cur=arc3((18.3,-14.),(12.6,-27.8),(-3.,-33.6));Hb=15.4
foy=orient(Polygon([X(*q) for q in[(-3.4,-14.)]+[(18.3,-14.)]+cur[1:]]));inn=foy.buffer(-2.2,join_style=2);side(inn,b,4.);ext(foy,4.,4.6,True);glass(foy,4.6,Hb-2.2,2.1,1.9,.12);side(foy.buffer(.25),Hb-2.2,Hb);flat(foy.buffer(.25).difference(foy.buffer(-.1)),Hb-2.2,False);roof(foy.buffer(.25),Hb,.5,.4)
for q in cur[1::2]:v=np.array(q)-np.array([3.,-14.]);v=v/np.hypot(*v)*.7;ext(Point(*X(*(np.array(q)-v))).buffer(.55,quad_segs=3),b,4.)
lathe(*X(6,-20),[(3.4,Hb),(3.2,Hb+.9),(2.2,Hb+1.8),(0,Hb+2.2)],20);beam([*X(6,-20),Hb+2],[*X(6,-20),Hb+8],.16)
hall=orient(Polygon([X(*q) for q in((-4.9,45.2),(17.6,45.6),(18.3,-14),(-3.4,-14))]));side(hall,b,.8);windows(hall,.8,12.6,3,4.2,.4,.2,.8,.4);belt(hall,11.9,.7,.35);roof(hall,12.6,.7,.4)
st_=orient(Polygon([X(*q) for q in((-1.6,36),(15.2,36.8),(15.8,22),(-.8,21.2))]));ext(st_,12.6,19.6);belt(st_,18.9,.7,.3)
A=[X(-2.4,20.6),X(16.6,21.2),X(17.2,-13),X(-1.6,-13.4)];m0,m1=X(7.2,20.9),X(7.8,-13.2);z=13.2;quads(([*A[0],z],[*A[3],z],[*m1,z+1.8],[*m0,z+1.8]),([*A[2],z],[*A[1],z],[*m0,z+1.8],[*m1,z+1.8]))
wing=orient(p0.difference(hall.buffer(.05)).difference(foy.buffer(.05)).buffer(-.3).buffer(.3,join_style=2));wing=max(pp(wing),key=lambda g:g.area);wing=orient(wing.simplify(.4));side(wing,b,.6);windows(wing,.6,8.6,2,3.6,.52,.24,.84,.4);belt(wing,8.,.6,.4);roof(wing,8.6,.7,.4)
done('w50878588','Уйгурский театр имени К. Кужамьярова',*C)
