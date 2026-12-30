"""Contact sheet of the pictures that class Eyes takes: run.sh eyesheet.py RUN FROM TO OUT.png COLUMNS [SCALE]; under each picture its moment, place and occasion"""
import sys,glob,os
from PIL import Image,ImageDraw
d=os.path.expanduser('~/quintet/play/run/'+sys.argv[1]+'/eyes/'); L=sorted(glob.glob(d+'*.png')); a,b=int(sys.argv[2]),int(sys.argv[3]); print(len(L)); L=L[a:b]; c=int(sys.argv[5]); im=[Image.open(f).convert('RGB') for f in L]; k=float(sys.argv[6]) if len(sys.argv)>6 else .75
w,h=max(i.width for i in im),max(i.height for i in im); W,Hh=int(w*k),int(h*k)+10; o=Image.new('RGB',(c*(W+3),(len(im)+c-1)//c*(Hh+3)),(60,60,60)); D=ImageDraw.Draw(o)
for i,x in enumerate(im): X,Y=i%c*(W+3),i//c*(Hh+3); o.paste(x.resize((int(x.width*k),int(x.height*k))),(X,Y+10)); D.text((X+1,Y),os.path.basename(L[i])[:-4],fill=(255,255,0))
o.save(sys.argv[4])
