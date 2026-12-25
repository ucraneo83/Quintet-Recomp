# text speed 1, 2, 3 against 0: same inputs on all maps; memory must be the same wherever no text is typed
from boss_lib import *
import tour, port as pp
from concurrent.futures import ThreadPoolExecutor
pp.EXE=H+'/soulblazerecomp/build-rc/SoulBlazerSNESRecomp'
CFG=open(H+'/runs/base/app/config.ini').read().replace('DisableFrameDelay = 0','DisableFrameDelay = 1'); SAV=open(H+'/runs/base/app/saves/save1.sav','rb').read(); K=3
def go(j):
    ts,k=j; ev,tags,end=tour.events(tour.SP[k::K*2]); rc,o,t,d=pp.port(f'ts{ts}_{k}','turbo on\nwait 16\nloadstate 1\n'+tour.script(ev)+'wait 5\nquit\n',files={'saves/save1.sav':SAV,'config.ini':CFG,'sb_menu.ini':tour.setini(0,3).replace('textspeed=0',f'textspeed={ts}')},timeout=300); return rc
r=list(ThreadPoolExecutor(6).map(go,[(ts,k) for ts in (0,1,2,3) for k in range(K)])); print('exits',r)
for ts in (1,2,3):
    same=0;bad=[]
    for k in range(K):
        for f in sorted(glob.glob(f'{H}/runs/ts0_{k}/dump/*.wram.bin')):
            g=f.replace('ts0_',f'ts{ts}_'); a=np.fromfile(f,np.uint8); b=np.fromfile(g,np.uint8) if os.path.exists(g) else None
            if b is None: bad.append((os.path.basename(f)[:3],'missing')); continue
            n=np.nonzero(a!=b)[0]; 
            if len(n)==0: same+=1
            else: bad.append((os.path.basename(f)[:3],len(n),[hex(x) for x in n[:4]]))
    print('speed',ts,'identical',same,'different',len(bad),bad[:14])
