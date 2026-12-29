"""«Нурлы-Тау»: четыре одинаково устроенных корпуса из стеклянных секций, которые ступенями поднимаются к башне с шатром.
Общее для districts/bostandyk/models/nurly_tau_west.py и nurly_tau_east.py."""
from zonekit import *
from zoneinfo import buildings
ALL={i:orient(Polygon(C[0]).buffer(0)) for i,C,_ in buildings((4200,3000,4560,3440))}      # корпуса заходят в соседние зоны, поэтому контуры берём с запасом
def of(m,f):
    def g(*a,**k):
        with made(m):return f(*a,**k)
    return g
dark=lambda f,*a:of(METAL,f)(*a)
def strips(f,Z):
    with made(METAL):f.rows(Z,.2,0,.08)
def block(id,name,C,parts,also=()):
    """parts: {дом OSM: (высота, вид)}; вид: 'arm' — секция со скатом от башни, 'peak' — башня с шатром, 'hub' — низкий узел с гранёной кровлей"""
    g=lambda x,y:gz(x,y)-gz(*C);S={}
    for i,(h,kind) in parts.items():
        p=ALL[i];c=p.representative_point();S[i]=(orient(p.simplify(.6)),h+g(c.x,c.y),kind,np.array([c.x,c.y]))
    eave=lambda i:S[i][1]-{'arm':3.,'peak':15.,'hub':7.}[S[i][2]]
    for i,(p,H,kind,c) in S.items():
        E=eave(i);near=sorted((j for j in S if j!=i and S[j][0].distance(p)<.8),key=lambda j:-S[j][1]);up=next((j for j in near if S[j][1]>H+.5),near[0] if near else None)
        base=min(g(*q[:2]) for q in p.exterior.coords)-1.5;pts=[np.array(q[:2]) for q in p.exterior.coords[:-1]]
        if kind=='arm':      # кровля падает от более высокой соседней секции наружу
            d=S[up][3]-c;d/=np.hypot(*d);t=np.array([(q-c)@d for q in pts]);t=(t-t.min())/(np.ptp(t)+1e-9);Z=list(E+t*5.)
        else:Z=[E]*len(pts)
        n=len(pts)
        for k in range(n):
            a,b=pts[k],pts[(k+1)%n];L=np.hypot(*(b-a))
            if L<.4:continue
            m=(a+b)/2;d=(b-a)/L;o=m+np.array([d[1],-d[0]])*.7;z0=base
            for j in near:
                if S[j][0].buffer(.1).contains(Point(*o)):z0=max(z0,eave(j)-1.5)
            za,zb=Z[k],Z[(k+1)%n]
            if z0>max(za,zb):continue
            z0=min(z0,min(za,zb)-.5);f=Face(a,b,z0,za,zb);f.pane();gr=max(g(*a),g(*b))
            f.mull(2.7,.14,0,.16,big=0);strips(f,[z for z in np.arange(gr+9.6,min(za,zb)-1,3.45) if z>z0]);dark(f.box,0,1,za-.5,za+.35,0,.3,zb+.35)
            if z0<=base+.1 and L>3:      # гранитный цоколь в два этажа: пилоны и перекладина
                q=max(1,round(L/5.4))
                for r in range(q+1):u=min(max(r/q,.55/L),1-.55/L);f.box(u-.55/L,u+.55/L,base,gr+8.2,0,.75)
                f.box(0,1,gr+7.4,gr+8.9,0,.85);f.box(0,1,gr+3.9,gr+4.5,0,.4)
        if kind=='arm':
            d=S[up][3]-c;d/=np.hypot(*d);s=np.array([-d[1],d[0]]);v=[(q-c)@d for q in pts];zt=lambda q:E+5.*((q-c)@d-min(v))/(np.ptp(v)+1e-9);cap([tuple(q) for q in pts],Z)
            for w in np.arange(-9,9.1,3.):
                l=LineString([c+s*w-d*30,c+s*w+d*30]).intersection(p.buffer(-.3))
                if l.geom_type=='LineString' and l.length>3:a,b=(np.array(e) for e in(l.coords[0],l.coords[-1]));beam([*a,zt(a)+.08],[*b,zt(b)+.08],.16)
        else:
            top=H+(3 if kind=='peak' else 0);x=np.array(p.centroid.coords[0]);r=[np.array(q)+(x-q)*(0. if kind=='hub' else .06) for q in pts]
            if kind=='peak':flat(p,E+.02)
            for k in range(n):
                a,b=r[k],r[(k+1)%n]
                if np.hypot(*(b-a))<.4:continue
                of(GRAPHITE if kind=='peak' else CLEAR,T)([[[*a,E],[*b,E],[*x,top]]]);dark(beam,[*a,E],[*x,top-.05],.3)
                for t in np.arange(.25,.99,.25) if np.hypot(*(b-a))>6 else ():      # рёбра вдоль ската до гребня
                    e=a*(1-t)+b*t;w=2*min(t,1-t);dark(beam,[*e,E],[*(e+(x-(a+b)/2)*w),E+(top-E)*w-.05],.13)
                for t in(.3,.6):dark(beam,[*(a+(x-a)*t),E+(top-E)*t],[*(b+(x-b)*t),E+(top-E)*t],.13)
            if kind=='peak':lathe(*x,[(.3,top-.6),(.12,top+1),(.05,top+5),(0,top+5.1)],8)
            else:lathe(*x,[(1.3,top-1.1),(1.3,top+.3),(0,top+1.1)],8,False)
    done(id,name,*C,also=[i for i in parts if i!=id]+list(also))
