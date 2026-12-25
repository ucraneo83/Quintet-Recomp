from tour2 import *
from multiprocessing.pool import ThreadPool
ev0,b=intro('tn'); P={p[0]:p for p in places('tn')}; t=b+8
def go(a):
    bd,sp,m=a; G['t_'+bd+sp+'%x'%m]=(f'tnrecomp/{bd}','TerranigmaSNESRecomp','tn_eu.sfc')
    ev=list(ev0)+warp('tn',t,P[m])+[(t+k,'dump',f'x{k}') for k in (120,200,300,500)]
    rc,o,tt,d=run('t_'+bd+sp+'%x'%m,f'q_{bd}_{sp}_{m:x}','turbo on\n'+script(ev)+'quit\n',nomods=True,timeout=100,env={'TERRA_SPEED':sp}); return bd,sp,'map %x'%m,['%x'%cur('tn',wr(d,f'x{k}')) for k in (120,200,300,500)]
for r in ThreadPool(4).imap(go,[(b_,s,m) for b_ in('build','build-rc') for s in('50','60') for m in(0x252,)]): print(*r,flush=True)
