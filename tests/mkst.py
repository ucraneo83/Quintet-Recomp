# save state right after a normal new game (nothing loaded before), made by the given program
from start import *
import port as pp
def make(exe,tag):
    pp.EXE=exe; CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); T0=7400
    o=['turbo on'];c=0
    for f,x,n in [(f,x,n) for f,x,n in new_game_inputs() if f<T0-60]:
        if f>c: o.append(f'wait {f-c}'); c=f
        o.append(f'press {x} {n}'); c=f+n+1
    o+=[f'wait {T0-c}','savestate 1','wait 10','quit']; rc,out,t,d=pp.port('mk'+tag,'\n'.join(o)+'\n',files={'config.ini':CFG},timeout=300); print(tag,rc,round(t),os.listdir(d+'/app/saves')); shutil.copy(d+'/app/saves/save1.sav',H+f'/runs/norm_{tag}.sav')
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    # one module global holds the program path, so one after the other in separate processes
    make(os.path.expanduser(sys.argv[1]),sys.argv[2])
