"""Дома вокруг Вознесенского собора: «Светлица» (Гоголя 40Г), церковная лавка, дом 40А у площади. Контуры — OSM и спутник 2025, фасады — панорамы Яндекса 2023, высоты — по дверям и окнам, оценка ±0,5 м."""
import zonekit;zonekit.footprints((4870,6300,5000,6440))
from districts.kits.old_center import *
bt=-1.5
def house(p,Z,H,step=3.4):   # красный цоколь, жёлтые стены, белые лопатки, наличники и карниз
    with made(TERRACOTTA):ext(p.buffer(.12,join_style=2),bt,Z)
    for a,b in edges(p):
        L=math.dist(a,b);win(a,b,Z,H,1,step,.36,.26,.78,.25)
        m=max(1,round(L/step));s=L/m;q=s*.36;z0,z1=Z+.26*(H-Z),Z+.78*(H-Z)
        with made(WHITE):
            for k in range(m):
                c=(k+.5)*s;o=box(c-q/2,z0,c+q/2,z1);pan(a,b,o.buffer(.16,join_style=2).difference(o),0,.08);pan(a,b,box(c-.04,z0,c+.04,z1),-.22,-.14);pan(a,b,box(c-q/2,z0+(z1-z0)*.66,c+q/2,z0+(z1-z0)*.72),-.22,-.14)
                pan(a,b,LineString([(c-s*.42,z1-.35),(c-q/2-.3,z1-.35),(c-q/2-.3,z1+.4),(c+q/2+.3,z1+.4),(c+q/2+.3,z1-.35),(c+s*.42,z1-.35)]).buffer(.07,cap_style=2,join_style=2),0,.05)
            pil(a,b,Z,H,L if L<9 else L/2,.55,.14)
    with made(WHITE):band(p,H-.45,H,.3)
# ---- «Светлица»: восьмигранный белый фонарь над зелёной шатровой кровлей, южный вход под прозрачным навесом
A=At(4896.7,6380.6,10.7);C=A(0,0);p=orient(fp('w53588659').simplify(.2));B=A.bounds(p);Z,H=1.6,5.9
house(p,Z,H)
u0,v0,u1,v1=B;o=.55;E_=[A(*q) for q in((u0-o,v0-o),(0,v0-o),(u1+o,v0-o),(u1+o,0),(u1+o,v1+o),(0,v1+o),(u0-o,v1+o),(u0-o,0))]
t8=[(-.7,-.7),(0,-1),(.7,-.7),(1,0),(.7,.7),(0,1),(-.7,.7),(-1,0)];I=[A(3.7*x,3.7*y) for x,y in t8]
with made(ACCENT):
    loft(E_,I,H,H+2.7)
    for a,b in zip(E_,I):beam([*a,H+.06],[*b,H+2.76],.16)
with made(WHITE):flat(orient(Polygon(E_)),H,False)
with made(WHITE):ext(orient(Polygon(I)),H+2.3,H+4.1)
for a,b in edges(orient(Polygon(I))):
    with made(PANE):pan(a,b,box(.5,H+2.95,math.dist(a,b)-.5,H+3.8),0,.05)
with made(WHITE):lathe(*C,[(4.15,H+4.1),(4.15,H+4.3),(3.7,H+4.9),(2.8,H+5.8),(1.5,H+6.5),(.4,H+6.8),(0,H+6.85)],8,False,math.radians(10.7+22.5))
with made(ACCENT):
    for k in range(8):
        t=math.radians(10.7+22.5)+k*TAU/8;R_=[(4.17,4.32),(3.72,4.92),(2.82,5.82),(1.52,6.52),(.3,6.85)]
        for (r,z),(s,w) in zip(R_[:-1],R_[1:]):beam([*pol(C,r,t),H+z],[*pol(C,s,t),H+w],.12)
with made(METAL):finial(*C,H+6.8,.5)
um=0;a,b=A(um-3.2,v0-.5),A(um+3.2,v0-.5);O=arch(3.2,Z,2.9,4.1,0,9)   # ризалит с арочной нишей и деревянной дверью
wall(a,b,bt,6.7,[O],.5);[wall(*A.side(k,um-3.2,v0-.5,um+3.2,v0+.1),bt,6.7) for k in'ew'];flat(A.box(um-3.2,v0-.5,um+3.2,v0+.1),6.7);D=arch(3.2,Z,1.7,2.9,0,9)
pan(a,b,O,-.6,-.45)
with made(TIMBER):pan(a,b,D,-.5,-.36);[pan(a,b,box(3.2+s*.42-.28,z,3.2+s*.42+.28,z+.75),-.36,-.31) for s in(-1,1) for z in(Z+.25,Z+1.25)]
with made(WHITE):
    for u in(.45,5.95):pan(a,b,box(u-.42,Z,u+.42,6.2),0,.16)
    pan(a,b,box(-.2,6.15,6.6,6.55),0,.3)
    pan(a,b,O.buffer(.22,join_style=2).difference(O).intersection(box(0,Z,7,9)),0,.1)
with made(STONE):
    for k in range(5):R_=1.7+k*.36;ext(orient(Polygon([A(um+R_*math.cos(t),v0-.5+R_*.95*math.sin(t)) for t in np.linspace(-math.pi,0,17)])),bt,Z-k*.19)
Q=[(3.4*math.cos(t),5.6+1.9*math.sin(t)) for t in np.linspace(0,math.pi,11)]   # дуга навеса на тонких стойках
with made(CLEAR):
    for (x,z),(y,w) in zip(Q[:-1],Q[1:]):
        q=[A(um+x,v0-4.4,z),A(um+x,v0-.6,z),A(um+y,v0-.6,w),A(um+y,v0-4.4,w)];quad(*q);quad(*q[::-1])
with made(METAL):
    for v in(-4.4,-2.5,-.6):
        for (x,z),(y,w) in zip(Q[:-1],Q[1:]):beam(A(um+x,v0+v,z),A(um+y,v0+v,w),.09)
    for s in(-1,1):beam(A(um+s*3.4,v0-4.3,bt),A(um+s*3.4,v0-4.3,5.65),.13);beam(A(um+s*3.4,v0-4.4,5.6),A(um+s*3.4,v0-.6,5.6),.09)
finish('w53588659','«Светлица»',C)
# ---- церковная лавка: низкий дом с зелёной вальмовой кровлей и стендом на восточном торце
A=At(4937,6333.2,5.2);C=A(0,0);p=orient(fp('w1456470539').simplify(.2));B=A.bounds(p)
house(p,.95,3.8,3.);band(p,3.8,3.95,.1)
with made(ACCENT):hip(A,*B,3.95,1.75,.7)
a,b=A.side('e',*B);m=math.dist(a,b)/2
with made(ACCENT):pan(a,b,box(m-3.6,.5,m+3.6,1.5),.3,1.)
with made(WHITE):pan(a,b,box(m-1.3,1.45,m+1.3,3.4),.7,.8)
finish('w1456470539','Церковная лавка',C)
# ---- дом 40А у площади (контура в OSM нет, план по снимку)
A=At(4930.7,6422.3,5.2);C=A(0,0);p=A.box(-6.2,-5.6,6.2,5.6);house(p,1.25,5.2,3.1)
with made(ACCENT):hip(A,-6.2,-5.6,6.2,5.6,5.2,3.,.6)
finish('park-40a','Гоголя 40А',C)
