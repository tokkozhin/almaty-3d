"""Исключения зоны «Абая» для zone_ground.py."""
from shapely.geometry import box
# кромка газона и тень трибун Центрального стадиона похожи на кроны
NO_TREES=[box(2566,4022,2657,4150)]
# ---- Музей Алматы (Верненский приют), Кабанбай Батыра, 132: палисадник с газоном, тротуар из плитки, дорожка к крыльцу, мощёный проезд с запада.
# Панорамы Яндекса 2017–2024 и спутник 23.10.2025. Метры от середины уличного фасада (3576.8, 5246), u на восток, v на север
from shapely.geometry import Polygon
from shapely import affinity
M_=lambda *q:affinity.translate(affinity.rotate(Polygon(q),3.7,origin=(0,0)),3576.8,5246)
R_=lambda u0,v0,u1,v1:M_((u0,v0),(u1,v0),(u1,v1),(u0,v1))
LAWNS=[R_(-35.5,-6,-4,3),R_(4,-2.2,34,3)]
SQUARES=[R_(-36,3.2,35,7.6),R_(-4,-4,4,9.5),R_(-3,7.6,3,13.5),R_(-44,-24,-37.6,12)]
MANUAL_TREES=dict(file='abay.museum_trees.json',within=box(3539,5240,3615,5262))
