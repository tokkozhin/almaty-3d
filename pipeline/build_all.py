"""Вся карта одним набором: слои земли, здания, деревья, дороги -> web/public/map.gzbin; свойства, места, граф -> web/public/db.gzbin"""
import boot
from common import *;import pickle,shapely,time,gzip,os,struct,collections,sys,multiprocessing as mp;from terrain import Land,TILE;from shapely.strtree import STRtree
T0=time.time();log=lambda *a:print(f'{time.time()-T0:5.1f}s',*a,flush=True);SC=10
L_=dict(green=1,parking=2,paths=3,pitches=4,water=5,streets=6,roads=7,snow=8,rock=9,rail=10)
def P_(g):
    if g is None or g.is_empty:return[]
    return[p for p in(g.geoms if hasattr(g,'geoms') else[g]) if p.geom_type=='Polygon']
TOL={1:1.2,2:.4,3:.3,4:.4,5:.4,6:.12,7:.1,8:2,9:6,10:.2};MN={1:12,2:8,3:3,4:6,5:3,6:2,7:1,8:30,9:300,10:2}
def tile(k):
    """слои одного участка без взаимных наложений; дороги важнее всего остального"""
    x,y=k;bx=box(x,y,x+TILE,y+TILE);z=bx.intersection(ZN)
    if z.is_empty:return k,{}
    def u(n):
        g=GEO[n]
        if g is None:return Polygon()
        i=g[1].query(z,predicate='intersects');q=shapely.union_all(shapely.intersection(g[0][i],bx)) if len(i) else Polygon();return q.intersection(z) if not bx.within(ZN) else q
    R1=u('roads');R2=u('streets').difference(R1);top=shapely.union_all([R1,R2]);RL=u('rail').difference(top);WA=u('water').difference(shapely.union_all([R1,RL]));hard=shapely.union_all([top,WA,RL]);PT=u('pitches').difference(hard);PK=u('parking').difference(shapely.union_all([hard,PT]));WK=u('paths').difference(hard);SN=u('snow').difference(hard);GR=u('green').difference(shapely.union_all([hard,PT,PK,SN]));RK=u('rock').difference(shapely.union_all([hard,SN,GR]));o={}
    for i,g in((1,GR),(2,PK),(3,WK),(4,PT),(5,WA),(6,R2),(7,R1),(8,SN),(9,RK),(10,RL)):
        q=[]
        for p in P_(g):
            if p.area<MN[i]:continue
            for s in P_(p.simplify(TOL[i])):
                s=shapely.geometry.polygon.orient(s if s.is_valid else s.buffer(0)) if s.is_valid else None
                if s is None or s.area<MN[i]:continue
                q.append([np.round((np.array(r.coords)[:-1,:2]-[x+TILE/2,y+TILE/2])*SC).astype(int) for r in[s.exterior,*[h for h in s.interiors if Polygon(h).area>MN[i]/2]]])
        if q:o[i]=q
    return k,o
def split(B,O):
    """дома, у которых в OSM описаны части со своей высотой: башня и подиум становятся отдельными объёмами одного здания"""
    def ht(t):
        for k,f in(('height',lambda v:v),('building:levels',lambda v:v*3+(2.5 if v>=12 else 1.2 if v>2 else .6))):
            try:v=float(str(t[k]).replace('m','').replace(',','.').split(';')[0]);return f(v) if 0<v<400 else None
            except(KeyError,ValueError,IndexError):pass
    tr=STRtree(B['P']);par=collections.defaultdict(list);kids={}
    for i,t,p in O['way']:
        if 'building:part' not in t or len(p)<4 or p[0][0]!=p[-1][0] or t['building:part']=='roof':continue
        g=Polygon([loc(b,a) for _,a,b in p]);h=ht(t)
        if not g.is_valid:g=g.buffer(0)
        if h is None or g.area<4:continue
        for j in tr.query(g,predicate='intersects'):
            if B['P'][j].intersection(g).area>.6*g.area:par[j].append((h,i,t,g));break
    for j,v in par.items():
        own=B['P'][j];cov=shapely.union_all([a[3] for a in v]).area/own.area
        if cov<.12 or B['id'][j]=='w207798752' or len(v)<2 and cov>.9:continue
        v.sort(key=lambda a:-a[0]);done=Polygon();vol=[]
        for h,i,t,g in v:
            for q in P_(g.difference(done.buffer(.02,join_style=2))):
                if q.area>11:vol.append((h,i,t,q))
            done=done.union(g)
        if cov<.92:   # непокрытый остаток — подиум: ниже самой низкой части
            low=min(a[0] for a in v);rest=min(low,B['H'][j]) if cov>.5 or B['H'][j]>=.8*v[0][0] else B['H'][j];rest=min(rest,12) if cov<.6 and B['fl'][j]==0 and rest>12 else rest
            for q in P_(own.difference(done.buffer(.05,join_style=2))):
                if q.area>25:vol.append((rest,0,{},q))
        if not vol:continue
        big_=max(a[3].area for a in vol);k=max(range(len(vol)),key=lambda a:(vol[a][3].area>=max(25,.08*big_),vol[a][0],vol[a][3].area));B['P'][j]=vol[k][3];B['H'][j]=vol[k][0];B['Q'][j]=max(1,B['Q'][j]) if B['Q'][j]!=4 else 1;B['S'][j]=f'OSM, высоты частей здания: до {vol[k][0]:g} м'
        for a,(h,i,t,q) in enumerate(vol):
            if a==k:continue
            n=len(B['P']);kids[n]=j;B['P'].append(q);B['H']=np.append(B['H'],h);B['Q']=np.append(B['Q'],1);B['S'].append('OSM, часть здания');B['id'].append(f"p{len(kids)}");B['ms']=np.append(B['ms'],False);B['T'].append({'building':B['T'][j].get('building','yes')});B['name'].append(None);B['cl'].append(B['cl'][j]);B['fl']=np.append(B['fl'],0)
    log('зданий с частями',len(set(kids.values())),'частей',len(kids));return kids
def main():
    global GEO,ZN
    G=Land();ZN=G.zone;shapely.prepare(ZN);O=pickle.load(open('data/all/osm.pkl','rb'));log('загружено');tr=lambda g:shapely.transform(g,lambda c:np.c_[(c[:,0]-LON0)*KX,(c[:,1]-LAT0)*KY]);LL=lambda p:np.array([loc(b,a) for _,a,b in p]);acc=collections.defaultdict(list)
    def kind(t):
        n,l,le,a=t.get('natural'),t.get('landuse'),t.get('leisure'),t.get('amenity')
        if n=='water' or le=='swimming_pool' or l=='reservoir' or t.get('waterway')=='riverbank':return'water'
        if n in('wood',) or l in('forest','orchard'):return'wood'
        if l in('grass','meadow','cemetery','flowerbed','village_green','recreation_ground') or n in('grassland','scrub') or le in('park','garden','golf_course','nature_reserve_'):return'green'
        if le in('pitch','track','ice_rink'):return'pitches'
        if a=='parking' and t.get('parking') not in('underground','multi-storey'):return'parking'
        if n=='glacier':return'snow'
        if n in('scree','bare_rock'):return'rock'
        if t.get('highway') in('pedestrian','footway') and t.get('area')=='yes':return'paths'
        if t.get('aeroway')=='apron':return'parking'
        if t.get('aeroway') in('runway','taxiway'):return'streets'
        return None
    isl=[];wood=[]
    for s,i,t,g in O['area']:
        if t.get('building') or t.get('boundary'):continue
        k=kind(t)
        if t.get('area:highway')=='traffic_island':isl.append(tr(g));continue
        if not k:continue
        g=tr(g)
        if not g.is_valid:g=g.buffer(0)
        if not ZN.intersects(g):continue
        if k=='wood':wood.append(g);k='green'
        acc[k].append(g)
    W=json.load(open('data/big/w.json'));MJ=('motorway','trunk','primary','secondary','tertiary','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link');WD=dict(motorway=14,trunk=13,primary=11,secondary=9,tertiary=7,unclassified=5.5,residential=5,living_street=4.5,service=4,track=3,motorway_link=6,trunk_link=6,primary_link=5.5,secondary_link=5.5,tertiary_link=5)
    # типовые ширины берём из замеров центра для того же класса и того же движения
    med=collections.defaultdict(list)
    for i,t,p in O['way']:
        w=W.get(str(i))
        if w and w['s'] in('замер участка','замер улицы') and 'highway' in t:med[t['highway'],t.get('oneway')=='yes'].append(w['w'])
    med={k:float(np.median(v)) for k,v in med.items() if len(v)>14};log('типовые ширины',{k[0]+('→' if k[1] else ''):round(v,1) for k,v in med.items()});lines=[];air=[];Wl={'river':7,'canal':4,'stream':2.2,'drain':1.6,'ditch':1.4};lk=collections.Counter()
    for i,t,p in O['way']:
        k=t.get('highway');ae=t.get('aerialway');tun=t.get('tunnel') in('yes','building_passage','culvert')
        if len(p)<2 or not(k or ae or 'waterway' in t or 'railway' in t or 'piste:type' in t or 'aeroway' in t):continue
        c=LL(p);l=LineString(c)
        if not ZN.intersects(l):continue
        nm=t.get('name:ru') or t.get('name','')
        if ae in('gondola','cable_car','chair_lift','mixed_lift','drag_lift','t-bar','platter','magic_carpet','j-bar','rope_tow'):
            if ZN.contains(l):air.append((ae,nm,c))
        elif t.get('waterway') in Wl and not tun and not k:w=t.get('width','');acc['water'].append(l.buffer((float(w) if w.replace('.','',1).isdigit() and float(w)<40 else Wl[t['waterway']])/2,quad_segs=2))
        elif t.get('railway') in('rail','light_rail','narrow_gauge','tram') and not tun:acc['rail'].append(l.buffer(1.5,cap_style=2,quad_segs=2))
        elif t.get('aeroway')=='runway' and c[0].tolist()!=c[-1].tolist():acc['streets'].append(l.buffer(float(t.get('width','45').split()[0])/2,cap_style=2))
        elif t.get('aeroway')=='taxiway' and c[0].tolist()!=c[-1].tolist():acc['streets'].append(l.buffer(10,cap_style=2,quad_segs=3))
        elif t.get('piste:type')=='downhill' and not k:acc['snow'].append(Polygon(c).buffer(0) if len(c)>4 and (c[0]==c[-1]).all() else l.buffer(14))
        elif k in WD and not tun:
            if t.get('area')=='yes':continue
            ow=t.get('oneway')=='yes';mj=k in MJ;La=str(t.get('lanes',''));La=int(La) if La.isdigit() and 0<int(La)<13 else 0;w=W.get(str(i));tw=str(t.get('width',''))
            if w and w['s']!='типовая':w,s=w['w'],w['s']
            elif tw.replace('.','',1).isdigit() and 2<float(tw)<40:w,s=float(tw),'тег OSM'
            elif La and mj:w,s=La*3.5+1,'полосы x норма'
            else:w,s=(w['w'] if w else med.get((k,ow),WD[k]*(.7 if ow and mj else 1))),'типовая'
            acc['roads' if mj else 'streets'].append(l.buffer(w/2,quad_segs=3 if mj else 2));lines.append((l,w,s,nm,La,mj,ow));lk[s]+=l.length/1000
        elif k in('footway','path','cycleway','steps','pedestrian','bridleway') and not tun and t.get('footway')!='crossing' and t.get('area')!='yes':acc['paths'].append(l.buffer(1.5 if k=='pedestrian' else 1.1 if k!='path' else .7,cap_style=2,quad_segs=1))
    if isl:
        IT=STRtree(isl);R=acc['roads']
        for n,g in enumerate(R):
            q=IT.query(g,predicate='intersects')
            if len(q):R[n]=g.difference(shapely.union_all([isl[j] for j in q]))
    log('ширина дорог, км',{k:round(v) for k,v in lk.items()},'канаток',len(air));GEO=collections.defaultdict(lambda:None)
    for k,v in acc.items():v=np.array(v,object);GEO[k]=(v,STRtree(v))
    GEO=dict(GEO);[GEO.setdefault(k,None) for k in L_];x0,y0,x1,y1=ZN.bounds;fl=lambda v,o:o+np.floor((v-o)/TILE)*TILE;KS=[(float(x),float(y)) for x in np.arange(fl(x0,G.X0),x1,TILE) for y in np.arange(fl(y0,G.Y0),y1,TILE) if ZN.intersects(box(x,y,x+TILE,y+TILE))]
    with mp.get_context('fork').Pool(8) as pool:TL=dict(pool.imap_unordered(tile,KS,chunksize=2))
    log('участков',len(KS))
    # --- здания: дубли и наложения
    B=pickle.load(open('data/all/bld.pkl','rb'));PAR=split(B,O);P=np.array(B['P'],object);H=np.array(B['H']);A=shapely.area(P);n=len(P);drop=np.zeros(n,bool);t_=STRtree(P);a,b=t_.query(P,predicate='intersects');m=a<b;a,b=a[m],b[m];I=shapely.area(shapely.intersection(P[a],P[b]));m=I>1.5
    for i,j,q in zip(a[m],b[m],I[m]):
        if drop[i] or drop[j]:continue
        s,l=(i,j) if A[i]<A[j] else(j,i)
        if q>.8*A[s]:
            if H[s]<=H[l]+1.5:drop[s]=True
        else:
            lo,hi=(i,j) if H[i]<H[j] else(j,i);g=P[lo].difference(P[hi].buffer(.03,join_style=2));g=max(g.geoms,key=lambda v:v.area) if hasattr(g,'geoms') and len(g.geoms) else g
            if g.geom_type!='Polygon' or g.area<.35*A[lo]:drop[lo]=True
            else:P[lo]=g
    rt=GEO['roads'];ci=np.where(B['ms']&~drop)[0];q=rt[1].query(P[ci],predicate='intersects');ov=collections.Counter()
    for u,v in zip(ci[q[0]],q[1]):ov[u]+=P[u].intersection(rt[0][v]).area
    for u,v in ov.items():
        if v>.2*A[u]:drop[u]=True
    P=shapely.simplify(P,.25);ok=~drop&(shapely.get_type_id(P)==3)&shapely.is_valid(P)&(shapely.area(P)>10);c=shapely.get_coordinates(shapely.centroid(P));tk=[(float(fl(x,G.X0)),float(fl(y,G.Y0))) for x,y in c];bt=collections.defaultdict(list)
    for i in np.where(ok)[0]:bt[tk[i]].append(i)
    big=(A>=300)|(H>=11);log('зданий',ok.sum(),'дублей и ошибок',(~ok).sum(),'крупных',(big&ok).sum())
    # --- деревья
    rng=np.random.default_rng(4);tt=STRtree(P[ok]);bad=[GEO['roads'],GEO['streets'],GEO['water']];TR=[]
    N=np.array([loc(la,lo) for _,t,lo,la in O['node'] if t.get('natural')=='tree']).reshape(-1,2);TR.append(np.c_[N,rng.uniform(6,10,len(N))])
    for i,t,p in O['way']:
        if t.get('natural')=='tree_row' and len(p)>1:l=LineString(LL(p));q=shapely.get_coordinates(shapely.line_interpolate_point(l,np.arange(0,l.length,7)));TR.append(np.c_[q,rng.uniform(7,11,len(q))])
    own=sum(map(len,TR));wa=np.array([w.area for w in wood]);sl=lambda x,y:np.hypot(G.H(x+60,y)-G.H(x-60,y),G.H(x,y+60)-G.H(x,y-60))/120
    for w,a_ in zip(wood,wa):
        x,y=w.centroid.coords[0];city=G.city.contains(Point(x,y)) and a_<4e5;d=1/220 if city else 1/3600;b_=w.bounds;k=int((b_[2]-b_[0])*(b_[3]-b_[1])*d);Q=rng.uniform(b_[:2],b_[2:],(k,2));Q=Q[shapely.contains_xy(w,*Q.T)] if k else Q;TR.append(np.c_[Q,rng.uniform(7,12,len(Q)) if city else rng.uniform(9,17,len(Q))])
    T=np.vstack(TR);T=T[shapely.contains_xy(ZN,T[:,0],T[:,1])];pt=shapely.points(T[:,:2]);kill=np.zeros(len(T),bool);kill[tt.query(pt,predicate='intersects')[0]]=True
    for b_ in bad:q=b_[1].query(pt[own:] if 0 else pt,predicate='intersects')[0];kill[q]=True
    T=T[~kill];_,u=np.unique(np.floor(T[:,:2]/3.5)@[1,1e6],return_index=True);T=T[u];tt_=collections.defaultdict(list)
    for v in T:tt_[(float(fl(v[0],G.X0)),float(fl(v[1],G.Y0)))].append(v)
    log('деревьев',len(T),'из них отдельных в OSM',own)
    # --- запись потоками: младшие и старшие байты отдельно, так файл сжимается заметно лучше
    CX=[];CY=[];RN=[];cn=rn=0;hdr=[];ORD=[];TX=[]
    def put(rings,ox=0,oy=0):
        nonlocal cn
        for r in rings:CX.append(np.diff(r[:,0],prepend=put.x));CY.append(np.diff(r[:,1],prepend=put.y));put.x,put.y=r[-1];cn+=len(r)
    mort=lambda x,y:sum(((int(x)>>i&1)<<(2*i))|((int(y)>>i&1)<<(2*i+1)) for i in range(11))
    for k in KS:
        put.x=put.y=0;h=dict(x=k[0]+TILE/2,y=k[1]+TILE/2,c=cn,r=rn,L=[],b=[len(ORD),0,0])
        for i,pl in sorted(TL[k].items()):
            for rs in pl:RN+= [len(rs)]+[len(r) for r in rs];rn+=1+len(rs);put(rs)
            h['L'].append([i,len(pl)])
        q=sorted(bt.get(k,[]),key=lambda i:(not big[i],mort(c[i][0]-k[0],c[i][1]-k[1])));h['b'][1]=len(q);h['b'][2]=int(sum(big[i] for i in q));ORD+=q
        for i in q:p=shapely.geometry.polygon.orient(P[i]);rs=[np.round((np.array(r.coords)[:-1,:2]-[h['x'],h['y']])*SC).astype(int) for r in[p.exterior,*p.interiors]];RN+=[len(rs)]+[len(r) for r in rs];rn+=1+len(rs);put(rs)
        a_=np.array(tt_.get(k,[])).reshape(-1,3);a_=a_[np.lexsort((a_[:,1],np.floor(a_[:,0]/80)))] if len(a_) else a_;TX.append(np.c_[np.round(a_[:,:2],1),np.round(a_[:,2])]);hdr.append(h)
    CX=np.concatenate(CX);CY=np.concatenate(CY);np.save('data/all/trees.npy',np.vstack(TX));nm={};rd=[];buf=[];src=['замер участка','замер улицы','полосы x норма','типовая','тег OSM']
    for l,w,s,nn_,La,mj,ow in lines:
        l=l.intersection(ZN)
        for g in(l.geoms if hasattr(l,'geoms') else[l]):
            if g.geom_type=='LineString' and g.length>3:q=np.round(np.array(g.simplify(1).coords)[:,:2]).astype(int);rd+=[nm.setdefault(nn_,len(nm)),round(w*10),src.index(s)|int(ow)<<3|La<<4,len(q)];buf.append(q)
    RP=np.vstack(buf);out=bytearray();o={}
    def w16(k,v):
        v=np.asarray(v);assert v.min()>-65536 and v.max()<65536,k;v=(v.astype(np.int64)&65535).astype('<u2');o[k]=[len(out),len(v)];out.extend((v&255).astype('u1').tobytes());out.extend((v>>8).astype('u1').tobytes())
    n=len(ORD);w16('cx',CX);w16('cy',CY);w16('rn',RN);w16('rd',rd);w16('rx',np.diff(RP[:,0],prepend=0));w16('ry',np.diff(RP[:,1],prepend=0))
    # --- свойства зданий: столбцы
    KN=dict(apartments='Жилой дом',residential='Жилой дом',dormitory='Общежитие',house='Частный дом',detached='Частный дом',semidetached_house='Частный дом',terrace='Частный дом',retail='Торговля',supermarket='Торговля',kiosk='Торговля',commercial='Коммерция',office='Офисы',hotel='Гостиница',school='Школа',kindergarten='Детский сад',university='Вуз',college='Колледж',hospital='Медицина',clinic='Медицина',industrial='Производство',warehouse='Склад',garages='Гаражи',garage='Гаражи',carport='Гаражи',construction='Стройка',roof='Навес',church='Храм',cathedral='Храм',mosque='Мечеть',public='Общественное',civic='Общественное',government='Общественное',sports_centre='Спорт',stadium='Спорт',train_station='Транспорт',service='Служебное',shed='Служебное');sid={'':0};S=lambda v:sid.setdefault(v,len(sid)) if v else 0;kid={'Здание':0};RUS={}
    for i,t,p in O['way']:
        if t.get('highway') and t.get('name') and t.get('name:ru'):RUS.setdefault(t['name'].strip().lower(),t['name:ru'])
    ru=lambda v:RUS.get((v or '').strip().lower(),v);ids=[B['id'][i] for i in ORD];ex=[]
    def kindof(t,cl):return KN.get(t.get('building') if t.get('building')!='yes' else None) or ('Торговля' if t.get('shop') else {'school':'Школа','kindergarten':'Детский сад','hospital':'Медицина','clinic':'Медицина','university':'Вуз','place_of_worship':'Мечеть' if t.get('religion')=='muslim' else 'Храм'}.get(t.get('amenity')) or('Гостиница' if t.get('tourism')=='hotel' else 'Офисы' if t.get('office') else KN.get(cl,'Здание')))
    k_,n_,s_,a__,l_,q_,m_=[],[],[],[],[],[],{}
    for j,i in enumerate(ORD):
        t=B['T'][i];k_.append(kid.setdefault(kindof(t,B['cl'][i]),len(kid)));n_.append(S(t.get('name:ru') or t.get('name') or B['name'][i]));s_.append(S(ru(t.get('addr:street'))));a__.append(S(t.get('addr:housenumber')));l_.append(int(B['fl'][i]));q_.append(int(B['Q'][i]));z=B['S'][i]
        if z and not z.startswith(('OSM высота','OSM этажность')) or ';' in z:m_[j]=z
        elif z.startswith('OSM высота'):m_[j]=1
    if 'w207798752' in ids:j=ids.index('w207798752');n_[j]=S('MEGA Alma-Ata');H[ORD[j]]=23.4;q_[j]=3
    F=json.load(open('data/big/lmfoot.json'))
    for i,nm_,x,y,h,ar in(('w292274862','Колоннада парка Первого Президента',-428,-884,17.2,Polygon(F['w292274862']).area),('kok-tobe','Телебашня Кок-Тобе',6842,3012,371.5,1600)):
        if i not in ids:ex.append([i,x,y,round(ar)]);ids.append(i);ORD.append(None);k_.append(kid.setdefault('Достопримечательность',len(kid)));n_.append(S(nm_));s_.append(0);a__.append(0);l_.append(0);q_.append(3);H=np.append(H,h);ORD[-1]=len(H)-1
    lm={}
    AR=json.load(open('web/public/detail/index.json'))['items'];st=STRtree(P[[i for i in ORD if i<len(P)]])
    for it in AR:
        f=F.get(it['id']);f=Polygon(f).buffer(0) if f else Point(it['x'],it['y']).buffer(24) if it['id']=='kok-tobe' else P[ORD[ids.index(it['id'])]] if it['id'] in ids and ORD[ids.index(it['id'])]<len(P) else None
        if it['id']=='w1458250144':f=f.union(Polygon([(2990,1950),(3012,1971),(3056,2014),(3074,2000),(3049,1931),(3027,1911)]))
        lm[it['id']]=[int(j) for j in st.query(f) if P[ORD[j]].intersection(f).area>.4*P[ORD[j]].area] if f is not None else []
    miss=[B['id'][j] for j in set(PAR.values()) if B['id'][j] not in ids];print('потеряны главные части:',miss);assert len(miss)<4
    log('заменяются моделями',{k:len(v) for k,v in lm.items()});uc=set();num=[]
    for i in ids:
        num.append((0,int(i[1:])) if i[0]=='w' and i[1:].isdigit() else(1,int(i[1:])) if i[0]=='r' else(2,int(i[1:13],16)) if i[0]=='m' else(4,int(i[1:])) if i[0]=='p' else(3,0));assert num[-1] not in uc or num[-1][0]==3 or not uc.add(num[-1]),i;uc.add(num[-1])
    w16('ik',[a[0] for a in num]);w16('i0',[a[1]&65535 for a in num]);w16('i1',[a[1]>>16&65535 for a in num]);w16('i2',[a[1]>>32 for a in num]);w16('h',[int(round(H[i]*10)) for i in ORD]);w16('lv',l_);w16('q',q_);w16('k',k_);w16('n0',[v&65535 for v in n_]);w16('n1',[v>>16 for v in n_]);w16('s',s_);w16('a0',[v&65535 for v in a__]);w16('a1',[v>>16 for v in a__])
    hj=json.dumps(dict(sc=SC,tile=TILE,n=n,tiles=hdr,o=o,names=list(nm),air=[[k,m,np.round(c,1).tolist()] for k,m,c in air]),ensure_ascii=False,separators=(',',':')).encode();hj+=b' '*(-len(hj)%4);g=gzip.compress(struct.pack('<I',len(hj))+hj+bytes(out),9);open('web/public/map.gzbin','wb').write(g);log('map МБ',round(len(g)/1e6,2),{k:round(len(gzip.compress(bytes(out[v[0]:v[0]+2*v[1]]),6))/1e6,2) for k,v in o.items() if v[1]>90000})
    # --- места и адреса
    PT=dict(cafe='Кафе',restaurant='Ресторан',fast_food='Фастфуд',bank='Банк',school='Школа',pharmacy='Аптека',kindergarten='Детский сад',doctors='Врачи',clinic='Клиника',hospital='Больница',fuel='АЗС',bar='Бар',post_office='Почта',supermarket='Супермаркет',convenience='Магазин',mall='Торговый центр',hotel='Гостиница',university='Вуз',college='Колледж',bus_stop='Остановка',cinema='Кинотеатр',theatre='Театр',park='Парк',stadium='Стадион',place_of_worship='Храм',charging_station='Зарядка',museum='Музей',attraction='Достопримечательность',fitness_centre='Фитнес',sports_centre='Спорт',suburb='Район',neighbourhood='Микрорайон',quarter='Квартал',peak='Вершина',saddle='Перевал',cave_entrance='Пещера',spring='Родник',viewpoint='Смотровая',alpine_hut='Приют',guest_house='Гостевой дом',hostel='Хостел',village='Посёлок',hamlet='Посёлок',locality='Местность',water='Озеро',resort='Курорт',chalet='Шале',picnic_site='Пикник',station='Станция',aerodrome='Аэропорт',marketplace='Рынок',library='Библиотека',monument='Памятник',memorial='Памятник')
    poi=[];seen=set();hs=set(zip(s_,a__))
    def addp(t,x,y):
        n=t.get('name:ru') or t.get('name')
        if n:
            v='bus_stop' if t.get('highway')=='bus_stop' or t.get('public_transport') in('platform','stop_position') else next((t[k] for k in('natural','amenity','shop','tourism','leisure','healthcare','aeroway','railway','historic','place') if k in t),'')
            if v not in PT and not any(k in t for k in('shop','office','amenity','tourism','leisure','healthcare','place','historic','man_made')):return
            if t.get('landuse')=='residential' or t.get('boundary') or (t.get('railway') and v!='station'):return
            if v=='peak' and t.get('ele'):
                try:n=f"{n}, {round(float(str(t['ele']).replace(',','.').split()[0]))} м"
                except ValueError:pass
            k=(n,round(x/90),round(y/90))
            if k in seen or v=='peak' and (n,) in seen:return
            seen.add(k);poi.append([S(n),S(PT.get(v,'Магазин' if 'shop' in t else 'Офис' if 'office' in t else 'Место')),round(x),round(y)])
        elif t.get('addr:housenumber'):
            q=(S(ru(t.get('addr:street'))),S(t['addr:housenumber']))
            if q not in hs:poi.append([0,-1,round(x),round(y),*q])
    for i,t,lo,la in O['node']:
        x,y=loc(la,lo)
        if ZN.contains(Point(x,y)):addp(t,x,y)
    for s,i,t,g in O['area']:
        if t.get('name') and not t.get('boundary') and any(k in t for k in('amenity','shop','tourism','leisure','natural','place','aeroway','office','healthcare','historic')):
            x,y=shapely.get_coordinates(tr(g.centroid))[0]
            if ZN.contains(Point(x,y)):addp(t,x,y)
    lab=[]
    for l,w,s,n1,La,mj,ow in lines:
        if not n1 or l.length<45:continue
        k=max(1,int(l.length//350))
        for q in range(k):
            d=(q+.5)/k*l.length;a1,c1=l.interpolate(max(0,d-12)),l.interpolate(min(l.length,d+12));m1=l.interpolate(d)
            if ZN.contains(m1):lab.append([S(n1),round(m1.x),round(m1.y),round(np.degrees(np.arctan2(c1.y-a1.y,c1.x-a1.x))),2 if mj and l.length>150 else 1 if mj else 0])
    # подпись одной улицы не чаще раза на 150 м
    sn=set();lab=[q for q in sorted(lab,key=lambda q:-q[4]) if (k:=(q[0],q[1]//150,q[2]//150)) not in sn and not sn.add(k)]
    Q=pickle.load(open('data/all/graph.pkl','rb'));E=Q['E']
    for e in E:   # плавные дуги без лишних точек, отклонение до 0,5 м
        if e['c']:e['c']=list(LineString([Q['XY'][e['a']][:2],*e['c'],Q['XY'][e['b']][:2]]).simplify(.5).coords)[1:-1]
    dl=lambda a:np.diff(np.array(a),prepend=0).tolist();r10=lambda v:int(round(v*10));gr=dict(x=dl([r10(a[0]) for a in Q['XY']]),y=dl([r10(a[1]) for a in Q['XY']]),sg=[i for i,a in enumerate(Q['XY']) if a[2]],a=dl([e['a'] for e in E]),b=dl([e['b'] for e in E]),L=[r10(e['L']) for e in E],v=[e['v'] for e in E],nm=[e['n'] for e in E],names=Q['names'],ban=[[i,v,j,int(k)] for i,v,j,k in Q['ban']],f=[int(e['f'])|int(e['r'])*2|int(e['p'])*4|int(e['st'])*8|(16 if (e['f'] or e['r']) and e['a'] in Q['sc'] and e['b'] in Q['sc'] else 0)|(32 if e['p'] and e['a'] in Q['pc'] and e['b'] in Q['pc'] else 0)|int(e['rb'])*64 for e in E],c=[len(e['c']) for e in E],px=dl([r10(c[0]) for e in E for c in e['c']]),py=dl([r10(c[1]) for e in E for c in e['c']]))
    # --- границы: город и районы. Линии для показа, контуры для заливки, точка для подписи
    AD=pickle.load(open('data/all/adm.pkl','rb'));rg=lambda c:(lambda q:dl(q[:,0])+dl(q[:,1]))(np.round(np.array(c)[:,:2]*2).astype(int))   # полуметры, разности: сначала x, потом y
    def ln(g):g=shapely.line_merge(g);return[rg(l.coords) for l in(g.geoms if hasattr(g,'geoms') else[g]) if l.length>1]
    ci=tr(AD['city']);ds=[(i,nd,tr(g)) for i,nd,g in AD['districts']];assert ZN.contains(ci) and all(ZN.contains(g) for _,_,g in ds)
    adm=dict(city=ln(shapely.simplify(ci.boundary,.5)),lines=ln(shapely.union_all([g.boundary for _,_,g in ds])),items=[])
    for i,nd,g in ds:
        c=max(P_(g),key=lambda p:p.area);q=shapely.get_coordinates(shapely.maximum_inscribed_circle(c,tolerance=20))[0];adm['items'].append(dict(id=f'r{i}',name=nd,area=round(g.area/1e6,1),x=round(q[0]),y=round(q[1]),rings=[rg(p.exterior.coords) for p in P_(g.simplify(5))]))
    log('границы: районов',len(ds),'линии, км',round(ci.length/1000),round(shapely.union_all([g.boundary for _,_,g in ds]).length/1000))
    pos={i:j for j,i in enumerate(ORD)};db=dict(v=2,adm=adm,par=[[pos[a],pos[b]] for a,b in PAR.items() if a in pos and b in pos],lm=lm,ex=ex,o=[LON0,LAT0,KX,KY],kinds=list(kid),quality=['оценка','один источник','подтверждена источниками','задана вручную','источники расходятся'],str=list(sid),m=m_,src={},poi=poi,labels=lab,graph=gr);g=gzip.compress(json.dumps(db,ensure_ascii=False,separators=(',',':')).encode(),9);open('web/public/db.gzbin','wb').write(g);log('db: объектов',len(ids),'мест',sum(p[1]>=0 for p in poi),'адресов отдельно',sum(p[1]<0 for p in poi),'подписей',len(lab),'МБ',round(len(g)/1e6,2))
    if 'geo' in sys.argv:
        SL,KL=list(sid),list(kid);ll=lambda p:[[[round(LON0+x/KX,7),round(LAT0+y/KY,7)] for x,y,*_ in r.coords] for r in[p.exterior,*p.interiors]];os.makedirs('dataset',exist_ok=True)
        with open('dataset/buildings.geojsonl','w') as f:
            for j,i in enumerate(ORD[:n]):f.write(json.dumps(dict(type='Feature',id=ids[j],geometry=dict(type='Polygon',coordinates=ll(P[i])),properties=dict(name=SL[n_[j]],street=SL[s_[j]],house=SL[a__[j]],kind=KL[k_[j]],height=round(float(H[i]),1),levels=l_[j] or None,height_quality=db['quality'][q_[j]],height_sources=B['S'][i])),ensure_ascii=False)+'\n')
        log('dataset МБ',round(os.path.getsize('dataset/buildings.geojsonl')/1e6))
if __name__=='__main__':main()
