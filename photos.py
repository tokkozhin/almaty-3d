import urllib.request,urllib.parse,json,io
from PIL import Image,ImageDraw
H={'User-Agent':'map-prototype/1.0'}
q="https://commons.wikimedia.org/w/api.php?action=query&generator=geosearch&ggscoord=43.2016%7C76.892&ggsradius=1000&ggslimit=50&ggsnamespace=6&prop=imageinfo&iiprop=url&iiurlwidth=960&format=json"
P=json.load(urllib.request.urlopen(urllib.request.Request(q,headers=H)))['query']['pages'].values()
P=[p for p in P if any(k in p['title'] for k in('Mega','МЕГА','Alatau','Bostandyk'))]
sheet=Image.new('RGB',(5*400,5*300));d=ImageDraw.Draw(sheet)
for i,p in enumerate(P[:25]):
    try:
        im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(p['imageinfo'][0]['thumburl'],headers=H),timeout=20).read())).convert('RGB');im.save(f'data/photos/{i}.jpg');im.thumbnail((396,296));sheet.paste(im,(i%5*400,i//5*300));d.text((i%5*400+5,i//5*300+5),str(i),fill='red')
    except Exception as e:print(i,e)
sheet.save('data/photos/sheet.jpg')
