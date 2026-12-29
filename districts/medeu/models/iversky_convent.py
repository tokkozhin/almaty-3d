"""Софийский собор Иверско-Серафимовского монастыря: низкий корпус, шатровая колокольня, малые главы. По фотографиям."""
import zonekit;zonekit.footprints('zhetysu-6')
from zonetools import *
p0=orient(fp('w248978467'));C=mid(p0);b=low(C,p0);F=Fr(C,8.8);side(p0,b,.8)
for s,t in edges(p0):
    L=math.dist(s,t);m=max(1,round(L/3.4));wall(s,t,.8,7.4,[arch((k+.5)*L/m,2.,1.25,3.6,.2) for k in range(m)] if L>2.6 else [],.4)
glazing(p0.buffer(-.8,join_style=2),.8,7.3);belt(p0,7.,.5,.4);q=p0.buffer(.5,join_style=2);C2,R=polar(q,48);shell(q,[(1.,7.4),(.55,10.6),(.3,11.2),(0,11.4)],48)
def tent(u,v,w,z0,z1,h,n=8):  # восьмерик с шатром и главкой
    x,y=F(u,v);q=rect(x,y,w,w,8.8);ext(q,z0,z1);belt(q,z1-.5,.5,.3);r=w*.5
    for k in range(n):
        A,B=[(x+r*np.cos(2*np.pi*(k+e)/n),y+r*np.sin(2*np.pi*(k+e)/n)) for e in(0,1)];L=math.dist(A,B);wall(A,B,z1,z1+3.4,[arch(L/2,z1+.6,L*.5,2.3,.1)],.3)
    lathe(x,y,[(r*1.25,z1+3.3),(r*1.25,z1+3.6),(r*.16,z1+3.6+h)],n,False);cupola(x,y,z1+3.4+h,r*.2,1.5,.7,8,1.3)
tent(-17.2,-2.2,6.4,b,12.6,6.);x,y=F(4,.5);ext(Point(x,y).buffer(5.6,quad_segs=2),8,13.2);belt(Point(x,y).buffer(5.6,quad_segs=2),12.7,.5,.35);lathe(x,y,[(6.2,13.2),(6.2,13.5),(1.7,17.2)],8,False);cupola(x,y,17.,1.5,3.2,2.,12,1.7)
for u,v in((-4.5,7.),(-4.5,-6.),(12.5,6.),(12.5,-5.)):x,y=F(u,v);ext(rect(x,y,2.6,2.6,8.8),8,11.);cupola(x,y,11.,.8,2.,1.4,10,1.2)
done('w248978467','Софийский собор',*C)
