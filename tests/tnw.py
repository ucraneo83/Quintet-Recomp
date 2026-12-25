# Terranigma scenes at 1280x800, given program. usage: tnw.py program tag scene,scene,...
from tour2 import *
import g as G_
from gw import wide
exe=os.path.expanduser(sys.argv[1]); tag=sys.argv[2]; bd=H+'/tnw_'+tag
def go(want,name,dumps=('b','c')):
    CFG=open(H+'/runs/boot_tn/app/config.ini').read().replace('WindowSize = Auto','WindowSize = 1280x800').replace('DisableFrameDelay = 0','DisableFrameDelay = 1')
    PL={p[0]:p for p in places('tn')}; ev,b=intro('tn'); ev=list(ev)+[(b,'savestate','1')]; t=b+4; T=[]
    for s in want:
        if s not in PL: continue
        ev+=[(t,'loadstate','1')]+warp('tn',t+8,PL[s])+[(t+162,'press','right',40),(t+205,'press','down+b',30),(t+238,'dump',f'{s:03x}b'),(t+240,'press','left+b',28),(t+270,'press','up',22),(t+296,'dump',f'{s:03x}c')]; t+=300; T+=[f'{s:03x}b',f'{s:03x}c']
    return (T,)+run('tn',name,'turbo on\n'+script(ev)+'wait 5\nquit\n',timeout=600,files={'config.ini':CFG})
def setup():
    if not os.path.isdir(bd): os.makedirs(bd); [shutil.copytree(f'{H}/tnrecomp/build-rc/{x}',f'{bd}/{x}') for x in ('assets','mods')]
    (os.path.exists(bd+"/TerranigmaSNESRecomp") and os.environ.get("KEEP")) or shutil.copy(exe,bd+'/TerranigmaSNESRecomp'); G_.G['tn']=(f'tnw_{tag}','TerranigmaSNESRecomp','tn_eu.sfc')
if __name__=='__main__':
    setup(); T,rc,o,tm,d=go([int(x,16) for x in sys.argv[3].split(',')],f'tnw_{tag}_{sys.argv[4]}'); print(tag,sys.argv[4],'exit',rc,round(tm),len(T),flush=True)
