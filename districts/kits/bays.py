"""Фасад строкой знаков: стена делится на полосы сверху донизу, у каждой свой приём. Полосы идут слева направо, если смотреть снаружи.
Запись полосы — знак, ширина в метрах (без неё остаток делится поровну) и, если нужно, материал стены: w · w2.6 · c.8@W · F2.4
w окно · W широкое окно · d узкое окно · c глухая · F витраж заподлицо · G витраж выступом · C витраж дугой · Y эркер дугой с поясами
B гранёный остеклённый балкон · O открытый балкон с глухим экраном · A лоджия с экраном внизу. Экраны и пояса — ACCENT (второй цвет дома в walls.json)."""
from zonetools import *
MAT={'W':WHITE,'P':PLASTER,'R':TERRACOTTA,'S':STONE,'T':TRAVERTINE,'A':ACCENT,'K':CONCRETE,'L':SILVER,'G':GRAPHITE}
def tokens(s,L):
    q=[]
    for t in s.split():
        t,_,m=t.partition('@');q.append((t[0],float(t[1:] or 0),MAT[m] if m else None))
    free=sum(not w for _,w,_ in q);fix=sum(w for _,w,_ in q);k=1.
    if fix>L or not free:k=L/fix if fix else 1.   # не помещается или нет свободных — ужать или растянуть
    r=(L-fix)/free if free and fix<L else 0;u=0
    for t,w,m in q:
        w=w*k if w else r
        if w>.05:yield t,u,u+w,m
        u+=w
def bow(f,u0,u1,d,n=6):   # дуга выступа в плане: точки слева направо
    c,h=(u0+u1)/2,(u1-u0)/2;R=(h*h+d*d)/(2*d);return[tuple(f.at((c+h*x)/f.L,f.z0,math.sqrt(max(0,R*R-(h*x)**2))-R+d)[:2]) for x in np.linspace(-1,1,n+1)]
def curtainbay(f,P,z0,z1,fl,glass,frame=METAL,step=1.2):
    """витраж по ломаной P: стекло, полосы по этажам, стойки"""
    for a,b in zip(P[:-1],P[1:]):
        g=Face(a,b,z0,z1)
        with made(glass):quad(g.at(0,z0),g.at(1,z0),g.at(1,z1),g.at(0,z1))
        with made(frame):
            for z in np.arange(z0,z1+.01,fl):
                for e,h in((0,.16),(fl*.36,.07)):
                    if z+e+h<=z1+.17:quad(g.at(0,z+e,.03),g.at(1,z+e,.03),g.at(1,z+e+h,.03),g.at(0,z+e+h,.03))
            m=max(1,round(g.L/step))
            for k in range(m+1):u=min(max(k/m,.04/g.L),1-.04/g.L);h=.04/g.L;quad(g.at(u-h,z0,.05),g.at(u+h,z0,.05),g.at(u+h,z1,.05),g.at(u-h,z1,.05))
def ledge(f,P,z0,z1,m):   # выступ по ломаной P с крышкой и дном
    p=Polygon(P)
    if p.is_valid and p.area>.05:
        with made(m):
            for a,b in zip(P[:-1],P[1:]):quad([*a,z0],[*b,z0],[*b,z1],[*a,z1])
            flat(orient(p),z1);flat(orient(p),z0,False)
def cross(f,u0,u1,z0,z1,o=-.1,m=PLASTER):   # переплёт окна: средняя стойка и рама
    with made(m):
        for a,b,c,d in((u0,u1,z0,z0+.07),(u0,u1,z1-.07,z1),((u0+u1)/2-.035,(u0+u1)/2+.035,z0,z1)):quad(f.at(a/f.L,c,o),f.at(b/f.L,c,o),f.at(b/f.L,d,o),f.at(a/f.L,d,o))
def facade(a,b,z0,z1,n,spec,mat=AUTO,glass=GLASS,frame=METAL,win=(1.45,1.45),d=.2,arch_at=None,skip=0):
    """стена a→b из полос; n этажей от z0 до z1; win — размер окна; arch_at — этаж, где лоджии A кончаются арками; skip — сколько нижних этажей без балконов"""
    f=Face(a,b,z0,z1);fl=(z1-z0)/n;sill=min(.9,fl*.3);D=np.array(f.d)
    pt=lambda u:tuple(np.array(a[:2],float)+D*u)
    for t,u0,u1,m in tokens(spec,f.L):
        m=mat if m is None else m;w=u1-u0;c=(u0+u1)/2;H=[]
        if t in'FGCY' and w>.4:
            if t=='F':P=[pt(u0),pt(u1)]
            elif t=='G':P=[pt(u0),f.at(u0/f.L,z0,.5)[:2],f.at(u1/f.L,z0,.5)[:2],pt(u1)]
            else:P=bow(f,u0,u1,min(1.1,w*.24),6 if w>3 else 4)
            P=[tuple(q) for q in P];curtainbay(f,P,z0,z1,fl,glass,frame)
            if t=='Y':
                for r in range(n):
                    Q=bow(f,u0-.12,u1+.12,min(1.1,w*.24)+.12,6);Q=[tuple(q) for q in Q];ledge(f,Q,z0+r*fl-.3,z0+r*fl+.75,ACCENT)
            if t!='F':
                q=orient(Polygon(P));flat(q,z1);flat(q,z0,False)
            continue
        if t in'wWd':
            ww=min(w-.3,{'w':win[0],'W':win[0]*1.55,'d':.75}[t]);H=[box(c-u0-ww/2,z0+r*fl+sill,c-u0+ww/2,z0+r*fl+sill+min(win[1],fl-sill-.35)) for r in range(n)] if ww>.3 else []
            if t!='d':[cross(f,c-ww/2,c+ww/2,h.bounds[1],h.bounds[3],-d*.5) for h in H]
        elif t in'OBA':
            if t=='A':
                for r in range(n):
                    e=z0+r*fl;ar=arch_at is not None and r==arch_at
                    H.append(arch(w/2,e+.12,w-.5,fl-.3,0.,6) if ar else box(.25,e+.12,w-.25,e+fl-.18))
                with made(m):wall(pt(u0),pt(u1),z0,z1,H,.55)
                for r in range(n):
                    e=z0+r*fl
                    with made(ACCENT if (arch_at is None or r<=arch_at) else m):f.box((u0+.25)/f.L,(u1-.25)/f.L,e+.1,e+1.05,-.5,-.12)
                    with made(PLASTER):[quad(f.at((x-.04)/f.L,e+1.05,-.4),f.at((x+.04)/f.L,e+1.05,-.4),f.at((x+.04)/f.L,e+fl-.3,-.4),f.at((x-.04)/f.L,e+fl-.3,-.4)) for x in(u0+w*.36,u0+w*.64)]
                continue
            for r in range(skip,n):
                e=z0+r*fl
                if t=='O':
                    dp=1.05;P=[f.at(u0/f.L,z0,0)[:2],f.at((u0+.35)/f.L,z0,dp)[:2],f.at((u1-.35)/f.L,z0,dp)[:2],f.at(u1/f.L,z0,0)[:2]];P=[tuple(q) for q in P]
                    ledge(f,P,e-.22,e+.98,ACCENT)
                    H.append(box(.45,e+1.,w-.45,e+fl-.55))
                else:
                    dp=1.1;cu=min(.8,w*.2);P=[tuple(f.at(x/f.L,z0,o)[:2]) for x,o in((u0+.1,0),(u0+.1+cu,dp),(u1-.1-cu,dp),(u1-.1,0))]
                    ledge(f,P,e-.28,e+.95,ACCENT);Q=[tuple(f.at(x/f.L,z0,o)[:2]) for x,o in((u0+.16,0),(u0+.16+cu,dp-.06),(u1-.16-cu,dp-.06),(u1-.16,0))]
                    for q,s in zip(Q[:-1],Q[1:]):
                        g=Face(q,s,e+.95,e+fl-.28)
                        with made(PANE):quad(g.at(0,g.z0),g.at(1,g.z0),g.at(1,g.za),g.at(0,g.za))
                        with made(PLASTER):
                            k=max(1,round(g.L/.9))
                            for j in range(k+1):x=min(max(j/k,.04/g.L),1-.04/g.L);h=.04/g.L;quad(g.at(x-h,g.z0,.02),g.at(x+h,g.z0,.02),g.at(x+h,g.za,.02),g.at(x-h,g.za,.02))
            if t=='B':
                P=[tuple(f.at(x/f.L,z0,o)[:2]) for x,o in((u0+.1,0),(u0+.1+cu,dp),(u1-.1-cu,dp),(u1-.1,0))];ledge(f,P,z1-.28,z1-.05,ACCENT)
        with made(m):wall(pt(u0),pt(u1),z0,z1,H,d)
def inside(q,a,b,o=.5):   # середина ребра a→b, сдвинутая наружу, лежит в многоугольнике q
    d=np.subtract(b,a);n=np.array([d[1],-d[0]])/math.hypot(*d);return q.contains(Point(*(np.add(a,b)/2+n*o)))
def shops(p,z0,z1,step=3.6,m=STONE,glass=SHOP,blank=2.4,top=.6,exclude=None):
    """нижний ярус: витрины между пилонами, козырёк"""
    p=orient(p)
    for a,b in edges(p):
        if exclude is not None and inside(exclude,a,b):continue
        L=math.dist(a,b);f=Face(a,b,z0,z1);k=max(1,round(L/step));hs=0 if L<blank else 1
        with made(m):wall(a,b,z0,z1,[box((j+.12)*L/k,max(z0,.35),(j+.88)*L/k,z1-top) for j in range(k)] if hs else [],.25,back=False)
        if hs:
            with made(glass):quad(f.at(0,max(z0,.3),-.25),f.at(1,max(z0,.3),-.25),f.at(1,z1-top,-.25),f.at(0,z1-top,-.25))
def plinth(C,p):return low(C,p)+.3
