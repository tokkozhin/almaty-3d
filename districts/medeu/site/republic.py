"""Исключения листа «Республика» для zone_ground.py: опоры канатной дороги на Кок-Тобе и просека перед нижней станцией."""
from shapely.geometry import Point,LineString
NO_TREES=[Point(5929.6,4204.3).buffer(7.5),Point(5727.9,4339.9).buffer(4),Point(5600.8,4425.5).buffer(6),LineString([(5455,4523.6),(5502,4491.9)]).buffer(5.5)]
