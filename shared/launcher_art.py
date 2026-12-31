"""The launcher's two small pictures as drawings of our own, in the game's colours: a cartridge for the corner and a controller.
usage: python3 launcher_art.py ASSETS_IMG_DIR LABEL STRIPE      (colours RRGGBB; needs Pillow)   (PolyForm Noncommercial 1.0.0)
They replace brand_mark.tga and pad.tga of recomp-ui, which show the console maker's mark and controller with its lettering."""
import sys
from PIL import Image,ImageDraw
def c(h,a=255): return tuple(int(h[i:i+2],16) for i in (0,2,4))+(a,)
def mix(p,q,t): return tuple(round(a+(b-a)*t) for a,b in zip(p,q))
def cart(size,label,stripe):
    S=4; w,h=size[0]*S,size[1]*S; i=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(i); u=min(w/68,h/52); ox,oy=(w-68*u)/2,(h-52*u)/2
    R=lambda x0,y0,x1,y1,f,r=0:d.rounded_rectangle([ox+x0*u,oy+y0*u,ox+x1*u,oy+y1*u],r*u,fill=f)
    g=(178,178,182,255); dark=(122,122,128,255); R(0,6,68,50,dark,2); R(1,7,67,49,g,2); R(12,1,56,51,dark,2); R(13,2,55,50,mix(g,(255,255,255,255),.25),2)
    for y in range(12,44,6): R(2,y,10,y+1.6,dark); R(58,y,66,y+1.6,dark)
    R(17,6,51,31,mix(c(label),(0,0,0,255),.35),1.5); R(18,7,50,30,c(label),1.5); R(20,23,48,27,c(stripe)); R(22,36,46,48,mix(g,(0,0,0,255),.15),1.5)
    return i.resize(size,Image.LANCZOS)
def pad(size,label,stripe):
    S=4; w,h=size[0]*S,size[1]*S; i=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(i); u=min(w/200,h/96); ox,oy=(w-200*u)/2,(h-96*u)/2
    E=lambda x,y,r,f:d.ellipse([ox+(x-r)*u,oy+(y-r)*u,ox+(x+r)*u,oy+(y+r)*u],fill=f); R=lambda x0,y0,x1,y1,f,r=0:d.rounded_rectangle([ox+x0*u,oy+y0*u,ox+x1*u,oy+y1*u],r*u,fill=f)
    body=(168,168,176,255); edge=(104,104,112,255); inner=(188,188,196,255); black=(44,44,50,255)
    for f,k in ((edge,0),(body,2)): E(46,48,46-k,f); E(154,48,46-k,f); R(46,6+k,154,74-k,f,4)
    E(46,48,30,inner); E(154,48,36,inner); R(38,24,54,72,black,2); R(22,40,70,56,black,2); E(46,48,5,(66,66,74,255))
    for x in (84,104):          # two slanted pills
        p=Image.new('RGBA',(w,h),(0,0,0,0)); q=ImageDraw.Draw(p); cx,cy=ox+(x+6)*u,oy+54*u; q.rounded_rectangle([cx-9*u,cy-3*u,cx+9*u,cy+3*u],3*u,fill=black); i.alpha_composite(p.rotate(35,center=(cx,cy)))
    for x,y,f in ((154,28,label),(174,48,stripe),(134,48,stripe),(154,68,label)): E(x,y,9.5,mix(c(f),(0,0,0,255),.35)); E(x,y,8.3,c(f)); E(x-2.5,y-2.5,2.4,mix(c(f),(255,255,255,255),.45))
    return i.resize(size,Image.LANCZOS)
if __name__=='__main__':
    o,label,stripe=sys.argv[1:4]
    for n,f in (('brand_mark.tga',cart),('pad.tga',pad)):
        try: size=Image.open(o+'/'+n).size
        except OSError: size=(128,128) if n[0]=='b' else (512,300)
        f(size,label,stripe).save(o+'/'+n)
