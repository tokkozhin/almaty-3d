"""Вырезка снимка с контурами домов: python district.py view <id> x y полуразмер файл.jpg [trees]. Со словом trees рисует и найденные кроны, цвет — порода."""
import boot
import sys,json,math
from PIL import Image,ImageDraw
import zone_sat as S
from zoneinfo import Zone,buildings
Image.MAX_IMAGE_PIXELS=None
COLOR=['magenta','purple','cyan','orange','yellow','red','white','lime','tan']   # ель, сосна, туя, широкая, округлая, тополь, берёза, ива, плодовое
def crop(id,x,y,r,out,trees=False):
    z=Zone(id);g,path=S.photo(z);Q=g.get('z',19);px=lambda a,b:((S.tile(a,b,Q)[0]-g['x0'])*256,(S.tile(a,b,Q)[1]-g['y0'])*256);a,b=px(x-r,y+r),px(x+r,y-r);k=1000/(b[0]-a[0])
    q=Image.open(path).crop(tuple(map(int,(*a,*b)))).resize((1000,1000));d=ImageDraw.Draw(q);P=lambda u,v:((px(u,v)[0]-a[0])*k,(px(u,v)[1]-a[1])*k)
    for _,C,_ in buildings((x-r,y-r,x+r,y+r),60):
        for c in C:d.line([P(*p) for p in c],fill=(255,40,40),width=2)
    if trees:
        for u,v,_,w,kind in json.load(open(z.data+'/trees.json'))['trees']:
            if abs(u-x)<r and abs(v-y)<r:c=P(u,v);w*=500/r;d.ellipse((c[0]-w,c[1]-w,c[0]+w,c[1]+w),outline=COLOR[kind])
    q.save(out,quality=90);print(out)
if __name__=='__main__':crop(sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5],'trees' in sys.argv[6:])
