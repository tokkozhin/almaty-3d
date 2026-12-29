import duckdb,json,collections
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2'")
c.execute("""copy (select id,height,num_floors as f,sources[1].dataset as src,class,sources[1].record_id as rid,names.primary as name,ST_AsWKB(geometry) as g from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/*',hive_partitioning=1)
where bbox.xmin>76.60 and bbox.xmax<77.24 and bbox.ymin>42.93 and bbox.ymax<43.47) to 'data/all/ov.parquet'""");print(c.execute("select src,count(*),count(f),count(height) from 'data/all/ov.parquet' group by 1").fetchall())
