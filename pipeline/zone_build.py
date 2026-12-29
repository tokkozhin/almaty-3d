"""Земля листов: параллельно и только там, где что-то изменилось.
Запуск: python district.py ground [лист…] [--force]; без имён — весь город.
Отпечаток входных данных листа лежит в data/zones/<лист>/ground.key вместе с отпечатком готового файла. Появились новые входные данные
у zone_ground.py — их надо добавить в stamps(), иначе лист будет ошибочно пропущен."""
import boot
import concurrent.futures as cf,glob,hashlib,inspect,json,os,pickle,subprocess,sys,time
import numpy,shapely,scipy
import roads
from zoneinfo import DATA,SHEETS,Zone
JOBS=min(7,max(1,(os.cpu_count() or 2)-3))
md=lambda *q:hashlib.md5(b'\0'.join(v if isinstance(v,bytes) else json.dumps(v,sort_keys=True,ensure_ascii=False).encode() for v in q)).hexdigest()
def raw(p):
    if not os.path.exists(p):return b'-'
    with open(p,'rb') as f:return f.read()
stat=lambda p:[os.path.getsize(p),os.stat(p).st_mtime_ns]
def stamps(want):
    """лист → отпечаток всего, от чего зависит его земля"""
    with open('data/levels.json') as f:LV=json.load(f)
    with open('web/public/overrides.json') as f:fix={i:[v.get('hidden'),v.get('height'),v.get('props',{}).get('levels')] for i,v in json.load(f)['buildings'].items()}
    common=md(raw('pipeline/zone_ground.py'),raw('pipeline/zoneinfo.py'),[inspect.getsource(f) for f in(roads.osm,roads.load,roads.body,roads.width_at,roads.TAPER)],roads.MAJOR,roads.TYPICAL,
        [sys.version,numpy.__version__,scipy.__version__,shapely.__version__,shapely.geos_version_string],stat(roads.FULL),stat(DATA),{i:v for i,v in fix.items() if any(q is not None for q in v)})
    net={s:raw(f'{roads.DIR}/{s}.pkl') for s in SHEETS};ids={s:set(map(str,pickle.loads(b)['lines'])) for s,b in net.items()};known=set().union(*ids.values());o={}
    for s in want:
        z=Zone(s);x0,y0,x1,y1=z.box
        def near(*L):   # с запасом: zone_ground.py берёт линии ближе 8 м
            return any(min(p[0] for p in l)<x1+20 and max(p[0] for p in l)>x0-20 and min(p[1] for p in l)<y1+20 and max(p[1] for p in l)>y0-20 for l in L if l)
        # исключения места читают соседние файлы района и наборы: учитываем их все
        site=[[p,md(raw(p))] for g in(f'{z.code}/*',os.path.dirname(z.code)+'/extra/*','districts/kits/*.py') for p in sorted(glob.glob(g)) if os.path.isfile(p)] if z.exc else []
        o[s]=md(common,SHEETS[s],site,raw(z.data+'/trees.json'),net[s],[v for v in LV['viaducts'] if near(v[3])],[t for t in LV['tunnels'] if near(*t[2:5])],
            {i:c for i,c in LV['cut'].items() if i in ids[s] or i not in known},*([raw('pipeline/corridor.py'),q] if (q:=[c for c in LV['cuttings'] if near(c[0])]) else []))
    return o
def build(s):
    t=time.time();r=subprocess.run([sys.executable,'pipeline/zone_ground.py',s],capture_output=True,text=True);return s,r.returncode,r.stdout+r.stderr,time.time()-t
def main(names):
    force='--force' in names;want=[s for s in names if s!='--force'] or sorted(SHEETS);t=time.time()
    for s in want:Zone(s)
    if not roads.fresh():roads.main()     # один раз здесь, а не в каждом процессе
    if not os.path.exists(roads.LITE) or os.path.getmtime(roads.LITE)<os.path.getmtime(roads.FULL):roads.osm()
    S=stamps(want);out=lambda s:f'data/zones/{s}/ground.gzbin';key=lambda s:f'data/zones/{s}/ground.key'
    job=[s for s in want if force or not os.path.exists(out(s)) or raw(key(s)).decode()!=S[s]+' '+md(raw(out(s)))];bad=[];new=[]
    job.sort(key=lambda s:-os.path.getsize(out(s)) if os.path.exists(out(s)) else -1e12)     # тяжёлые первыми
    print('листов',len(want),'без изменений',len(want)-len(job),'считаем',len(job),flush=True)
    with cf.ThreadPoolExecutor(JOBS) as ex:
        old={s:md(raw(out(s))) for s in job}
        for n,q in enumerate(cf.as_completed([ex.submit(build,s) for s in job]),1):
            s,code,log,sec=q.result()
            if code:bad.append(s);print(f'ОШИБКА {s}\n{log}',flush=True);continue
            h=md(raw(out(s)))
            with open(key(s),'w') as f:f.write(S[s]+' '+h)
            if h!=old[s]:new.append(s)
            print(f'{n}/{len(job)} {s} {sec:.0f} с','' if h!=old[s] else '— результат тот же',flush=True)
    print('готово за',round(time.time()-t),'с; изменились:',' '.join(sorted(new)) or 'нет','| дальше district.py cells' if new else '',*(['| ошибки:',*bad] if bad else []));return bool(bad)
if __name__=='__main__':sys.exit(main(sys.argv[1:]))
