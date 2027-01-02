"""Does the game keep its full speed on a slow display (the Steam Deck's frame limit)? Starts the finished programs without a window on a pretended display of 30, 40, 45, 60 and 90
pictures a second (screen_shim.c, ActRaiser 1's, put before SDL), lets them play their opening and reads game steps and pictures from what they print on leaving.
python3 pace.py [sb iog tn] [old]   (WSL; old: the released Deck packages before the cure, have to FAIL at 30, 40 and 45; about 15 s a display; ticket)"""
import os,subprocess,sys,time,signal,re,tempfile,shutil
H=os.path.expanduser('~/quintet/'); OLD='old' in sys.argv; W=[a for a in sys.argv[1:] if a!='old'] or ['sb','iog','tn']; T=float(os.environ.get('SECONDS_EACH','10')); src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'exitq.py'),encoding='utf-8').read()
G=dict(sb=('soulblazerecomp','SoulBlazerSNESRecomp'),iog=('babel','GaiaSNESRecomp'),tn=('tnrecomp','TerranigmaSNESRecomp')); ROM=eval(os.environ.get('ROMS','None')) or dict(sb='sb_us.sfc',iog='iog_us.sfc',tn='tn_eu.sfc'); bad=0
Z=tempfile.mkdtemp(prefix='pace_shim_'); subprocess.run(['cc','-O2','-shared','-fPIC',os.path.dirname(os.path.abspath(__file__))+'/screen_shim.c','-o',Z+'/screen.so','-ldl','-lm'],check=True)
PK=dict(sb='SoulBlazer',iog='IllusionOfGaia',tn='Terranigma')
if OLD:
    for g in W: subprocess.run(['tar','xzf',os.environ.get('OLD_DIR',os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/release')+f'/{PK[g]}-SteamDeck.tar.gz','-C',Z],check=True)
def start(g,hz):
    d=tempfile.mkdtemp(prefix=f'pace_{g}_{hz}_'); e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',HOME=d,LD_PRELOAD=Z+'/screen.so',SCREEN_HZ=str(hz)); e.pop('DISPLAY',None)
    a,x=G[g]; exe=f'{Z}/{PK[g]}-SteamDeck/{x}' if OLD else f'{H}{a}/build-rc/{x}'
    return d,subprocess.Popen([exe,'--no-launcher','--rom',H+'roms/'+ROM[g]],cwd=d,env=e,stdout=open(d+'/out','w'),stderr=subprocess.STDOUT)
for hz in [float(x) for x in os.environ.get('SCREENS','30,40,50,57,59.94,60,90').split(',')]:
    L=[(g,*start(g,hz)) for g in W]; time.sleep(T)
    for g,d,p in L: p.send_signal(signal.SIGTERM)
    for g,d,p in L:
        try: p.wait(8)
        except subprocess.TimeoutExpired: p.kill()
        t=open(d+'/out',errors='replace').read(); m=re.search(r'simulations=(\d+) presentations=(\d+) seconds=([\d.]+)',t); k=re.search(r'left out for a slower screen: (\d+)',t)
        if not m: print(f'FAULT {g} {hz}: no totals, code {p.returncode}',t[-300:]); bad+=1; continue
        s,n,sec=int(m[1]),int(m[2]),float(m[3]); ok=59<=s/sec<=61 and n/sec>min(hz,60)*.93 and (hz<59 or not k or int(k[1])<4); bad+=not ok
        print('ok   ' if ok else 'FAULT',g,f'display {hz}: {s/sec:.1f} game steps, {n/sec:.1f} pictures a second,',k[1]+' left out' if k else ''); shutil.rmtree(d,ignore_errors=True)
shutil.rmtree(Z,ignore_errors=True); print('faults:',bad); sys.exit(bad>0)
