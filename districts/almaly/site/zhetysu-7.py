"""Исключения листа zhetysu-7 для zone_ground.py: терраса мавзолея Райымбек батыра."""
from shapely.geometry import box
from shapely import affinity
# метры от середины шатра (1208.2, 7057.2), u вдоль проспекта на восток, v к проспекту; тень шатра и плитка похожи на кроны (фото 2025–2026: терраса открыта)
K=lambda u0,v0,u1,v1:affinity.translate(affinity.rotate(box(u0,v0,u1,v1),13,origin=(0,0)),1208.2,7057.2)
NO_TREES=[K(-26,-10,11,12.4),K(-2,12,7,16)]
# у лестницы вместо одной большой кроны — ель около 8 м (панорама Яндекса 2024, место ±1,5 м)
MANUAL_TREES=dict(file='zhetysu-7.raiymbek_trees.json',within=box(1209,7068,1220,7079))
