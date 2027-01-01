"""The MENU button for touch screens in the finished program (build-rc) at the size of a Steam Deck, and the CRT filter gone.
usage (WSL): python3 tests/menu_button.py OUT_DIR [sb iog tn]      GL=1: through OpenGL (SDL's offscreen driver)
A small library put before SDL clicks at a place of the window at a time (CLICKS="ms:x:y ...") and keeps the window's picture every half second.
What a finger does on a real Steam Deck (touch, or the click of a mouse that Gaming Mode makes of it) is not covered."""
import os,sys,subprocess,shutil,re,glob,time
from PIL import Image,ImageDraw
H=os.path.expanduser('~/quintet'); R=H+'/play/run/'; out=os.path.realpath(sys.argv[1]); os.makedirs(out,exist_ok=True); W=H+'/mbutton'; os.makedirs(W,exist_ok=True); bad=0; GLW=os.environ.get('GL')=='1'
G=dict(sb=('soulblazerecomp/build-rc/SoulBlazerSNESRecomp','sb_us','full_port/st/leg_wood1','sb_menu.ini'),iog=('babel/build-rc/babel-recomp','iog_us','g_full_port/st/leg_lilly','menu.ini'),tn=('tnrecomp/build-rc/TerranigmaSNESRecomp','tn_eu','t_full_port/st/leg_ratree1','menu.ini'))
open(W+'/m.c','w').write(r'''#define _GNU_SOURCE
#include <SDL.h>
#include <SDL_opengl.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
static Uint32 t0,next; static int ww,wh;
SDL_Window*SDL_CreateWindow(const char*t,int x,int y,int a,int b,Uint32 f){ static SDL_Window*(*r)(const char*,int,int,int,int,Uint32); if(!r)r=dlsym(RTLD_NEXT,"SDL_CreateWindow"); return r(t,x,y,ww?ww:(ww=atoi(getenv("WIN_W"))),wh?wh:(wh=atoi(getenv("WIN_H"))),f); }
void SDL_SetWindowSize(SDL_Window*w,int a,int b){ static void(*r)(SDL_Window*,int,int); if(!r)r=dlsym(RTLD_NEXT,"SDL_SetWindowSize"); r(w,ww,wh); }
int SDL_PollEvent(SDL_Event*e){ static int(*r)(SDL_Event*); static const char*k=(char*)1; if(!r)r=dlsym(RTLD_NEXT,"SDL_PollEvent"); if(k==(char*)1){k=getenv("CLICKS");t0=SDL_GetTicks();}
 while(k&&*k){ unsigned ms,x,y; int n; if(sscanf(k,"%u:%u:%u%n",&ms,&x,&y,&n)!=3||SDL_GetTicks()-t0<ms)break; k+=n; while(*k==' ')k++; for(int d=1;d>=0;d--){ SDL_Event v; SDL_zero(v); v.type=d?SDL_MOUSEBUTTONDOWN:SDL_MOUSEBUTTONUP; v.button.button=SDL_BUTTON_LEFT; v.button.state=d; v.button.clicks=1; v.button.x=x; v.button.y=y; SDL_PushEvent(&v); } fprintf(stderr,"CLICK %u\n",ms); }
 return r(e); }
static void keep(unsigned char*q,int w,int h,int up){ char p[500]; sprintf(p,"%s/%06u.ppm",getenv("SHOTS"),SDL_GetTicks()-t0); FILE*o=fopen(p,"wb"); fprintf(o,"P6\n%d %d\n255\n",w,h); for(int y=0;y<h;y++)fwrite(q+(up?h-1-y:y)*w*3,3,w,o); fclose(o); }
static int due(void){ Uint32 n=SDL_GetTicks()-t0; if(!t0||n<next)return 0; next=n+500; return 1; }
void SDL_RenderPresent(SDL_Renderer*r){ static void(*f)(SDL_Renderer*); if(!f)f=dlsym(RTLD_NEXT,"SDL_RenderPresent"); if(due()){ int w,h; SDL_GetRendererOutputSize(r,&w,&h); unsigned char*q=malloc(w*h*3); if(!SDL_RenderReadPixels(r,0,SDL_PIXELFORMAT_RGB24,q,w*3))keep(q,w,h,0); free(q); } f(r); }
void SDL_GL_SwapWindow(SDL_Window*v){ static void(*f)(SDL_Window*); if(!f)f=dlsym(RTLD_NEXT,"SDL_GL_SwapWindow"); if(due()){ int w,h; SDL_GL_GetDrawableSize(v,&w,&h); unsigned char*q=malloc(w*h*3); void(*rp)(int,int,int,int,int,int,void*)=SDL_GL_GetProcAddress("glReadPixels"); void(*ps)(int,int)=SDL_GL_GetProcAddress("glPixelStorei"); ps(GL_PACK_ALIGNMENT,1); rp(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE,q); keep(q,w,h,1); free(q); } f(v); }
''')
subprocess.run(f'gcc -O2 -shared -fPIC -w {W}/m.c -o {W}/m.so $(sdl2-config --cflags) -ldl',shell=True,check=True)
def ok(what,good,got=''):
    global bad
    bad+=not good; print('ok  ' if good else 'BAD ',what,got,flush=True)
def go(g,secs,clicks='',ini='',touch='1',script='',conf='',size=(1280,800)):
    ex,rom,st,mi=G[g]; b=H+'/'+os.path.dirname(ex); d=f'{W}/{g}'
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/saves'); os.makedirs(d+'/f'); shutil.copy(H+'/'+ex,d); shutil.copy(R+st+'.sav',d+'/saves/save0.sav')
    for x in ('assets','mods','i18n'):
        if os.path.isdir(f'{b}/{x}'): shutil.copytree(f'{b}/{x}',f'{d}/{x}',symlinks=True)
    open(f'{d}/{mi}','w').write('aspect=1\n'+ini)
    if conf or GLW: open(d+'/config.ini','w').write('[Graphics]\n'+('Renderer = opengl\nOutputMethod = OpenGL\n' if GLW else '')+conf)
    e=dict(os.environ,HOME=d,SDL_VIDEODRIVER='offscreen' if GLW else 'dummy',SDL_AUDIODRIVER='dummy',SNESRECOMP_DATA_DIR=d,LD_PRELOAD=W+'/m.so',CLICKS=clicks,SHOTS=d+'/f',WIN_W=str(size[0]),WIN_H=str(size[1]),QM_TOUCH=touch)
    e.pop('SteamDeck',None)
    if not GLW: e['SDL_RENDER_DRIVER']='software'
    if script: e.update(QM_OPEN='30',QM_SCRIPT=script)
    p=subprocess.Popen([d+'/'+os.path.basename(ex),'--no-launcher','--rom',f'{H}/roms/{rom}.sfc'],cwd=d,env=e,stdout=open(d+'/log','w'),stderr=subprocess.STDOUT); time.sleep(secs); p.terminate(); p.wait(20)
    L=open(d+'/log',errors='replace').read(); ev=re.findall(r'CLICK (\d+)|game menu (OPEN|CLOSED)',L); ev=[a or b for a,b in ev]
    return [(int(os.path.basename(f)[:-4]),Image.open(f).convert('RGB')) for f in sorted(glob.glob(d+'/f/*.ppm'))],ev,L,d,mi
def there(i):          # the word MENU: bright dots in the middle of the button; the ring around it
    w,h=i.size; u=min(w,h); m=.066*u; r=.056*u; box=i.crop((int(m-r*.75),int(m-r*.25),int(m+r*.75),int(m+r*.25))).convert('L'); return sum(v>200 for v in box.tobytes())/(box.width*box.height)
def at(P,t): return min(P,key=lambda p:abs(p[0]-t))[1]
B='53:53'; w='.'*10
for g in sys.argv[2:] or G:
    S=[]
    P,ev,L,d,mi=go(g,8,f'2500:{B} 2600:{B} 4500:{B} 5500:700:400'); S+=[('in play',at(P,2000)),('menu open',at(P,4000))]
    if GLW: ok(f'{g}: drawn by OpenGL','OpenGL' in L or 'opengl' in L.lower(),'')
    a=[there(i) for t,i in P if 1000<t<7000]; ok(f'{g}: the button is there all the time, {len(a)} pictures',len(a)>5 and min(a)>.1,f'{min(a or [0]):.2f}')
    ok(f'{g}: a press opens, the same touch again does nothing, a press closes, a press in the picture does nothing',ev==['2500','OPEN','2600','4500','CLOSED','5500'],ev)
    P,ev,L,d,mi=go(g,8,script='.'*6+'DDDDDD..A..DA'); S+=[('over the game',at(P,7000))]; at(P,7000).save(f'{out}/deck{"_gl" if GLW else ""}_{g}_play.png')
    for k,n in ((0,'AUTO'),(2,'16:9'),(3,'16:10'),(4,'21:9')): P,ev,L,d,mi=go(g,7,ini=f'aspect={k}\n',script='.'*6+'DDDDDD..A..DA'); S+=[('SHAPE '+n,at(P,6200))]
    P,ev,L,d,mi=go(g,11,f'2000:{B} 3000:{B} 4000:{B}','menubutton=0\n'); q={t:there(i) for t,i in P}; S+=[('hidden',at(P,1400)),('hidden, place tapped',at(P,2800))]
    ok(f'{g}: hidden: not there',max([v for t,v in q.items() if t<1900] or [1])<.1); ok(f'{g}: a tap on its place shows it and opens nothing, the next one opens, the next closes',ev==['2000','3000','OPEN','4000','CLOSED'],ev)
    ok(f'{g}: ... and after a few seconds it is gone',there(at(P,2600))>.1 and there(at(P,10200))<.1,f'{there(at(P,2600)):.2f} {there(at(P,10200)):.2f}')
    P,ev,L,d,mi=go(g,6,f'2500:{B}',touch='0'); ok(f'{g}: no touch screen: no button, a click does nothing',ev==['2500'] and max(there(i) for t,i in P if t>1000)<.1,ev)
    P,ev,L,d,mi=go(g,8,'','',script='.'*4+'DDDD..A'+w+'D'*7+w*3+'R'+w*3+'.'*100); S+=[('CONTROLS',at(P,3300)),('CONTROLS after',at(P,7000))]; ok(f'{g}: the line hides it and writes it down','menubutton=0' in open(f'{d}/{mi}').read() and there(at(P,7000))<.1)
    P,ev,L,d,mi=go(g,6,'','',touch='0',script='.'*4+'DDDD..A'+w+'D'*7+'.'*100); S+=[('CONTROLS, no touch',at(P,5500))]
    P,ev,L,d,mi=go(g,6,'','crtscan=55\n',conf='Shader = assets/shaders/crt.glslp\n',script='.'*4+'A'+'.'*100); c=open(d+'/config.ini').read(); S+=[('PICTURE, a CRT filter had been chosen',at(P,5500))]; ok(f'{g}: an old choice of the CRT filter is dropped',not re.search(r'(?m)^Shader[ \t]*=[ \t]*\S',c),re.findall(r'(?m)^Shader.*',c))
    for z in ((1920,1080),(800,1280)): P,ev,L,d,mi=go(g,4,'',size=z); S+=[('%dx%d'%z,at(P,3500))]; ok(f'{g}: {z[0]}x{z[1]}',there(at(P,3500))>.08,f'{there(at(P,3500)):.2f}')
    O=Image.new('RGB',(5*420,((len(S)+4)//5)*290),(90,0,90)); D=ImageDraw.Draw(O)
    for k,(t,i) in enumerate(S): i=i.copy(); i.thumbnail((412,272)); D.text((k%5*420,k//5*290),f'{g} {t}',fill='yellow'); O.paste(i,(k%5*420,k//5*290+13))
    O.save(f'{out}/button{"_gl" if GLW else ""}_{g}.png'); S[1][1].save(f'{out}/deck{"_gl" if GLW else ""}_{g}_menu.png')
print('faults:',bad); sys.exit(bool(bad))
