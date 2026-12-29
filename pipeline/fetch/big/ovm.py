import duckdb,json,sys;sys.path.insert(0,'pipeline');import collections
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2'")
r=c.execute("""select id,height,num_floors,sources[1].dataset,class,sources[1].record_id,names.primary,ST_AsGeoJSON(geometry) from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/*',hive_partitioning=1)
where bbox.xmin>76.6646 and bbox.xmax<77.1815 and bbox.ymin>42.9543 and bbox.ymax<43.2358""").fetchall()
json.dump([dict(id=a,h=h,f=f,src=s,c=k,rid=q,n=n,g=json.loads(g)) for a,h,f,s,k,q,n,g in r],open('data/big/ovm.json','w'));print(len(r),collections.Counter(x[3] for x in r))
