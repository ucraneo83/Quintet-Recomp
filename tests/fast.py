"""Fast forward in the finished program (build-rc), no window: speed, the same game, the sign, off after a state, the menu's pages.
usage (WSL): python3 tests/fast.py OUT_DIR [sb iog tn]
The keys come from a small library put before SDL: KEYS="frame:key:1,..." by the number of polls is not steady enough, so it goes by the time since the start."""
import os,sys,subprocess,shutil,re,glob,time
from PIL import Image,ImageDraw
H=os.path.expanduser('~/quintet'); R=H+'/play/run/'; out=os.path.realpath(sys.argv[1]); os.makedirs(out,exist_ok=True); W=H+'/fast'; os.makedirs(W,exist_ok=True); bad=0
G=dict(sb=('soulblazerecomp/build-rc/SoulBlazerSNESRecomp','sb_us','full_port/st/leg_wood1','sb_menu.ini',60.0988),iog=('babel/build-rc/GaiaSNESRecomp','iog_us','g_full_port/st/leg_lilly','menu.ini',60.0988),tn=('tnrecomp/build-rc/TerranigmaSNESRecomp','tn_eu','t_full_port/st/leg_ratree1','menu.ini',60.0988))
open(W+'/k.c','w').write(r'''#define _GNU_SOURCE
#include <SDL.h>
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
/* KEYS="ms:scancode:down ..." ; PAD likewise "ms:button:down" on a pretend controller (21 and 22: the triggers) */
static Uint32 t0; static int ki; static Uint8 st[512]; static int shots; static SDL_Joystick*joy;
static void tick(void){ static const char*k=(char*)1; if(k==(char*)1){k=getenv("KEYS"); t0=SDL_GetTicks(); if(getenv("PADS")){ int v=SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_GAMECONTROLLER,6,15,0); joy=SDL_JoystickOpen(v);} }
 while(k&&*k){ unsigned ms,sc,d; int n; if(sscanf(k,"%u:%u:%u%n",&ms,&sc,&d,&n)!=3||SDL_GetTicks()-t0<ms)break; k+=n; while(*k==' ')k++;
  if(joy){ if(sc>=21)SDL_JoystickSetVirtualAxis(joy,sc==21?4:5,d?32767:-32768); else SDL_JoystickSetVirtualButton(joy,sc,d); }
  else { SDL_Event e; SDL_zero(e); e.type=d?SDL_KEYDOWN:SDL_KEYUP; e.key.state=d; e.key.keysym.scancode=sc; e.key.keysym.sym=SDL_GetKeyFromScancode(sc); st[sc]=d; SDL_PushEvent(&e); } } }
int SDL_PollEvent(SDL_Event*e){ static int(*r)(SDL_Event*); if(!r)r=dlsym(RTLD_NEXT,"SDL_PollEvent"); tick(); return r(e); }
void SDL_RenderPresent(SDL_Renderer*r){ static void(*f)(SDL_Renderer*); if(!f)f=dlsym(RTLD_NEXT,"SDL_RenderPresent"); static Uint32 next; const char*d=getenv("SHOTS"); Uint32 n=SDL_GetTicks(); shots++;
 if(d&&n-t0>=next){ int w,h; SDL_GetRendererOutputSize(r,&w,&h); unsigned char*q=malloc(w*h*3); if(!SDL_RenderReadPixels(r,0,SDL_PIXELFORMAT_RGB24,q,w*3)){ char p[500]; sprintf(p,"%s/%06u.ppm",d,n-t0); FILE*o=fopen(p,"wb"); fprintf(o,"P6\n%d %d\n255\n",w,h); fwrite(q,3,w*h,o); fclose(o);} free(q); next=n-t0+1000; }
 static Uint32 last; static int was; if(n-last>=500){ if(last)fprintf(stderr,"SHOWN %u %.1f\n",n-t0,(shots-was)*1000./(n-last)); last=n; was=shots; } f(r); }
''')
subprocess.run(f'gcc -O2 -shared -fPIC -w {W}/k.c -o {W}/k.so $(sdl2-config --cflags) -ldl',shell=True,check=True)
def ok(what,good,got=''):
    global bad
    bad+=not good; print('ok  ' if good else 'BAD ',what,got,flush=True)
def go(g,secs,keys='',ini='',script='',pads=False,fresh=True,shots=True):
    ex,rom,st,mi,_=G[g]; b=H+'/'+os.path.dirname(ex); d=f'{W}/{g}'
    if fresh:
        shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/saves'); shutil.copy(H+'/'+ex,d); shutil.copy(R+st+'.sav',d+'/saves/save0.sav')
        for x in ('assets','mods','i18n'):
            if os.path.isdir(f'{b}/{x}'): shutil.copytree(f'{b}/{x}',f'{d}/{x}',symlinks=True)
        open(f'{d}/{mi}','w').write('aspect=1\n'+ini)
    shutil.rmtree(d+'/f',ignore_errors=True); os.makedirs(d+'/f')
    e=dict(os.environ,HOME=d,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DATA_DIR=d,LD_PRELOAD=W+'/k.so',KEYS=keys,SNESRECOMP_OSD_FPS='0')
    if shots: e['SHOTS']=d+'/f'
    if pads: e['PADS']='1'
    if script: e.update(QM_OPEN='30',QM_SCRIPT=script)
    p=subprocess.Popen([d+'/'+os.path.basename(ex),'--no-launcher','--rom',f'{H}/roms/{rom}.sfc'],cwd=d,env=e,stdout=open(d+'/log','w'),stderr=subprocess.STDOUT); time.sleep(secs); p.terminate(); p.wait(20)
    L=open(d+'/log',errors='replace').read(); n=re.findall(r'simulations=(\d+) presentations=(\d+) seconds=([0-9.]+)',L); P=[(int(os.path.basename(f)[:-4]),Image.open(f).convert('RGB')) for f in sorted(glob.glob(d+'/f/*.ppm'))]
    return (int(n[-1][0]),int(n[-1][1]),float(n[-1][2])) if n else (0,0,1),P,[(int(a),float(b)) for a,b in re.findall(r'SHOWN (\d+) ([0-9.]+)',L)],L
TAB=43; LOADS='.'*6+'DDDDDDD..A..DA'          # the menu opens by itself and loads the state in slot 1
for g in sys.argv[2:] or G:
    S=[]; base=go(g,8,script=LOADS)[0]; rate=base[0]/base[2]; ok(f'{g}: without it',48<rate<62,f'{rate:.1f} pictures of the game a second')
    for k,(name,want) in enumerate((('2X',2),('3X',3),('4X',4),('MAX',None))):
        r,P,sh,L=go(g,8,f'3000:{TAB}:1 3100:{TAB}:0',f'fastspeed={k}\n',LOADS); fast=r[0]-rate*3; f=fast/(r[2]-3)/rate; vis=[v for t,v in sh if 4000<t<7800]; vis=sum(vis)/max(1,len(vis)); ok(f'{g}: {name}',(abs(f-want)<.3 or want==4 and f>3.2 if want else f>3.2) and 40<vis<75,f'{f:.2f} times as fast, {vis:.0f} pictures a second shown'); S+=[(f'{g} {name} {t}',i) for t,i in P if 4500<t<6000][:1]
    r,P,sh,L=go(g,8,f'3000:{TAB}:1 5000:{TAB}:0','fasthold=1\nfastspeed=1\n',LOADS); f=(r[0]-rate*r[2])/rate/2+1; ok(f'{g}: HOLD 3X for two seconds',abs(f-3)<.4,f'{f:.2f}'); S+=[(f'{g} after HOLD {t}',i) for t,i in P if t>6000][:1]
    r,P,sh,L=go(g,8,'3000:22:1 3100:22:0 5000:22:1 5100:22:0','fastspeed=0\n',LOADS,pads=True); f=(r[0]-rate*r[2])/rate/2+1; ok(f'{g}: R2 on, two seconds later off',abs(f-2)<.3,f'{f:.2f}'); c=open(f'{W}/{g}/config.ini').read(); ok(f'{g}: R2 is written down',re.search(r'(?m)^Turbo = R2\s*$',c[c.index('[GamepadMap]'):]) is not None)
    r,P,sh,L=go(g,8,f'300:{TAB}:1 400:{TAB}:0','',LOADS); f=r[0]/rate/r[2]; ok(f'{g}: on before a state is loaded, off after it',f<1.25,f'{f:.2f}')
    w='.'*10; r,P,sh,L=go(g,9,'','','.'*4+'DDDDD..A'+w+'DDDDD'+w+'R'+w+'D'+w+'R'+'.'*90); S+=[(f'{g} controls {t}',i) for t,i in P if 5500<t<8800][:1]
    r,P,sh,L=go(g,7,'','','.'*4+'DDDDD..A..D..A'+w+'D'*12+'.'*90); S+=[(f'{g} controller {t}',i) for t,i in P if t>4500][:1]; r,P,sh,L=go(g,7,'','','.'*4+'DDDDD..A..A'+w+'D'*12+'.'*90); S+=[(f'{g} keyboard {t}',i) for t,i in P if t>4500][:1]
    O=Image.new('RGB',(4*420,((len(S)+3)//4)*330),(90,0,90)); D=ImageDraw.Draw(O)
    for k,(t,i) in enumerate(S): i=i.resize((412,int(i.height*412/i.width))); D.text((k%4*420,k//4*330),t,fill='yellow'); O.paste(i,(k%4*420,k//4*330+12))
    O.save(f'{out}/fast_{g}.png')
print('faults:',bad); sys.exit(bool(bad))
