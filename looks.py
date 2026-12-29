"""Вид домов для слоя «Цвета»: номера цветов крыши и стен → web/public/looks.gzbin. Читает web/src/looks.js.
  looks.py [лист]…      цвет крыш со снимков этих листов (по умолчанию всех, 30 с), у остальных домов — правило по типу; файл пишется заново, поэтому список листов стирает прочие
  looks.py view <лист> x y полуразмер файл.jpg     снимок рядом с раскраской, для проверки глазами
Файл: длина заголовка, JSON (v, n, сумма порядка домов, палитры), потоки по байту на дом: крыша (старший бит — девятый бит номера стен), стены, источник.
Источник: младшие 4 бита — крыша, старшие — стены; 0 неизвестно, 1 правило по типу (догадка), 2 снимок Esri или фото.
Цвета стен, увиденные на фото, — в districts/<район>/walls.json.
Порядок домов — как в map.gzbin. Он меняется при пересборке карты: после build_all.py запускать заново."""
import sys,os,json,gzip,struct,zlib,time,glob
import numpy as np,cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import zoneinfo as zi
RULE,PHOTO,NCOL,NGREEN,WALLS=1,2,26,4,511   # на зелёные крыши свои цвета: их мало, общая палитра их бы потеряла
OUT='web/public/looks.gzbin'
# палитры «по типу»: догадка, а не замер. Номер 0 в обеих палитрах — белый, «вида нет»
ROOF={'flat':['#8d8b87','#9a9790','#807f7d'],'home':['#8a7468','#8b8a88','#7d6257','#97918a'],'metal':['#9ba0a3','#8b9094']}
WALL={'home':['#cfc3ae','#d8d2c6','#b99d84','#c4b8a6'],'panel':['#c3bdb1','#cbc4b4','#b8b4ac'],'new':['#cfc8bb','#bfae98','#d3d0c9','#a98d78'],'public':['#d2c7b1','#cdbf9f','#d0cdc6'],'office':['#a9aeb1','#bdbdb9','#979da2'],'shed':['#a8a7a3','#b5b1a8']}
rgb=lambda c:[int(c[k:k+2],16) for k in(1,3,5)]
pick=lambda L,i,salt:L[zlib.crc32((salt+i).encode())%len(L)]
def houses():
    """id, тип, высота, этажи в порядке карты; сумма, по которой карта узнаёт тот же порядок"""
    raw=gzip.open('web/public/map.gzbin').read();hl,=struct.unpack_from('<I',raw);H=json.loads(raw[4:4+hl]);db=json.loads(gzip.open('web/public/db.gzbin').read())
    def un(k):o,n=H['o'][k];a=np.frombuffer(raw,np.uint8,2*n,4+hl+o).astype(np.uint32);return a[:n]|a[n:]<<8
    S={k:un(k) for k in('ik','i0','i1','i2','k','h','lv')};n=len(S['ik']);N=np.arange(n,dtype=np.uint32);s=np.uint32(0)
    for m,k in enumerate(('ik','i0','i1','i2')):s=s+np.sum((N*np.uint32(2654435761)+np.uint32(m*2+1))*S[k],dtype=np.uint32)   # по модулю 2^32
    v=S['i2'].astype(np.int64)*2**32+S['i1'].astype(np.int64)*65536+S['i0'];pre={0:'w',1:'r',4:'p'};m0=H['n']
    ids=[db['ex'][q-m0][0] if t==3 else 'm%012x'%u if t==2 else pre[t]+str(u) for q,(t,u) in enumerate(zip(S['ik'].tolist(),v.tolist()))]
    return ids,[db['kinds'][k] for k in S['k']],S['h']/10,S['lv'],int(s),db['par']
def rule(i,kind,h,lv):
    if kind=='Частный дом' or kind=='Здание' and h<8:return pick(ROOF['home'],i,'r'),pick(WALL['home'],i,'w')
    if kind in('Производство','Склад','Гаражи','Навес','Служебное','Стройка'):return pick(ROOF['metal'],i,'r'),pick(WALL['shed'],i,'w')
    if kind in('Жилой дом','Общежитие'):return pick(ROOF['flat'],i,'r'),pick(WALL['panel' if (lv or h/3)<=9.5 else 'new'],i,'w')
    if kind in('Торговля','Коммерция','Офисы','Гостиница','Транспорт'):return pick(ROOF['metal'],i,'r'),pick(WALL['office'],i,'w')
    if kind=='Здание':return pick(ROOF['flat'],i,'r'),pick(WALL['panel'],i,'w')
    return pick(ROOF['flat'],i,'r'),pick(WALL['public'],i,'w')
def roofs(id):
    """id дома → цвет крыши со снимка листа (sRGB); только дома, где осталось достаточно чистых точек"""
    import zone_sat as S;from zone_trees import haze;from shapely.geometry import Polygon
    z=zi.Zone(id);g,path=S.photo(z);N=g.get('z',19);I=cv2.imread(path);D=haze(I);R={};seen=0
    px=lambda p:((S.tile(*p,N)[0]-g['x0'])*256,(S.tile(*p,N)[1]-g['y0'])*256)
    for i,C,_ in zi.buildings(z.box,60):
        P=Polygon(C[0],C[1:]).buffer(0);Q=P.buffer(-1.2)
        if Q.area<12:Q=P.buffer(-.5)
        if Q.is_empty or Q.area<6:continue
        seen+=1;L=[np.array([px(p) for p in q.exterior.coords]) for q in(Q.geoms if hasattr(Q,'geoms') else [Q])];a=np.floor(np.min(np.vstack(L),0)).astype(int);b=np.ceil(np.max(np.vstack(L),0)).astype(int)+1
        if (a<0).any() or b[0]>I.shape[1] or b[1]>I.shape[0]:continue
        m=np.zeros((b-a)[::-1],np.uint8);cv2.fillPoly(m,[np.int32(np.round(l-a)) for l in L],1);q=I[a[1]:b[1],a[0]:b[0]][m>0].astype(np.float32)
        q=np.clip((q-D)*255/(255-D),0,255);v=q.mean(1);B,G,Rr=q.T;ok=((2*G-Rr-B)/(B+G+Rr+1)<.07)&(v>38)&(v<248)   # листва, тень, пересвет
        if ok.sum()<max(40,.35*len(q)):
            # зелёная краска: ровная и с синевой, у листвы красного не меньше, чем синего, и яркость пёстрая
            w=(v>38)&(v<248)&(2*G-Rr-B>.07*(B+G+Rr+1))&(B>Rr*1.12)
            if w.sum()<max(40,.6*len(q)) or v[w].std()>.24*v[w].mean():continue
            ok=w
        q=q[ok];v=v[ok];q=q[v>=np.percentile(v,35)];R[i]=np.median(q,0)[::-1]   # освещённая часть крыши
    print(id,'домов',seen,'цвет крыши найден у',len(R));return R
def palette(X,n):
    """близкие цвета сводятся к палитре в Lab; насыщенность приглушена, яркость поднята до дневной"""
    L=cv2.cvtColor(np.float32(X)[None]/255,cv2.COLOR_RGB2LAB)[0];L[:,1:]*=.85;L[:,0]=np.clip(L[:,0]*1.04+3,30,88);cv2.setRNGSeed(1)
    _,k,c=cv2.kmeans(L,n,None,(3,60,.05),4,cv2.KMEANS_PP_CENTERS);c=np.clip(cv2.cvtColor(c[None],cv2.COLOR_LAB2RGB)[0],0,1)
    return ['#%02x%02x%02x'%tuple(int(round(v*255)) for v in q) for q in c],k[:,0]
def main(sheets):
    t=time.time();ids,kinds,h,lv,s,par=houses();R={}
    from multiprocessing import Pool   # листы независимы; снимок листа велик, поэтому не больше четырёх сразу
    with Pool(min(4,len(sheets)),maxtasksperchild=4) as P:
        for q in P.imap(roofs,sheets,1):R.update(q)
    green=lambda c:2*c[1]-c[0]-c[2]>.07*sum(c)
    K=[k for k in R if not green(R[k])];Q=[k for k in R if green(R[k])];cols,no=palette([R[k] for k in K],NCOL)
    if len(Q)>=50:c,n=palette([R[k] for k in Q],NGREEN);cols=cols+c;no=np.concatenate([no,n+NCOL]);K+=Q
    print('зелёных крыш',len(Q));rp=['#ffffff',*cols];rp+=[c for L in ROOF.values() for c in L];wp=['#ffffff',*(c for L in WALL.values() for c in L)];base=len(wp);seen={k:1+int(v) for k,v in zip(K,no)}
    M=measured();S=accents();assert not set(S)&set(wp),'у цвета с accent не должно быть пары в WALL'
    for c in sorted(set(M.values())):wp+=[c,*S.get(c,[])] if c not in wp else []   # второй цвет — сразу за первым
    assert len(rp)<=40,'палитра крыш больше, чем в web/src/looks.js'
    A=np.zeros((3,len(ids)),np.uint16);own=len(wp)
    for q,i in enumerate(ids):r,w=rule(i,kinds[q],h[q],lv[q]);p=seen.get(i);A[:,q]=p or rp.index(r),wp.index(w),(PHOTO if p else RULE)|RULE<<4
    at={i:q for q,i in enumerate(ids)}
    for i,c in M.items():
        if i in at:q=at[i];A[1,q]=wp.index(c);A[2,q]=A[2,q]&15|PHOTO<<4
        else:print('walls.json: нет дома',i)
    for a,b in par:   # часть здания без своего замера — как главный дом
        A[1:,a]=A[1:,b]
        if ids[a] not in seen:A[0,a]=A[0,b]
        else:A[2,a]=PHOTO|RULE<<4
    O={}   # сооружения без дома в базе: свои строки палитры стен, [верх, стены]; второй цвет — сразу за стенами
    for i,o in objects().items():
        if 'like' in o:q=at[o['like']];w=[wp[A[1,q]],*S.get(wp[A[1,q]],[])];r=rp[A[0,q]]
        else:w=[o['wall'],*([o['accent']] if 'accent' in o else [])];r=o.get('roof',o['wall'])
        O[i]=[len(wp),len(wp)+(r!=w[0])];wp+=w if r==w[0] else [r,*w]   # крыша цвета стен второго места не занимает
    # краски сооружений — сразу после палитры по типу: номер их верха занимает 7 бит, старший бит отдан номеру стен
    new=len(wp)-own;at_=lambda k:k if k<base else k+new if k<own else k-own+base;wp=wp[:base]+wp[own:]+wp[base:own]
    A[1]=np.array([at_(k) for k in range(len(wp))],np.uint16)[A[1]];O={i:[at_(k) for k in q] for i,q in O.items()}
    assert len(wp)<=WALLS and base+new<=128,'палитра стен больше, чем в web/src/looks.js'
    A[0]|=(A[1]>>8)<<7;A=A.astype(np.uint8)
    H=json.dumps(dict(v=1,n=len(ids),sum=s,roof=rp,wall=wp,objects=O)).encode();o=gzip.compress(struct.pack('<I',len(H))+H+A.tobytes(),9,mtime=0);open(OUT,'wb').write(o)
    print(f"домов {len(ids)}, крыш со снимка {int((A[2]&15==PHOTO).sum())}, {len(o)/1e6:.2f} МБ, {time.time()-t:.0f} с")
def accents():return {c:[v['accent']] for f in sorted(glob.glob('districts/*/walls.json')) for c,v in json.load(open(f)).items() if v.get('accent')}   # материал ACCENT в модели
def objects():
    """districts/<район>/objects.json: {id модели без своего дома: {wall, roof, accent, source} или {like: id дома, source}}"""
    return {i:o for f in sorted(glob.glob('districts/*/objects.json')) for i,o in json.load(open(f)).items()}
def measured():
    """districts/<район>/walls.json: цвет стен, увиденный на фото, {цвет: {source, ids}} → id дома: цвет"""
    return {i:c for f in sorted(glob.glob('districts/*/walls.json')) for c,v in json.load(open(f)).items() for i in v['ids']}
def read():
    raw=gzip.open(OUT).read();n,=struct.unpack_from('<I',raw);H=json.loads(raw[4:4+n]);A=np.frombuffer(raw,np.uint8,offset=4+n).reshape(3,-1).astype(np.uint16);A[1]|=(A[0]>>7)<<8;A[0]&=127;return H,A
def view(id,x,y,r,out):
    from zone_view import crop
    x,y,r=map(float,(x,y,r));H,A=read();at={k:q for q,k in enumerate(houses()[0])};crop(id,x,y,r,out);a=cv2.imread(out);b=np.full_like(a,236);k=500/r
    for i,C,_ in zi.buildings((x-r,y-r,x+r,y+r),60):
        if i in at:cv2.fillPoly(b,[np.int32([[(u-x+r)*k,(y+r-v)*k] for u,v in c]) for c in C],rgb(H['roof'][A[0,at[i]]])[::-1],cv2.LINE_AA);A[2,at[i]]&15!=PHOTO and cv2.polylines(b,[np.int32([[(u-x+r)*k,(y+r-v)*k] for u,v in C[0]])],True,(200,60,255),2)
    cv2.imwrite(out,np.hstack([a,b]));print(out,'розовый контур — догадка по типу')
if __name__=='__main__':
    A=sys.argv[1:]
    if A[:1]==['view']:view(*A[1:])
    else:main(list(json.load(open('districts/sheets.json'))) if A==['all'] or not A else A)
