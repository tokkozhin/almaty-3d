"""Дома вдоль Арбата и пешеходной Панфилова: один генератор. Контур — OSM, у каждой стороны свой ритм окон, балконы, витрины внизу.
Высоты — от земли у середины дома; низ витрин каждой стены подстраивается под уклон улицы."""
from districts.kits.old_center import *
from zone_signs import sign,on
ANG=5.3   # поворот сетки кварталов
def base_at(C,a,b):return max(gz(*a),gz(*b),gz((a[0]+b[0])/2,(a[1]+b[1])/2))-gz(*C)+.2   # самая высокая земля у стены
def way(A,a,b):   # куда смотрит стена: s, e, n, w
    d=np.array(b)-np.array(a);n=np.array([d[1],-d[0]]);u,v=n@A.e,n@A.f;return('e' if u>0 else 'w') if abs(u)>abs(v) else('n' if v>0 else 's')
def frames(a,b,H,d,bars=(.5,),cross=.68):   # белые переплёты окон
    L=math.dist(a,b);f=Face(a,b,0,1)
    with made(WHITE):
        for h in H:
            x0,y0,x1,y1=h.bounds
            for q in bars:u=x0+(x1-x0)*q;f.box((u-.05)/L,(u+.05)/L,y0,y1,-d,-d+.07)
            if cross:z=y0+(y1-y0)*cross;f.box(x0/L,x1/L,z-.04,z+.04,-d,-d+.07)
def upper(a,b,z0,z1,n,step=3.3,w=.46,lo=.27,hi=.8,d=.28,trim=0,arch_=(),bars=(.5,),cross=.68,blind=(),**k):
    """этажи с окнами: arch_ — номера этажей с полукруглым верхом, blind — глухие оси; возвращает шаг и высоту этажа"""
    L=math.dist(a,b);fl=(z1-z0)/n;m=max(1,round(L/step));s=L/m;H=[]
    for i in range(m):
        if i in blind or i-m in blind:continue
        for r in range(n):
            c=(i+.5)*s;q=s*w;z=z0+(r+lo)*fl;h=(hi-lo)*fl;H.append(arch(c,z,q,h+.3,0,5) if r in arch_ else box(c-q/2,z,c+q/2,z+h))
    wall(a,b,z0,z1,H,d);frames(a,b,H,d,bars,cross)
    if trim:
        with made(WHITE):
            for h in H:x0,y0,x1,y1=h.bounds;pan(a,b,box(x0-.22,y0-.2,x1+.22,y1+.24).difference(box(x0,y0,x1,y1) if len(h.exterior.coords)<7 else h),0,trim)
    return s,fl,m
def balconies(a,b,z0,z1,n,step,cols,rows=None,out=1.1,mat=ACCENT,glaze=.4,seed=1,h=1.05,wide=.92,alt=None):
    """балконы на осях cols: плита, ограждение, часть застеклена; alt(k,r) — материал ограждения"""
    L=math.dist(a,b);m=max(1,round(L/step));fl=(z1-z0)/n;f=Face(a,b,0,1);r_=np.random.default_rng(seed)
    for k in cols(m) if callable(cols) else cols:
        if not 0<=k<m:continue
        for r in rows or range(n):
            u0,u1=(k+.5-wide/2)/m,(k+.5+wide/2)/m;z=z0+r*fl
            with made(alt(k,r) if alt else mat):f.box(u0,u1,z-.08,z+h,0,out)
            if r_.random()<glaze:
                with made(PANE):f.box(u0+.004,u1-.004,z+h,z+fl-.45,0,out-.08)
                with made(WHITE):f.box(u0,u1,z+fl-.45,z+fl-.3,0,out);[f.box(u-.05/L,u+.05/L,z+h,z+fl-.45,out-.08,out-.02) for u in np.linspace(u0+.06/L,u1-.06/L,3)]
def shops(a,b,z0,z1,step=4.2,pier=.9,mat=ACCENT,band_=.75,lit=.5,canopy=0,seed=1,awn=0,d=.55):
    """витрины первого этажа: светящееся стекло, простенки, полоса вывесок, козырёк или маркизы"""
    L=math.dist(a,b);m=max(1,round(L/step));f=Face(a,b,z0,z1);r=np.random.default_rng(seed)
    with made(SHOP):quad(f.at(0,z0,-d),f.at(1,z0,-d),f.at(1,z1-band_,-d),f.at(0,z1-band_,-d))
    with made(mat):
        for k in range(m+1):u=min(max(k/m,pier/2/L),1-pier/2/L);f.box(u-pier/2/L,u+pier/2/L,z0,z1-band_,-d,.05)
        f.box(0,1,z0-.05,z0+.3,-d,.02);f.box(0,1,z1-band_,z1,-d,.05)
    with made(METAL):
        for k in range(m):[f.box((k+q)/m-.035/L,(k+q)/m+.035/L,z0+.3,z1-band_,-d,-d+.1) for q in(.35,.65)]
    for k in range(m):
        if r.random()<lit:
            q=r.uniform(.45,.8);g=[SIGN_W,SIGN_O,SIGN_W,SIGN_B,SIGN_R][int(r.integers(5))]
            with made(BLACK):f.box((k+.1)/m,(k+.9)/m,z1-band_+.05,z1-.05,.05,.14)
            with made(g):f.box((k+.5-q/2.4)/m,(k+.5+q/2.4)/m,z1-band_+.26,z1-.26,.14,.2)
        if r.random()<awn:
            with made(ACCENT):p,q=(k+.08)/m,(k+.92)/m;x=[f.at(p,z1-band_,.05),f.at(p,z1-band_-.7,1.5),f.at(q,z1-band_-.7,1.5),f.at(q,z1-band_,.05)];quad(*x);quad(*x[::-1])
    if canopy:
        with made(GRAPHITE):f.box(0,1,z1-.12,z1+.12,0,canopy)
def pitch(p,z,k=.42,over=.6,top=.93):
    """скатная крыша любого плана: высота растёт от края внутрь с уклоном k"""
    q=p.simplify(.4).buffer(over,join_style=2);r=0.
    while r<14 and not q.buffer(-r-.25,join_style=2).is_empty:r+=.25
    I=[0,r*.35,r*.65,r*top];side(q,z-.18,z);flat(q.difference(p.buffer(-.1)),z-.18,False)
    for d0,d1 in zip(I,I[1:]):
        g=q.buffer(-d0,join_style=2).difference(q.buffer(-d1,join_style=2));e=q.exterior
        for s in pp(g):
            a=cut(s);o=shapely.distance(shapely.points(a.reshape(-1,2)),e).reshape(a.shape[:2]);T(np.dstack([a,z+np.clip(o,d0,d1)*k]))
    flat(q.buffer(-I[-1],join_style=2),z+I[-1]*k)
def bld(p,A,C,H,n,zb=4.2,st={},sides={},corn=.6,par=.8,pit=0,over=.6,base='win',cmat=WHITE,plinth=STONE):
    """корпус: цоколь, первый этаж (win — окна, shop — витрины), n этажей над ним, карниз, крыша плоская или скатная"""
    p=orient(p.simplify(.35));bt=rise(C,p)
    for i,(a,b) in enumerate(edges(p)):
        k=way(A,a,b);s={**st,**sides.get(k,{})};L=math.dist(a,b);z=min(base_at(C,a,b),zb-2.4);bs=s.pop('base',base);sh=s.pop('shop',{});bal=s.pop('bal',None);ex=s.pop('extra',None)
        with made(plinth):wall(a,b,bt,z)
        if L<2.4:
            with made(ACCENT):wall(a,b,z,zb)
            wall(a,b,zb,H);continue
        if bs=='shop':shops(a,b,z,zb,**{'seed':i+1,**sh})
        elif bs=='blank':
            with made(ACCENT):wall(a,b,z,zb)
        else:
            with made(ACCENT):m=max(1,round(L/s.get('step',3.3)));w=L/m;hs=[(arch(((j+.5)*w),z+.7,w*.5,min(zb-z-1.1,3.2),0,5) if bs=='arch' else box((j+.5-.24)*w,z+.8,(j+.5+.24)*w,zb-.7)) for j in range(m)];wall(a,b,z,zb,hs,.3)
            frames(a,b,hs,.3)
        upper(a,b,zb,H,n,**s)
        if bal:balconies(a,b,zb,H,n,**{'step':s.get('step',3.3),'seed':i+3,**bal})
        if ex:ex(a,b,zb,H)
    with made(cmat):
        band(p,zb-.12,zb+.14,.14)
        if corn:band(p,H-corn,H-corn*.45,corn*.5);band(p,H-corn*.45,H,corn)
    if pit:pitch(p,H,pit,over)
    else:roof(p,H,par,.35)
    return p
def pilasters(step,w=.7,o=.28,mat=WHITE,z1=0):   # для extra: пилястры во всю высоту верхних этажей
    def f(a,b,zb,H):
        with made(mat):pil(a,b,zb+.1,H-.4-z1,step,w,o)
    return f
def text(a,b,t,z,h,u=.5,mat=SIGN_W,font='bold',off=.1,back=None):   # надпись на стене a→b: u — доля длины
    f=Face(a,b,0,1);L=f.L
    if back is not None:
        G=max(q.bounds[2] for q in __import__('zone_signs').letters(t,font))*h
        with made(back):f.box(u-(G/2+.4)/L,u+(G/2+.4)/L,z-.35,z+h+.35,0,off)
    sign(lambda s,zz,o:f.at(s/L,zz,o),t,u*L,z,h,font,mat,.08,off,True)
