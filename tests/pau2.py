# from a normal start (no saved state): pause twice, list the commands to the sound chip
from start import *
import port as pp
from concurrent.futures import ThreadPoolExecutor
CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); T0=7400
def one(j):
    ev=[(f,x,n) for f,x,n in new_game_inputs() if f<T0-60]+[(T0,'start',5),(T0+120,'start',5)]; o=['turbo on'];c=0
    for f,x,n in ev:
        if f>c: o.append(f'wait {f-c}'); c=f
        o.append(f'press {x} {n}'); c=f+n+1
    o+=['wait 100','quit']; d=f'{H}/runs/pau2{j[1]}'; EXE=j[0]
    os.makedirs(d,exist_ok=True); b=d+'/app'; shutil.rmtree(b,ignore_errors=True); os.makedirs(b); shutil.copy(EXE,b+'/g'); os.symlink(H+'/soulblazerecomp/build/assets',b+'/assets'); shutil.copytree(H+'/soulblazerecomp/build/mods',b+'/mods'); open(b+'/config.ini','w').write(CFG); open(d+'/s.txt','w').write('\n'.join(o)+'\n')
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_PORT_LOG='1'); e.pop('DISPLAY',None)
    p=subprocess.run(f"./g --no-launcher --rom {ROM} --script {d}/s.txt 2>&1 | grep -aE 'CW .* 0$|MSU' | tail -6",shell=True,cwd=b,env=e,capture_output=True,text=True,timeout=300); print(j[1],[l.split()[2] for l in p.stdout.splitlines() if 'CW' in l],flush=True)
list(ThreadPoolExecutor(2).map(one,[(H+'/old/sb_new6','old'),(H+'/old/sb_new8','new')]))
