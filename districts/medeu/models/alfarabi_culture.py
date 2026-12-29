"""Театр Алматы и Музей искусств Алматы. Только геометрия, без цвета и текстур."""
import zonekit;zonekit.footprints('alfarabi-east')
from zonekit import *
U=shapely.union_all
low=lambda C,p:min(gz(*q[:2]) for q in p.exterior.coords)-gz(*C)-1.5      # низ стен: ниже земли у самого низкого угла
smooth=lambda p,r=3:orient(p.buffer(-r).buffer(2*r,quad_segs=4).buffer(-r,quad_segs=4).simplify(.12))
def clad(p,z0,z1,step=3.2,rows=2.4):   # облицовка: швы крупных панелей
    p=orient(p);side(p,z0,z1)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,z0,z1);L>step and f.mull(step,.07,0,.05)
        f.rows(np.arange(z0+rows,z1-.5,rows),.07,0,.05)
def glass(p,z0,z1,step=1.8,fl=3.6,o=.22):
    p=orient(p);glazing(p,z0,z1,GLASS)
    for a,b in edges(p):
        L=math.dist(a,b)
        if L<.3:continue
        f=Face(a,b,z0,z1);f.mull(step if L>step else L,.12,0,o);f.rows(np.arange(z0+fl,z1-.3,fl),.16,0,o*.8)
# ==================== Театр Алматы: волна козырька на колоннах, стеклянные скруглённые углы, белые барабаны зала и сцены
C=(4447.,2808.);A=lambda i:fp(i)
front=smooth(U([A(i).buffer(.3) for i in('p730','p731','p732')]),2);b=low(C,front);H=19.
gl=front.buffer(-2.6);gl=orient(max(pp(gl),key=lambda g:g.area).simplify(.15));glass(gl,b,H-4.2)
ext(front,H-4.4,H,True);r=front.difference(front.buffer(-.5));ext(r,H,H+.9)      # волнистый белый пояс
for z in(H-3.2,H-2.,H-.8):belt_=front.buffer(.06);side(belt_,z,z+.08)
E_=LineString(front.buffer(-1.1).exterior.coords)
for s in np.arange(0,E_.length,5.2):      # стройные колонны по краю козырька
    x,y=E_.interpolate(s).coords[0][:2]
    if y>2836:lathe(x,y,[(.42,b),(.36,H-4.4)],10)
sw=front.difference(front.buffer(-1.5)).intersection(box(4414,2840,4431,2866));ext(sw,b,H+.9)      # глухая стена с названием
for x in np.arange(4416.5,4429,1.05):
    q=front.exterior.interpolate(front.exterior.project(Point(x,2870))).coords[0]
    ext(rect(q[0],q[1]+.05,.62,.5),14.2,15.4,True)
drum=smooth(A('p727').buffer(.2),1).simplify(.25);clad(drum,b,29);roof(drum,29,1.1,.5)
main=orient(A('p721').union(A('p722')).union(A('p723')).buffer(.05));clad(main,b,38.);roof(main,38.,1.2,.5)
cyl=A('w1458074153').centroid;R=math.sqrt(A('w1458074153').area/math.pi)
lathe(cyl.x,cyl.y,[(R,37),(R,44.6),(R+.35,44.6),(R+.35,45.6),(R-.5,45.6),(R-.5,44.8),(0,44.8)],56,False)
for z in(39.5,42.):lathe(cyl.x,cyl.y,[(R,z),(R+.08,z),(R+.08,z+.12),(R,z+.12)],56,False)
for i,h in(('p725',29),('p726',29)):p=orient(A(i).simplify(.4));glass(p,b,h-2.4);ext(p.buffer(.35,join_style=2),h-2.6,h,True)      # остеклённые скруглённые углы
for i,h in(('p724',30),('p728',27),('p729',27)):      # административный корпус: белые стены, узкие окна
    p=orient(A(i).simplify(.4));glazing(p.buffer(-.5,join_style=2),b,h-1);n=6
    for a_,b_ in edges(p):
        L=math.dist(a_,b_);m=max(1,round(L/3.4))
        wall(a_,b_,b,h,[box((k+.3)*L/m,2.2+r*4,(k+.7)*L/m,4.6+r*4) for k in range(m) for r in range(n)] if L>5 else [],.35)
    roof(p,h,1.,.4)
for x,y in((4440,2776),(4460,2777),(4452,2773)):hvac(x,y,2.4,5,1.8,6,30)
c=front.centroid
for k in range(4):ext(front.buffer(1.2+k*.5).intersection(box(4400,2838,4490,2880)),b,.6-k*.16+max(-1.6,gz(4445,2862)-gz(*C)))      # ступени у входа
done('w1458074153','Театр Алматы',*C,also=['p%d'%k for k in range(721,733)])
# ==================== Музей искусств Алматы: два Г-образных объёма, каменный и алюминиевый, между ними стеклянный атриум
C=(4632.,2838.);P={};G=lambda x,y:gz(x,y)-gz(*C)
def prism(c,top,zt,zb,skip=()):
    """призма с наклонными стенами: низ c, верх top, высоты верха zt по вершинам; грани skip оставляем открытыми"""
    for k in range(len(c)):
        j=(k+1)%len(c)
        if k not in skip:quad([*c[k],zb],[*c[j],zb],[*top[j],zt[j]],[*top[k],zt[k]])
    cap(top,zt)
def seams(a0,b0,a1,b1,z0,za,zb_,step=2.4,rows=1.6):      # швы каменной или металлической облицовки на наклонной грани
    f=Face(a0,b0,z0,za,zb_,a1,b1);f.mull(step,.07,0,.06)
    for z in np.arange(z0+rows,max(za,zb_)-.4,rows):
        u0,u1=0.,1.
        if z>min(za,zb_):
            t=(z-za)/(zb_-za);u0,u1=(t,1.) if zb_>za else(0.,t)
        if u1-u0>.03:f.box(u0,u1,z,z+.07,0,.06)
def mouth(a0,b0,a1,b1,z0,z1,za,zb_,m=1.3,depth=5.):
    """торец-«раструб»: толстая рама, глубокая лоджия и витраж в глубине; ниже z1 — обычная стена"""
    f=Face(a0,b0,z0,za,zb_,a1,b1);L=f.L;h=lambda u:(f.top(u)-m*.8)
    o=[f.at(0,z1),f.at(1,z1),f.at(1,zb_),f.at(0,za)];i=[f.at(m/L,z1+m*.6),f.at(1-m/L,z1+m*.6),f.at(1-m/L,h(1-m/L)),f.at(m/L,h(m/L))]
    quad(f.at(0,z0),f.at(1,z0),o[1],o[0])
    for k in range(4):j=(k+1)%4;quad(o[k],o[j],i[j],i[k])
    n=np.array([*f.n,0.]);d=[np.array(q)-n*depth for q in i]
    for k in range(4):j=(k+1)%4;quad(i[k],i[j],d[j],d[k])
    quad(*d)
    for t in np.linspace(0,1,8):beam(d[0]*(1-t)+d[1]*t+n*.1,d[3]*(1-t)+d[2]*t+n*.1,.14)
    for t in(.33,.66):beam(d[0]*(1-t)+d[3]*t+n*.1,d[1]*(1-t)+d[2]*t+n*.1,.12)
def volume(c,top,zt,ends=(),z0=None,lift=4.2):
    zb=low(C,orient(Polygon(c))) if z0 is None else z0
    prism(c,top,zt,zb,ends)
    for k in range(len(c)):
        j=(k+1)%len(c)
        if k in ends:mouth(c[k],c[j],top[k],top[j],zb,lift,zt[k],zt[j])
        elif math.dist(c[k],c[j])>4:seams(c[k],c[j],top[k],top[j],zb,zt[k],zt[j])
# каменный объём: острый нос на северо-западе, вдоль проспекта ступенями ниже
W0=[(4586.3,2810.4),(4601.4,2809.),(4602.,2860.3),(4661.7,2851.9),(4663.4,2868.),(4652.,2869.),(4584.6,2886.6)]
W1=[(4585.6,2807.6),(4601.6,2806.2),(4602.,2860.3),(4661.7,2851.9),(4663.4,2868.),(4652.,2869.),(4582.4,2889.)]
volume(W0,W1,[14.5,13.,12.4,10.4,10.6,11.4,19.],ends=(0,),lift=3.6)
# алюминиевый объём: раструб к проспекту, южное крыло с фонарями
M0=[(4601.4,2819.5),(4672.,2799.),(4678.6,2872.),(4664.6,2872.),(4659.,2830.2),(4601.8,2847.)]
M1=[(4601.4,2819.5),(4673.4,2797.),(4680.,2877.6),(4664.2,2877.2),(4659.,2830.2),(4601.8,2847.)]
volume(M0,M1,[11.2,13.6,17.4,16.,12.,11.2],ends=(2,),lift=5.)
at=orient(Polygon([(4601.9,2847.2),(4659.2,2830.4),(4661.8,2851.7),(4602.1,2860.1)]));side(at,0,11.6);cap(ccw(at),[11.6]*4)      # атриум: стекло на белых рёбрах
q=np.array(ccw(at));q=q[np.argsort(q[:,0])];l=q[:2][np.argsort(q[:2,1])];r_=q[2:][np.argsort(q[2:,1])]
for t in np.linspace(0,1,19):beam([*(l[0]*(1-t)+r_[0]*t),11.75],[*(l[1]*(1-t)+r_[1]*t),11.75],.22,.35)
for t in(0,.25,.5,.75,1):beam([*(l[0]*(1-t)+l[1]*t),11.75],[*(r_[0]*(1-t)+r_[1]*t),11.75],.16,.25)
def lights(c,nu,nv,z,h=.9):      # решётка зенитных фонарей: четыре угла поля, по одной раме на ячейку
    c=[np.array(v,float) for v in c];Q=lambda u,v:(c[0]*(1-u)+c[1]*u)*(1-v)+(c[3]*(1-u)+c[2]*u)*v
    for i in range(nu):
        for j in range(nv):
            e=orient(Polygon([Q((i+a)/nu,(j+b_)/nv) for a,b_ in((.1,.1),(.9,.1),(.9,.9),(.1,.9))]));k=(z((i+.5)/nu,(j+.5)/nv));ring=e.difference(e.buffer(-.3,join_style=2));ext(ring,k,k+h);flat(e.buffer(-.28,join_style=2),k+.35)
lights([(4609,2822.4),(4654,2809.6),(4657,2826.6),(4606,2841.6)],17,6,lambda u,v:11.35+u*.9)
lights([(4618.5,2862.),(4648,2857.6),(4649,2866.4),(4618.,2873.6)],11,4,lambda u,v:12.9-u*1.7)
for i in range(3):
    for j in range(2):ext(rect(4598+i*7,2866+j*6.2-i*.9,4.4,3.8,-8),13,14.3-i*.3+(1.2 if i==0 else 0))
v=orient(fp('p716'));ext(v,b:=low(C,v),4.2)      # треугольный козырёк-пандус к западу
T([[[4572.2,2827.3,4.2],[4586.3,2824.3,4.2],[4585.5,2849.4,9.5]],[[4586.3,2824.3,4.2],[4586.3,2824.3,9.5],[4585.5,2849.4,9.5]],[[4585.5,2849.4,4.2],[4572.2,2827.3,4.2],[4585.5,2849.4,9.5]]])
v=orient(fp('p717'));glass(v,low(C,v),8.2);roof(v,8.2,.8,.4)
for k in range(9):      # широкая лестница к входу с востока
    z=G(4702,2838)+.2+k*.32;ext(Polygon([(4676,2826),(4700-k*1.3,2822),(4702-k*1.3,2842),(4677,2846)]),low(C,at)-1,z)
hx,hy=4693.,2893.;g=G(hx,hy)      # «Надес» Жауме Пленсы: вытянутая белая голова, 12 м
prof=[(1.5,0),(1.35,1.2),(1.3,2.4),(1.75,3.2),(2.25,4.6),(2.45,6.4),(2.5,8.2),(2.3,9.8),(1.75,11.),(.9,11.8),(0,12.)];n0=len(OUT);lathe(0,0,prof,28)
for k in range(n0,len(OUT)):o=OUT[k].reshape(-1,6);o[:,0]*=.62;o[:,3]/=.62;o[:,3:]/=np.maximum(np.linalg.norm(o[:,3:],axis=1)[:,None],1e-9);o[:,0]+=hx;o[:,1]+=hy;o[:,2]+=g;OUT[k]=o.reshape(OUT[k].shape)
T([[[hx-.35,hy+1.9,g+6.4],[hx,hy+3.1,g+5.9],[hx,hy+2.2,g+7.8]],[[hx,hy+3.1,g+5.9],[hx+.35,hy+1.9,g+6.4],[hx,hy+2.2,g+7.8]],[[hx+.35,hy+1.9,g+6.4],[hx,hy+3.1,g+5.9],[hx-.35,hy+1.9,g+6.4]]])
lathe(4594,2797,[(0,G(4594,2797)),(1.3,G(4594,2797)+.8),(1.6,G(4594,2797)+1.7),(1.1,G(4594,2797)+2.9),(0,G(4594,2797)+3.3)],18)      # каменный шар у входа
done('w1348663141','Музей искусств Алматы',*C,also=['p%d'%k for k in range(714,721)])
