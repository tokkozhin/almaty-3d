"""Самал у Жолдасбекова: Samal Towers (Самал-2, 97), ЖК «Фантазия» (105), Life Town (98), гостиница Grand Mildom (Достык, 172).
Контуры — OSM, крыши — снимок Esri, фасады — панорамы Яндекса 2024 (samal_towers.sources.json)."""
import zonekit;zonekit.footprints((4880,3420,5540,3600))
from districts.kits.bays import *
# ==================== Samal Towers: две сдвинутые пластины синего стекла в раме из светлого камня
W=orient(Polygon([(5061.2,3526.7),(5060.4,3534.8),(5045.,3533.5),(5041.8,3535.9),(5039.3,3559.1),(5055.4,3560.4),(5058.3,3558.2),(5059.1,3549.7)]));E=orient(Polygon([(5061.2,3526.7),(5064.3,3524.4),(5080.1,3525.4),(5078.,3548.4),(5074.8,3550.9),(5059.1,3549.7)]));C=mid(shapely.union_all([W,E]));lo=low(C,shapely.union_all([W,E]))
for p,o,H,n in((W,E,58.,15),(E,W,53.5,14)):
    for a,b in edges(p):
        L=math.dist(a,b)
        if inside(o,a,b,.6):
            if H>55:wall(a,b,53.,H)
            continue
        if L<4.5:wall(a,b,lo,H);continue
        s='c1.3 F c1.3' if L>12 else 'c1. F c1.'
        with made(STONE):wall(a,b,lo,.6)
        facade(a,b,.6,H-2.6,n,s,AUTO,GLASS,METAL);wall(a,b,H-2.6,H);f=Face(a,b,lo,H);[f.box(u0,u1,.6,H,0,.35) for u0,u1 in((0,1.3/L),(1-1.3/L,1))];f.box(0,1,H-2.6,H,0,.35)
    roof(p,H,.9,.4);c=p.centroid;q=rect(c.x,c.y,11,8,5);ext(q,H,H+4);hvac(c.x+(-3),c.y,2.6,5,2,5,H+4)
b_=orient(fp('p77').difference(shapely.union_all([W,E])).buffer(0));b_=orient(max(pp(b_),key=lambda q:q.area));lb=low(C,b_)
for a,b in edges(b_):   # стилобат: глухой светлый камень с редкими окнами
    L=math.dist(a,b)
    if not inside(shapely.union_all([W,E]),a,b,.4):wall(a,b,lb,6.6,[box((j+.3)*L/max(1,round(L/6)),1.2,(j+.7)*L/max(1,round(L/6)),4.4) for j in range(round(L/6))] if L>9 else [],.3)
roof(b_,6.6,.8,.35)
with made(CLEAR):   # сводчатый фонарь
    F=Fr((5029.,3540.),95.5);A=[(-3.2*math.cos(t),6.6+3.2*math.sin(t)) for t in np.linspace(0,math.pi,9)]
    for (v0,z0),(v1,z1) in zip(A[:-1],A[1:]):quad(F(9,v0,z0),F(-9,v0,z0),F(-9,v1,z1),F(9,v1,z1))
    for u,s in((-9,1),(9,-1)):T([[F(u,0,6.6),F(u,*(A[j+(s>0)])),F(u,*(A[j+(s<0)]))] for j in range(8)])
for x,y in((5068.,3553.2),(5029.,3561.),(5047.,3562.6)):   # порталы с золочёными куполами
    [ext(rect(x+u,y+v,1.,1.,5),lo,4.6) for u in(-2.3,2.3) for v in(-1.6,1.6)];ext(rect(x,y,6.2,4.6,5),4.6,5.4,True)
    with made(GOLD):lathe(x,y,[(2.2,5.4),(2.1,6.1),(1.6,6.9),(.8,7.4),(0,7.6)],20)
done('w1464454166','Samal Towers',*C,also=['p77'])
# ==================== ЖК «Фантазия»: бурый камень, кремовые пояса, эркеры дугой, зелёные кровельные козырьки
S=[('p970',34.),('p969',36.),('p971',36.),('w240947837',43.)];Q={i:fp(i).buffer(.05,join_style=2) for i,_ in S};C=mid(shapely.union_all(list(Q.values())));top=dict(S)
for i,H in S:
    p=orient(Q[i].simplify(.3));lo=low(C,p);n=round((H-7.4)/3.05)
    for a,b in edges(p):
        L=math.dist(a,b);nb=[j for j in Q if j!=i and inside(Q[j],a,b,.8)]
        if nb:
            z=top[nb[0]]
            if z<H:wall(a,b,z-.1,H)
            continue
        with made(STONE):k=max(1,round(L/3.8));wall(a,b,lo,7.4,[box((j+.18)*L/k,z,(j+.82)*L/k,z+h) for j in range(k) for z,h in((.6,2.6),(4.5,1.9))] if L>3 else [],.25)
        s='c' if L<1.4 else 'w' if L<3 else 'Y' if L<5.6 else 'w Y3.8' if L<8.4 else 'w Y4 w' if L<13.2 else 'w Y4 w O3 w Y4 w'
        facade(a,b,7.4,H,n,s,AUTO,TEAL,PLASTER)
        with made(ACCENT):f=Face(a,b,lo,H);[f.box(0,1,z,z+h,0,o) for z,h,o in((7.1,.6,.35),(H-6.4,.35,.2),(H-.5,.9,.7))]
        if L>9:   # фронтоны над эркерами
            with made(ACCENT):f.box(.32,.68,H+.4,H+1.9,-.4,.75)
    roof(p,H,1.,.35);c=p.representative_point();q=rect(c.x,c.y,5.5,5,5);ext(q,H,H+3.2);belt(q,H+2.9,.35,.5)
c=mid(Polygon([(4952,3481),(4955,3484),(4955,3488),(4950,3488),(4948,3480)]))
with made(ACCENT):lathe(*c,[(2.6,43.),(2.6,46.),(2.9,46.1),(2.9,46.5),(2.,47.3),(0,47.8)],20)
done('w240947837','ЖК «Фантазия»',*C,also=['p969','p970','p971'])
# ==================== Life Town: низкий тёмный корпус, чёрная лента окон под карнизом
p=fp('w189199958');C=mid(p);lo=low(C,p);H=8.4
for a,b in edges(p):
    L=math.dist(a,b);facade(a,b,5.4,H-.6,1,'F',GRAPHITE,GLASS,METAL,(1.4,1.4));k=round(L/6);f=Face(a,b,lo,H)
    with made(CONCRETE):wall(a,b,lo,5.4,[box((j+.12)*L/k,.4,(j+.88)*L/k,3.4) for j in range(k) if j%3!=1],.25)
    with made(GRAPHITE):f.box(0,1,H-.6,H+.5,0,.9);f.box(0,1,3.7,4.3,0,.5)
roof(p,H,.5,.3);vents(p,H,7,3,5);done('w189199958','Life Town',*C)
# ==================== Grand Mildom: стеклянные барабаны, серые каменные пилоны, светлый верхний пояс
p=orient(fp('w51214896').simplify(.15));C=mid(p);lo=low(C,p);H=36.;c0=(5480.2,3479.9)   # высота — по панораме: десять этажей
for a,b in edges(p):
    L=math.dist(a,b);facade(a,b,lo,H-2.4,11,'c1.2 F c1.2' if L>9 else 'F',AUTO,TEAL,METAL);wall(a,b,H-2.4,H)
    if L>9:f=Face(a,b,lo,H);r=np.random.default_rng(int(L*10));[(quad(*[f.at(u,z,.07) for u,z in((u,z),(u+1.1/L,z),(u+1.1/L,z+1.5),(u,z+1.5))])) for u,z in zip(r.uniform(.14,.82,14),4+3.05*r.integers(1,9,14)+.6)]
belt(p,H-2.6,.4,.45);belt(p,H-.3,.5,.5);roof(p,H,1.,.4)
with made(SILVER):lathe(*c0,[(5.6,H),(5.6,H+2.2),(6.,H+2.3),(6.,H+2.8),(0,H+3.4)],28)
q=rect(5492,3482,9,7,-17);ext(q,H,H+3);[ext(rect(x,y,.9,.9,-17),lo,H) for x,y in((5478.,3490.3),(5484.4,3466.8))]
f=Face((5477.,3490.7),(5478.,3487.),lo,H);ext(rect(5473.,3488.,6.,5.,-17),3.6,4.2,True);done('w51214896','Гостиница Grand Mildom',*C)
