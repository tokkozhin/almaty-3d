from common import *;import cv2,sys
R={e['id']:e for e in json.load(open('data/big/r.json'))['elements']};W=json.load(open('data/big/w_raw.json'))
sat=cv2.imread('data/sat.jpg');out=[]
for cx,cy,s in((175,60,130),(60,235,130),(-300,-150,130),(470,-420,130)):
    a=px(cx-s,cy+s);b=px(cx+s,cy-s);x0,y0=int(a[0]),int(a[1]);im=sat[y0:int(b[1]),x0:int(b[0])].copy();f=950/im.shape[1];im=cv2.resize(im,(950,950))
    for i,v in W.items():
        l=LineString(line(R[int(i)]['geometry']))
        if not l.intersects(box(cx-s,cy-s,cx+s,cy+s)):continue
        ok=v['d']<1.1 and v['cf']>.35
        for o,c in((v['l'],(0,0,255) if ok else (0,160,255)),(-v['r'],(0,0,255) if ok else(0,160,255)),(v['w0']/2,(255,255,0)),(-v['w0']/2,(255,255,0))):
            q=l.offset_curve(o)
            for g in(q.geoms if hasattr(q,'geoms') else[q]):
                if g.is_empty:continue
                P=np.array(g.coords);u,w=px(P[:,0],P[:,1]);cv2.polylines(im,[np.c_[(u-x0)*f,(w-y0)*f].astype(int)],False,c,2 if c[0]==0 else 1)
        c=l.interpolate(.5,normalized=True);u,w=px(c.x,c.y);cv2.putText(im,f"{v['w']:.1f}/{v['w0']:.1f}",(int((u-x0)*f),int((w-y0)*f)),0,.45,(0,255,0),1)
    out.append(im)
cv2.imwrite('data/big/wcheck.jpg',np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]))
