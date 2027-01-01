# finished Steam Deck programs: change the save memory while running, then ask them to stop (as Steam does). Time to exit, code, save on disk?
import os,subprocess,time,struct,shutil,signal,tarfile
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser('~/quintet/'); R='/tmp/quintet-repo/release/'
def one(a):
    pk,exe,rom,sig=a; d=H+f'runs/term_{pk}_{sig}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); tarfile.open(R+pk+'-SteamDeck.tar.gz').extractall(d,filter='data'); b=f'{d}/{pk}-SteamDeck'
    open(d+'/s.txt','w').write('wait 100000\nquit\n')
    p=subprocess.Popen([b+'/'+exe,'--no-launcher','--rom',H+'roms/'+rom,'--script',d+'/s.txt'],cwd=b,env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software'),stdout=open(d+'/log.txt','w'),stderr=subprocess.STDOUT); time.sleep(8); alive=p.poll() is None
    t=time.time(); p.send_signal(getattr(signal,sig))
    try: rc=p.wait(20)
    except subprocess.TimeoutExpired: rc='DID NOT STOP'; p.kill()
    return f'{pk} {sig}: running {alive}, stopped after {time.time()-t:.1f} s, code {rc}, saves {sorted(os.listdir(b+"/saves")) if os.path.isdir(b+"/saves") else None}'
J=[(p,e,r,s) for p,e,r in (('SoulBlazer','SoulBlazerSNESRecomp','sb_us.sfc'),('IllusionOfGaia','GaiaSNESRecomp','iog_us.sfc'),('Terranigma','TerranigmaSNESRecomp','tn_eu.sfc')) for s in ('SIGTERM','SIGINT')]
for x in ThreadPoolExecutor(3).map(one,J): print(x)
