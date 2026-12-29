"""Улица Луганского, 1: жилое кольцо 14–17 этажей у Дворца Республики. Бежевая плитка, белые балконы, бирюзово-зелёные пояса, арочные фронтоны.
Контуры и высоты частей — OSM, крыши — снимок Esri, фасады — съёмка с дрона (ролик 4K, 3:12) и панорама Яндекса 2024 (lugansky.sources.json)."""
import zonekit;zonekit.footprints((5440,4300,5580,4440))
import districts.kits.bays as K
from districts.kits.bays import *
K.ACCENT=K.WHITE   # экраны балконов здесь белые, а второй цвет дома (ACCENT) — зелёные пояса
S={'p782':44.5,'p780':47.5,'w1458466095':53.5,'p781':47.5,'p783':44.5,'w1458466094':52.};Q={i:fp(i).buffer(.12,join_style=2) for i in S};C=mid(shapely.union_all(list(Q.values())));G=4.2
def pan(a,b,g,o0,o1):   # плоская фигура (u,z), выдавленная от o0 до o1
    f=Face(a,b,0,1);slabz(g,lambda u,v,z:[*(f.a+f.d*u+f.n*v),z],o1,o0)
for i,H in S.items():
    p=orient(Q[i].simplify(.35));lo=low(C,p);n=round((H-G)/3.05);fl=(H-G)/n;best=0
    for a,b in edges(p):
        L=math.dist(a,b);nb=[j for j in S if j!=i and inside(Q[j],a,b,.7)]
        if nb:
            z=S[nb[0]]
            if z<H:wall(a,b,z-.1,H)
            continue
        with made(STONE):m=max(1,round(L/3.8));wall(a,b,lo,G,[box((j+.2)*L/m,.5,(j+.8)*L/m,3.3) for j in range(m)] if L>3 else [],.25)
        s='c' if L<1.5 else 'w' if L<3.4 else 'O3 w' if L<6.6 else 'w O3.2 w' if L<11.5 else 'O3.2 w w O3.2' if L<16.5 else 'O3.2 w w O3.4 w w O3.2'
        facade(a,b,G,H,n,s,AUTO,GLASS,METAL,(9,9));f=Face(a,b,lo,H+1)
        with made(ACCENT):[f.box(0,1,z,z+h,0,o) for z,h,o in((G-.5,.9,.3),(G+2*fl-.35,.7,.28),(G+(n-5)*fl-.35,.7,.28),(H-.5,1.2,.55))]
        with made(TERRACOTTA):[f.box(0,1,z,z+.16,0,.32) for z in(G+2*fl+.4,G+(n-5)*fl+.4)]
        if L>9.5:   # арочный фронтон: белая дуга на зелёном поясе
            r=min(3.6,L*.3);t=np.linspace(0,math.pi,13);o=[(L/2+r*math.cos(x),H+.7+r*.8*math.sin(x)) for x in t];w=[(L/2+(r-.55)*math.cos(x),H+.7+(r-.55)*.8*math.sin(x)) for x in t]
            with made(ACCENT):pan(a,b,Polygon(o).difference(Polygon(w)),-.5,.6)
            with made(WHITE):pan(a,b,Polygon(w).buffer(-.02),-.3,.3)
    roof(p,H,1.,.35);c=p.representative_point();q=rect(c.x,c.y,6,5,-15);ext(q,H,H+3.2);belt(q,H+2.9,.35,.45);hvac(c.x+5,c.y+2,1.8,3.4,1.6,-15,H)
with made(CLEAR):lathe(5517.,4371.,[(3.4,-.5),(3.4,2.4),(3.,3.6),(2.,4.6),(0,5.1)],20)   # стеклянный купол во дворе
done('w1458466095','Жилой комплекс, улица Луганского, 1',*C,also=[i for i in S if i!='w1458466095'])
