"""Улица Панфилова, 101 и 103: две бетонные башни по 18 этажей из сдвинутых блоков — глухие панели и ленты лоджий меняются местами через шесть этажей.
Контуры и высота — OSM, крыши — снимок Esri, фасады — съёмка с дрона (ролик 4K, 1:13–1:15, panfilova_towers.sources.json)."""
import zonekit;zonekit.footprints((4100,6560,4230,6640))
from zonetools import *
H=57.;G=3.6;n=18;fl=(H-G)/n
def tower(id,no):
    p=orient(fp(id).buffer(-.7,join_style=2));C=mid(p);lo=low(C,p);x,y=C;r=np.random.default_rng(no);glazing(p.buffer(-.8,join_style=2),lo,H-.2)
    for a,b in edges(p):
        L=math.dist(a,b);f=Face(a,b,lo,H);h=.5/L;m=max(1,round(L/4));wall(a,b,lo,G,[box((k+.2)*L/m,.6,(k+.8)*L/m,2.7) for k in range(m)],.4)
        for g in range(3):   # блок в шесть этажей
            z0=G+g*6*fl;z1=z0+6*fl
            for s in(0,1):
                u0,u1=(.015,.47) if s==0 else (.53,.985);out=(g+s)%2==0;o=1.5 if out else .25
                k=.26 if s==0 else .74
                if out:   # выступ: внешняя часть глухая, к середине лоджии
                    v0,v1=(u0,u0+.17) if s==0 else (u1-.17,u1);f.box(v0,v1,z0,z1-.15,-.8,o);w0,w1=(v1,u1) if s==0 else (u0,v0)
                else:w0,w1=u0,u1
                for q in range(6):
                    z=z0+q*fl;f.box(w0,w1,z,z+.16,-.8,o);f.box(w0,w1,z+.16,z+1.12,o-.14,o)
                    if r.random()<.6:   # часть лоджий застеклена жильцами
                        c0=w0+(w1-w0)*r.choice([0,.34,.5]);c1=min(w1,c0+(w1-w0)*r.choice([.5,.66]))
                        with made(PANE):quad(f.at(c0,z+1.12,o-.06),f.at(c1,z+1.12,o-.06),f.at(c1,z+fl-.02,o-.06),f.at(c0,z+fl-.02,o-.06))
                        with made(PLASTER):[f.box(u-.05/L,u+.05/L,z+1.12,z+fl,o-.08,o) for u in np.linspace(c0,c1,5)]
                f.box(w0,w1,z1-.16,z1,-.8,o);[f.box(u-.08/L,u+.08/L,z0,z1,-.8,o-.02) for u in(w0+.1/L,(w0+w1)/2,w1-.1/L)]
        f.box(.47,.53,G,H,-.8,.1)   # глухой стык блоков
        with made(PANE):[f.box(.49,.51,G+q*fl+1.,G+q*fl+2.1,.1,.13) for q in range(n)]
    roof(p,H,1.1,.4);q=rect(x,y,8,7,40);ext(q,H,H+3.6);belt(q,H+3.3,.3,.4);[beam([x+u,y+v,H+3.6],[x+u,y+v,H+8.5],.12) for u,v in((2,1),(-2,-1))];done(id,f'Жилая башня, улица Панфилова, {no}',*C)
tower('w252584361',101);tower('w252584362',103)
