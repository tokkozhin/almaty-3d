"""Доступ к калиброванным съёмкам: (x,y,h над землёй) -> пиксели."""
import boot
from common import *
import cv2
C=json.load(open('data/calib.json'));G_=json.load(open('data/wb/grid.json'));mpp=C['mpp'];cams=C['cams'];c0_=px(0.,0.);OX=(G_['x0']-S['x0'])*256-c0_[0];OY=(G_['y0']-S['y0'])*256-c0_[1]
def seam(c):
    if c['d']=='2021-02-24':return (330,999) if c['L'][0]<-.1 and c['L'][1]<.2 else(-999,170)
    if c['d']=='2026-04-30':return (225,999) if c['L'][0]>0 else(-999,175)
    return(-999,999)
for c in cams:c['seam']=seam(c);c['L']=np.array(c['L']);c['O']=np.array(c['O'])
def proj(c,x,y,h):
    return ((x+c['L'][0]*h+c['O'][0])/mpp-OX-.5).astype('f4'),(-(y+c['L'][1]*h+c['O'][1])/mpp-OY-.5).astype('f4')
