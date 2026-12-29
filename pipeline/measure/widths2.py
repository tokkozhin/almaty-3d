"""Итоговая ширина каждой дороги + источник. data/big/w.json, roads_width.csv"""
import boot
from widths import *
import widths as Wd,csv
raw=json.load(open('data/big/w_raw.json'));RR={str(e['id']):e for e in R};MJ=('motorway','trunk','primary','secondary','tertiary','primary_link','secondary_link','tertiary_link','trunk_link')
norm=lambda v:v['L']*3.5+1. if v['L'] else None      # полосы по СП РК 3.01-101-2013 + прибордюрные 2x0,5 м
def ok(v):
    if v['d']>1.1 or v['cf']<.35 or v['len']<40:return False
    q=norm(v)
    if v['k'] in MJ:return q is None and 5<v['w']<26 or q is not None and .82*q<v['w']<1.35*q
    return (4<=v['w']<=11) if v['k'] in('residential','unclassified','living_street') else 3<=v['w']<=7.5
def wm(a,w):a,w=np.array(a),np.array(w);i=np.argsort(a);c=np.cumsum(w[i]);return float(a[i][np.searchsorted(c,c[-1]/2)])
G=collections.defaultdict(list);C=collections.defaultdict(list)
for i,v in raw.items():
    if ok(v):
        G[(v['n'],v['ow'],v['L'],v['k'])].append(v) if v['n'] else None;C[(v['k'],v['ow'],v['L'])].append(v);C[(v['k'],v['ow'],None)].append(v)
out={};cn=collections.Counter();ln=collections.Counter()
for i,e in RR.items():
    t=e['tags'];k=t['highway'];v=raw.get(i) or dict(L=num(t.get('lanes')),k=k,n=t.get('name'),ow=t.get('oneway')=='yes',len=LineString(line(e['geometry'])).length,tw=num(t.get('width')),w=0,d=9,cf=0);g=G.get((v['n'],v['ow'],v['L'],k)) if v['n'] else None;q=norm(v)
    if v['tw'] and 2<v['tw']<40:w,s=v['tw'],'тег OSM'
    elif ok(v) and v['len']>90 and k in MJ and v['d']<=.6:w,s=v['w'],'замер участка'
    elif g and sum(a['len'] for a in g)>80:w,s=wm([a['w'] for a in g],[a['len'] for a in g]),'замер улицы'
    elif ok(v) and v['d']<=.6:w,s=v['w'],'замер участка'
    elif q and k in MJ:w,s=q,'полосы x норма'
    elif q and k in('residential','unclassified'):w,s=max(q-1,3.5),'полосы x норма'
    else:
        c=C.get((k,v['ow'],None)) or [];w,s=(wm([a['w'] for a in c],[a['len'] for a in c]) if len(c)>5 else PR[k]),'типовая'
    out[i]=dict(w=round(w,2),s=s);cn[(s)]+=1;ln[(k in MJ,s)]+=v['len']
json.dump(out,open('data/big/w.json','w'))
for mj in(True,False):
    T=sum(a for (m,_),a in ln.items() if m==mj);print('магистральные' if mj else 'местные и проезды',round(T/1000),'км',{s:round(a/T,2) for (m,s),a in ln.items() if m==mj})
g=[v for v in raw.values() if ok(v)];print('повторяемость замера (половины улицы): медиана',np.median([v['d'] for v in g if v['k'] in MJ]),'м магистрали,',np.median([v['d'] for v in g if v['k'] not in MJ]),'м местные')
# независимая сверка: совмещённый снимок центра (12 съёмок, 0,27 м)
T=cv2.imread('data/top.png',0);T=cv2.cvtColor(T,cv2.COLOR_GRAY2BGR);Wd.IM=T;Wd.pix=lambda x,y:((x+550)/1100*4096-.5,(550-y)/1100*4096-.5);E_=[]
for i,e in RR.items():
    l=LineString(line(e['geometry']))
    if i not in raw or not box(-525,-525,525,525).contains(l) or l.length<45:continue
    v=raw[i];s=np.arange(6,l.length-6,1.);S=Wd.prof(l,s)
    if S is None:continue
    A=Wd.edges(S,v['w0']);h=np.arange(len(s))//6%2==0;B,D=Wd.edges(S[h],v['w0']),Wd.edges(S[~h],v['w0'])
    if abs(B[0][0]+B[1][0]-D[0][0]-D[1][0])<.8 and min(A[0][2],A[1][2])>.35:E_.append((A[0][0]+A[1][0],out[i]['w'],out[i]['s'],v['k'],v['n'],v['L']))
for nm,f_ in(('магистральные',lambda a:a[3] in MJ),('местные',lambda a:a[3] not in MJ)):
    q=[a for a in E_ if f_(a)]
    if q:d=np.array([a[1]-a[0] for a in q]);print('сверка',nm,len(q),'медиана |ошибки|',np.median(abs(d)).round(2),'систематика',np.median(d).round(2),'м')
print([a for a in E_ if a[3] in MJ][:14])
with open('pipeline/tables/roads_width.csv','w') as f:
    w=csv.writer(f);w.writerow(['osm_id','улица','класс','полос','односторонняя','ширина_м','источник','длина_м'])
    for i,o in out.items():t=RR[i]['tags'];w.writerow([i,t.get('name',''),t['highway'],t.get('lanes',''),t.get('oneway',''),o['w'],o['s'],round(LineString(line(RR[i]['geometry'])).length)])
S_=collections.defaultdict(list)
for i,o in out.items():
    t=RR[i]['tags']
    if t.get('name') and t['highway'] in MJ:S_[t['name']].append((o['w'],t.get('lanes'),t.get('oneway')=='yes',o['s']))
for n in S_:
    if any(k in n for k in('Розыбакиев','Тимирязев','Фараби','Гагарин','Абай даң','Сәтбаев','Левитан')):print(n,collections.Counter(S_[n]).most_common(4))
