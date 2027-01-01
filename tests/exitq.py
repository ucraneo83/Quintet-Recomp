# Finished Steam Deck package: does it end when told to, whatever happens to the output of the program that started it, in the game and on the start screen, and when the display hangs?
# python3 exitq.py Terranigma release/Terranigma-SteamDeck.tar.gz TAG      (WSL, about 40 s; exit 1 = it hung)
import os,sys,subprocess,time,signal,shutil,tarfile
H=os.path.expanduser('~/quintet/'); nm=sys.argv[1]; tgz=sys.argv[2]; rom,ex={'IllusionOfGaia':('iog_us.sfc','GaiaSNESRecomp'),'SoulBlazer':('sb_us.sfc','SoulBlazerSNESRecomp'),'Terranigma':('tn_eu.sfc','TerranigmaSNESRecomp')}[nm]
root=H+'runs/exitq_'+nm+sys.argv[3]; shutil.rmtree(root,ignore_errors=True); os.makedirs(root); N=iter(range(99))
open(root+'/h.c','w').write('#define _GNU_SOURCE\n#include <dlfcn.h>\n#include <time.h>\n#include <unistd.h>\nvoid SDL_RenderPresent(void*r){ static void(*real)(void*); static time_t t; if(!real){real=dlsym(RTLD_NEXT,"SDL_RenderPresent");t=time(0);} if(time(0)-t>2) for(;;) sleep(1); real(r); }\n')
subprocess.run(['gcc','-shared','-fPIC','-w',root+'/h.c','-o',root+'/h.so','-ldl'],check=True); bad=[]
def one(kind,secs,how,start=False,hang=False):
    own=f'{root}/{next(N)}'; tarfile.open(tgz).extractall(own); b=f'{own}/{nm}-SteamDeck'; exe=b+'/'+ex          # a folder for each: they write rom.cfg and saves
    env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=own); env.pop('DISPLAY',None)
    if start: env['START_SCRIPT']='.'*9000          # or it opens no start screen without a display
    if hang: env['LD_PRELOAD']=root+'/h.so'          # the display takes no more pictures after two seconds
    args=[exe] if start else [exe,'--no-launcher','--rom',H+'roms/'+rom]; r=w=None
    if start and os.path.exists(b+'/rom.cfg'): os.remove(b+'/rom.cfg')
    if kind=='file': out=open(own+'/o.txt','w')
    else:
        r,w=os.pipe()
        if kind=='full':                       # the reader has stopped and the pipe is full
            os.set_blocking(w,False)
            try:
                while 1: os.write(w,b'x'*4096)
            except BlockingIOError: pass
            os.set_blocking(w,True)
        out=w
    p=subprocess.Popen(args,cwd=b,env=env,stdout=out,stderr=out)
    if w is not None: os.close(w)
    if kind=='closed': os.close(r); r=None
    time.sleep(secs); alive=p.poll() is None; t=time.time(); p.send_signal(how)
    try: rc=p.wait(12); res='ended after %.1f s, code %s'%(time.time()-t,rc)
    except subprocess.TimeoutExpired:
        res='HANGS: '+str([open(f'/proc/{p.pid}/task/{x}/comm').read().strip()+':'+open(f'/proc/{p.pid}/task/{x}/wchan').read() for x in os.listdir(f'/proc/{p.pid}/task')]); p.kill(); p.wait(); bad.append(kind)
    if r is not None: os.close(r)
    if not alive: bad.append('gone before it was asked'); print(nm,kind,'GONE BEFORE, code',p.returncode)
    print(nm,'start screen' if start else 'game','display hangs' if hang else '',kind,how.name,'alive before',alive,'|',res,flush=True)
from concurrent.futures import ThreadPoolExecutor
J=[(k,5,h) for k in ('file','pipe','closed','full') for h in (signal.SIGTERM,signal.SIGINT)]+[(k,4,signal.SIGTERM,True) for k in ('pipe','full')]+[('pipe',5,signal.SIGTERM,s,True) for s in (False,True)]
with ThreadPoolExecutor(3) as e: list(e.map(lambda a:one(*a),J))
print('faults:',len(bad)); sys.exit(bool(bad))
