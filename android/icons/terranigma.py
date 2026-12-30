"""Terranigma has no icon in its port: one of our own, a world half in light, half in dark.   python3 terranigma.py OUT.png"""
import sys
from PIL import Image,ImageDraw
import math
n=64; im=Image.new('RGBA',(n,n),(0,0,0,0)); p=im.load()
for y in range(n):
  for x in range(n):
    if min(x,63-x)+min(y,63-y)>=6 or (min(x,63-x)>=2 and min(y,63-y)>=2): p[x,y]=(18+y//6,16+y//8,44+y//3,255)
for x,y in ((9,10),(52,8),(56,30),(7,40),(14,55),(48,56),(30,5),(58,50),(20,7)): p[x,y]=(230,230,255,255)
land=lambda u,v: math.sin(3.1*u+1.2)+math.sin(4.3*v+u*2)+math.sin(5*u-3*v)*.6>.35
for y in range(n):
  for x in range(n):
    u=(x-31.5)/22; v=(y-31.5)/22; r=u*u+v*v
    if r<=1:
        z=math.sqrt(1-r); s=(-.55*u-.45*v+.7*z); lit=u*.8+v*.35<.12
        c=((88,200,96) if land(u,v) else (56,132,232)) if lit else ((104,40,120) if land(u,v) else (40,20,72)); k=.55+.5*max(0,s) if lit else .75+.35*z
        p[x,y]=tuple(min(255,int(a*k)) for a in c)+(255,)
    elif r<1.12: p[x,y]=(255,205,117,255) if u*.8+v*.35<.12 else (120,72,160,255)
im.resize((512,512),0).save(sys.argv[1])
