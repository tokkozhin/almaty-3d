import json,io,urllib.request,concurrent.futures as cf,sys
from common import *
from PIL import Image
c=json.load(urllib.request.urlopen("https://s3-us-west-2.amazonaws.com/config.maptiles.arcgis.com/waybackconfig.json"))
V=json.load(open('data/wb/versions.json'));z=19
x0,y1=[int(v//256) for v in px(-590,-590)];x1,y0=[int(v//256) for v in px(590,590)]
x0+=S['x0'];x1+=S['x0'];y0+=S['y0'];y1+=S['y0']
def g(a):
    k,x,y=a
    for _ in range(3):
        try:return a,Image.open(io.BytesIO(urllib.request.urlopen(c[k]['itemURL'].format(level=z,row=y,col=x),timeout=30).read())).convert('RGB')
        except Exception as e:pass
    return a,None
J=[(k,x,y) for _,k in V for x in range(x0,x1+1) for y in range(y0,y1+1)]
print(len(J),'tiles',x1-x0+1,y1-y0+1,flush=True)
im={k:Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256)) for _,k in V};miss={k:0 for _,k in V}
with cf.ThreadPoolExecutor(24) as ex:
    for (k,x,y),t in ex.map(g,J):
        if t:im[k].paste(t,((x-x0)*256,(y-y0)*256))
        else:miss[k]+=1
for d,k in V:im[k].save(f'data/wb/{d}.jpg',quality=92);print(d,'missing',miss[k])
json.dump(dict(x0=x0,y0=y0,z=z),open('data/wb/grid.json','w'))
o=px(-100,-200),px(150,120)
s=Image.new('RGB',(4*480,3*620))
from PIL import ImageDraw
for i,(d,k) in enumerate(V):
    ox=(x0-S['x0'])*256;oy=(y0-S['y0'])*256
    q=im[k].crop((int(o[0][0]-ox),int(o[1][1]-oy),int(o[1][0]-ox),int(o[0][1]-oy)));q=q.resize((476,int(476*q.height/q.width)));ImageDraw.Draw(q).text((5,5),d,fill='red');s.paste(q,(i%4*480,i//4*620))
s.save('data/wb/sheet.jpg')
