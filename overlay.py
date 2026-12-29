from PIL import Image,ImageDraw,ImageFont
import json,math
im=Image.open('data/sat.jpg');m=json.load(open('data/sat.json'));n=2**19
def px(lat,lon):
    r=math.radians(lat);return ((lon+180)/360*n-m['x0'])*256,((1-math.asinh(math.tan(r))/math.pi)/2*n-m['y0'])*256
d=ImageDraw.Draw(im);f=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',34)
for e in json.load(open('data/overture.json')):
    if e['src'].startswith('Micro'):
        g=e['g'];ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for p in ps:d.line([px(b,a) for a,b in p[0]],fill='cyan',width=4)
for e in json.load(open('data/osm.json'))['elements']:
    t=e.get('tags',{})
    if 'building' not in t and 'building:part' not in t: continue
    gs=[e['geometry']] if e['type']=='way' else [x['geometry'] for x in e.get('members',[]) if x.get('geometry')]
    if not gs: continue
    for g in gs:d.line([px(p['lat'],p['lon']) for p in g],fill='red' if 'building:levels' in t else 'yellow',width=5)
    x,y=px(gs[0][0]['lat'],gs[0][0]['lon']);d.text((x,y),t.get('building:levels','?'),fill='white',font=f,stroke_width=4,stroke_fill='black')
lat,lon=43.2016,76.8920;dy=600/111100;dx=600/(111320*math.cos(math.radians(lat)))
a=px(lat+dy,lon-dx);b=px(lat-dy,lon+dx);im.crop((*map(int,a),*map(int,b))).resize((2000,2000)).save('data/overlay.jpg')
