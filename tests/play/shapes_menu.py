"""Every picture shape on every kind of screen, with the settings menu open right after the choice, and in play: is a dot of the game as wide as it should be?
usage: T=280 run.sh shapes_menu.py OUT_DIR sb|iog|tn ...       (test copies of mkplay.py; VARIANT as there)
The sizes are a phone sideways and upright, the Steam Deck and a PC window. A small library notes what the program puts on the screen: the size of the picture it
draws and the place it takes. Out of it: the shape of the place and the shape of a dot (1.00 to 1.17; 0.6 is a wide picture squeezed into 4:3). Upright every shape must come out as 4:3. The pictures shape_*.png have to be LOOKED AT."""
import sys,os,subprocess,shutil,re,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from play import H,G,SHAPES,shapefiles,Play
from PIL import Image,ImageDraw
W=H+'/shapesmenu'; out=os.path.realpath(sys.argv[1]); os.makedirs(out,exist_ok=True); os.makedirs(W,exist_ok=True); SIZE=dict(phone='2340x1080',upright='1080x2340',deck='1280x800',pc='1920x1080')
C=r'''#define _GNU_SOURCE
#include <SDL.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define REAL(n) if(!real)real=dlsym(RTLD_NEXT,n)
static int ww,wh,n,sw,sh; static SDL_Rect to; static char was[200]; static int same;
static void size(void){ if(!ww)sscanf(getenv("UI_SIZE"),"%dx%d",&ww,&wh); }
SDL_Window*SDL_CreateWindow(const char*t,int x,int y,int a,int b,Uint32 f){ static SDL_Window*(*real)(const char*,int,int,int,int,Uint32); REAL("SDL_CreateWindow"); size(); return real(t,x,y,ww,wh,f); }
void SDL_SetWindowSize(SDL_Window*w,int a,int b){ static void(*real)(SDL_Window*,int,int); REAL("SDL_SetWindowSize"); size(); real(w,ww,wh); }
int SDL_RenderCopy(SDL_Renderer*r,SDL_Texture*t,const SDL_Rect*s,const SDL_Rect*d){ static int(*real)(SDL_Renderer*,SDL_Texture*,const SDL_Rect*,const SDL_Rect*); REAL("SDL_RenderCopy"); int a,b,acc; Uint32 f; SDL_QueryTexture(t,&f,&acc,&a,&b);
 if(acc==SDL_TEXTUREACCESS_STREAMING){ sw=s?s->w:a; sh=s?s->h:b; } if(!SDL_GetRenderTarget(r)&&d&&d->h>200)to=*d; return real(r,t,s,d); }
void SDL_RenderPresent(SDL_Renderer*r){ static void(*real)(SDL_Renderer*); REAL("SDL_RenderPresent"); char l[200]; snprintf(l,200,"%dx%d at %d,%d %dx%d",sw,sh,to.x,to.y,to.w,to.h); same=strcmp(l,was)?0:same+1; strcpy(was,l);
 static int ev=-1; if(ev<0){ const char*e=getenv("UI_EVERY"); ev=e?atoi(e):0; } if(ev?same&&same%ev==0:same==20){ int a,b; SDL_GetRendererOutputSize(r,&a,&b); unsigned char*q=malloc(a*b*3); if(!SDL_RenderReadPixels(r,0,SDL_PIXELFORMAT_RGB24,q,a*3)){ char p[600]; snprintf(p,600,"%s/f%03d.ppm",getenv("UI_SHOTS"),n); FILE*f=fopen(p,"wb"); fprintf(f,"P6\n%d %d\n255\n",a,b); fwrite(q,3,a*b,f); fclose(f);} free(q); fprintf(stderr,"SHAPE %d %s\n",n++,l);} real(r); }
'''
open(W+'/s.c','w').write(C); subprocess.run(f'gcc -O2 -shared -fPIC -w {W}/s.c -o {W}/s.so $(sdl2-config --cflags) -ldl',shell=True,check=True); NAME=('AUTO','4:3','16:9','16:10','21:9'); w='.'*14; bad=0
ROOM=dict(sb=(('narrow','full_port','leg_boss1'),('wide','full_port','leg_wood1')),iog=(('narrow','g_full_port','leg_prison'),('wide','g_full_port','leg_lilly')),tn=(('narrow','t_full_port','leg_taklama'),('wide','t_full_port','leg_ratree1')))          # a place one screen wide, and one that scrolls
def run(g,size,a,script,room):          # UI_EVERY: a picture again and again, the last one counts; without it one for every new size (each shape in the menu)
    _,src,st=room; os.environ.update(LD_PRELOAD=W+'/s.so',UI_SIZE=SIZE[size],UI_EVERY='0' if script and size!='upright' else '20' if script else '3'); os.environ.pop('QM_SCRIPT',None); os.environ.pop('QM_OPEN',None)
    if script: os.environ.update(QM_OPEN='90',QM_SCRIPT=script)
    d=f'{H}/play/run/shapesmenu_{g}'; shutil.rmtree(d+'/f',ignore_errors=True); os.makedirs(d+'/f'); os.makedirs(d+'/st',exist_ok=True); os.environ['UI_SHOTS']=d+'/f'; open(d+'/log.txt','w').close(); v=os.environ.get('VARIANT','')
    if g!='tn': os.environ['VARIANT']=''
    try:
        p=Play(g,f'shapesmenu_{g}',files=shapefiles(g,a,(os.environ.get('OPT','')+',').replace(',','\n').lstrip())); os.environ.pop('LD_PRELOAD')
        for x in ('.sav','.json'): shutil.copy(f'{H}/play/run/{src}/st/{st}{x}',d+'/st/x'+x)
        p.load('x')
        for _ in range(12): p.pic('',12)
        for _ in range(40): p.pic('',1)          # the menu opens by itself in between and runs its script
        p.quit()
    finally: os.environ['VARIANT']=v; os.environ.pop('LD_PRELOAD',None); os.environ.pop('UI_EVERY',None)
    return [(int(i),*map(int,q)) for i,*q in re.findall(r'SHAPE (\d+) (\d+)x(\d+) at (-?\d+),(-?\d+) (\d+)x(\d+)',open(d+'/log.txt',errors='replace').read())],d
def title(g,size,a,secs=5):          # the program as the player starts it, without the test's handles: the title screens
    ex,rom=G[g]; b=f'{H}/play/{g}'+(os.environ.get('VARIANT','') if g=='tn' else '')+'/b'; d=f'{W}/{g}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/f'); shutil.copy(f'{b}/{ex}',d)
    for x in ('assets','mods','i18n'):
        if os.path.isdir(f'{b}/{x}'): shutil.copytree(f'{b}/{x}',f'{d}/{x}',symlinks=True)
    for k,v in shapefiles(g,a,(os.environ.get('OPT','')+',').replace(',','\n').lstrip()).items(): open(f'{d}/{k}','a').write(v)
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d,LD_PRELOAD=W+'/s.so',UI_SHOTS=d+'/f',UI_SIZE=SIZE[size],UI_EVERY='20'); [e.pop(k,None) for k in ('QUINTET_PLAYER','QM_OPEN','QM_SCRIPT')]
    p=subprocess.Popen([f'{d}/{ex}','--no-launcher','--rom',f'{H}/roms/{rom}.sfc'],cwd=d,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT)
    try: p.wait(secs)
    except subprocess.TimeoutExpired: p.terminate(); p.wait()
    return [(int(i),*map(int,q)) for i,*q in re.findall(r'SHAPE (\d+) (\d+)x(\d+) at (-?\d+),(-?\d+) (\d+)x(\d+)',open(d+'/log.txt',errors='replace').read())],d
def note(g,size,what,r,d,P):
    global bad
    i,sw,sh,x,y,w_,h=r; place=w_/h; dot=(w_/sw)/(h/sh); ok=.97<dot<1.19; flat=size!='upright' or abs(place-4/3)<.02; bad+=not ok or not flat; print(f'{g} {size} {what}: picture {sw}x{sh}, place {w_}x{h} = {place:.2f}:1, dot {dot:.2f}',('' if ok else '  <== SQUEEZED OR STRETCHED')+('' if flat else '  <== UPRIGHT MUST BE 4:3'),flush=True)
    f=f'{d}/f/f{i:03d}.ppm'
    i=Image.open(f).convert('RGB') if os.path.exists(f) else None
    if i is None or 'play' in what and max(b for _,b in i.getextrema())<40: bad+=1; print(f'{g} {size} {what}: ','no picture' if i is None else 'black',' <==',flush=True)
    if i: P.append((f'{size} {what}',i))
def missing(g,size,what):
    global bad
    bad+=1; print(f'{g} {size} {what}: not on the screen long enough, no picture  <==',flush=True)
for g in sys.argv[2:]:
    n=max(SHAPES[g])+1
    for size in SIZE:
        P=[]
        for a in (0,)+tuple(SHAPES[g]):
            R,d=title(g,size,a)
            for r in R[-1:]: note(g,size,'started '+NAME[a],r,d,P)
            if not R: missing(g,size,'started '+NAME[a])
        if os.environ.get('TITLE'): R=()
        for room in (() if os.environ.get('TITLE') else ROOM[g]):
            if size!='pc':
                R,d=run(g,size,2,w+'DA'+w+(w*2).join('R'*n)+w*2,room)          # WIDESCREEN is the second line; its first is SHAPE: once through all shapes, from 16:9
                for k,r in enumerate(R if size!='upright' else R[-1:]): note(g,size,f'{room[0]} menu {k}',r,d,P)
                if not R: missing(g,size,room[0]+' menu')
            for a in SHAPES[g]:
                R,d=run(g,size,a,'',room)
                for r in R[-1:]: note(g,size,f'{room[0]} play {NAME[a]}',r,d,P)
                if not R: missing(g,size,f'{room[0]} play {NAME[a]}')
        if P:
            s=300; T=[(t,i.resize((int(i.width*s/max(i.size)),int(i.height*s/max(i.size))))) for t,i in P]; O=Image.new('RGB',(5*(s+6),((len(T)+4)//5)*(s+18)),(90,0,90)); D=ImageDraw.Draw(O)
            for k,(t,i) in enumerate(T): D.text((k%5*(s+6),k//5*(s+18)),t,fill='yellow'); O.paste(i,(k%5*(s+6),k//5*(s+18)+12))
            O.save(f'{out}/shape_{g}_{size}.png')
print('squeezed or stretched, or not 4:3 upright:',bad)
