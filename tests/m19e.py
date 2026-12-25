# Terranigma map 19c: every picture from the warp on, build 8 against build 9
from tour2 import *
from wide2 import ppm
from concurrent.futures import ThreadPoolExecutor
CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); s=0x19c; PL={p[0]:p for p in places('tn')}
def go(v):
    ev,b=intro('tn'); t=b+4; ev=list(ev)+[(b,'savestate','1'),(t,'loadstate','1')]+warp('tn',t+8,PL[s])+[(t+100,'turbo','off'),(t+162,'press','right',40),(t+205,'press','down+b',30),(t+238,'dump','19cb'),(t+240,'press','left+b',28),(t+270,'press','up',22),(t+296,'dump','19cc')]
    d=f'{H}/runs/m19e_{v}'; shutil.rmtree(d,ignore_errors=True); a=d+'/app'; os.makedirs(a+'/saves'); os.makedirs(d+'/dump'); 
    for x in ('assets','mods'): shutil.copytree(f'{H}/tnrecomp/build-rc/{x}',f'{a}/{x}')
    shutil.copy({'b8':H+'/old/tn_rc8','b9':H+'/tnrecomp/build-rc/TerranigmaSNESRecomp'}[v],a+'/T'); open(a+'/config.ini','w').write(CFG); open(d+'/s.txt','w').write('turbo on\n'+script(ev)+'wait 2\nquit\n')
    e=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SNESRECOMP_DUMP_DIR=d+'/dump',SNESRECOMP_SCREENSHOT_DIR=d+'/dump',HOME=d); e.pop('DISPLAY',None)
    subprocess.run([a+'/T','--no-launcher','--rom',H+'/roms/tn_eu.sfc','--script',d+'/s.txt'],cwd=a,env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=110)
    R=[r.split(',') for r in open(d+'/dump/presents.csv').read().split('\n')[1:] if r]; return {int(r[1])-t:p for r,p in zip(R,sorted(glob.glob(d+'/dump/*.ppm')))}
import subprocess
A,B=ThreadPoolExecutor(2).map(go,('b8','b9')); F=[f for f in sorted(set(A)&set(B)) if f>=100]; D=[]
for f in F:
    x,y=ppm(A[f]),ppm(B[f]); d=(x!=y).any(2)
    if d.any(): r,c=np.nonzero(d); D.append((f,int(d.sum()),'x',int(c.min()),int(c.max()),'y',int(r.min()),int(r.max())))
print('pictures compared one by one',len(F),'from frame',F[0],'to',F[-1],'| differ',len(D),D[:10])
if D:
    f=D[len(D)//2][0]; sheet([[ppm(A[f]),ppm(B[f])]],OUT+'m19e.png',2)
