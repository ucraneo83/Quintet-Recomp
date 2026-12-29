# runs a game's intro without a button and photographs it: title.py tn FROM TO STEP OUT.png
import sys,os
from play import *
from PIL import Image
g,a,b,st=sys.argv[1],*map(int,sys.argv[2:5]); p=Emu(g); O=sys.argv[5]
def pic():
    for n in ('picture','pic','shot','image'):
        if hasattr(p,n): return getattr(p,n)()
p.run('',a); I=[]
for f in range(a,b,st): I.append((f,pic())); p.run('',st)
print([ (f,type(x).__name__,getattr(x,'shape',getattr(x,'size',None))) for f,x in I[:2]])
T=[x if isinstance(x,Image.Image) else Image.fromarray(np.asarray(x)[...,:3].astype(np.uint8)) for _,x in I if x is not None]
if T:
    w,h=T[0].size; c=8; o=Image.new('RGB',(c*(w//2),((len(T)-1)//c+1)*(h//2)))
    for i,t in enumerate(T): o.paste(t.convert('RGB').resize((w//2,h//2)),(i%c*(w//2),i//c*(h//2)))
    o.save(O); print(o.size,'frames',a,'to',b,'step',st)
