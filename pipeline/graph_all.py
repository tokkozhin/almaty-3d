"""Дорожный граф всего города и гор из полной выгрузки OSM -> data/all/graph.pkl"""
import boot
import pickle,collections,numpy as np,shapely,networkx as nx;from common import loc;from terrain import Land
G_=Land();Z=G_.zone;shapely.prepare(Z);O=pickle.load(open('data/all/osm.pkl','rb'))
CAR=dict(motorway=90,trunk=75,primary=60,secondary=55,tertiary=45,unclassified=35,residential=28,living_street=15,service=14,motorway_link=50,trunk_link=45,primary_link=40,secondary_link=35,tertiary_link=30);FOOT=set(CAR)-{'motorway','motorway_link'}|{'footway','path','pedestrian','steps','cycleway','track'}
def acc(t):
    k=t['highway'];no=('no','private','customers','delivery');car=k in CAR and t.get('motor_vehicle',t.get('vehicle',t.get('access','yes'))) not in no and t.get('motorcar')!='no';foot=k in FOOT and t.get('foot',t.get('access','yes')) not in('no','private')
    ow=t.get('oneway');rb=t.get('junction') in('roundabout','circular') or k in('motorway','motorway_link');return car and ow!='-1',car and ow not in('yes','1','true') and not(rb and ow!='no') or car and ow=='-1',foot
use=collections.Counter();ways=[]
for i,t,p in O['way']:
    if 'highway' not in t or t.get('area')=='yes':continue
    f,b,q=acc(t)
    if not(f or b or q):continue
    c=[loc(la,lo) for _,lo,la in p];ok=shapely.contains_xy(Z,np.array(c))   # всё, что выходит за край карты, обрезаем по узлам
    s=0
    while s<len(p):
        if not ok[s]:s+=1;continue
        e=s
        while e+1<len(p) and ok[e+1]:e+=1
        if e>s:
            n=[a[0] for a in p[s:e+1]];ways.append((i,t,n,c[s:e+1],f,b,q));use.update(n);use[n[0]]+=1;use[n[-1]]+=1
        s=e+1
sig={i for i,t,*_ in O['node'] if t.get('highway')=='traffic_signals'};nid={};XY=[];E=[];names={};by=collections.defaultdict(list)
def nd_(i,c):
    if i not in nid:nid[i]=len(XY);XY.append((*c,i in sig))
    return nid[i]
for i,t,n,c,f,b,q in ways:
    s=0;nm=t.get('name:ru') or t.get('name','')
    for k in range(1,len(n)):
        if use[n[k]]>1 or k==len(n)-1:
            u=c[s:k+1];L=sum(np.hypot(a[0]-d[0],a[1]-d[1]) for a,d in zip(u,u[1:]))
            if L>.05:by[i].append(len(E));E.append(dict(a=nd_(n[s],u[0]),b=nd_(n[k],u[-1]),L=L,f=f,r=b,p=q,v=CAR.get(t['highway'],0),n=names.setdefault(nm,len(names)),c=u[1:-1],rb=t.get('junction')=='roundabout',st=t['highway']=='steps'))
            s=k
ban=[]
for i,t,m in O['rel']:
    k=t.get('restriction') or t.get('restriction:motorcar','');via=[r for ty,r,ro in m if ro=='via' and ty=='n']
    if not k or not via or via[0] not in nid:continue
    v=nid[via[0]]
    for ty,a,ro in m:
        if ro!='from':continue
        for ty2,b,ro2 in m:
            if ro2!='to':continue
            for x in by.get(a,[]):
                if v in(E[x]['a'],E[x]['b']):
                    for y in by.get(b,[]):
                        if v in(E[y]['a'],E[y]['b']):ban.append((x,v,y,k.startswith('only')))
D=nx.DiGraph([(e['a'],e['b']) for e in E if e['f']]+[(e['b'],e['a']) for e in E if e['r']]);sc=max(nx.strongly_connected_components(D),key=len);pc=max(nx.connected_components(nx.Graph([(e['a'],e['b']) for e in E if e['p']])),key=len)
print('граф: узлов',len(XY),'рёбер',len(E),'авто',len(sc),'пешком',len(pc),'запретов',len(ban),'км',round(sum(e['L'] for e in E)/1000));pickle.dump(dict(XY=XY,E=E,names=list(names),ban=ban,sc=sc,pc=pc),open('data/all/graph.pkl','wb'))
