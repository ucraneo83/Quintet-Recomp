# all 198 Gaia scenes at 1280x800, with and without the margin refill: the original 256 columns must be identical
import g as G_
from tour2 import *
from concurrent.futures import ThreadPoolExecutor
G_.G['iog']=('gaia_refill','GaiaSNESRecomp','iog_us.sfc')
CFG=open(H+'/runs/gm1cfg.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
def wide(d,t):
    p=glob.glob(f'{d}/dump/{t}.*.wide.bgrx'); 
    if not p: return None
    w=int(p[0].split('.')[-3]); a=np.fromfile(p[0],np.uint8); return a.reshape(-1,w,4)[:224,:,2::-1]
def go(j):
    k,K,off=j; M=places('iog')[k::K]; ev,end=build('iog',M)
    rc,o,t,d=run('iog',f'gw{off}_{k}','turbo on\n'+script(ev)+'quit\n',timeout=280,files={'config.ini':CFG},env={'IOG_WS_NO_REFILL':'1'} if off else {})
    return rc,t
if __name__=='__main__':
    k0,k1,K=map(int,sys.argv[1:4])
    J=[(k,K,off) for k in range(k0,k1) for off in (0,1)]; print([(rc,round(t)) for rc,t in ThreadPoolExecutor(6).map(go,J)])
