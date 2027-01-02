"""Is the start window ever seen without a picture? It was black for a few pictures at launch (the user's Steam Deck). Notes what a finished program asks of SDL: window opened (hidden or not),
first picture, shown. Wanted for the start screen: opened hidden, a picture, then shown.   python3 first_picture.py PROGRAM [PROGRAM ...]   (WSL, 3 s each; exit 1 = seen empty)"""
import os,subprocess,sys,tempfile,time,signal
Z=tempfile.mkdtemp(prefix='first_'); open(Z+'/f.c','w').write(r'''#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>
#include <stdio.h>
#define REAL(T,n) static T real; if (!real) real = (T)dlsym(RTLD_NEXT, n)
static int shown;
void *SDL_CreateWindow(const char *t,int x,int y,int w,int h,uint32_t f){ typedef void*(*F)(const char*,int,int,int,int,uint32_t); REAL(F,"SDL_CreateWindow"); shown=0; fprintf(stderr,"[w] open %s%s %dx%d\n",f&8?"hidden":"SEEN",f&0x1001?" fullscreen":"",w,h); return real(t,x,y,w,h,f); }
void SDL_ShowWindow(void*w){ typedef void(*F)(void*); REAL(F,"SDL_ShowWindow"); fprintf(stderr,"[w] show\n"); real(w); }
void SDL_RenderPresent(void*r){ typedef void(*F)(void*); REAL(F,"SDL_RenderPresent"); if(shown<3){shown++; fprintf(stderr,"[w] picture\n");} real(r); }
''')
subprocess.run(['cc','-shared','-fPIC','-w',Z+'/f.c','-o',Z+'/f.so','-ldl'],check=True); bad=0
for exe in sys.argv[1:]:
    for desk in ('','gamescope'):
        d=tempfile.mkdtemp(prefix='first_run_'); e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d,LD_PRELOAD=Z+'/f.so',START_SCRIPT='.'*400,XDG_CURRENT_DESKTOP=desk); e.pop('DISPLAY',None)
        p=subprocess.Popen([os.path.abspath(exe)],cwd=d,env=e,stdout=open(d+'/o','w'),stderr=subprocess.STDOUT); time.sleep(1.5); p.send_signal(signal.SIGTERM)
        try: p.wait(6)
        except subprocess.TimeoutExpired: p.kill()
        L=[x[4:] for x in open(d+'/o',errors='replace').read().split('\n') if x.startswith('[w] ')]; ok=len(L)>3 and L[0].startswith('open hidden') and L[1:4]==['picture','show','picture']; bad+=not ok
        print('ok   ' if ok else 'EMPTY',os.path.basename(exe),desk or 'desktop','|',' > '.join(L[:6]))
sys.exit(bad>0)
