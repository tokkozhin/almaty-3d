import duckdb,json,collections
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2'")
r=c.execute("""select id,height,num_floors,sources[1].dataset,class,sources[1].record_id,ST_AsGeoJSON(geometry) from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/*',hive_partitioning=1)
where bbox.xmin>76.8295 and bbox.xmax<76.9545 and bbox.ymin>43.1560 and bbox.ymax<43.2472""").fetchall()
json.dump([dict(id=a,h=h,f=f,src=s,c=k,rid=q,g=json.loads(g)) for a,h,f,s,k,q,g in r],open('data/big/ov.json','w'))
print(len(r),'height',sum(x[1] is not None for x in r),'floors',sum(x[2] is not None for x in r),collections.Counter(x[3] for x in r),collections.Counter(x[4] for x in r).most_common(12),r[0][5])
