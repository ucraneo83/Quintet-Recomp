# contact sheets of a playthrough's pictures: album.py <run> <from> <to> <out>
import sys,glob,os
from PIL import Image
d=os.path.expanduser('~/quintet/play/run/'+sys.argv[1]+'/pics/'); L=sorted(f for f in glob.glob(d+'*.png') if os.path.basename(f)[0].isdigit()); a,b=int(sys.argv[2]),int(sys.argv[3]); L=L[a:b]; print(len(L),[os.path.basename(x)[:-4] for x in L[:3]])
if L:
    im=[Image.open(f) for f in L]; w,h=im[0].size; k=float(sys.argv[5]) if len(sys.argv)>5 else .5; W,Hh=int(w*k),int(h*k); c=int(sys.argv[6]) if len(sys.argv)>6 else 8
    o=Image.new('RGB',(c*(W+3),(len(im)+c-1)//c*(Hh+3)),(200,0,200))
    for i,x in enumerate(im): o.paste(x.resize((W,Hh)),(i%c*(W+3),i//c*(Hh+3)))
    o.save(sys.argv[4])
