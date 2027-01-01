"""Pictures of the start screen (no ROM yet, the list of files, the ROM found), of the start and of every page of the settings menu, from the finished Steam Deck packages, at 1280 x 800 as they reach the screen, with the
settings they come with.
usage: run.sh ui_shots.py OUT_DIR sb|iog|tn ...     (Linux; the packages from release/, a small library made here catches SDL_RenderPresent)
A picture is kept when it has stood still for three presentations and is a new one. Names: deck_<game>_<page>.png"""
import sys,os,subprocess,shutil,glob
from PIL import Image
H=os.path.expanduser('~/quintet'); R=os.path.realpath(os.path.dirname(os.path.abspath(__file__))+'/../../release'); W=H+'/uishots'+('_'+sys.argv[2] if len(sys.argv)==3 else '')
G=dict(sb=('SoulBlazer','SoulBlazerSNESRecomp','sb_us'),iog=('IllusionOfGaia','GaiaSNESRecomp','iog_us'),tn=('Terranigma','TerranigmaSNESRecomp','tn_eu'))
C=r'''#define _GNU_SOURCE
#include <SDL.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static unsigned char *now,*was,*kept; static int same,n,w,h;
static void look(SDL_Renderer*r){ int a,b; SDL_GetRendererOutputSize(r,&a,&b); if(a!=w||b!=h){w=a;h=b;now=realloc(now,w*h*3);was=realloc(was,w*h*3);kept=calloc(w*h,3);same=0;}
 if(SDL_RenderReadPixels(r,0,SDL_PIXELFORMAT_RGB24,now,w*3))return; same=memcmp(now,was,w*h*3)?0:same+1; unsigned char*t=was;was=now;now=t;
 if(same==3&&memcmp(was,kept,w*h*3)){ char p[600]; snprintf(p,600,"%s/f%03d.ppm",getenv("UI_SHOTS"),n++); FILE*f=fopen(p,"wb"); fprintf(f,"P6\n%d %d\n255\n",w,h); fwrite(was,3,w*h,f); fclose(f); memcpy(kept,was,w*h*3);} }
SDL_Window*SDL_CreateWindow(const char*t,int x,int y,int a,int b,Uint32 f){ static SDL_Window*(*real)(const char*,int,int,int,int,Uint32); if(!real)real=dlsym(RTLD_NEXT,"SDL_CreateWindow"); return real(t,x,y,1280,800,f); }
void SDL_SetWindowSize(SDL_Window*w_,int a,int b){ static void(*real)(SDL_Window*,int,int); if(!real)real=dlsym(RTLD_NEXT,"SDL_SetWindowSize"); real(w_,1280,800); }
void SDL_RenderPresent(SDL_Renderer*r){ static void(*real)(SDL_Renderer*); if(!real)real=dlsym(RTLD_NEXT,"SDL_RenderPresent"); look(r); real(r); }
'''
out=os.path.realpath(sys.argv[1]); os.makedirs(out,exist_ok=True); os.makedirs(W,exist_ok=True); open(W+'/s.c','w').write(C)
subprocess.run(f'gcc -O2 -shared -fPIC -w {W}/s.c -o {W}/s.so $(sdl2-config --cflags) -ldl',shell=True,check=True); w='.'*12          # a page stands for 48 passes
# SETTINGS, then each page with its first line chosen; CONTROLS goes on to the page CONTROLLER
P=[('settings',''),('picture','A'),('widescreen','BDA'),('accessibility','BDA'),('controls','BDDDA'),('controller','DA'),('gameoptions','BBDA'),('savestates','BDA')]
for g in sys.argv[2:]:
    n,x,rom=G[g]; d=f'{W}/{g}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/f'); subprocess.run(['tar','xzf',f'{R}/{n}-SteamDeck.tar.gz','-C',d],check=True); b=f'{d}/{n}-SteamDeck'; os.makedirs(d+'/home'); shutil.copy(f'{H}/roms/{rom}.sfc',d+'/home/My own ROM.sfc'); v='.'*14
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d+'/home',START_SCRIPT=v+'A'+v+'A'+v+'A',LD_PRELOAD=W+'/s.so',UI_SHOTS=d+'/f',QM_HINT='1',QM_TOUCH='1',QM_OPEN='300',QM_SCRIPT=w+w.join(k for _,k in P[1:]).replace('BBDA'+w,'BBDA'+w+('UU'+w if g=='iog' else ''))+w+'...',QM_SHARP='1')
    p=subprocess.Popen([b+'/'+x],cwd=b,env=e,stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT)
    try: p.wait(int(os.environ.get('T','40')))
    except subprocess.TimeoutExpired: p.terminate(); p.wait()
    F=sorted(glob.glob(d+'/f/*.ppm')); print(g,len(F),'pictures')
    for i,f in enumerate(F): Image.open(f).save(f'{out}/raw_{g}_{i:02d}.png')
