import boot
from common import *
s=np.array(json.load(open('data/ground.json')))
def gl(x,y):u,v=x/500,y/500;return float(np.array([1,u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3])@s)
