"""Обзор листа: что на нём повторяется. Карту не меняет, ничего не скачивает.
  repeats.py <лист> [вторая съёмка, например 2026-09-24]
Мелкие предметы ищутся на снимке по фрагментам 88 м с перекрытием 8 м. Предмет засчитан, если он на твёрдом покрытии или крыше и он стоит на том же месте на двух съёмках: машины и сезонная мебель так отсеиваются.
Наблюдения с перекрытий сводятся по координатам в одно. Дома, кроны, дорожки и мебель берутся из готовых данных листа.
Результат: data/zones/<лист>/repeats.json (группы, экземпляры, время) и repeats.jpg (по два примера каждой частой группы). Кэш — repeats.cache/, ключ — пиксели фрагментов и VERSION."""
import sys,os,json,gzip,math,time,hashlib,collections
import concurrent.futures as cf
import numpy as np,cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import zone_sat as S
from zoneinfo import Zone,CELL,GX,GY,buildings
VERSION=5;PART,EDGE=88.,8.;PX=4   # пикселей на метр после приведения
def frame(g):
    z=g.get('z',19);x0,y0,x1,y1=(None,)*4
    return lambda a,b:((S.tile(a,b,z)[0]-g['x0'])*256,(S.tile(a,b,z)[1]-g['y0'])*256)
IM={}
def load(files):
    for k,f in files.items():IM[k]=cv2.imread(f)
def cut(k,to,b):   # рамка в метрах → картинка PX пикселей на метр, север сверху
    (a,c),(d,e)=to(b[0],b[3]),to(b[2],b[1]);w,h=round((b[2]-b[0])*PX),round((b[3]-b[1])*PX)
    return cv2.warpAffine(IM[k],np.array([[(d-a)/w,0,a],[0,(e-c)/h,c]]),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def spots(im):
    """светлые и тёмные пятна 0,8…40 м², похожие на прямоугольник: (x, y, длина, ширина, цвет, знак) в пикселях"""
    L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB);g=cv2.GaussianBlur(L[...,0],(3,3),0);k=np.ones((21,21),np.uint8);R=[]
    for sign,op in((1,cv2.MORPH_TOPHAT),(-1,cv2.MORPH_BLACKHAT)):
        m=(cv2.morphologyEx(g,op,k)>46).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
        for i in range(1,n):
            x,y,w,h,a=st[i]
            if not .8*PX*PX<a<40*PX*PX:continue
            q=(lab[y:y+h,x:x+w]==i);(cx,cy),(p,r),_=cv2.minAreaRect(np.argwhere(q)[:,::-1].astype('f4'));p,r=max(p,r)+1,min(p,r)+1
            if a/(p*r)<.7 or p/r>7 or r<1.1*PX:continue
            R.append((x+cx,y+cy,p/PX,r/PX,*L[y:y+h,x:x+w][q].mean(0),sign))
    return R
def scan(job):
    i,j,to,out,at=job;R=[];fake=0;h=hashlib.sha1(str(VERSION).encode());P=[]
    for a in range(4):
        for b in range(4):
            x,y=GX+i*CELL+a*PART,GY+j*CELL+b*PART;f=(x-EDGE,y-EDGE,x+PART+EDGE,y+PART+EDGE);q=[cut(k,to,f) for k in('a','b')];P.append((f,q));[h.update(v.tobytes()) for v in q]
    c=f'{out}/{i}_{j}.json';key=h.hexdigest()
    if os.path.exists(c):
        o=json.load(open(c))
        if o['key']==key:return i,j,o['items'],o['seen'],True,o['fake']
    seen=0
    for f,(p,q) in P:
        ga,gb=(cv2.cvtColor(v,cv2.COLOR_BGR2GRAY).astype('f4') for v in(p,q));(dx,dy),_=cv2.phaseCorrelate(ga,gb,cv2.createHanningWindow(ga.shape[::-1],cv2.CV_32F))
        if math.hypot(dx,dy)>4*PX:dx=dy=0   # сдвиг съёмок больше 4 м — сопоставление ненадёжно, берём как есть
        A,B=spots(p),spots(q);seen+=len(A)
        near=lambda s,o:[t for t in B if t[7]==s[7] and math.hypot(t[0]-dx-o-s[0],t[1]-dy-s[1])<1.3*PX and abs(t[2]-s[2])<.35*s[2]+.3 and abs(t[3]-s[3])<.35*s[3]+.3]
        hard=lambda s:at(f[0]+s[0]/PX,f[3]-s[1]/PX) not in '01'   # на траве и грунте пятна совпадают случайно
        A=[s for s in A if hard(s)]
        for s in A:
            m=near(s,0);fake+=bool(near(s,12*PX))   # контроль: те же правила при заведомо неверном сдвиге 12 м
            if m:R.append([round(f[0]+s[0]/PX,2),round(f[3]-s[1]/PX,2),round((s[2]+m[0][2])/2,2),round((s[3]+m[0][3])/2,2),*(round(float(v)) for v in s[4:7]),s[7]])
    json.dump(dict(key=key,items=R,seen=seen,fake=fake),open(c,'w'));return i,j,R,seen,False,fake
def cells(sheet):return json.loads(gzip.open(f'data/zones/{sheet}/ground.gzbin').read())['cells']
NAMES={'0':'грунт','1':'газон','2':'парковка','3':'тротуар','4':'площадка','6':'проезд','7':'магистраль','r':'крыша'}
def layer_map(C):   # слой земли под точкой, 0,5 м на пиксель; крыши поверх
    x0=min(int(k.split(',')[0]) for k in C);y0=min(int(k.split(',')[1]) for k in C);n=1+max(int(k.split(',')[0]) for k in C)-x0;ox,oy=GX+x0*CELL,GY+y0*CELL;W=int(n*CELL*2);M=np.zeros((W,W),np.uint8);pt=lambda r:np.round((np.array(r)-(ox,oy))*2).astype(np.int32)
    for c in C.values():
        for k,L in c['ground'].items():
            for p in L:cv2.fillPoly(M,[pt(r) for r in p if len(r)>2],int(k)+1)
    for _,R,_ in buildings((ox,oy,ox+n*CELL,oy+n*CELL),60):cv2.fillPoly(M,[pt(R[0])],20)
    return lambda x,y:(lambda v:'r' if v==20 else str(max(0,v-1)))(int(M[min(W-1,max(0,int((y-oy)*2))),min(W-1,max(0,int((x-ox)*2)))]))
def main(sheet,other='2026-09-24'):
    t0=time.time();c0=os.times();z=Zone(sheet);g=json.load(open(z.data+'/sat.json'));to=frame(g);out=z.data+'/repeats.cache';os.makedirs(out,exist_ok=True)
    C=cells(sheet);at=layer_map(C);files=dict(a=f'{z.data}/{other}.jpg',b=f"{z.data}/{g['date']}.jpg");c,r,w,h=z.rect;load(files)
    with cf.ThreadPoolExecutor(6) as ex:D=list(ex.map(scan,[(i,j,to,out,at) for i in range(c,c+w) for j in range(r,r+h)]))
    raw=[q for d in D for q in d[2]]
    # одно и то же с соседних фрагментов — один предмет
    grid=collections.defaultdict(list);items=[]
    for q in sorted(raw):
        a,b=int(q[0]//2),int(q[1]//2)
        if any(o[7]==q[7] and math.hypot(o[0]-q[0],o[1]-q[1])<1. for u in(-1,0,1) for v in(-1,0,1) for o in grid[a+u,b+v]):continue
        grid[a,b].append(q);items.append(q)
    # группы: слой, знак, габариты ±0,5 м, цвет ±14
    G=[]
    for q in sorted(items,key=lambda q:-q[2]*q[3]):
        k=at(q[0],q[1])
        for e in G:
            m=e['m']
            if e['k']==k and e['s']==q[7] and abs(m[0]-q[2])<.5 and abs(m[1]-q[3])<.5 and math.dist(m[2:],q[4:7])<14:e['q'].append(q);break
        else:G.append(dict(k=k,s=q[7],m=q[2:7],q=[q]))
    many=[e for e in G if len(e['q'])>=8];many.sort(key=lambda e:-len(e['q']))
    V=vector(C)
    res=dict(лист=sheet,клеток=len(D),фрагментов=16*len(D),замечено_на_свежей=sum(d[3] for d in D),стоят_на_двух_съёмках=len(raw),случайных_по_контролю=sum(d[5] for d in D),без_двойников=len(items),групп_всего=len(G),частых_групп=len(many),в_частых=sum(len(e['q']) for e in many),одиночек=sum(len(e['q'])==1 for e in G),из_кэша=sum(d[4] for d in D),
        снимок=[dict(где=NAMES[e['k']],тон='светлое' if e['s']>0 else 'тёмное',длина=round(float(np.median([q[2] for q in e['q']])),1),ширина=round(float(np.median([q[3] for q in e['q']])),1),число=len(e['q'])) for e in many[:40]],данные=V)
    sheet_jpg(many[:16],to,z.data+'/repeats.jpg');c1=os.times();res['секунд']=round(time.time()-t0,1);res['CPU_секунд']=round(sum(c1[:4])-sum(c0[:4]),1)
    json.dump(dict(res,группы=[dict(где=e['k'],знак=e['s'],q=e['q']) for e in many]),open(z.data+'/repeats.json','w'),ensure_ascii=False);print(json.dumps(res,ensure_ascii=False,indent=1))
def vector(C):
    """повторы, которые видны по данным: число объектов, сколько для них нужно шаблонов, сколько остаётся одиночек"""
    N=lambda c:dict(объектов=sum(c.values()),шаблонов=sum(v>1 for v in c.values()),повторных=sum(v-1 for v in c.values() if v>1),одиночек=sum(v==1 for v in c.values()));K=collections.Counter
    t=K();p=K();r=K();b=K();x0=y0=1e9;x1=y1=-1e9;KIND=['ель','сосна','туя','широкая','округлая','тополь','берёза','ива','плодовое']
    ids={i for c in C.values() for i in c['buildings']}
    for c in C.values():
        for q in c['trees']:t[KIND[q[4]],round(q[2]/3)*3]+=1
        for q in c['props']:p[q[0]]+=1
        for s,w,L in c['paths']:r['ступени' if s else 'дорожка',round(w*2)/2]+=1
    B=[GX,GY,GX+8*CELL,GY+8*CELL]
    for i,R,q in buildings(B,60):
        if i in ids:(_,(w,l),_)=cv2.minAreaRect(np.array(R[0],'f4'));w,l=sorted((w,l));b[q.get('kind'),q.get('levels'),round(l/2),round(w/2)]+=1
    return dict(кроны=N(t),мебель=N(p),дорожки=N(r),дома=N(b),дома_частые=[[*map(str,k),v] for k,v in b.most_common(6)])
def sheet_jpg(E,to,path):
    rows=[]
    for e in E:
        q=e['q'];m=np.median([v[2:7] for v in q],0);q=sorted(q,key=lambda v:math.dist(v[2:7],m));a=q[0];b=next((v for v in q[1:] if math.dist(v[:2],a[:2])>300),q[-1]);row=[]
        for v in(a,b):
            for k in('a','b'):
                im=cv2.resize(cut(k,to,(v[0]-7,v[1]-7,v[0]+7,v[1]+7)),(150,150));cv2.circle(im,(75,75),24,(0,0,255),1);row.append(im)
        lab=np.full((150,150,3),255,np.uint8);[cv2.putText(lab,s,(4,30+i*28),0,.5,(0,0,0),1) for i,s in enumerate((f"layer {e['k']} {'+' if e['s']>0 else '-'}",f'{m[0]:.1f}x{m[1]:.1f} m',f'n={len(q)}'))];rows.append(np.hstack([lab,*row]))
    if rows:
        h=(len(rows)+1)//2;rows+=[np.full_like(rows[0],255)]*(2*h-len(rows));cv2.imwrite(path,np.hstack([np.vstack(rows[:h]),np.vstack(rows[h:])]))
if __name__=='__main__':main(*sys.argv[1:]) if len(sys.argv)>1 else sys.exit(__doc__)
